from django.contrib import admin
from .models import Order, OrderItem


class ItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "country", "shipping_method", "payment_mode", "total", "status")
    list_filter = ("status", "shipping_method", "country")
    inlines = [ItemInline]