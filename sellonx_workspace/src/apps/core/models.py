from django.db import models


class SiteSetting(models.Model):
    """Singleton: branding, invoice details and policy texts (editable in admin)."""
    company_name = models.CharField(max_length=120, default="Sellonx")
    tagline = models.CharField(max_length=200, default="Handmade in Nepal. Exported worldwide.")
    address = models.TextField(default="Kathmandu, Nepal")
    email = models.EmailField(default="export@sellonx.example")
    phone = models.CharField(max_length=40, blank=True)
    pan_vat_no = models.CharField("PAN/VAT no.", max_length=40, blank=True)
    bank_details = models.TextField(blank=True, help_text="Printed on commercial invoices")
    brand_story = models.TextField(default="Twenty years of handmade craftsmanship from Nepal.")
    terms = models.TextField(default="Terms & Conditions go here.")
    return_policy = models.TextField(default="Return policy goes here.")
    info_security_policy = models.TextField(default="Information security policy goes here.")

    def save(self, *a, **k):
        self.pk = 1
        super().save(*a, **k)

    @classmethod
    def load(cls):
        return cls.objects.get_or_create(pk=1)[0]

    def __str__(self):
        return self.company_name