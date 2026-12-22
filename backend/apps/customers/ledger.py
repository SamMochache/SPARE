from decimal import Decimal

from django.db.models import Q, Sum
from .models import CustomerAccountEntry


def customer_balance(customer, branch=None):
    entries = CustomerAccountEntry.objects.filter(customer=customer)
    if branch is not None:
        entries = entries.filter(branch=branch)
    totals = entries.aggregate(
        charges=Sum("amount", filter=Q(entry_type=CustomerAccountEntry.EntryType.CHARGE)),
        credits=Sum("amount", filter=Q(entry_type__in=(
            CustomerAccountEntry.EntryType.PAYMENT,
            CustomerAccountEntry.EntryType.CREDIT_NOTE,
            CustomerAccountEntry.EntryType.ADJUSTMENT_CREDIT,
        ))),
        debits=Sum("amount", filter=Q(entry_type=CustomerAccountEntry.EntryType.ADJUSTMENT_DEBIT)),
    )
    return (totals["charges"] or Decimal("0.00")) + (totals["debits"] or Decimal("0.00")) - (totals["credits"] or Decimal("0.00"))
