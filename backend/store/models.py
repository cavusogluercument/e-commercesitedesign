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
