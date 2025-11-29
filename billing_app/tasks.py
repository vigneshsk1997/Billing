from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from django.conf import settings
from celery import shared_task
import threading

@shared_task
def send_invoice_email_async(purchase_id, html_string):
    """
    Celery async task: sends invoice email HTML to customer.
    """
    from .models import Purchase
    purchase = Purchase.objects.get(pk=purchase_id)
    msg = EmailMessage(
        subject=f"Invoice #{purchase_id}",
        body=html_string,
        to=[purchase.customer_email],
    )
    msg.content_subtype = "html"
    msg.send(fail_silently=False)

def send_invoice_email_thread(purchase_id, html_string):
    """
    Fallback: spawn a thread to send an email (not recommended for heavy load).
    """
    def _send():
        from .models import Purchase
        purchase = Purchase.objects.get(pk=purchase_id)
        msg = EmailMessage(
            subject=f"Invoice #{purchase_id}",
            body=html_string,
            to=[purchase.customer_email],
        )
        msg.content_subtype = "html"
        msg.send(fail_silently=False)
    threading.Thread(target=_send, daemon=True).start()
