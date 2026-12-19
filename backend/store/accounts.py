import json
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import ensure_csrf_cookie

def payload(request):
    try:
        data = json.loads(request.body)
        return data if isinstance(data, dict) else {}
    except (ValueError, UnicodeError):
        return {}

@ensure_csrf_cookie
@require_GET
def session(request):
    return JsonResponse({"authenticated": request.user.is_authenticated, "username": request.user.get_username()})

@require_POST
def register(request):
    data = payload(request)
    username, password = data.get("username"), data.get("password")
    if not isinstance(username,str) or not isinstance(password,str) or not username.strip():
        return JsonResponse({"error":"Kullanıcı adı ve parola gerekli."},status=400)
    user = get_user_model()(username=username.strip())
    try:
        user.full_clean(exclude=["password"])
        validate_password(password,user)
        user.set_password(password)
        user.save()
    except (ValidationError, IntegrityError):
        return JsonResponse({"error":"Kullanıcı adı veya parola geçersiz ya da kullanımda."},status=400)
    login(request,user)
    return JsonResponse({"username":user.username},status=201)

@require_POST
def sign_in(request):
    data=payload(request)
    if not all(isinstance(data.get(k),str) for k in ("username","password")):
        return JsonResponse({"error":"Geçersiz istek."},status=400)
    user=authenticate(request,username=data["username"],password=data["password"])
    if user is None:
        return JsonResponse({"error":"Giriş başarısız."},status=401)
    login(request,user)
    return JsonResponse({"username":user.username})

@require_POST
def sign_out(request):
    logout(request)
    return JsonResponse({"authenticated":False})
