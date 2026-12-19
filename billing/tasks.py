from celery import shared_task
from django.db import transaction
from django.utils import timezone

from .models import Heartbeat, Invoice


@shared_task
def issue_invoice(invoice_id):
    with transaction.atomic():
        invoice = Invoice.objects.select_for_update().get(pk=invoice_id)
        if invoice.status != Invoice.Status.QUEUED:
            return invoice.number
        invoice.total = invoice.compute_total()
        invoice.number = f"INV-{timezone.now():%Y}-{invoice.pk:04d}"
        invoice.issued_at = timezone.now()
        invoice.status = Invoice.Status.OVERDUE if invoice.is_past_due() else Invoice.Status.ISSUED
        invoice.save()
    Heartbeat.beat("worker")
    return invoice.number


@shared_task
def mark_overdue():
    count = Invoice.objects.filter(
        status=Invoice.Status.ISSUED, due_on__lt=timezone.localdate()
    ).update(status=Invoice.Status.OVERDUE)
    Heartbeat.beat("beat")
    return count
