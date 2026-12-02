from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .models import SiteSetting

PAGES = {"story": ("Our Story", "brand_story"), "terms": ("Terms & Conditions", "terms"),
         "returns": ("Return Policy", "return_policy"),
         "security": ("Information Security Policy", "info_security_policy")}


def home(request):
    from apps.catalog.models import Category, Product, ProductImage
    imgs = ProductImage.objects.filter(product__is_active=True)
    tiles = []
    for c in Category.objects.filter(parent__isnull=True)[:8]:
        tiles.append({"c": c, "img": imgs.filter(product__category_id__in=c.tree_ids()).first()})
    return render(request, "core/home.html", {
        "featured": Product.objects.filter(is_active=True).prefetch_related("images").order_by("-created")[:8],
        "tiles": tiles,
        "hero": list(imgs.select_related("product").order_by("-product__created")[:3]),
    })


def page(request, key):
    if key not in PAGES:
        raise Http404
    title, field = PAGES[key]
    return render(request, "core/page.html", {"title": title, "body": getattr(SiteSetting.load(), field)})


@require_POST
def set_currency(request):
    code = request.POST.get("code")
    if code in settings.DISPLAY_CURRENCIES:
        request.session["currency"] = code
    nxt = request.META.get("HTTP_REFERER", "/")
    if not url_has_allowed_host_and_scheme(nxt, {request.get_host()}):
        nxt = "/"
    return redirect(nxt)