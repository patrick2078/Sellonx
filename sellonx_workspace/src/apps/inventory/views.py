from django import forms
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import redirect, render
from apps.catalog.models import Product
from .models import StockMovement


class MovementForm(forms.ModelForm):
    class Meta:
        model = StockMovement
        fields = ("product", "kind", "quantity", "reference", "note")

    def clean(self):
        d = super().clean()
        if d.get("kind") == "OUT" and d.get("product") and d["quantity"] > d["product"].stock:
            raise forms.ValidationError("Not enough stock for this Stock Out.")
        return d


@staff_member_required
def dashboard(request):
    form = MovementForm(request.POST or None)
    if form.is_valid():
        m = form.save(commit=False)
        m.created_by = request.user
        m.save()
        messages.success(request, "Stock movement recorded.")
        return redirect("inventory:dashboard")
    rows = [(p, p.stock) for p in Product.objects.select_related("category")]
    low = [(p, s) for p, s in rows if s <= p.low_stock_threshold]
    return render(request, "inventory/dashboard.html", {
        "rows": rows, "low": low, "form": form,
        "movements": StockMovement.objects.select_related("product")[:25]})