from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.management import call_command
from django.utils import timezone

from billing.models import Heartbeat, Invoice
from billing.tasks import mark_overdue

pytestmark = pytest.mark.django_db


@pytest.fixture
def demo():
    call_command("seed_demo")


def test_home_lists_draft_invoices(client, demo):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Draft 3" in response.content
    assert b"no task run yet" in response.content


def test_issuing_runs_the_task_and_totals_lines(client, demo):
    globex = Invoice.objects.get(customer__name="Globex")
    response = client.post(f"/invoices/{globex.pk}/issue")
    assert response.status_code == 302

    globex.refresh_from_db()
    assert globex.status == Invoice.Status.ISSUED
    assert globex.total == Decimal("1545.00")
    assert globex.number.startswith("INV-")
    assert Heartbeat.objects.filter(name="worker").exists()


def test_issuing_a_past_due_invoice_marks_it_overdue(client, demo):
    initech = Invoice.objects.get(customer__name="Initech")
    client.post(f"/invoices/{initech.pk}/issue")
    initech.refresh_from_db()
    assert initech.status == Invoice.Status.OVERDUE


def test_beat_task_flags_issued_invoices_past_their_due_date(demo):
    invoice = Invoice.objects.get(customer__name="Acme Corp")
    Invoice.objects.filter(pk=invoice.pk).update(
        status=Invoice.Status.ISSUED, due_on=timezone.localdate() - timedelta(days=1)
    )
    assert mark_overdue() == 1
    invoice.refresh_from_db()
    assert invoice.status == Invoice.Status.OVERDUE


def test_only_drafts_can_be_issued(client, demo):
    invoice = Invoice.objects.first()
    Invoice.objects.filter(pk=invoice.pk).update(status=Invoice.Status.ISSUED)
    assert client.post(f"/invoices/{invoice.pk}/issue").status_code == 404
