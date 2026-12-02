from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Address, User

@admin.register(User)
class BuyerAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Buyer", {"fields": ("company_name", "country", "phone", "tax_id")}),)
    list_display = ("username", "email", "company_name", "country", "is_staff")

admin.site.register(Address)