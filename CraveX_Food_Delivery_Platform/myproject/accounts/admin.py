from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
admin.site.register(User,UserAdmin.__class__('UA',(UserAdmin,),{'fieldsets':UserAdmin.fieldsets+(('CraveX',{'fields':('role','phone','address')}),)}))
