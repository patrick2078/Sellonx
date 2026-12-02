from django.conf import settings
from django.db.utils import OperationalError, ProgrammingError
from .models import SiteSetting


def site(request):
    try:
        from apps.catalog.models import Category
        return {"site": SiteSetting.load(),
                "nav_categories": Category.objects.filter(parent__isnull=True)[:12],
                "cart_count": len(request.session.get("cart", {})),
                "currency": request.session.get("currency", "USD"),
                "currencies": list(settings.DISPLAY_CURRENCIES)}
    except (OperationalError, ProgrammingError):
        return {}