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
