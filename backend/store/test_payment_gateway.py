from decimal import Decimal
from types import SimpleNamespace
from django.test import SimpleTestCase
from .payment_gateway import verify_payment_result

class PaymentVerificationTests(SimpleTestCase):
    def test_confirmation(self):
        payment = SimpleNamespace(amount=Decimal("100.00"), currency="TRY", order_id=12, reference="ref")
        result = dict(status="success", paymentStatus="SUCCESS", currency="TRY", basketId="12", conversationId="ref", paymentId="provider-id", paidPrice="100.00", price="100.00")
        self.assertTrue(verify_payment_result(result, payment))
        for key, value in [("paidPrice","99"),("price","NaN"),("currency","USD"),("basketId","13"),("conversationId","other"),("paymentId",""),("paymentStatus","FAILURE"),("status","failure")]:
            with self.subTest(key=key):
                self.assertFalse(verify_payment_result(dict(result, **{key:value}), payment))


from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from .models import Order, Payment

class PaymentOwnershipTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(username="payment-owner")
        self.other = get_user_model().objects.create_user(username="payment-other")
        self.order = Order.objects.create(user=self.owner, total=Decimal("100.00"), delivery_address={}, payment_mode="sandbox")
        self.url = f"/api/orders/{self.order.pk}/payment/"
    def test_ownership(self):
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(self.url).json()["payment_status"], "not_started")
    def test_unique_active_payment(self):
        first = Payment.objects.create(order=self.order, amount=self.order.total)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Payment.objects.create(order=self.order, amount=self.order.total)
        first.status = Payment.Status.FAILED
        first.save(update_fields=["status"])
        Payment.objects.create(order=self.order, amount=self.order.total)

    def test_reserve_payment(self):
        from .payment_service import reserve_payment, PaymentConflict
        with self.assertRaises(PaymentConflict):
            reserve_payment(self.other, self.order.pk)
        first, created = reserve_payment(self.owner, self.order.pk)
        self.assertTrue(created)
        second, created = reserve_payment(self.owner, self.order.pk)
        self.assertFalse(created)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(first.amount, self.order.total)
        first.status = Payment.Status.PAID
        first.save(update_fields=["status"])
        with self.assertRaises(PaymentConflict):
            reserve_payment(self.owner, self.order.pk)

    def test_confirm_retrieved_payment(self):
        from .payment_service import reserve_payment, confirm_retrieved_payment, PaymentConflict
        payment, _ = reserve_payment(self.owner, self.order.pk)
        result = dict(status="success", paymentStatus="SUCCESS", currency="TRY", basketId=str(self.order.pk), conversationId=str(payment.reference), paymentId="provider-confirmed", paidPrice="100.00", price="100.00")
        with self.assertRaises(PaymentConflict):
            confirm_retrieved_payment(payment.reference, dict(result, paidPrice="1.00"))
        payment.refresh_from_db()
        self.assertEqual(payment.status, Payment.Status.PENDING)
        confirm_retrieved_payment(payment.reference, result)
        confirm_retrieved_payment(payment.reference, result)
        payment.refresh_from_db()
        self.assertEqual(payment.status, Payment.Status.PAID)
        self.assertEqual(payment.provider_payment_id, "provider-confirmed")
        with self.assertRaises(PaymentConflict):
            confirm_retrieved_payment(payment.reference, dict(result, paymentId="different"))

    def test_checkout_token_binding(self):
        from unittest.mock import Mock
        from .payment_service import reserve_payment, bind_checkout_token, retrieve_and_confirm, PaymentConflict
        payment, _ = reserve_payment(self.owner, self.order.pk)
        bind_checkout_token(payment.reference, "sandbox-token")
        payment.refresh_from_db()
        self.assertNotEqual(payment.checkout_token_digest, "sandbox-token")
        self.assertEqual(len(payment.checkout_token_digest), 64)
        with self.assertRaises(PaymentConflict):
            bind_checkout_token(payment.reference, "replacement")
        gateway = Mock()
        with self.assertRaises(PaymentConflict):
            retrieve_and_confirm("unknown-token", gateway)
        gateway.retrieve.assert_not_called()
        gateway.retrieve.return_value = dict(status="success", paymentStatus="SUCCESS", currency="TRY", basketId=str(self.order.pk), conversationId=str(payment.reference), paymentId="token-confirmed", paidPrice="100.00", price="100.00")
        self.assertEqual(retrieve_and_confirm("sandbox-token", gateway).status, Payment.Status.PAID)
        gateway.retrieve.assert_called_once_with("sandbox-token")

    def test_callback_disabled(self):
        from django.test import override_settings
        with override_settings(IYZICO_CALLBACK_ENABLED=False):
            self.assertEqual(self.client.post("/api/payments/iyzico/callback/", {"token": "test"}).status_code, 503)
        self.assertEqual(self.client.get("/api/payments/iyzico/callback/").status_code, 405)

    def test_demo_order_cannot_be_charged(self):
        from .payment_service import reserve_payment, PaymentConflict
        self.order.payment_mode = "demo"
        self.order.save(update_fields=["payment_mode"])
        with self.assertRaises(PaymentConflict):
            reserve_payment(self.owner, self.order.pk)
