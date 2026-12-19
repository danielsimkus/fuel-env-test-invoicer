from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from billing.models import Customer, Invoice, LineItem


class Command(BaseCommand):
    help = "Create demo customers and draft invoices (does nothing if invoices exist)."

    def handle(self, *args, **options):
        if Invoice.objects.exists():
            self.stdout.write("Demo data already present.")
            return
        today = timezone.localdate()
        drafts = [
            ("Acme Corp", "billing@acme.test", today + timedelta(days=14), [("Consulting", 10, "120.00")]),
            ("Globex", "ap@globex.test", today + timedelta(days=30), [("Licence", 1, "999.00"), ("Support", 12, "45.50")]),
            ("Initech", "pay@initech.test", today - timedelta(days=3), [("Printer repair", 2, "75.00")]),
        ]
        for name, email, due_on, lines in drafts:
            invoice = Invoice.objects.create(customer=Customer.objects.create(name=name, email=email), due_on=due_on)
            for description, quantity, price in lines:
                LineItem.objects.create(invoice=invoice, description=description, quantity=quantity, unit_price=Decimal(price))
        self.stdout.write(self.style.SUCCESS("Created 3 draft invoices."))
