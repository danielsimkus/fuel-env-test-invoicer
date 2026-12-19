from decimal import Decimal

from django.db import models
from django.utils import timezone


class Customer(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()

    def __str__(self):
        return self.name


class Invoice(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft"
        QUEUED = "queued"
        ISSUED = "issued"
        OVERDUE = "overdue"

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="invoices")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    number = models.CharField(max_length=20, blank=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    due_on = models.DateField()
    issued_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-id"]

    def compute_total(self):
        return sum((line.quantity * line.unit_price for line in self.lines.all()), Decimal("0"))

    def is_past_due(self, today=None):
        return self.due_on < (today or timezone.localdate())


class LineItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="lines")
    description = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)


class Heartbeat(models.Model):
    """Last time each background process did something, shown on the home page."""

    name = models.CharField(max_length=20, unique=True)
    at = models.DateTimeField()

    @classmethod
    def beat(cls, name):
        cls.objects.update_or_create(name=name, defaults={"at": timezone.now()})
