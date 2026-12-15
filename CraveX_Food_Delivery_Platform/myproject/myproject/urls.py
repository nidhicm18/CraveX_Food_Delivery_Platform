from django.contrib import admin
from django.urls import path, include
urlpatterns=[path('admin/',admin.site.urls),path('accounts/',include('accounts.urls')),
 path('',include('restaurants.urls')),path('',include('orders.urls'))]
