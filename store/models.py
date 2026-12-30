from decimal import Decimal

from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Product(models.Model):
    CATEGORY_CHOICES = [
        ("tops", "Tops"),
        ("outerwear", "Outerwear"),
        ("bottoms", "Bottoms"),
        ("knitwear", "Knitwear"),
    ]

    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    category = models.CharField(max_length=32, choices=CATEGORY_CHOICES, default="tops")
    description = models.TextField(blank=True)
    price_pkr = models.PositiveIntegerField(
        help_text="Price in Pakistani Rupees (PKR), whole number."
    )
    image_url = models.URLField(
        max_length=500,
        help_text="Direct HTTPS link to the product image (no file upload).",
    )
    sizes = models.CharField(
        max_length=64,
        default="S,M,L,XL",
        help_text="Comma-separated available sizes, e.g. S,M,L,XL",
    )
    is_active = models.BooleanField(default=True, help_text="Show this product in the store.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name) or "product"
            slug = base_slug
            counter = 2
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("store:product_detail", kwargs={"slug": self.slug})

    @property
    def size_list(self):
        return [s.strip() for s in self.sizes.split(",") if s.strip()] or ["M"]

    @property
    def formatted_price(self):
        return f"PKR {self.price_pkr:,}"


class Order(models.Model):
    STATUS_PENDING = "pending"
    STATUS_CONFIRMED = "confirmed"
    STATUS_SHIPPED = "shipped"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_SHIPPED, "Shipped"),
        (STATUS_DELIVERED, "Delivered"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    address = models.TextField()
    payment_method = models.CharField(max_length=30, default="Cash on Delivery", editable=False)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    total_amount = models.PositiveIntegerField(default=0, help_text="Order total in PKR.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk} - {self.customer_name}"

    @property
    def formatted_total(self):
        return f"PKR {self.total_amount:,}"

    def recalculate_total(self, save: bool = True):
        total = sum(
            (item.line_total for item in self.items.all()),
            0,
        )
        self.total_amount = int(Decimal(total))
        if save:
            self.save(update_fields=["total_amount", "updated_at"])
        return self.total_amount


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
    )
    product_name = models.CharField(max_length=160)
    size = models.CharField(max_length=20, default="M")
    unit_price_pkr = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.product_name} ({self.size}) x {self.quantity}"

    @property
    def line_total(self):
        return self.unit_price_pkr * self.quantity

    @property
    def formatted_line_total(self):
        return f"PKR {self.line_total:,}"

    @property
    def formatted_unit_price(self):
        return f"PKR {self.unit_price_pkr:,}"
