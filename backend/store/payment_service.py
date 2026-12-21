from django.db import transaction
from .models import Order, Payment

class PaymentConflict(Exception):
    pass

@transaction.atomic
def reserve_payment(user, order_id):
    """Internal service; does not charge or contact the payment provider."""
    if not user.is_authenticated:
        raise PaymentConflict("Authentication required")
    order = Order.objects.select_for_update().filter(pk=order_id, user=user).first()
    if order is None:
        raise PaymentConflict("Order not found")
    if order.status != "pending" or order.total <= 0:
        raise PaymentConflict("Order is not payable")
    if Payment.objects.filter(order=order, status__in=[Payment.Status.PAID, Payment.Status.REFUNDED]).exists():
        raise PaymentConflict("Order already processed")
    payment, created = Payment.objects.get_or_create(
        order=order, status=Payment.Status.PENDING,
        defaults={"amount": order.total, "currency": "TRY", "provider": "iyzico"},
    )
    if payment.amount != order.total:
        raise PaymentConflict("Order amount changed")
    return payment, created
