from django.utils import timezone
from .models import Invoice


def create_invoice(order):
    return Invoice.objects.create(order=order, number=f"SX-{timezone.now():%Y}-{order.pk:05d}")