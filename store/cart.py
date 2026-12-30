from django.conf import settings

from .models import Product


class Cart:
    """Session-backed shopping cart for frame and form."""

    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if cart is None:
            cart = {}
            self.session[settings.CART_SESSION_ID] = cart
        self.cart = cart

    @staticmethod
    def _make_key(product_id: int, size: str) -> str:
        clean_size = (size or "M").strip().upper()
        return f"{product_id}:{clean_size}"

    def add(self, product: Product, quantity: int = 1, size: str = "M", override_quantity: bool = False):
        quantity = max(1, min(int(quantity), 20))
        valid_sizes = product.size_list
        clean_size = (size or valid_sizes[0]).strip()
        if clean_size not in valid_sizes:
            clean_size = valid_sizes[0]

        key = self._make_key(product.id, clean_size)
        if key not in self.cart:
            self.cart[key] = {
                "product_id": product.id,
                "size": clean_size,
                "quantity": 0,
            }

        if override_quantity:
            self.cart[key]["quantity"] = quantity
        else:
            self.cart[key]["quantity"] = min(self.cart[key]["quantity"] + quantity, 20)

        self.save()

    def update(self, key: str, quantity: int):
        if key not in self.cart:
            return
        quantity = int(quantity)
        if quantity <= 0:
            del self.cart[key]
        else:
            self.cart[key]["quantity"] = min(quantity, 20)
        self.save()

    def remove(self, key: str):
        if key in self.cart:
            del self.cart[key]
            self.save()

    def clear(self):
        self.session[settings.CART_SESSION_ID] = {}
        self.cart = self.session[settings.CART_SESSION_ID]
        self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        product_ids = {item["product_id"] for item in self.cart.values()}
        products = {
            product.id: product
            for product in Product.objects.filter(id__in=product_ids, is_active=True)
        }
        stale_keys = []
        for key, raw_item in list(self.cart.items()):
            product = products.get(raw_item["product_id"])
            if product is None:
                stale_keys.append(key)
                continue
            quantity = int(raw_item["quantity"])
            line_total = product.price_pkr * quantity
            yield {
                "key": key,
                "product": product,
                "size": raw_item.get("size", "M"),
                "quantity": quantity,
                "unit_price_pkr": product.price_pkr,
                "formatted_unit_price": f"PKR {product.price_pkr:,}",
                "line_total": line_total,
                "formatted_line_total": f"PKR {line_total:,}",
            }
        if stale_keys:
            for key in stale_keys:
                self.cart.pop(key, None)
            self.save()

    def __len__(self):
        return sum(int(item["quantity"]) for item in self.cart.values())

    @property
    def total_price(self) -> int:
        return sum(item["line_total"] for item in self)

    @property
    def formatted_total(self) -> str:
        return f"PKR {self.total_price:,}"
