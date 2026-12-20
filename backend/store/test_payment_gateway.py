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
