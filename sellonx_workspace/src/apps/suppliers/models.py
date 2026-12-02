from django.db import models


class Supplier(models.Model):
    """CONFIDENTIAL. Never import into buyer-facing templates/serializers."""
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=20, unique=True)
    contact_person = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    pan_vat_no = models.CharField(max_length=40, blank=True)
    payment_terms = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} - {self.name}"