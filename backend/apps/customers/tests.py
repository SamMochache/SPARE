from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from apps.accounts.models import Branch
from .models import Customer, CustomerAccountEntry


class CustomerApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        User = get_user_model()
        self.cashier = User.objects.create_user(username="cashier", password="safe-test-password", role="cashier")
        self.accountant = User.objects.create_user(username="accountant", password="safe-test-password", role="accountant")
        self.client.force_authenticate(self.cashier)

    def test_cashier_can_create_and_search_customer_without_financial_fields(self):
        response = self.client.post("/api/v1/customers/", {"name": "Kamau Garage", "phone": "+254722000000", "type": "wholesale", "discountRate": "5.00", "creditLimit": "900.00"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["name"], "Kamau Garage")
        self.assertNotIn("kraPin", response.data)
        self.assertNotIn("creditLimit", response.data)
        self.assertNotIn("discountRate", response.data)
        customer = Customer.objects.get(pk=response.data["id"])
        self.assertEqual(customer.credit_limit, Decimal("0.00"))
        found = self.client.get("/api/v1/customers/?search=Kamau")
        self.assertEqual(found.status_code, 200)
        self.assertEqual(found.data["results"][0]["id"], response.data["id"])

    def test_duplicate_active_phone_is_rejected(self):
        Customer.objects.create(name="First", phone="+254700000001")
        response = self.client.post("/api/v1/customers/", {"name": "Second", "phone": "+254700000001"}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_accountant_cannot_mutate_customers(self):
        self.client.force_authenticate(self.accountant)
        response = self.client.post("/api/v1/customers/", {"name": "Blocked customer"}, format="json")
        self.assertEqual(response.status_code, 403)

    def test_delete_archives_customer(self):
        customer = Customer.objects.create(name="Archive me")
        response = self.client.delete(f"/api/v1/customers/{customer.id}/")
        self.assertEqual(response.status_code, 204)
        customer.refresh_from_db()
        self.assertFalse(customer.is_active)


class CustomerAccountLedgerApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        User = get_user_model()
        self.branch_a = Branch.objects.create(code="branch-a", name="Branch A")
        self.branch_b = Branch.objects.create(code="branch-b", name="Branch B")
        self.cashier = User.objects.create_user(username="ledger-cashier", password="safe-test-password", role="cashier", branch=self.branch_a)
        self.accountant = User.objects.create_user(username="ledger-accountant", password="safe-test-password", role="accountant")
        self.client.force_authenticate(self.cashier)
        self.customer = Customer.objects.create(name="Ledger Customer", credit_limit=Decimal("500.00"))
        CustomerAccountEntry.objects.create(
            customer=self.customer,
            branch=self.branch_a,
            entry_type=CustomerAccountEntry.EntryType.CHARGE,
            amount=Decimal("100.00"),
            reference="INV-A-100",
            notes="Branch A credit sale",
            created_by=self.cashier,
        )
        CustomerAccountEntry.objects.create(
            customer=self.customer,
            branch=self.branch_b,
            entry_type=CustomerAccountEntry.EntryType.CHARGE,
            amount=Decimal("200.00"),
            reference="INV-B-200",
            notes="Branch B credit sale",
            created_by=self.cashier,
        )

    def test_payment_and_statement_are_limited_to_cashiers_branch(self):
        response = self.client.post(
            f"/api/v1/customers/{self.customer.pk}/payments/",
            {"amount": "30.00", "reference": "PAY-A-1"},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["balance"], "70.00")
        self.assertEqual(response.data["entry"]["branch"], self.branch_a.pk)
        statement = self.client.get(f"/api/v1/customers/{self.customer.pk}/statement/")
        self.assertEqual(statement.status_code, 200)
        self.assertEqual(statement.data["balance"], "70.00")
        self.assertEqual(len(statement.data["entries"]), 2)
        self.assertNotIn("credit_limit", statement.data)
        self.assertEqual(statement.data["entries"][-1]["running_balance"], "70.00")

    def test_cashier_cannot_pay_against_another_branch(self):
        response = self.client.post(
            f"/api/v1/customers/{self.customer.pk}/payments/",
            {"amount": "30.00", "branch": self.branch_b.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_payment_cannot_exceed_outstanding_balance_at_own_branch(self):
        response = self.client.post(
            f"/api/v1/customers/{self.customer.pk}/payments/",
            {"amount": "101.00"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(CustomerAccountEntry.objects.filter(
            customer=self.customer,
            entry_type=CustomerAccountEntry.EntryType.PAYMENT,
        ).count(), 0)

    def test_accountant_can_view_consolidated_statement_and_allocate_payment_to_branch(self):
        self.client.force_authenticate(self.accountant)
        statement = self.client.get(f"/api/v1/customers/{self.customer.pk}/statement/")
        self.assertEqual(statement.status_code, 200)
        self.assertEqual(statement.data["balance"], "300.00")
        self.assertEqual(statement.data["credit_limit"], "500.00")
        payment = self.client.post(
            f"/api/v1/customers/{self.customer.pk}/payments/",
            {"amount": "40.00", "branch": self.branch_b.pk, "idempotency_key": "accountant-branch-b-payment"},
            format="json",
        )
        self.assertEqual(payment.status_code, 201, payment.data)
        self.assertEqual(payment.data["balance"], "160.00")
        self.assertEqual(payment.data["entry"]["branch"], self.branch_b.pk)

    def test_payment_idempotency_key_prevents_duplicate_ledger_entries(self):
        payload = {"amount": "30.00", "reference": "PAY-IDEMPOTENT", "idempotency_key": "customer-payment-001"}
        first = self.client.post(f"/api/v1/customers/{self.customer.pk}/payments/", payload, format="json")
        second = self.client.post(f"/api/v1/customers/{self.customer.pk}/payments/", payload, format="json")
        self.assertEqual(first.status_code, 201, first.data)
        self.assertEqual(second.status_code, 200, second.data)
        self.assertEqual(first.data["entry"]["id"], second.data["entry"]["id"])
        self.assertEqual(CustomerAccountEntry.objects.filter(
            customer=self.customer,
            branch=self.branch_a,
            entry_type=CustomerAccountEntry.EntryType.PAYMENT,
        ).count(), 1)
        self.assertEqual(second.data["balance"], "70.00")

    def test_payment_idempotency_key_cannot_be_reused_for_different_amount(self):
        payload = {"amount": "30.00", "idempotency_key": "customer-payment-002"}
        first = self.client.post(f"/api/v1/customers/{self.customer.pk}/payments/", payload, format="json")
        changed = self.client.post(
            f"/api/v1/customers/{self.customer.pk}/payments/",
            {"amount": "40.00", "idempotency_key": "customer-payment-002"},
            format="json",
        )
        self.assertEqual(first.status_code, 201, first.data)
        self.assertEqual(changed.status_code, 400, changed.data)
        self.assertEqual(CustomerAccountEntry.objects.filter(
            customer=self.customer,
            branch=self.branch_a,
            entry_type=CustomerAccountEntry.EntryType.PAYMENT,
        ).count(), 1)
