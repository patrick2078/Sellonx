from django.contrib import admin
from .models import Category, Product, ProductImage, Review


class ImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("__str__", "order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "category", "supplier", "price_usd", "moq", "is_active")  # supplier: staff only
    list_filter = ("category", "supplier", "is_active")
    search_fields = ("sku", "name")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ImageInline]


admin.site.register(Review)