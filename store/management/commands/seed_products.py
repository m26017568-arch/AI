from django.core.management.base import BaseCommand

from store.models import Product

SAMPLE_PRODUCTS = [
    {
        "name": "Heavyweight Essential Tee",
        "slug": "heavyweight-essential-tee",
        "category": "tops",
        "price_pkr": 2850,
        "sizes": "S,M,L,XL",
        "image_url": "https://images.unsplash.com/photo-1521572267360-ee0c2909d518?auto=format&fit=crop&w=900&q=80",
        "description": (
            "Cut in a clean boxy silhouette from 260 GSM combed cotton. "
            "Soft brushed handfeel with a reinforced ribbed collar built for everyday wear."
        ),
    },
    {
        "name": "Noir Relaxed Cotton Tee",
        "slug": "noir-relaxed-cotton-tee",
        "category": "tops",
        "price_pkr": 2950,
        "sizes": "S,M,L,XL",
        "image_url": "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?auto=format&fit=crop&w=900&q=80",
        "description": (
            "Deep charcoal-black essential t-shirt with dropped shoulders and a draped fit. "
            "Easy to layer beneath structured jackets or wear solo year-round."
        ),
    },
    {
        "name": "Structured Linen Blazer",
        "slug": "structured-linen-blazer",
        "category": "outerwear",
        "price_pkr": 8900,
        "sizes": "S,M,L,XL",
        "image_url": "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?auto=format&fit=crop&w=900&q=80",
        "description": (
            "Tailored single-breasted silhouette crafted in a breathable linen-cotton blend. "
            "Finished with clean welt pockets and subtle natural horn buttons."
        ),
    },
    {
        "name": "Minimal Utility Jacket",
        "slug": "minimal-utility-jacket",
        "category": "outerwear",
        "price_pkr": 7450,
        "sizes": "S,M,L,XL",
        "image_url": "https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?auto=format&fit=crop&w=900&q=80",
        "description": (
            "Everyday cropped outerwear in crisp twill cotton with a sharp collar and concealed placket. "
            "Designed for transitional weather and effortless layering."
        ),
    },
    {
        "name": "Draped Wool Trench Coat",
        "slug": "draped-wool-trench-coat",
        "category": "outerwear",
        "price_pkr": 12500,
        "sizes": "S,M,L",
        "image_url": "https://images.unsplash.com/photo-1539109136881-3be0616acf4b?auto=format&fit=crop&w=900&q=80",
        "description": (
            "Full-length tailored coat with wide notched lapels and a fluid drape. "
            "Brings quiet architectural structure to cool evenings and winter layers."
        ),
    },
    {
        "name": "Studio Knitwear Layer",
        "slug": "studio-knitwear-layer",
        "category": "knitwear",
        "price_pkr": 5600,
        "sizes": "S,M,L,XL",
        "image_url": "https://images.unsplash.com/photo-1544441893-675973e31985?auto=format&fit=crop&w=900&q=80",
        "description": (
            "Mid-weight relaxed knit crafted for warmth without bulk. "
            "Subtle textured weave in muted tonal hues that pair seamlessly with denim."
        ),
    },
    {
        "name": "Raw Selvedge Straight Jeans",
        "slug": "raw-selvedge-straight-jeans",
        "category": "bottoms",
        "price_pkr": 6200,
        "sizes": "28,30,32,34,36",
        "image_url": "https://images.unsplash.com/photo-1542272604-787c3835535d?auto=format&fit=crop&w=900&q=80",
        "description": (
            "Mid-rise straight leg jeans cut from rigid 13oz cotton denim. "
            "Classic five-pocket construction designed to break in with every wear."
        ),
    },
    {
        "name": "High-Rise Tapered Denim",
        "slug": "high-rise-tapered-denim",
        "category": "bottoms",
        "price_pkr": 5800,
        "sizes": "26,28,30,32,34",
        "image_url": "https://images.unsplash.com/photo-1541099649105-f69ad21f3246?auto=format&fit=crop&w=900&q=80",
        "description": (
            "Refined high-waisted denim with a gentle taper through the ankle. "
            "Lightly washed for instant softness while keeping a tailored silhouette."
        ),
    },
]


class Command(BaseCommand):
    help = "Seed 8 sample clothing products for frame and form (safe to run multiple times)."

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0
        for data in SAMPLE_PRODUCTS:
            _, created = Product.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "name": data["name"],
                    "category": data["category"],
                    "price_pkr": data["price_pkr"],
                    "sizes": data["sizes"],
                    "image_url": data["image_url"],
                    "description": data["description"],
                    "is_active": True,
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded products: {created_count} created, {updated_count} updated "
                f"(total active: {Product.objects.filter(is_active=True).count()})."
            )
        )
