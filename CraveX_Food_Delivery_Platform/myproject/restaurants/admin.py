from django.contrib import admin
from .models import *
for m in (Restaurant,Category,MenuItem,Coupon): admin.site.register(m)
