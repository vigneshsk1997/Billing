from django import template

register = template.Library()

@register.filter
def mul(a, b):
    return float(a) * float(b)

@register.filter
def div(a, b):
    if b == 0:
        return 0
    return float(a) / float(b)
