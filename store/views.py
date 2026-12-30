from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm
from .models import Order, OrderItem, Product


def product_list(request):
    category = request.GET.get("category", "").strip().lower()
    query = request.GET.get("q", "").strip()

    products = Product.objects.filter(is_active=True)
    valid_categories = dict(Product.CATEGORY_CHOICES)

    if category in valid_categories:
        products = products.filter(category=category)
    else:
        category = ""

    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(category__icontains=query)
        )

    context = {
        "products": products,
        "categories": Product.CATEGORY_CHOICES,
        "active_category": category,
        "search_query": query,
    }
    return render(request, "store/product_list.html", context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related_products = (
        Product.objects.filter(is_active=True, category=product.category)
        .exclude(pk=product.pk)[:4]
    )
    return render(
        request,
        "store/product_detail.html",
        {
            "product": product,
            "related_products": related_products,
        },
    )


def cart_detail(request):
    cart = Cart(request)
    items = list(cart)
    return render(
        request,
        "store/cart.html",
        {
            "cart_items": items,
            "cart_total": cart.total_price,
            "formatted_cart_total": cart.formatted_total,
        },
    )


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = Cart(request)
    size = request.POST.get("size", product.size_list[0]).strip()
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    cart.add(product=product, quantity=quantity, size=size)
    messages.success(request, f"Added {product.name} ({size}) to your bag.")

    next_url = request.POST.get("next", "").strip()
    if next_url.startswith("/") and not next_url.startswith("//"):
        return redirect(next_url)
    return redirect("store:cart_detail")


@require_POST
def cart_update(request, item_key):
    cart = Cart(request)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1
    cart.update(item_key, quantity)
    if quantity <= 0:
        messages.info(request, "Item removed from your bag.")
    else:
        messages.success(request, "Bag updated.")
    return redirect("store:cart_detail")


@require_POST
def cart_remove(request, item_key):
    cart = Cart(request)
    cart.remove(item_key)
    messages.info(request, "Item removed from your bag.")
    return redirect("store:cart_detail")


def checkout(request):
    cart = Cart(request)
    items = list(cart)
    if not items:
        messages.info(request, "Your bag is empty. Add items before checking out.")
        return redirect("store:product_list")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = Order.objects.create(
                    customer_name=form.cleaned_data["customer_name"],
                    phone=form.cleaned_data["phone"],
                    address=form.cleaned_data["address"],
                    payment_method="Cash on Delivery",
                    status=Order.STATUS_PENDING,
                )
                total = 0
                for item in items:
                    product = item["product"]
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        size=item["size"],
                        unit_price_pkr=product.price_pkr,
                        quantity=item["quantity"],
                    )
                    total += product.price_pkr * item["quantity"]
                order.total_amount = total
                order.save(update_fields=["total_amount", "updated_at"])

            cart.clear()
            request.session["last_order_id"] = order.id
            return redirect("store:order_confirmation", order_id=order.id)
    else:
        form = CheckoutForm()

    return render(
        request,
        "store/checkout.html",
        {
            "form": form,
            "cart_items": items,
            "cart_total": cart.total_price,
            "formatted_cart_total": cart.formatted_total,
        },
    )


def order_confirmation(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related("items"), pk=order_id)
    # Only allow viewing the confirmation for an order placed in this browser session
    # or by logged-in staff users, so customer phone/address stay private.
    last_order_id = request.session.get("last_order_id")
    if last_order_id != order.id and not (request.user.is_authenticated and request.user.is_staff):
        messages.info(request, "That order confirmation link is no longer active in this session.")
        return redirect("store:product_list")

    return render(request, "store/order_confirmation.html", {"order": order})
