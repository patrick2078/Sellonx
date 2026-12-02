from django.urls import path
from . import views

app_name = "catalog"
urlpatterns = [
    path("", views.product_list, name="list"),
    path("c/<slug:slug>/", views.category, name="category"),
    path("p/<slug:slug>/", views.detail, name="detail"),
    path("p/<slug:slug>/review/", views.review, name="review"),
]