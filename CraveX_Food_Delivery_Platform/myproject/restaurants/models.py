from django.conf import settings
from django.db import models
class Restaurant(models.Model):
    PENDING,APPROVED,REJECTED='pending','approved','rejected'
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='restaurants')
    name=models.CharField(max_length=120); cuisine=models.CharField(max_length=80); area=models.CharField(max_length=80)
    description=models.TextField(blank=True); image_url=models.URLField(blank=True)
    min_order=models.DecimalField(max_digits=8,decimal_places=2,default=0)
    delivery_fee=models.DecimalField(max_digits=6,decimal_places=2,default=30)
    is_open=models.BooleanField(default=True)
    status=models.CharField(max_length=10,default=PENDING,choices=[(PENDING,'Pending'),(APPROVED,'Approved'),(REJECTED,'Rejected')])
    created=models.DateTimeField(auto_now_add=True)
    class Meta: indexes=[models.Index(fields=['status','area'])]
    def __str__(self): return self.name
class Category(models.Model):
    restaurant=models.ForeignKey(Restaurant,on_delete=models.CASCADE,related_name='categories')
    name=models.CharField(max_length=80)
    class Meta: unique_together=('restaurant','name')
    def __str__(self): return self.name
class MenuItem(models.Model):
    restaurant=models.ForeignKey(Restaurant,on_delete=models.CASCADE,related_name='items')
    category=models.ForeignKey(Category,on_delete=models.SET_NULL,null=True,blank=True,related_name='items')
    name=models.CharField(max_length=120); description=models.TextField(blank=True)
    price=models.DecimalField(max_digits=8,decimal_places=2)
    is_veg=models.BooleanField(default=True); available=models.BooleanField(default=True)
    prep_time=models.PositiveIntegerField(default=15); image_url=models.URLField(blank=True)
    def __str__(self): return self.name
class Coupon(models.Model):
    code=models.CharField(max_length=30,unique=True); percent=models.PositiveIntegerField()
    max_discount=models.DecimalField(max_digits=8,decimal_places=2,default=100)
    min_order=models.DecimalField(max_digits=8,decimal_places=2,default=0)
    expires=models.DateTimeField(); active=models.BooleanField(default=True)
    def __str__(self): return self.code
