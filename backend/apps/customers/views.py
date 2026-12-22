from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models import Q, Sum, Count
from django.shortcuts import get_object_or_404
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from apps.accounts.models import Branch
from .models import Customer, CustomerAccountEntry
from .account_serializers import CustomerAccountEntrySerializer, CustomerPaymentInputSerializer
from .ledger import customer_balance
from .permissions import CustomerAccess
from .serializers import CustomerSerializer
from apps.sales.models import Sale
from apps.sales.serializers import SaleSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    permission_classes = (CustomerAccess,)
    filter_backends = (filters.OrderingFilter,)
    ordering_fields = ("name", "created_at", "updated_at")
    ordering = ("name", "id")
    http_method_names = ("get", "post", "patch", "delete", "head", "options")

    def get_queryset(self):
        queryset = Customer.objects.all()
        if getattr(self, "action", None) == "restore":
            return queryset
        active = self.request.query_params.get("is_active")
        if active is None or active.lower() in ("true", "1"):
            queryset = queryset.filter(is_active=True)
        elif active.lower() in ("false", "0"):
            queryset = queryset.filter(is_active=False)
        search = self.request.query_params.get("search", "").strip()
        if search:
            search_filter = Q(name__icontains=search) | Q(phone__icontains=search) | Q(email__icontains=search)
            user = self.request.user
            if user.is_superuser or user.role in ("owner", "accountant"):
                search_filter |= Q(kra_pin__icontains=search)
            queryset = queryset.filter(search_filter)
        return queryset

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=("is_active", "updated_at"))

    def _financial_scope(self, request):
        user = request.user
        if user.is_superuser or user.role in ("owner", "accountant"):
            return None
        if user.role not in ("manager", "cashier"):
            raise PermissionDenied("Your role cannot access customer financial information.")
        if not user.branch_id or not user.branch.is_active:
            raise PermissionDenied("Your account must be assigned to an active branch.")
        return user.branch

    @action(detail=True, methods=("get",), url_path="sales")
    def sales(self, request, pk=None):
        from apps.sales.views import scope_sales
        customer = self.get_object()
        queryset = scope_sales(Sale.objects.filter(customer=customer).select_related("branch", "cashier").prefetch_related("items"), request.user)
        summary = queryset.aggregate(count=Count("id"), total=Sum("total"), refunded=Sum("refunded_total"))
        page = self.paginate_queryset(queryset)
        serialized = SaleSerializer(page if page is not None else queryset, many=True)
        payload = {
            "customer_id": customer.pk,
            "count": summary["count"] or 0,
            "total": str(summary["total"] or Decimal("0.00")),
            "refunded": str(summary["refunded"] or Decimal("0.00")),
            "results": serialized.data,
        }
        if page is not None:
            response = self.get_paginated_response(serialized.data)
            response.data.update({"customer_id": customer.pk, "total_sales": payload["total"], "total_refunded": payload["refunded"]})
            return response
        return Response(payload)

    @action(detail=True, methods=("get",), url_path="statement")
    def statement(self, request, pk=None):
        customer = self.get_object()
        branch = self._financial_scope(request)
        entries_qs = customer.account_entries.select_related("created_by", "sale", "branch").all()
        if branch is not None:
            entries_qs = entries_qs.filter(branch=branch)
        entries = list(entries_qs)
        balance = Decimal("0.00")
        rows = []
        for entry in entries:
            if entry.entry_type in (CustomerAccountEntry.EntryType.CHARGE, CustomerAccountEntry.EntryType.ADJUSTMENT_DEBIT):
                balance += entry.amount
            else:
                balance -= entry.amount
            row = CustomerAccountEntrySerializer(entry).data
            row["running_balance"] = str(balance)
            rows.append(row)
        payload = {
            "customer_id": customer.pk,
            "customer_name": customer.name,
            "balance": str(balance),
            "entries": rows,
        }
        if request.user.is_superuser or request.user.role in ("owner", "accountant"):
            payload["credit_limit"] = str(customer.credit_limit)
        return Response(payload)

    @action(detail=True, methods=("post",), url_path="payments")
    def record_payment(self, request, pk=None):
        user = request.user
        if not (user.is_superuser or user.role in ("owner", "manager", "cashier", "accountant")):
            raise PermissionDenied("Your role cannot record customer account payments.")
        serializer = CustomerPaymentInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        values = serializer.validated_data
        if user.is_superuser or user.role in ("owner", "accountant"):
            branch_id = values.get("branch")
            if not branch_id:
                raise ValidationError({"branch": "Select the branch to which this payment should be allocated."})
            branch = get_object_or_404(Branch, pk=branch_id, is_active=True)
        else:
            if not user.branch_id or not user.branch.is_active:
                raise PermissionDenied("Your account must be assigned to an active branch.")
            branch = user.branch
            if values.get("branch") and values["branch"] != branch.pk:
                raise PermissionDenied("You cannot record a payment against another branch.")
        idempotency_key = values.get("idempotency_key")
        try:
            with transaction.atomic():
                customer = Customer.objects.select_for_update().filter(pk=pk, is_active=True).first()
                if customer is None:
                    from django.http import Http404
                    raise Http404
                if idempotency_key:
                    existing = CustomerAccountEntry.objects.filter(idempotency_key=idempotency_key).first()
                    if existing:
                        if (existing.customer_id != customer.pk or existing.amount != values["amount"]
                                or existing.entry_type != CustomerAccountEntry.EntryType.PAYMENT
                                or existing.branch_id != branch.pk):
                            raise ValidationError({"idempotency_key": "This key has already been used for a different payment."})
                        return Response({
                            "entry": CustomerAccountEntrySerializer(existing).data,
                            "balance": str(customer_balance(customer, branch=branch)),
                        }, status=status.HTTP_200_OK)
                balance = customer_balance(customer, branch=branch)
                if balance <= 0:
                    raise ValidationError({"amount": "This customer has no outstanding balance at this branch."})
                if values["amount"] > balance:
                    raise ValidationError({"amount": f"Payment cannot exceed this branch's outstanding balance of {balance}."})
                entry = CustomerAccountEntry.objects.create(
                    customer=customer,
                    branch=branch,
                    entry_type=CustomerAccountEntry.EntryType.PAYMENT,
                    amount=values["amount"],
                    reference=values.get("reference", ""),
                    notes=values.get("notes", ""),
                    idempotency_key=idempotency_key or None,
                    created_by=user,
                )
        except IntegrityError:
            if idempotency_key:
                existing = CustomerAccountEntry.objects.filter(idempotency_key=idempotency_key).first()
                if existing and existing.customer_id == int(pk) and existing.amount == values["amount"] and existing.entry_type == CustomerAccountEntry.EntryType.PAYMENT and existing.branch_id == branch.pk:
                    return Response({
                        "entry": CustomerAccountEntrySerializer(existing).data,
                        "balance": str(customer_balance(existing.customer, branch=branch)),
                    }, status=status.HTTP_200_OK)
                if existing:
                    raise ValidationError({"idempotency_key": "This key has already been used for a different payment."})
            raise
        return Response({
            "entry": CustomerAccountEntrySerializer(entry).data,
            "balance": str(customer_balance(customer, branch=branch)),
        }, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=("post",), url_path="restore")
    def restore(self, request, pk=None):
        customer = self.get_object()
        customer.is_active = True
        customer.save(update_fields=("is_active", "updated_at"))
        return Response(self.get_serializer(customer).data, status=status.HTTP_200_OK)
