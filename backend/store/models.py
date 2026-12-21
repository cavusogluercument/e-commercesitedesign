from django.db import models
class Product(models.Model):
    id = models.PositiveIntegerField(primary_key=True)
    name = models.CharField(max_length=250)
    author = models.CharField(max_length=250, blank=True)
    type = models.CharField(max_length=50, db_index=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    oldPrice = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    description = models.TextField(blank=True)
    starRate = models.FloatField(default=0)
    reviewCount = models.PositiveIntegerField(default=0)
    stock = models.PositiveIntegerField(default=0)
    imgSource = models.CharField(max_length=500)
    def __str__(self):
        return self.name

from django.conf import settings
class Address(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="addresses")
    label = models.CharField(max_length=60)
    recipient = models.CharField(max_length=120)
    city = models.CharField(max_length=80)
    district = models.CharField(max_length=80)
    street = models.CharField(max_length=300)
    postal_code = models.CharField(max_length=10,blank=True)
    def __str__(self):
        return self.label

class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20,default="pending",choices=[("pending","Pending"),("shipped","Shipped"),("delivered","Delivered")])
    total = models.DecimalField(max_digits=14,decimal_places=2)
    delivery_address = models.JSONField()
    payment_mode = models.CharField(max_length=16, choices=[("demo", "Demo"), ("sandbox", "Sandbox")], default="demo")
class OrderItem(models.Model):
    order = models.ForeignKey(Order,on_delete=models.CASCADE,related_name="items")
    product = models.ForeignKey(Product,on_delete=models.PROTECT)
    name = models.CharField(max_length=250)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10,decimal_places=2)

class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="payments")
    reference = models.UUIDField(unique=True, editable=False, default=__import__("uuid").uuid4)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3, default="TRY")
    provider = models.CharField(max_length=20, default="iyzico")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    checkout_token_digest = models.CharField(max_length=64, null=True, blank=True, unique=True, editable=False)
    provider_payment_id = models.CharField(max_length=128, null=True, blank=True, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(amount__gt=0), name="payment_positive_amount"),
            models.UniqueConstraint(fields=["order"], condition=models.Q(status__in=["pending", "paid"]), name="one_active_payment_per_order"),
        ]
