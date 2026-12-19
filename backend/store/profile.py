from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.exceptions import ValidationError
from .accounts import payload
from .models import Address

FIELDS=("label","recipient","city","district","street","postal_code")

@require_http_methods(["GET","PATCH"])
def profile(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error":"Giriş gerekli."},status=401)
    user=request.user
    if request.method=="PATCH":
        data=payload(request)
        for key in ("first_name","last_name"):
            if key in data:
                if not isinstance(data[key],str) or len(data[key])>150:
                    return JsonResponse({"error":"Geçersiz profil bilgisi."},status=400)
                setattr(user,key,data[key])
        user.save(update_fields=["first_name","last_name"])
    return JsonResponse({"username":user.username,"first_name":user.first_name,"last_name":user.last_name})

@require_http_methods(["GET","POST","PATCH","DELETE"])
def addresses(request,pk=None):
    if not request.user.is_authenticated:
        return JsonResponse({"error":"Giriş gerekli."},status=401)
    qs=Address.objects.filter(user=request.user)
    if request.method=="GET":
        return JsonResponse({"results":list(qs.values("id",*FIELDS))})
    if request.method=="POST" and pk is None:
        obj=Address(user=request.user)
    elif request.method in ("PATCH","DELETE") and pk is not None:
        obj=qs.filter(pk=pk).first()
        if obj is None:
            return JsonResponse({"error":"Adres bulunamadı."},status=404)
    else:
        return JsonResponse({"error":"Geçersiz işlem."},status=405)
    if request.method=="DELETE":
        obj.delete()
        return JsonResponse({"deleted":True})
    data=payload(request)
    for key in FIELDS:
        if key in data:
            if not isinstance(data[key],str):
                return JsonResponse({"error":"Geçersiz adres."},status=400)
            setattr(obj,key,data[key].strip())
    try:
        obj.full_clean()
    except ValidationError:
        return JsonResponse({"error":"Adres alanlarını kontrol edin."},status=400)
    obj.save()
    return JsonResponse({"id":obj.pk,**{k:getattr(obj,k) for k in FIELDS}},status=201 if request.method=="POST" else 200)
