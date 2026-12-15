from django.contrib.auth.models import AbstractUser
from django.db import models
class User(AbstractUser):
    CUSTOMER,OWNER,DELIVERY,KITCHEN,ADMIN='customer','owner','delivery','kitchen','admin'
    ROLES=[(CUSTOMER,'Customer'),(OWNER,'Restaurant Owner'),(DELIVERY,'Delivery Partner'),(KITCHEN,'Kitchen Staff'),(ADMIN,'Administrator')]
    role=models.CharField(max_length=10,choices=ROLES,default=CUSTOMER)
    phone=models.CharField(max_length=20,blank=True)
    address=models.CharField(max_length=255,blank=True)
