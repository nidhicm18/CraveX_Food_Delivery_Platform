from django.urls import path
from . import views as v
urlpatterns=[path('cart/',v.cart_view,name='cart'),path('cart/add/<int:pk>/',v.cart_add,name='cart_add'),
 path('cart/update/<int:pk>/',v.cart_update,name='cart_update'),path('cart/coupon/',v.cart_coupon,name='cart_coupon'),
 path('checkout/',v.checkout,name='checkout'),path('orders/',v.order_list,name='order_list'),
 path('orders/<int:pk>/',v.order_detail,name='order_detail'),path('orders/<int:pk>/status/',v.order_status,name='order_status')]
