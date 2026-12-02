from decimal import Decimal
from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.billing.services import create_invoice
from apps.catalog.models import Product
from apps.inventory.models import StockMovement
from .cart import Cart
from .models import Order, OrderItem


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ("full_name", "company", "line1", "line2", "city", "state", "postal_code",
                  "country", "phone", "shipping_method", "payment_mode", "notes")
        widgets = {"notes": forms.Textarea(attrs={"rows": 2})}


def cart_detail(request):
    c = Cart(request)
    items = c.items()
    return render(request, "orders/cart.html", {"items": items, "subtotal": c.subtotal(items)})


@require_POST
def cart_add(request, pk):
    p = get_object_or_404(Product, pk=pk, is_active=True)
    try:
        Cart(request).set(p, int(request.POST.get("qty", p.moq)))
        messages.success(request, f"{p.name} saved to cart.")
    except ValueError as e:
        messages.error(request, str(e))
        return redirect(p)
    return redirect("orders:cart")


@require_POST
def cart_remove(request, pk):
    Cart(request).remove(pk)
    return redirect("orders:cart")


@login_required
def checkout(request):
    c = Cart(request)
    items = c.items()
    if not items:
        return redirect("orders:cart")
    u = request.user
    form = CheckoutForm(request.POST or None, initial={
        "full_name": u.get_full_name(), "company": u.company_name, "country": u.country, "phone": u.phone})
    if request.method == "POST" and form.is_valid():
        for i in items:
            if i["qty"] < i["product"].moq or i["qty"] > i["product"].stock:
                messages.error(request, f"{i['product'].name}: check MOQ / available stock.")
                return redirect("orders:cart")
        with transaction.atomic():
            o = form.save(commit=False)
            o.user = u
            o.subtotal = c.subtotal(items)
            rate = Decimal(settings.SHIPPING_RATE_PER_KG_USD[o.shipping_method])
            o.shipping_cost = (c.weight(items) * rate).quantize(Decimal("0.01"))
            o.total = o.subtotal + o.shipping_cost
            o.save()
            for i in items:
                p = i["product"]
                OrderItem.objects.create(order=o, product=p, sku=p.sku, name=p.name,
                                         unit_price=p.price_usd, quantity=i["qty"])
                StockMovement.objects.create(product=p, kind="OUT", quantity=i["qty"],
                                             reference=o.number, created_by=u)
            inv = create_invoice(o)
        c.clear()
        messages.success(request, f"Order {o.number} placed.")
        return redirect("orders:detail", pk=o.pk)
    return render(request, "orders/checkout.html", {
        "form": form, "items": items, "subtotal": c.subtotal(items),
        "rates": settings.SHIPPING_RATE_PER_KG_USD})


@login_required
def my_orders(request):
    return render(request, "orders/manage.html", {"orders": request.user.orders.all(), "mine": True})


@staff_member_required
def manage(request):
    return render(request, "orders/manage.html", {"orders": Order.objects.select_related("user")})