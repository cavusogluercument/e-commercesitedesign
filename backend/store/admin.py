from django.contrib import admin
from .models import Product
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "type", "price", "stock")
    list_filter = ("type",)
    search_fields = ("name", "author")
    list_editable = ("price", "stock")

from .models import Order, OrderItem
admin.site.site_header = "E&C Yönetim Paneli"
admin.site.site_title = "E&C Admin"
admin.site.index_title = "Mağaza yönetimi"
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product","name","quantity","unit_price")
    can_delete = False
    def has_add_permission(self, request, obj=None):
        return False
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id","user","status","total","created_at")
    list_filter = ("status","created_at")
    search_fields = ("=id","user__username")
    readonly_fields = ("user","total","created_at","delivery_address")
    inlines = [OrderItemInline]
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False


from .models import Payment
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("reference", "order", "amount", "currency", "status", "created_at")
    list_filter = ("status", "provider", "currency")
    search_fields = ("reference", "provider_payment_id", "order__id")
    readonly_fields = tuple(field.name for field in Payment._meta.fields)
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
    def has_delete_permission(self, request, obj=None):
        return False
