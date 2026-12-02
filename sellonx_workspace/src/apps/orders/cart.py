from decimal import Decimal
from apps.catalog.models import Product


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.data = self.session.setdefault("cart", {})

    def set(self, product, qty):
        if qty < product.moq:
            raise ValueError(f"Minimum order quantity for {product.name} is {product.moq}.")
        self.data[str(product.pk)] = qty
        self.session.modified = True

    def remove(self, pk):
        self.data.pop(str(pk), None)
        self.session.modified = True

    def clear(self):
        self.session["cart"] = {}

    def items(self):
        prods = Product.objects.filter(pk__in=self.data).prefetch_related("images")
        return [{"product": p, "qty": self.data[str(p.pk)], "line": p.price_usd * self.data[str(p.pk)]}
                for p in prods]

    @staticmethod
    def subtotal(items):
        return sum((i["line"] for i in items), Decimal("0"))

    @staticmethod
    def weight(items):
        return sum((i["product"].weight_kg * i["qty"] for i in items), Decimal("0"))