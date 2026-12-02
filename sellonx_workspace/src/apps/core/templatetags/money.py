from decimal import Decimal
from django import template
from django.conf import settings

register = template.Library()


@register.simple_tag(takes_context=True)
def money(context, amount):
    cur = settings.DISPLAY_CURRENCIES
    code = context["request"].session.get("currency", "USD")
    sym, rate = cur.get(code, cur["USD"])
    return f"{sym}{Decimal(str(amount)) * Decimal(str(rate)):,.2f}"