from functools import wraps

from django.contrib import admin
from django.db.models import Sum
from django.utils.html import format_html

from .models import Order, OrderItem, Product

admin.site.site_header = "frame and form Admin"
admin.site.site_title = "frame and form"
admin.site.index_title = "Store Dashboard"


def get_store_metrics():
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status=Order.STATUS_PENDING).count()
    cancelled_orders = Order.objects.filter(status=Order.STATUS_CANCELLED).count()
    total_sales = (
        Order.objects.exclude(status=Order.STATUS_CANCELLED)
        .aggregate(total=Sum("total_amount"))
        .get("total")
        or 0
    )
    delivered_sales = (
        Order.objects.filter(status=Order.STATUS_DELIVERED)
        .aggregate(total=Sum("total_amount"))
        .get("total")
        or 0
    )
    active_products = Product.objects.filter(is_active=True).count()
    return {
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "cancelled_orders": cancelled_orders,
        "total_sales": total_sales,
        "formatted_total_sales": f"PKR {total_sales:,}",
        "delivered_sales": delivered_sales,
        "formatted_delivered_sales": f"PKR {delivered_sales:,}",
        "active_products": active_products,
    }


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("image_preview", "name", "category", "price_pkr", "sizes", "is_active", "created_at")
    list_display_links = ("image_preview", "name")
    list_editable = ("price_pkr", "is_active")
    list_filter = ("category", "is_active", "created_at")
    search_fields = ("name", "description", "slug")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("image_preview_large", "created_at", "updated_at")
    fieldsets = (
        (
            "Product Details",
            {
                "fields": ("name", "slug", "category", "description", "price_pkr", "sizes", "is_active"),
            },
        ),
        (
            "Product Image (Link Only)",
            {
                "fields": ("image_url", "image_preview_large"),
            },
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    @admin.display(description="Image")
    def image_preview(self, obj):
        if not obj.image_url:
            return "-"
        return format_html(
            '<img src="{}" alt="{}" style="width:48px;height:60px;object-fit:cover;'
            'border-radius:4px;border:1px solid #ddd;" />',
            obj.image_url,
            obj.name,
        )

    @admin.display(description="Preview")
    def image_preview_large(self, obj):
        if not obj or not obj.image_url:
            return "Paste an image URL above and save to see a preview."
        return format_html(
            '<img src="{}" alt="{}" style="max-width:220px;max-height:280px;object-fit:cover;'
            'border-radius:6px;border:1px solid #ddd;" />',
            obj.image_url,
            obj.name,
        )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ("product", "product_name", "size", "unit_price_pkr", "quantity", "line_total_display")
    readonly_fields = ("line_total_display",)

    @admin.display(description="Line Total")
    def line_total_display(self, obj):
        if not obj or not obj.pk:
            return "-"
        return obj.formatted_line_total


def _make_status_action(status_value: str, label: str):
    @admin.action(description=f"Mark selected orders as {label}")
    def action(modeladmin, request, queryset):
        updated = queryset.update(status=status_value)
        modeladmin.message_user(request, f"{updated} order(s) updated to {label}.")

    action.__name__ = f"mark_{status_value}"
    return action


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    change_list_template = "admin/store/order/change_list.html"
    list_display = (
        "order_number",
        "customer_name",
        "phone",
        "status",
        "formatted_total_display",
        "payment_method",
        "created_at",
    )
    list_display_links = ("order_number", "customer_name")
    list_editable = ("status",)
    list_filter = ("status", "created_at")
    search_fields = ("id", "customer_name", "phone", "address")
    readonly_fields = ("payment_method", "total_amount", "formatted_total_display", "created_at", "updated_at")
    inlines = [OrderItemInline]
    actions = [
        _make_status_action(Order.STATUS_PENDING, "Pending"),
        _make_status_action(Order.STATUS_CONFIRMED, "Confirmed"),
        _make_status_action(Order.STATUS_SHIPPED, "Shipped"),
        _make_status_action(Order.STATUS_DELIVERED, "Delivered"),
        _make_status_action(Order.STATUS_CANCELLED, "Cancelled"),
    ]
    fieldsets = (
        (
            "Order Status & Payment",
            {
                "fields": ("status", "payment_method", "formatted_total_display", "total_amount"),
            },
        ),
        (
            "Customer Delivery Details",
            {
                "fields": ("customer_name", "phone", "address"),
            },
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    @admin.display(description="Order", ordering="id")
    def order_number(self, obj):
        return f"#{obj.pk}"

    @admin.display(description="Total (PKR)", ordering="total_amount")
    def formatted_total_display(self, obj):
        return obj.formatted_total

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        form.instance.recalculate_total(save=True)

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context["store_metrics"] = get_store_metrics()
        return super().changelist_view(request, extra_context=extra_context)


# Inject live store KPIs into the main built-in Django admin index page
if not getattr(admin.site.index, "_frame_and_form_wrapped", False):
    _original_admin_index = admin.site.index

    @wraps(_original_admin_index)
    def _dashboard_index(request, extra_context=None):
        extra_context = extra_context or {}
        extra_context["store_metrics"] = get_store_metrics()
        extra_context["recent_orders"] = Order.objects.order_by("-created_at")[:5]
        return _original_admin_index(request, extra_context=extra_context)

    _dashboard_index._frame_and_form_wrapped = True
    admin.site.index = _dashboard_index
