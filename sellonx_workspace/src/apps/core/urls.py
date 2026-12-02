from django.urls import path
from . import dashboard, views

app_name = "core"
urlpatterns = [
    path("", views.home, name="home"),
    path("p/<str:key>/", views.page, name="page"),
    path("currency/", views.set_currency, name="currency"),
    path("ops/", dashboard.home, name="dashboard"),
]