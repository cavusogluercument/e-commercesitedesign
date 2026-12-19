import json
from pathlib import Path
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path
from django.views.decorators.http import require_GET

@require_GET
def health(request):
    return JsonResponse({"status":"ok"})

@require_GET
def catalog(request):
    products = json.loads((Path(__file__).resolve().parents[2]/"products.json").read_text(encoding="utf-8"))
    category = request.GET.get("category")
    if category:
        products = [p for p in products if p["type"] == category]
    return JsonResponse({"count":len(products),"results":products})

urlpatterns = [path("admin/",admin.site.urls),path("api/health/",health),path("api/products/",catalog)]
