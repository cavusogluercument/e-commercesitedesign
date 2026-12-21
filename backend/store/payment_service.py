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
    if order.payment_mode != "sandbox" or order.status != "pending" or order.total <= 0:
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


@transaction.atomic
def confirm_retrieved_payment(reference, result):
    """Internal only: result must originate from the authenticated provider SDK."""
    from .payment_gateway import verify_payment_result
    payment = Payment.objects.select_for_update().filter(reference=reference).first()
    if payment is None or not verify_payment_result(result, payment):
        raise PaymentConflict("Payment verification failed")
    provider_id = str(result["paymentId"])
    if payment.status == Payment.Status.PAID:
        if payment.provider_payment_id != provider_id:
            raise PaymentConflict("Provider reference mismatch")
        return payment
    if payment.status != Payment.Status.PENDING:
        raise PaymentConflict("Payment is not pending")
    payment.provider_payment_id = provider_id
    payment.status = Payment.Status.PAID
    payment.save(update_fields=["provider_payment_id", "status", "updated_at"])
    return payment


import hashlib

def token_digest(token):
    if not isinstance(token, str) or not token or len(token) > 512:
        raise PaymentConflict("Invalid checkout token")
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

@transaction.atomic
def bind_checkout_token(reference, token):
    payment = Payment.objects.select_for_update().get(reference=reference)
    digest = token_digest(token)
    if payment.status != Payment.Status.PENDING or (payment.checkout_token_digest and payment.checkout_token_digest != digest):
        raise PaymentConflict("Cannot replace checkout token")
    payment.checkout_token_digest = digest
    payment.save(update_fields=["checkout_token_digest", "updated_at"])
    return payment

def retrieve_and_confirm(token, gateway):
    payment = Payment.objects.filter(checkout_token_digest=token_digest(token)).first()
    if payment is None:
        raise PaymentConflict("Unknown checkout token")
    result = gateway.retrieve(token)
    return confirm_retrieved_payment(payment.reference, result)
