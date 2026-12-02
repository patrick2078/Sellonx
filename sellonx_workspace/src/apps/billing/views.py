from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, render
from .models import Invoice


@login_required
def invoice(request, pk):
    inv = get_object_or_404(Invoice.objects.select_related("order__user").prefetch_related("order__items"), pk=pk)
    if not (request.user.is_staff or inv.order.user_id == request.user.pk):
        raise PermissionDenied
    return render(request, "billing/invoice.html", {"inv": inv, "o": inv.order})


@staff_member_required
def invoice_list(request):
    return render(request, "billing/list.html", {"invoices": Invoice.objects.select_related("order")})