from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from store.models import Order, OrderItem, Product

User = get_user_model()


class StoreFlowTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name="Essential Cotton Tee",
            category="tops",
            price_pkr=3000,
            image_url="https://images.unsplash.com/photo-1521572267360-ee0c2909d518?auto=format&fit=crop&w=800&q=80",
            sizes="S,M,L,XL",
            description="Soft heavyweight cotton tee.",
            is_active=True,
        )

    def test_product_list_and_detail(self):
        res = self.client.get(reverse("store:product_list"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "frame and form")
        self.assertContains(res, "Essential Cotton Tee")
        self.assertContains(res, "PKR 3,000")

        detail_res = self.client.get(self.product.get_absolute_url())
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, "Add to Bag")

    def test_cart_add_update_remove(self):
        self.client.post(
            reverse("store:cart_add", args=[self.product.id]),
            {"size": "M", "quantity": 2},
        )
        cart_res = self.client.get(reverse("store:cart_detail"))
        self.assertEqual(cart_res.status_code, 200)
        self.assertContains(cart_res, "PKR 6,000")

        key = f"{self.product.id}:M"
        self.client.post(reverse("store:cart_update", args=[key]), {"quantity": 3})
        cart_res = self.client.get(reverse("store:cart_detail"))
        self.assertContains(cart_res, "PKR 9,000")

        self.client.post(reverse("store:cart_remove", args=[key]))
        cart_res = self.client.get(reverse("store:cart_detail"))
        self.assertContains(cart_res, "Your bag is empty")

    def test_checkout_creates_cod_order_and_clears_cart(self):
        self.client.post(
            reverse("store:cart_add", args=[self.product.id]),
            {"size": "L", "quantity": 2},
        )
        res = self.client.post(
            reverse("store:checkout"),
            {
                "customer_name": "Ayesha Khan",
                "phone": "0300-1234567",
                "address": "House 12, Street 4, Gulberg, Lahore",
            },
        )
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.payment_method, "Cash on Delivery")
        self.assertEqual(order.status, Order.STATUS_PENDING)
        self.assertEqual(order.total_amount, 6000)
        self.assertEqual(order.items.count(), 1)
        self.assertRedirects(res, reverse("store:order_confirmation", args=[order.id]))

        # Cart is empty after checkout
        cart_res = self.client.get(reverse("store:cart_detail"))
        self.assertContains(cart_res, "Your bag is empty")

    def test_seed_products_is_idempotent(self):
        call_command("seed_products")
        self.assertEqual(Product.objects.filter(is_active=True).count(), 9)  # 1 setUp + 8 seeded
        call_command("seed_products")
        self.assertEqual(Product.objects.filter(is_active=True).count(), 9)

    def test_admin_dashboard_shows_total_orders_and_sales(self):
        staff = User.objects.create_superuser("admin", "admin@example.com", "StrongPass123!")
        self.client.force_login(staff)

        o1 = Order.objects.create(
            customer_name="Ali Raza",
            phone="03001112222",
            address="Model Town, Lahore",
            status=Order.STATUS_DELIVERED,
            total_amount=5000,
        )
        OrderItem.objects.create(
            order=o1, product=self.product, product_name=self.product.name, size="M", unit_price_pkr=5000, quantity=1
        )
        Order.objects.create(
            customer_name="Cancelled Buyer",
            phone="03009998888",
            address="Clifton, Karachi",
            status=Order.STATUS_CANCELLED,
            total_amount=9999,
        )

        index_res = self.client.get(reverse("admin:index"))
        self.assertEqual(index_res.status_code, 200)
        self.assertContains(index_res, "Total Orders")
        self.assertContains(index_res, "PKR 5,000")
        self.assertNotContains(index_res, "PKR 14,999")

        changelist_res = self.client.get(reverse("admin:store_order_changelist"))
        self.assertEqual(changelist_res.status_code, 200)
        self.assertContains(changelist_res, "PKR 5,000")
