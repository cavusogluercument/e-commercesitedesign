"""Sandbox-only adapter. Call from a validated, authenticated checkout service."""
import json
from django.conf import settings

class GatewayError(Exception):
    pass

class IyzicoSandbox:
    def __init__(self, sdk=None):
        if not settings.IYZICO_API_KEY or not settings.IYZICO_SECRET_KEY:
            raise GatewayError("Sandbox credentials are missing")
        if sdk is None:
            import iyzipay as sdk
        self.sdk = sdk
        self.options = {
            "api_key": settings.IYZICO_API_KEY,
            "secret_key": settings.IYZICO_SECRET_KEY,
            "base_url": "sandbox-api.iyzipay.com",
        }

    def _decode(self, response):
        try:
            result = json.loads(response.read())
        except (ValueError, TypeError, AttributeError) as exc:
            raise GatewayError("Invalid provider response") from exc
        if not isinstance(result, dict) or result.get("status") != "success":
            raise GatewayError("Sandbox provider rejected the request")
        return result

    def initialize(self, validated_request):
        result = self._decode(self.sdk.CheckoutFormInitialize().create(validated_request, self.options))
        if not result.get("token") or not result.get("paymentPageUrl"):
            raise GatewayError("Incomplete checkout response")
        return result

    def retrieve(self, token):
        if not isinstance(token, str) or not token or len(token) > 512:
            raise GatewayError("Invalid checkout token")
        return self._decode(self.sdk.CheckoutForm().retrieve({"locale": "tr", "token": token}, self.options))


def verify_payment_result(result, payment):
    """Validate retrieved provider data before any payment state transition."""
    from decimal import Decimal, InvalidOperation
    try:
        amount = Decimal(str(result["paidPrice"]))
        price = Decimal(str(result["price"]))
        return (result.get("status") == "success"
                and result.get("paymentStatus") == "SUCCESS"
                and result.get("currency") == payment.currency
                and str(result.get("basketId")) == str(payment.order_id)
                and result.get("conversationId") == str(payment.reference)
                and bool(result.get("paymentId"))
                and amount.is_finite() and price.is_finite()
                and amount == price == payment.amount)
    except (KeyError, InvalidOperation, TypeError, ValueError):
        return False
