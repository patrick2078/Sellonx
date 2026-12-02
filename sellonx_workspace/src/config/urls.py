from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("shop/", include("apps.catalog.urls")),
    path("orders/", include("apps.orders.urls")),
    path("billing/", include("apps.billing.urls")),
    path("ops/inventory/", include("apps.inventory.urls")),
    path("ops/suppliers/", include("apps.suppliers.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)