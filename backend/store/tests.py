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
