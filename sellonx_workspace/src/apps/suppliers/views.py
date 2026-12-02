from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from .models import Supplier


@staff_member_required
def supplier_list(request):
    return render(request, "suppliers/list.html", {"suppliers": Supplier.objects.prefetch_related("products")})