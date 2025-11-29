from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.db import transaction
from django.contrib import messages
from django.template.loader import render_to_string
from .models import Product, Denomination, Purchase, PurchaseItem
from .forms import BillingForm, LineItemFormSet
from .tasks import send_invoice_email_async, send_invoice_email_thread
import math



def compute_change_denominations(change_amount, denominations_qs):
    remaining = math.floor(change_amount)
    result = {}
    for d in denominations_qs:
        use = min(d.available_count, remaining // d.value)
        
        if use > 0:
            result[d.value] = use
            remaining -= use * d.value
              

    if remaining != 0:
        raise ValueError("Unable to make exact change with available denominations.")
    return result

@transaction.atomic
def billing_page(request):
    products = Product.objects.all()

    if request.method == "POST":
        form = BillingForm(request.POST)
        formset = LineItemFormSet(request.POST)

        if form.is_valid() and formset.is_valid():

            email = form.cleaned_data['customer_email']
            paid_amount = Decimal(form.cleaned_data['paid_amount'])

            subtotal = Decimal('0.00')
            tax_total = Decimal('0.00')
            items_data = []

         
            for line in formset:
                if line.cleaned_data and not line.cleaned_data.get('DELETE', False):

                    pid = line.cleaned_data['product_id']
                    qty = int(line.cleaned_data['quantity'])

                    try:
                        prod = Product.objects.get(product_id=pid)
                    except Product.DoesNotExist:
                        form.add_error(None, f"Product ID '{pid}' does not exist.")
                        return render(request, "billing_app/billing.html",
                                      {"form": form, "formset": formset, "products": products})

                    if prod.available_stocks < qty:
                        form.add_error(None, f"Not enough stock for {pid}")
                        return render(request, "billing_app/billing.html",
                                      {"form": form, "formset": formset, "products": products})

                    line_total = prod.price * qty
                    line_tax = (line_total * (prod.tax_percentage / Decimal('100.00')))

                    subtotal += line_total
                    tax_total += line_tax
                    items_data.append((prod, qty, prod.price, prod.tax_percentage))

            grand_total = subtotal + tax_total

         
            if paid_amount < grand_total:
                due_amount = grand_total - paid_amount
                change_amount = 0
            else:
                due_amount = 0
                change_amount = paid_amount - grand_total

           
            purchase = Purchase.objects.create(
                customer_email=email,
                sub_total=subtotal,
                tax_total=tax_total,
                grand_total=grand_total,
                paid_amount=paid_amount,
                change_amount=change_amount,
            )

        
            for prod, qty, unit_price, tax_pct in items_data:
                PurchaseItem.objects.create(
                    purchase=purchase,
                    product=prod,
                    unit_price=unit_price,
                    quantity=qty,
                    tax_percentage=tax_pct
                )
                prod.available_stocks -= qty
                prod.save()

           
            denom_map = {}
            if change_amount > 0:
                denominations = Denomination.objects.all().order_by('-value')

                try:
                    denom_map = compute_change_denominations(change_amount, denominations)
                except Exception as e:
                    denom_map = None  
          
            return render(request, "billing_app/invoice.html", {
                "purchase": purchase,
                "items": purchase.items.all(),
                "change_amount": change_amount,
                "denom_map": denom_map,
            })

        return render(request, "billing_app/billing.html",
                      {"form": form, "formset": formset, "products": products})

    else:
        form = BillingForm()
        formset = LineItemFormSet()

    return render(request, "billing_app/billing.html",
                  {"form": form, "formset": formset, "products": products})
