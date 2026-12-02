from django.urls import path
from . import ops, views

app_name = "orders"
urlpatterns = [
    path("cart/", views.cart_detail, name="cart"),
    path("cart/add/<int:pk>/", ops.cart_add, name="cart_add"),
    path("cart/remove/<int:pk>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("mine/", ops.my_orders, name="mine"),
    path("<int:pk>/", ops.order_detail, name="detail"),
    path("manage/", views.manage, name="manage"),
    path("manage/<int:pk>/status/", ops.update_status, name="status"),
    path("manage/<int:pk>/paid/", ops.toggle_paid, name="paid"),
]