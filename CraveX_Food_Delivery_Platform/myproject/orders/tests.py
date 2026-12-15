from datetime import timedelta
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from accounts.models import User
from restaurants.models import *
from orders.models import Order
from orders.services import *
class Base(TestCase):
    def setUp(self):
        self.cu=User.objects.create_user('c','c@x.com','pw',role='customer'); self.ow=User.objects.create_user('o','o@x.com','pw',role='owner')
        self.ow2=User.objects.create_user('o2','o2@x.com','pw',role='owner'); self.rd=User.objects.create_user('d','d@x.com','pw',role='delivery')
        self.kt=User.objects.create_user('k','k@x.com','pw',role='kitchen'); self.ad=User.objects.create_user('a','a@x.com','pw',role='admin')
        self.r=Restaurant.objects.create(owner=self.ow,name='R',cuisine='X',area='A',status='approved',min_order=50,delivery_fee=Decimal('30'))
        self.i=MenuItem.objects.create(restaurant=self.r,name='Dish',price=Decimal('100'))
        self.c=Coupon.objects.create(code='SAVE',percent=10,max_discount=Decimal('50'),expires=timezone.now()+timedelta(days=1))
    def order(self,code=''): return place_order(self.cu,{str(self.i.pk):2},'addr','','cod',code)
class Tests(Base):
    def test_totals_and_coupon(self):
        o=self.order('SAVE'); self.assertEqual((o.subtotal,o.discount,o.tax,o.total),(Decimal('200'),Decimal('20.00'),Decimal('9.00'),Decimal('219.00')))
    def test_expired_coupon(self):
        self.c.expires=timezone.now()-timedelta(days=1); self.c.save()
        with self.assertRaises(OrderError): self.order('SAVE')
    def test_unavailable_and_invalid_qty(self):
        self.i.available=False; self.i.save()
        with self.assertRaises(OrderError): self.order()
        self.i.available=True; self.i.save()
        with self.assertRaises(OrderError): place_order(self.cu,{str(self.i.pk):0},'a','','cod')
    def test_snapshot(self):
        o=self.order(); self.i.price=Decimal('999'); self.i.save(); self.assertEqual(o.lines.first().price,Decimal('100.00'))
    def test_full_flow_and_payment(self):
        o=self.order(); self.assertEqual(o.payment.status,'pending')
        for u,s in [(self.ow,'accepted'),(self.kt,'preparing'),(self.kt,'ready'),(self.rd,'picked'),(self.rd,'out'),(self.rd,'delivered')]: o=change_status(o,u,s)
        self.assertEqual(o.delivery_partner,self.rd); self.assertEqual(o.events.count(),7)
    def test_invalid_transitions(self):
        o=self.order()
        with self.assertRaises(OrderError): change_status(o,self.rd,'picked')
        with self.assertRaises(OrderError): change_status(o,self.ow2,'accepted')
        with self.assertRaises(OrderError): change_status(o,self.ow,'delivered')
    def test_cancel_rules(self):
        o=self.order(); o=change_status(o,self.cu,'cancelled'); self.assertEqual(o.status,'cancelled')
    def test_order_isolation(self):
        o=self.order(); self.client.force_login(User.objects.create_user('z','z@x.com','pw'))
        self.assertEqual(self.client.get(reverse('order_detail',args=[o.pk])).status_code,403)
    def test_cart_flow_view(self):
        self.client.force_login(self.cu); self.client.post(reverse('cart_add',args=[self.i.pk]),{'qty':2})
        self.assertEqual(self.client.get(reverse('cart')).status_code,200)
        self.client.post(reverse('checkout'),{'address':'x','method':'cod'}); self.assertEqual(Order.objects.count(),1)
        self.client.post(reverse('cart_add',args=[self.i.pk]),{'qty':99}); self.assertNotIn(str(self.i.pk),self.client.session['cart'])
    def test_admin_approval_and_permissions(self):
        r=Restaurant.objects.create(owner=self.ow,name='N',cuisine='x',area='a')
        self.client.force_login(self.cu); self.client.post(reverse('restaurant_review',args=[r.pk]),{'action':'approve'}); r.refresh_from_db(); self.assertEqual(r.status,'pending')
        self.client.force_login(self.ad); self.client.post(reverse('restaurant_review',args=[r.pk]),{'action':'approve'}); r.refresh_from_db(); self.assertEqual(r.status,'approved')
    def test_menu_management_and_register(self):
        self.client.force_login(self.ow); self.client.post(reverse('menu_add',args=[self.r.pk]),{'name':'New','price':'50','is_veg':'on','available':'on','prep_time':10})
        self.assertTrue(MenuItem.objects.filter(name='New').exists())
        self.client.force_login(self.ow2); self.client.post(reverse('menu_add',args=[self.r.pk]),{'name':'Hack','price':'5','prep_time':1}); self.assertFalse(MenuItem.objects.filter(name='Hack').exists())
        self.client.logout(); self.client.post(reverse('register'),{'username':'nu','password1':'Str0ngPass!x','password2':'Str0ngPass!x','role':'customer'}); self.assertTrue(User.objects.filter(username='nu').exists())
