from django.contrib.auth.models import AbstractUser
from django.db import models

COUNTRIES = [("DE", "Germany"), ("US", "United States"), ("FR", "France"), ("AU", "Australia"),
             ("GB", "United Kingdom"), ("CN", "China"), ("TH", "Thailand"), ("OT", "Other")]


class User(AbstractUser):
    email = models.EmailField(unique=True)
    company_name = models.CharField(max_length=150, blank=True)
    country = models.CharField(max_length=2, choices=COUNTRIES, default="US")
    phone = models.CharField(max_length=40, blank=True)
    tax_id = models.CharField("VAT / Tax ID", max_length=40, blank=True)


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="addresses")
    label = models.CharField(max_length=40, default="Warehouse")
    full_name = models.CharField(max_length=120)
    line1 = models.CharField(max_length=200)
    line2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=2, choices=COUNTRIES)
    phone = models.CharField(max_length=40, blank=True)
    is_default = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "addresses"

    def __str__(self):
        return f"{self.label}: {self.city}, {self.get_country_display()}"