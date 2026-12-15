import uuid
from decimal import Decimal, ROUND_HALF_UP
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from restaurants.models import MenuItem, Coupon
from .models import Order, OrderItem, OrderEvent, Payment
class OrderError(Exception): pass
Q=Decimal('0.01')
# status -> (roles allowed, allowed next statuses)
TRANSITIONS={'placed':{'accepted':('owner',),'rejected':('owner',),'cancelled':('customer',)},
 'accepted':{'preparing':('owner','kitchen'),'cancelled':('customer',)},
 'preparing':{'ready':('owner','kitchen')},'ready':{'picked':('delivery',)},
 'picked':{'out':('delivery',)},'out':{'delivered':('delivery',)}}
def cart_lines(cart):
    items=MenuItem.objects.filter(pk__in=[int(k) for k in cart],available=True,restaurant__status='approved',restaurant__is_open=True).select_related('restaurant')
    return [(i,int(cart[str(i.pk)])) for i in items]
def validate_coupon(code,subtotal):
    if not code: return None
    c=Coupon.objects.filter(code__iexact=code.strip(),active=True,expires__gt=timezone.now()).first()
    if not c: raise OrderError('Coupon is invalid or expired.')
    if subtotal<c.min_order: raise OrderError(f'Coupon needs a minimum order of {c.min_order}.')
    return c
def compute_totals(lines,coupon_code=''):
    if not lines: raise OrderError('Your cart is empty.')
    if len({i.restaurant_id for i,_ in lines})>1: raise OrderError('Cart has items from multiple restaurants.')
    if any(q<1 or q>20 for _,q in lines): raise OrderError('Invalid quantity.')
    r=lines[0][0].restaurant
    sub=sum((i.price*q for i,q in lines),Decimal('0')).quantize(Q)
    if sub<r.min_order: raise OrderError(f'Minimum order for {r.name} is {r.min_order}.')
    c=validate_coupon(coupon_code,sub); disc=Decimal('0')
    if c: disc=min(sub*c.percent/100,c.max_discount).quantize(Q,ROUND_HALF_UP)
    tax=((sub-disc)*Decimal(settings.TAX_RATE)).quantize(Q,ROUND_HALF_UP)
    fee=r.delivery_fee
    return dict(restaurant=r,subtotal=sub,discount=disc,tax=tax,delivery_fee=fee,total=sub-disc+tax+fee,coupon=c)
@transaction.atomic
def place_order(user,cart,address,instructions,method,coupon_code=''):
    if method not in ('cod','online'): raise OrderError('Invalid payment method.')
    if not address.strip(): raise OrderError('Delivery address is required.')
    lines=cart_lines(cart)
    if len(lines)!=len(cart): raise OrderError('Some dishes are no longer available. Please review your cart.')
    t=compute_totals(lines,coupon_code)
    o=Order.objects.create(number='CX'+uuid.uuid4().hex[:8].upper(),customer=user,restaurant=t['restaurant'],address=address,
        instructions=instructions,coupon_code=t['coupon'].code if t['coupon'] else '',subtotal=t['subtotal'],discount=t['discount'],
        tax=t['tax'],delivery_fee=t['delivery_fee'],total=t['total'])
    OrderItem.objects.bulk_create([OrderItem(order=o,item=i,name=i.name,price=i.price,qty=q) for i,q in lines])
    ref=''
    # Online: without gateway credentials the payment stays 'pending' for manual confirmation. Never auto-marked paid.
    Payment.objects.create(order=o,method=method,amount=o.total,reference=ref)
    OrderEvent.objects.create(order=o,status='placed'); return o
@transaction.atomic
def change_status(order,user,new):
    order=Order.objects.select_for_update().get(pk=order.pk)
    allowed=TRANSITIONS.get(order.status,{}).get(new)
    if allowed is None: raise OrderError(f'Cannot move from {order.status} to {new}.')
    role=user.role
    if role not in allowed: raise OrderError('You are not allowed to perform this action.')
    if role=='customer' and order.customer_id!=user.pk: raise OrderError('Not your order.')
    if role=='owner' and order.restaurant.owner_id!=user.pk: raise OrderError('Not your restaurant.')
    if role=='delivery':
        if order.delivery_partner_id not in (None,user.pk): raise OrderError('Assigned to another partner.')
        order.delivery_partner=user
    order.status=new; order.save(); OrderEvent.objects.create(order=order,status=new)
    if new in ('cancelled','rejected') and order.payment.status=='paid':
        order.payment.status='refunded'; order.payment.save()
    return order
