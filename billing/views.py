from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Heartbeat, Invoice
from .tasks import issue_invoice


def index(request):
    invoices = Invoice.objects.select_related("customer").all()
    counts = dict(Invoice.objects.values_list("status").annotate(n=Count("id")))
    beats = {h.name: h.at for h in Heartbeat.objects.all()}
    return render(request, "billing/index.html", {"invoices": invoices, "counts": counts, "beats": beats})


@require_POST
def issue(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, status=Invoice.Status.DRAFT)
    invoice.status = Invoice.Status.QUEUED
    invoice.save(update_fields=["status"])
    issue_invoice.delay(invoice.pk)
    return redirect("index")


def health(request):
    return JsonResponse({"ok": True, "invoices": Invoice.objects.count()})
