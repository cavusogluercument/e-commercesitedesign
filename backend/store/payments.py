from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET

@require_GET
def payment_status(request):
    return JsonResponse({
        "provider": "iyzico",
        "environment": "sandbox",
        "credentials_configured": bool(settings.IYZICO_API_KEY and settings.IYZICO_SECRET_KEY),
        "checkout_enabled": False,
        "real_payments": False,
    })


@require_GET
def order_payment_status(request, order_id):
    from .models import Order, Payment
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)
    order = Order.objects.filter(pk=order_id, user=request.user).first()
    if order is None:
        return JsonResponse({"error": "Order not found"}, status=404)
    payment = Payment.objects.filter(order=order).order_by("-created_at", "-pk").first()
    return JsonResponse({"order_id": order.pk, "amount": str(order.total),
                         "currency": "TRY", "payment_status": payment.status if payment else "not_started",
                         "checkout_enabled": False})


from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

@csrf_exempt
@require_POST
def sandbox_callback(request):
    from .payment_gateway import IyzicoSandbox, GatewayError
    from .payment_service import retrieve_and_confirm, PaymentConflict
    if not getattr(settings, "IYZICO_CALLBACK_ENABLED", False):
        return JsonResponse({"error": "Sandbox callback disabled"}, status=503)
    token = request.POST.get("token", "")
    try:
        retrieve_and_confirm(token, IyzicoSandbox())
    except (GatewayError, PaymentConflict):
        return JsonResponse({"error": "Payment could not be verified"}, status=400)
    return JsonResponse({"verified": True})
