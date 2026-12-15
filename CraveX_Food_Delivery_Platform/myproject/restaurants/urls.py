from django.urls import path
from . import views as v
urlpatterns=[path('',v.home,name='home'),path('restaurants/',v.restaurant_list,name='restaurant_list'),
 path('restaurants/<int:pk>/',v.restaurant_detail,name='restaurant_detail'),path('dashboard/',v.dashboard,name='dashboard'),
 path('dashboard/restaurant/new/',v.restaurant_register,name='restaurant_register'),
 path('dashboard/restaurant/<int:pk>/menu/',v.menu_add,name='menu_add'),
 path('dashboard/restaurant/<int:pk>/category/',v.category_add,name='category_add'),
 path('dashboard/menu/<int:pk>/toggle/',v.menu_toggle,name='menu_toggle'),
 path('dashboard/menu/<int:pk>/delete/',v.menu_delete,name='menu_delete'),
 path('dashboard/restaurant/<int:pk>/review/',v.restaurant_review,name='restaurant_review')]
