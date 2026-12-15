from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from restaurants.models import *
class Command(BaseCommand):
    help='Create DEVELOPMENT demo data and accounts (password: demo12345). Do not use in production.'
    def handle(self,*a,**k):
        pw='demo12345'
        def mk(u,role,**x):
            o,c=User.objects.get_or_create(username=u,defaults=dict(role=role,email=f'{u}@example.com',**x))
            if c: o.set_password(pw); o.save()
            return o
        mk('customer1','customer',address='12 MG Road, Mysuru'); mk('kitchen1','kitchen'); mk('rider1','delivery')
        mk('admin1','admin',is_staff=True,is_superuser=True); ow=mk('owner1','owner')
        data={'Spice Route':('Indian','Mysuru Central',[('Paneer Tikka',220,True),('Butter Chicken',320,False),('Masala Dosa',120,True)]),
              'Pizza Piazza':('Italian','Vijayanagar',[('Margherita',250,True),('Pepperoni',340,False)])}
        for n,(cu,ar,items) in data.items():
            r,_=Restaurant.objects.get_or_create(name=n,owner=ow,defaults=dict(cuisine=cu,area=ar,status='approved',min_order=100,description=f'Great {cu} food.'))
            c,_=Category.objects.get_or_create(restaurant=r,name='Mains')
            for i,p,v in items: MenuItem.objects.get_or_create(restaurant=r,name=i,defaults=dict(price=p,is_veg=v,category=c,description='Freshly prepared.'))
        Coupon.objects.get_or_create(code='WELCOME10',defaults=dict(percent=10,max_discount=100,expires=timezone.now()+timedelta(days=365)))
        self.stdout.write('Seeded. Logins: customer1, owner1, kitchen1, rider1, admin1 / demo12345')
