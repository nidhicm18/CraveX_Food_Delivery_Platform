from django.conf import settings
from django.db import models
from restaurants.models import Restaurant, MenuItem
class Order(models.Model):
    STATUSES=[('placed','Order Placed'),('accepted','Restaurant Accepted'),('preparing','Food Preparing'),('ready','Ready for Pickup'),
      ('picked','Picked Up'),('out','Out for Delivery'),('delivered','Delivered'),('cancelled','Cancelled'),('rejected','Rejected')]
    number=models.CharField(max_length=20,unique=True)
    customer=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='orders')
    restaurant=models.ForeignKey(Restaurant,on_delete=models.PROTECT,related_name='orders')
    delivery_partner=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL,related_name='deliveries')
    status=models.CharField(max_length=10,choices=STATUSES,default='placed')
    address=models.CharField(max_length=255); instructions=models.CharField(max_length=255,blank=True)
    coupon_code=models.CharField(max_length=30,blank=True)
    subtotal=models.DecimalField(max_digits=9,decimal_places=2); discount=models.DecimalField(max_digits=9,decimal_places=2,default=0)
    tax=models.DecimalField(max_digits=9,decimal_places=2); delivery_fee=models.DecimalField(max_digits=9,decimal_places=2)
    total=models.DecimalField(max_digits=9,decimal_places=2)
    created=models.DateTimeField(auto_now_add=True); updated=models.DateTimeField(auto_now=True)
    class Meta: ordering=['-created']; indexes=[models.Index(fields=['status','created'])]
    def __str__(self): return self.number
class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='lines')
    item=models.ForeignKey(MenuItem,null=True,on_delete=models.SET_NULL)
    name=models.CharField(max_length=120); price=models.DecimalField(max_digits=8,decimal_places=2); qty=models.PositiveIntegerField()
    def line_total(self): return self.price*self.qty
class OrderEvent(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='events')
    status=models.CharField(max_length=10); at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['at']
class Payment(models.Model):
    order=models.OneToOneField(Order,on_delete=models.CASCADE,related_name='payment')
    method=models.CharField(max_length=10,choices=[('cod','Cash on Delivery'),('online','Online')])
    amount=models.DecimalField(max_digits=9,decimal_places=2)
    status=models.CharField(max_length=10,default='pending',choices=[('pending','Pending'),('paid','Paid'),('failed','Failed'),('refunded','Refunded')])
    reference=models.CharField(max_length=60,blank=True); created=models.DateTimeField(auto_now_add=True)
class AuditLog(models.Model):
    actor=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)
    action=models.CharField(max_length=255); at=models.DateTimeField(auto_now_add=True)
