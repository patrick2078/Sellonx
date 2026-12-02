from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.billing.models import Invoice
from apps.catalog.models import Product
from .cart import Cart
from .models import Order

FLOW = ["NEW", "CONFIRMED", "PACKED", "SHIPPED", "DELIVERED"]


@login_required
def my_orders(request):
    return render(request, "orders/mine.html", {"orders": request.user.orders.select_related("invoice")})


@login_required
def order_detail(request, pk):
    o = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk)
    if not (request.user.is_staff or o.user_id == request.user.pk):
        raise PermissionDenied
    labels = dict(Order.STATUS)
    idx = FLOW.index(o.status) if o.status in FLOW else -1
    steps = [{"label": labels[s], "done": i <= idx, "current": i == idx} for i, s in enumerate(FLOW)]
    return render(request, "orders/detail.html", {"o": o, "steps": steps})


@require_POST
def cart_add(request, pk):
    p = get_object_or_404(Product, pk=pk, is_active=True)
    try:
        qty = int(request.POST.get("qty") or p.moq)
        stock = p.stock
        if qty > stock:
            raise ValueError(f"Only {stock} units of {p.name} are available.")
        Cart(request).set(p, qty)
    except ValueError as e:
        messages.error(request, str(e))
        return redirect(p)
    messages.success(request, f"{p.name} added to your cart.")
    return redirect("orders:checkout" if request.POST.get("buy") else "orders:cart")


@staff_member_required
@require_POST
def update_status(request, pk):
    o = get_object_or_404(Order, pk=pk)
    s = request.POST.get("status")
    if s in dict(Order.STATUS):
        o.status = s
        o.save(update_fields=["status"])
        messages.success(request, f"{o.number} is now {o.get_status_display()}.")
    return redirect("orders:manage")


@staff_member_required
@require_POST
def toggle_paid(request, pk):
    inv = get_object_or_404(Invoice, order_id=pk)
    inv.is_paid = not inv.is_paid
    inv.save(update_fields=["is_paid"])
    return redirect("orders:manage")