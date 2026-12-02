from decimal import Decimal
from django.conf import settings
from django.db import models
from django.db.models import Q, Sum
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.CASCADE, related_name="children")
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return f"{self.parent} > {self.name}" if self.parent else self.name

    def get_absolute_url(self):
        return reverse("catalog:category", args=[self.slug])

    def tree_ids(self):
        """This category + all nested descendants (arbitrary depth)."""
        ids, frontier = [self.pk], [self.pk]
        while frontier:
            frontier = list(Category.objects.filter(parent_id__in=frontier).values_list("pk", flat=True))
            ids += frontier
        return ids


class Product(models.Model):
    sku = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    # Internal only - NEVER render in buyer templates.
    supplier = models.ForeignKey("suppliers.Supplier", null=True, blank=True,
                                 on_delete=models.PROTECT, related_name="products")
    description = models.TextField(blank=True)
    price_usd = models.DecimalField("Export price (USD)", max_digits=10, decimal_places=2)
    moq = models.PositiveIntegerField("Minimum order qty", default=1)
    weight_kg = models.DecimalField(max_digits=7, decimal_places=3, default=Decimal("0.5"))
    low_stock_threshold = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sku} {self.name}"

    def get_absolute_url(self):
        return reverse("catalog:detail", args=[self.slug])

    @property
    def stock(self):
        a = self.movements.aggregate(i=Sum("quantity", filter=Q(kind="IN")),
                                     o=Sum("quantity", filter=Q(kind="OUT")))
        return (a["i"] or 0) - (a["o"] or 0)

    @property
    def avg_rating(self):
        return self.reviews.aggregate(a=models.Avg("rating"))["a"]


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/")
    alt = models.CharField(max_length=150, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("product", "user")
        ordering = ["-created"]