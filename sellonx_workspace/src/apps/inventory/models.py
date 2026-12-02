from django.conf import settings
from django.db import models


class StockMovement(models.Model):
    IN, OUT = "IN", "OUT"
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="movements")
    kind = models.CharField(max_length=3, choices=[(IN, "Stock In"), (OUT, "Stock Out")])
    quantity = models.PositiveIntegerField()
    reference = models.CharField(max_length=60, blank=True, help_text="PO / order no.")
    note = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]