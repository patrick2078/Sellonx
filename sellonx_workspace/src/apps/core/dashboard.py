from decimal import Decimal
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.shortcuts import render
from django.utils import timezone
from apps.accounts.models import COUNTRIES
from apps.billing.models import Invoice
from apps.catalog.models import Product
from apps.orders.models import Order, OrderItem


@staff_member_required
def home(request):
    now = timezone.now()
    live = Order.objects.exclude(status="CANCELLED")
    month = live.filter(created__year=now.year, created__month=now.month)
    line = ExpressionWrapper(F("unit_price") * F("quantity"), output_field=DecimalField(max_digits=14, decimal_places=2))
    countries = dict(COUNTRIES)
    by_country = [{"name": countries.get(r["country"], r["country"]), "n": r["n"], "total": r["total"]}
                  for r in live.values("country").annotate(n=Count("id"), total=Sum("total")).order_by("-total")]
    low = [(p, p.stock) for p in Product.objects.filter(is_active=True)]
    low = [(p, s) for p, s in low if s <= p.low_stock_threshold]
    return render(request, "core/dashboard.html", {
        "month_sales": month.aggregate(t=Sum("total"))["t"] or Decimal("0"),
        "month_orders": month.count(),
        "all_sales": live.aggregate(t=Sum("total"))["t"] or Decimal("0"),
        "unpaid": Invoice.objects.filter(is_paid=False).exclude(order__status="CANCELLED").aggregate(t=Sum("order__total"))["t"] or Decimal("0"),
        "status_rows": [(label, Order.objects.filter(status=v).count()) for v, label in Order.STATUS],
        "low": low,
        "top": OrderItem.objects.exclude(order__status="CANCELLED").values("sku", "name")
                .annotate(units=Sum("quantity"), revenue=Sum(line)).order_by("-units")[:5],
        "by_country": by_country,
        "recent": Order.objects.select_related("user", "invoice")[:6],
    })