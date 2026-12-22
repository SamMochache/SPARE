from rest_framework.permissions import SAFE_METHODS, BasePermission


class PurchasingPermission(BasePermission):
    message = "Only owners, managers, or inventory staff may manage purchasing."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        # Supplier and purchase-order data includes commercial terms and unit
        # costs, so it is not exposed to cashier-only accounts.
        return bool(user.is_superuser or user.role in ("owner", "manager", "inventory", "accountant"))
