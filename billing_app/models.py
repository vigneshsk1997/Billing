from django.db import models
from django.utils import timezone

class Product(models.Model):
    name = models.CharField(max_length=200)
    product_id = models.CharField(max_length=50, unique=True)  
    available_stocks = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)  
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.0) 

    def __str__(self):
        return f"{self.name} ({self.product_id})"

class Denomination(models.Model):
    """
    Denominations available in shop, e.g., 2000, 500, 200, 100, 50, 20, 10, 5, 2, 1
    """
    value = models.PositiveIntegerField()  
    available_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-value']  

    def __str__(self):
        return f"{self.value} x {self.available_count}"

class Purchase(models.Model):
    customer_email = models.EmailField()
    created_at = models.DateTimeField(default=timezone.now)
    sub_total = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    tax_total = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    change_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Purchase {self.id} - {self.customer_email} - {self.created_at.date()}"

class PurchaseItem(models.Model):
    purchase = models.ForeignKey(Purchase, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)  
    quantity = models.PositiveIntegerField()
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2)

    def line_total(self):
        return (self.unit_price * self.quantity)

    def tax_amount(self):
        return (self.line_total() * (self.tax_percentage / 100))

    def __str__(self):
        return f"{self.product.product_id} x {self.quantity}"
