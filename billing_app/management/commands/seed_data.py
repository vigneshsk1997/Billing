from django.core.management.base import BaseCommand
from billing_app.models import Product, Denomination

class Command(BaseCommand):
    help = "Seeds initial products and denominations"

    def handle(self, *args, **options):
        products = [
            {"name": "Apple", "product_id": "P001", "available_stocks": 100, "price": 30.0, "tax_percentage": 5.0},
            {"name": "Banana", "product_id": "P002", "available_stocks": 150, "price": 10.0, "tax_percentage": 0.0},
            {"name": "Notebook", "product_id": "P003", "available_stocks": 50, "price": 120.0, "tax_percentage": 12.0},
        ]
        for p in products:
            Product.objects.update_or_create(product_id=p['product_id'], defaults=p)
        denom_defaults = [
            (2000, 2), (500, 5), (200, 10), (100, 20), (50, 40), (20, 50), (10, 100), (5, 200), (2, 300), (1, 500)
        ]
        for val, cnt in denom_defaults:
            Denomination.objects.update_or_create(value=val, defaults={"available_count": cnt})
        self.stdout.write(self.style.SUCCESS("Seeded products and denominations"))

