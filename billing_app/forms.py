from django import forms
from django.forms import formset_factory

class LineItemForm(forms.Form):
    product_id = forms.CharField(max_length=50)
    quantity = forms.IntegerField(min_value=1)

LineItemFormSet = formset_factory(LineItemForm, extra=1, can_delete=True)

class BillingForm(forms.Form):
    customer_email = forms.EmailField()
    paid_amount = forms.DecimalField(max_digits=12, decimal_places=2, min_value=0)
