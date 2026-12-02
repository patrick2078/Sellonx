from django import forms
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .models import Category, Product, Review

SORTS = {"new": "-created", "price_asc": "price_usd", "price_desc": "-price_usd", "name": "name"}


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "comment")


def _list(request, qs, title, category=None):
    q = request.GET.get("q")
    if q:
        qs = qs.filter(name__icontains=q)
    sort = request.GET.get("sort", "new")
    qs = qs.order_by(SORTS.get(sort, "-created"))
    return render(request, "catalog/list.html", {
        "products": qs.prefetch_related("images"), "title": title,
        "category": category, "sort": sort, "count": qs.count()})


def product_list(request):
    return _list(request, Product.objects.filter(is_active=True), "All Products")


def category(request, slug):
    c = get_object_or_404(Category, slug=slug)
    return _list(request, Product.objects.filter(is_active=True, category_id__in=c.tree_ids()), c.name, c)


def detail(request, slug):
    p = get_object_or_404(Product, slug=slug, is_active=True)
    related = Product.objects.filter(is_active=True, category=p.category).exclude(pk=p.pk).prefetch_related("images")[:4]
    return render(request, "catalog/detail.html", {"p": p, "form": ReviewForm(),
                                                   "in_stock": p.stock, "related": related})


@login_required
def review(request, slug):
    p = get_object_or_404(Product, slug=slug)
    f = ReviewForm(request.POST)
    if f.is_valid():
        Review.objects.update_or_create(product=p, user=request.user, defaults=f.cleaned_data)
    return redirect(p)