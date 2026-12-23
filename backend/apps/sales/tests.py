from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from apps.accounts.models import Branch
from apps.catalog.models import Category, Product
from apps.inventory.models import StockBalance, StockMovement
from apps.customers.models import Customer, CustomerAccountEntry
from .models import Sale, SaleItem, SaleReturn

User = get_user_model()


class SalesAPITests(TestCase):
    def setUp(self):
        self.branch = Branch.objects.create(code="nairobi", name="Nairobi")
        self.cashier = User.objects.create_user(username="cashier", password="pass12345", role="cashier", branch=self.branch)
        self.manager = User.objects.create_user(username="manager", password="pass12345", role="manager", branch=self.branch)
        self.other_branch = Branch.objects.create(code="mombasa", name="Mombasa")
        self.category = Category.objects.create(name="Filters")
        self.product = Product.objects.create(sku="FLT-01", name="Oil Filter", category=self.category, cost_price=Decimal("300"), selling_price=Decimal("500"))
        self.balance = StockBalance.objects.create(branch=self.branch, product=self.product, quantity_on_hand=10)
        self.client = APIClient()
        self.client.force_authenticate(self.cashier)

    def authenticate_manager(self):
        self.client.force_authenticate(self.manager)

    def checkout_payload(self, **overrides):
        data = {
            "sale_number": "POS-1001", "payment_method": "cash",
            "items": [{"product": self.product.pk, "quantity": 2}],
        }
        data.update(overrides)
        return data

    def test_checkout_links_customer_and_uses_database_snapshot(self):
        customer = Customer.objects.create(name="Fleet Garage", phone="+254712345678")
        response = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(customer=customer.pk, customer_name="Forged Name", customer_phone="000"), format="json")
        self.assertEqual(response.status_code, 201, response.data)
        sale = Sale.objects.get(pk=response.data["id"])
        self.assertEqual(sale.customer_id, customer.pk)
        self.assertEqual(sale.customer_name, "Fleet Garage")
        self.assertEqual(sale.customer_phone, "+254712345678")
        self.assertEqual(response.data["customer_id"], customer.pk)

    def test_customer_history_only_returns_linked_sales(self):
        customer = Customer.objects.create(name="History Garage", phone="+254711111111")
        created = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(customer=customer.pk), format="json")
        self.assertEqual(created.status_code, 201, created.data)
        response = self.client.get(f"/api/v1/customers/{customer.pk}/sales/")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["customer_id"], customer.pk)

    def test_checkout_rejects_archived_customer(self):
        customer = Customer.objects.create(name="Archived Garage", phone="+254700000000", is_active=False)
        response = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(customer=customer.pk), format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Sale.objects.count(), 0)

    def test_checkout_calculates_total_and_decrements_stock(self):
        response = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(), format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Decimal(response.data["total"]), Decimal("1000.00"))
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.quantity_on_hand, 8)
        movement = StockMovement.objects.get(reference="POS-1001")
        self.assertEqual(movement.movement_type, StockMovement.MovementType.SALE)
        self.assertEqual(movement.balance_after, 8)

    def test_checkout_rejects_insufficient_stock_without_partial_changes(self):
        response = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(items=[{"product": self.product.pk, "quantity": 99}]), format="json")
        self.assertEqual(response.status_code, 400)
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.quantity_on_hand, 10)
        self.assertEqual(Sale.objects.count(), 0)

    def test_idempotency_key_returns_existing_sale(self):
        payload = self.checkout_payload(idempotency_key="checkout-abc")
        first = self.client.post("/api/v1/sales/checkout/", payload, format="json")
        second = self.client.post("/api/v1/sales/checkout/", payload, format="json")
        self.assertEqual(first.status_code, 201, first.data)
        self.assertEqual(second.status_code, 200, second.data)
        self.assertEqual(Sale.objects.count(), 1)
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.quantity_on_hand, 8)

    def test_checkout_rejects_stale_expected_total(self):
        response = self.client.post(
            "/api/v1/sales/checkout/",
            self.checkout_payload(expected_total="999.00", amount_paid="1000.00"),
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Sale.objects.count(), 0)
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.quantity_on_hand, 10)

    def test_checkout_rejects_cash_underpayment(self):
        response = self.client.post(
            "/api/v1/sales/checkout/",
            self.checkout_payload(expected_total="1000.00", amount_paid="900.00"),
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Sale.objects.count(), 0)
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.quantity_on_hand, 10)

    def test_cashier_cannot_apply_discount_without_manager_approval(self):
        response = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(discount="100"), format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Sale.objects.count(), 0)
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.quantity_on_hand, 10)

    def test_manager_can_apply_valid_discount(self):
        self.authenticate_manager()
        response = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(discount="100"), format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Decimal(response.data["discount"]), Decimal("100.00"))
        self.assertEqual(Decimal(response.data["total"]), Decimal("900.00"))

    def test_discount_cannot_exceed_subtotal(self):
        self.authenticate_manager()
        response = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(discount="1001"), format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Sale.objects.count(), 0)

    def test_branch_staff_cannot_sell_from_another_branch(self):
        response = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(branch=self.other_branch.pk), format="json")
        self.assertEqual(response.status_code, 403)

    def test_cashier_cannot_process_return_or_refund(self):
        created = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(), format="json")
        sale_item_id = created.data["items"][0]["id"]
        response = self.client.post(
            f"/api/v1/sales/{created.data['id']}/returns/",
            {"return_number": "RET-BLOCKED", "reason": "Wrong part", "refund_method": "cash",
             "items": [{"sale_item": sale_item_id, "quantity": 1}]},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(SaleReturn.objects.count(), 0)

    def test_return_replenishes_stock_and_updates_sale_status(self):
        self.authenticate_manager()
        created = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(), format="json")
        sale_item_id = created.data["items"][0]["id"]
        response = self.client.post(
            f"/api/v1/sales/{created.data['id']}/returns/",
            {"return_number": "RET-1001", "reason": "Wrong part", "refund_method": "cash",
             "items": [{"sale_item": sale_item_id, "quantity": 1}]},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.quantity_on_hand, 9)
        sale = Sale.objects.get(pk=created.data["id"])
        self.assertEqual(sale.status, Sale.Status.PARTIALLY_REFUNDED)
        self.assertEqual(sale.refunded_total, Decimal("500.00"))
        self.assertEqual(StockMovement.objects.filter(movement_type=StockMovement.MovementType.RETURN).count(), 1)

    def test_return_cannot_exceed_sold_quantity(self):
        self.authenticate_manager()
        created = self.client.post("/api/v1/sales/checkout/", self.checkout_payload(), format="json")
        sale_item_id = created.data["items"][0]["id"]
        response = self.client.post(
            f"/api/v1/sales/{created.data['id']}/returns/",
            {"return_number": "RET-1002", "reason": "Wrong part", "refund_method": "cash",
             "items": [{"sale_item": sale_item_id, "quantity": 3}]},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(SaleReturn.objects.count(), 0)



    def test_mpesa_checkout_requires_transaction_code(self):
        response = self.client.post(
            "/api/v1/sales/checkout/",
            self.checkout_payload(payment_method="mpesa", expected_total="1000.00", amount_paid="1000.00"),
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Sale.objects.count(), 0)

    def test_mpesa_checkout_records_code_as_unverified(self):
        response = self.client.post(
            "/api/v1/sales/checkout/",
            self.checkout_payload(
                payment_method="mpesa",
                mpesa_reference="qHx7ab12cd",
                expected_total="1000.00",
                amount_paid="1000.00",
            ),
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        sale = Sale.objects.get(pk=response.data["id"])
        self.assertEqual(sale.mpesa_reference, "QHX7AB12CD")
        self.assertEqual(sale.mpesa_verification_status, "unverified")
        self.assertEqual(response.data["mpesa_verification_status"], "unverified")

    def test_mpesa_transaction_code_cannot_be_reused(self):
        payload = self.checkout_payload(
            payment_method="mpesa",
            mpesa_reference="QHX7AB12CD",
            expected_total="1000.00",
            amount_paid="1000.00",
        )
        first = self.client.post("/api/v1/sales/checkout/", payload, format="json")
        self.assertEqual(first.status_code, 201, first.data)
        payload["sale_number"] = "POS-1002"
        payload["idempotency_key"] = "mpesa-second-attempt"
        second = self.client.post("/api/v1/sales/checkout/", payload, format="json")
        self.assertEqual(second.status_code, 400)
        self.assertEqual(Sale.objects.count(), 1)


    def test_mpesa_idempotent_retry_returns_existing_sale(self):
        payload = self.checkout_payload(
            payment_method="mpesa",
            mpesa_reference="QHX7AB12CD",
            expected_total="1000.00",
            amount_paid="1000.00",
            idempotency_key="mpesa-idempotent",
        )
        first = self.client.post("/api/v1/sales/checkout/", payload, format="json")
        second = self.client.post("/api/v1/sales/checkout/", payload, format="json")
        self.assertEqual(first.status_code, 201, first.data)
        self.assertEqual(second.status_code, 200, second.data)
        self.assertEqual(first.data["id"], second.data["id"])
        self.assertEqual(Sale.objects.count(), 1)

    def test_credit_sale_posts_customer_charge(self):
        customer = Customer.objects.create(
            name="Credit Garage",
            credit_limit=Decimal("1500.00"),
        )
        response = self.client.post(
            "/api/v1/sales/checkout/",
            self.checkout_payload(payment_method="credit", customer=customer.pk),
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(
            CustomerAccountEntry.objects.filter(
                customer=customer,
                entry_type=CustomerAccountEntry.EntryType.CHARGE,
            ).count(),
            1,
        )
        entry = CustomerAccountEntry.objects.get(customer=customer)
        self.assertEqual(entry.amount, Decimal("1000.00"))
        self.assertEqual(entry.sale_id, response.data["id"])

    def test_credit_sale_over_limit_does_not_change_stock_or_create_sale(self):
        customer = Customer.objects.create(
            name="Small Credit Garage",
            credit_limit=Decimal("500.00"),
        )
        response = self.client.post(
            "/api/v1/sales/checkout/",
            self.checkout_payload(payment_method="credit", customer=customer.pk),
            format="json",
        )
        self.assertEqual(response.status_code, 400, response.data)
        self.assertEqual(Sale.objects.count(), 0)
        self.assertEqual(CustomerAccountEntry.objects.filter(customer=customer).count(), 0)
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.quantity_on_hand, 10)

    def test_credit_sale_return_posts_credit_note_and_reduces_balance(self):
        self.authenticate_manager()
        customer = Customer.objects.create(
            name="Returning Credit Garage",
            credit_limit=Decimal("1500.00"),
        )
        created = self.client.post(
            "/api/v1/sales/checkout/",
            self.checkout_payload(payment_method="credit", customer=customer.pk),
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.data)
        sale_item_id = created.data["items"][0]["id"]
        response = self.client.post(
            f"/api/v1/sales/{created.data['id']}/returns/",
            {
                "return_number": "RET-CREDIT-1001",
                "reason": "Incorrect part",
                "refund_method": "credit",
                "items": [{"sale_item": sale_item_id, "quantity": 1}],
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        charge = CustomerAccountEntry.objects.get(
            customer=customer,
            entry_type=CustomerAccountEntry.EntryType.CHARGE,
        )
        credit_note = CustomerAccountEntry.objects.get(
            customer=customer,
            entry_type=CustomerAccountEntry.EntryType.CREDIT_NOTE,
        )
        self.assertEqual(charge.amount, Decimal("1000.00"))
        self.assertEqual(credit_note.amount, Decimal("500.00"))
        self.assertEqual(credit_note.sale_id, created.data["id"])
        statement = self.client.get(f"/api/v1/customers/{customer.pk}/statement/")
        self.assertEqual(statement.status_code, 200, statement.data)
        self.assertEqual(statement.data["balance"], "500.00")
