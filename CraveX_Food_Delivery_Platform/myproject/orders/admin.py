from django.contrib import admin
from .models import *
for m in (Order,OrderItem,Payment,AuditLog,OrderEvent): admin.site.register(m)
