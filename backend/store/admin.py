from django.contrib import admin
from .models import Product
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "type", "price", "stock")
    list_filter = ("type",)
    search_fields = ("name", "author")
    list_editable = ("price", "stock")
