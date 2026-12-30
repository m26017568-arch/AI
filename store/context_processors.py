from django.conf import settings

from .cart import Cart


def store_context(request):
    cart = Cart(request)
    return {
        "store_name": getattr(settings, "STORE_NAME", "frame and form"),
        "store_currency": getattr(settings, "STORE_CURRENCY", "PKR"),
        "cart_item_count": len(cart),
    }
