import pytest
from django.conf import settings


@pytest.fixture(autouse=True)
def eager_celery():
    settings.CELERY_TASK_ALWAYS_EAGER = True
    from invoicer.celery import app

    app.conf.task_always_eager = True
    yield
