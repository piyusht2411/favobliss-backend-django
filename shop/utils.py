from .models import Order
import random
from django.utils import timezone

def generate_order_number(index=None):
    if index is None:
        index = random.randint(0, 999)
    now = timezone.now()
    year = str(now.year)[-2:]
    month = str(now.month).zfill(2)
    day = str(now.day).zfill(2)
    hour = str(now.hour).zfill(2)
    base = f"{year}{month}{day}{hour}"[:4]
    suffix = str(index % 1000).zfill(3)
    order_number = f"{base}{suffix}"
    
    max_attempts = 100
    attempts = 0
    while attempts < max_attempts:
        if not Order.objects.filter(order_number=order_number).exists():
            return order_number
        attempts += 1
        index = random.randint(0, 999)
        suffix = str(index % 1000).zfill(3)
        order_number = f"{base}{suffix}"
    
    raise Exception("Failed to generate a unique order number after maximum attempts")

def generate_invoice_number(index=None):
    if index is None:
        index = random.randint(0, 99999)
    prefix = "Retail"
    suffix = str(index % 100000).zfill(5)
    invoice_number = f"{prefix}{suffix}"
    
    max_attempts = 100
    attempts = 0
    while attempts < max_attempts:
        if not Order.objects.filter(invoice_number=invoice_number).exists():
            return invoice_number
        attempts += 1
        index = random.randint(0, 99999)
        suffix = str(index % 100000).zfill(5)
        invoice_number = f"{prefix}{suffix}"
    
    raise Exception("Failed to generate a unique invoice number after maximum attempts")