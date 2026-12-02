from django.conf import settings
from django.db import models
from apps.accounts.models import COUNTRIES


class Order(models.Model):
    STATUS = [("NEW", "New"), ("CONFIRMED", "Confirmed"), ("PACKED", "Packed"),
              ("SHIPPED", "Shipped"), ("DELIVERED", "Delivered"), ("CANCELLED", "Cancelled")]
    SHIPPING = [("AIR", "Air freight"), ("SEA", "Sea freight")]
    PAYMENT = [("TT", "Telegraphic transfer (T/T)"), ("LC", "Letter of credit (L/C)"),
               ("ADV", "Advance payment"), ("PP", "PayPal / card")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=10, choices=STATUS, default="NEW")
    full_name = models.CharField(max_length=120)
    company = models.CharField(max_length=150, blank=True)
    line1 = models.CharField(max_length=200)
    line2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=2, choices=COUNTRIES)
    phone = models.CharField(max_length=40)
    shipping_method = models.CharField(max_length=3, choices=SHIPPING, default="AIR")
    payment_mode = models.CharField(max_length=3, choices=PAYMENT, default="TT")
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    shipping_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    @property
    def number(self):
        return f"SXO-{self.pk:06d}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT)
    sku = models.CharField(max_length=40)
    name = models.CharField(max_length=200)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()

    @property
    def line_total(self):
        return self.unit_price * self.quantity