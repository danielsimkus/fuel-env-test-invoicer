from django.urls import path

from billing import views

urlpatterns = [
    path("", views.index, name="index"),
    path("invoices/<int:pk>/issue", views.issue, name="issue"),
    path("health", views.health, name="health"),
]
