from .models import Product
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path
from django.views.decorators.http import require_GET

@require_GET
def health(request):
    return JsonResponse({"status":"ok"})

@require_GET
def catalog(request):
    products = Product.objects.all().order_by("id")
    category = request.GET.get("category")
    if category:
        products = products.filter(type=category)
    results = list(products.values())
    for item in results:
        item["price"] = float(item["price"])
        item["oldPrice"] = float(item["oldPrice"])
    return JsonResponse({"count":len(results),"results":results})

urlpatterns = [path("admin/",admin.site.urls),path("api/health/",health),path("api/products/",catalog)]

from . import accounts
urlpatterns += [path('api/account/', accounts.session), path('api/account/register/', accounts.register), path('api/account/login/', accounts.sign_in), path('api/account/logout/', accounts.sign_out)]

from django.views.generic import TemplateView
urlpatterns += [path('account/', TemplateView.as_view(template_name='account.html'))]

from . import profile
urlpatterns += [path('api/profile/',profile.profile),path('api/addresses/',profile.addresses),path('api/addresses/<int:pk>/',profile.addresses)]

from . import orders
urlpatterns += [path('api/orders/',orders.orders)]

from pathlib import Path
from django.http import FileResponse, Http404
from django.views.static import serve
ROOT = Path(__file__).resolve().parents[2]
def storefront(request, filename="index.html"):
    if filename not in {"index.html","product.html","app.js","product.js","style.css"}:
        raise Http404()
    return FileResponse((ROOT/filename).open("rb"))
urlpatterns += [
    path("",storefront),
    path("index.html",storefront),
    path("product.html",storefront,{"filename":"product.html"}),
    path("app.js",storefront,{"filename":"app.js"}),
    path("product.js",storefront,{"filename":"product.js"}),
    path("style.css",storefront,{"filename":"style.css"}),
    path("assets/<path:path>",serve,{"document_root":ROOT/"assets"}),
]

urlpatterns += [path('checkout/', TemplateView.as_view(template_name='checkout.html'))]

from .payments import payment_status
urlpatterns += [path("api/payments/status/", payment_status)]

from .payments import order_payment_status
urlpatterns += [path("api/orders/<int:order_id>/payment/", order_payment_status)]

from .payments import sandbox_callback
urlpatterns += [path("api/payments/iyzico/callback/", sandbox_callback)]
