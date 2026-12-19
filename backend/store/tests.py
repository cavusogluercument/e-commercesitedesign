from django.test import TestCase
from .models import Product
class CatalogTests(TestCase):
    def test_health(self):
        self.assertEqual(self.client.get("/api/health/").json(), {"status":"ok"})
    def test_filter(self):
        Product.objects.create(id=1,name="Demo",type="TECH",price=10,imgSource="demo.svg")
        self.assertEqual(self.client.get("/api/products/?category=TECH").json()["count"],1)
        self.assertEqual(self.client.get("/api/products/?category=BOOK").json()["count"],0)

class AccountTests(TestCase):
    def test_account_lifecycle(self):
        credentials = {"username":"ec_customer","password":"Unique!Demo4827"}
        response = self.client.post("/api/account/register/", credentials, content_type="application/json")
        self.assertEqual(response.status_code,201)
        self.assertTrue(self.client.get("/api/account/").json()["authenticated"])
        self.assertEqual(self.client.post("/api/account/logout/").status_code,200)
        self.assertFalse(self.client.get("/api/account/").json()["authenticated"])
        self.assertEqual(self.client.post("/api/account/login/",credentials,content_type="application/json").status_code,200)
    def test_invalid_password(self):
        self.assertEqual(self.client.post("/api/account/register/",{"username":"demo","password":"123"},content_type="application/json").status_code,400)
    def test_csrf(self):
        from django.test import Client
        client=Client(enforce_csrf_checks=True)
        self.assertEqual(client.post("/api/account/logout/").status_code,403)

class OrderTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        from .models import Address
        self.user=get_user_model().objects.create_user(username="buyer",password="Demo!pass482")
        self.client.force_login(self.user)
        self.address=Address.objects.create(user=self.user,label="Ev",recipient="Demo",city="Ankara",district="Merkez",street="Demo")
        self.product=Product.objects.create(id=12,name="Demo",type="TECH",price=25,stock=3,imgSource="demo.svg")
    def checkout(self,quantity):
        return self.client.post("/api/orders/",{"address_id":self.address.pk,"items":[{"id":12,"quantity":quantity}]},content_type="application/json")
    def test_checkout(self):
        response=self.checkout(2)
        self.assertEqual(response.status_code,201)
        self.assertEqual(response.json()["total"],"50.00")
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock,1)
    def test_insufficient_stock(self):
        from .models import Order
        self.assertEqual(self.checkout(4).status_code,400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock,3)
        self.assertEqual(Order.objects.count(),0)

class StorefrontIntegrationTests(TestCase):
    def test_pages(self):
        for path in ("/","/product.html","/account/","/checkout/","/app.js","/style.css"):
            response=self.client.get(path)
            self.assertEqual(response.status_code,200,path)
            response.close()
    def test_private_endpoints(self):
        for path in ("/api/profile/","/api/addresses/","/api/orders/"):
            self.assertEqual(self.client.get(path).status_code,401,path)
    def test_address_isolation(self):
        from django.contrib.auth import get_user_model
        from .models import Address
        users=get_user_model()
        owner=users.objects.create_user(username="owner")
        other=users.objects.create_user(username="other")
        address=Address.objects.create(user=owner,label="Ev",recipient="Demo",city="Ankara",district="Merkez",street="Demo")
        self.client.force_login(other)
        self.assertEqual(self.client.get("/api/addresses/").json()["results"],[])
        self.assertEqual(self.client.delete(f"/api/addresses/{address.pk}/").status_code,404)
        self.assertTrue(Address.objects.filter(pk=address.pk).exists())

    def test_customer_journey(self):
        from django.test import Client
        client=Client(enforce_csrf_checks=True)
        client.get("/api/account/")
        def post(path,data):
            return client.post(path,data,content_type="application/json",HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)
        self.assertEqual(post("/api/account/register/",{"username":"journey_customer","password":"Example!Journey7284"}).status_code,201)
        address=post("/api/addresses/",{"label":"Ev","recipient":"Demo Customer","city":"Ankara","district":"Merkez","street":"Demo street","postal_code":"06000"})
        self.assertEqual(address.status_code,201)
        Product.objects.create(id=99,name="Demo item",type="TECH",price=125,stock=2,imgSource="demo.svg")
        order=post("/api/orders/",{"address_id":address.json()["id"],"items":[{"id":99,"quantity":1}]})
        self.assertEqual(order.status_code,201)
        self.assertEqual(client.get("/api/orders/").json()["results"][0]["id"],order.json()["id"])
        self.assertEqual(Product.objects.get(pk=99).stock,1)
        self.assertEqual(post("/api/account/logout/",{}).status_code,200)
        self.assertEqual(client.get("/api/orders/").status_code,401)


from django.test import override_settings
class PaymentReadinessTests(TestCase):
    @override_settings(IYZICO_API_KEY="", IYZICO_SECRET_KEY="")
    def test_unconfigured_provider(self):
        data = self.client.get("/api/payments/status/").json()
        self.assertFalse(data["credentials_configured"])
        self.assertFalse(data["checkout_enabled"])
        self.assertFalse(data["real_payments"])
    @override_settings(IYZICO_API_KEY="test-key", IYZICO_SECRET_KEY="test-secret")
    def test_credentials_never_exposed(self):
        response = self.client.get("/api/payments/status/")
        self.assertTrue(response.json()["credentials_configured"])
        self.assertNotContains(response, "test-secret")
        self.assertNotContains(response, "test-key")
        self.assertFalse(response.json()["checkout_enabled"])
