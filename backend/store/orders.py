from decimal import Decimal
from django.db import transaction
from django.db.models import F
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Product, Address, Order, OrderItem
from .accounts import payload

class CheckoutError(Exception):
    pass

@require_http_methods(["GET","POST"])
def orders(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error":"Giriş gerekli."},status=401)
    if request.method=="GET":
        return JsonResponse({"results":list(Order.objects.filter(user=request.user).order_by("-id").values("id","created_at","status","total"))})
    data=payload(request)
    items=data.get("items")
    address_id=data.get("address_id")
    if not isinstance(items,list) or not 1<=len(items)<=100 or type(address_id) is not int:
        return JsonResponse({"error":"Geçersiz sipariş."},status=400)
    quantities={}
    for item in items:
        if not isinstance(item,dict) or type(item.get("id")) is not int or type(item.get("quantity")) is not int or not 1<=item["quantity"]<=100:
            return JsonResponse({"error":"Geçersiz ürün."},status=400)
        quantities[item["id"]]=quantities.get(item["id"],0)+item["quantity"]
    try:
        with transaction.atomic():
            address=Address.objects.filter(user=request.user,pk=address_id).first()
            if address is None:
                raise CheckoutError("Adres bulunamadı.")
            snapshot={k:getattr(address,k) for k in ("recipient","city","district","street","postal_code")}
            order=Order.objects.create(user=request.user,total=Decimal("0"),delivery_address=snapshot)
            total=Decimal("0")
            for pk,qty in sorted(quantities.items()):
                product=Product.objects.select_for_update().filter(pk=pk).first()
                if product is None or qty>100 or not Product.objects.filter(pk=pk,stock__gte=qty).update(stock=F("stock")-qty):
                    raise CheckoutError("Ürün veya stok yetersiz.")
                OrderItem.objects.create(order=order,product=product,name=product.name,quantity=qty,unit_price=product.price)
                total+=product.price*qty
            order.total=total
            order.save(update_fields=["total"])
    except CheckoutError as exc:
        return JsonResponse({"error":str(exc)},status=400)
    return JsonResponse({"id":order.pk,"total":str(total),"status":order.status,"demo":True},status=201)
