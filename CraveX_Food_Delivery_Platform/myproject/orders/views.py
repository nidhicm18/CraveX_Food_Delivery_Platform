from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from restaurants.models import MenuItem
from .models import Order
from .services import *
def _cart(request): return request.session.setdefault('cart',{})
@require_POST
def cart_add(request,pk):
    i=get_object_or_404(MenuItem,pk=pk,available=True,restaurant__status='approved')
    try: q=int(request.POST.get('qty',1))
    except ValueError: q=0
    if not 1<=q<=20: messages.error(request,'Quantity must be between 1 and 20.'); return redirect('restaurant_detail',i.restaurant_id)
    cart=_cart(request)
    if cart and any(k for k in cart if not MenuItem.objects.filter(pk=k,restaurant=i.restaurant).exists()): cart.clear()
    cart[str(i.pk)]=min(cart.get(str(i.pk),0)+q,20); request.session.modified=True
    messages.success(request,f'{i.name} added to cart.'); return redirect('cart')
def cart_view(request):
    cart=_cart(request); lines=cart_lines(cart); coupon=request.session.get('coupon','')
    try: t=compute_totals(lines,coupon) if lines else None; err=None
    except OrderError as e: t=None; err=str(e)
    return render(request,'orders/cart.html',{'lines':[(i,q,i.price*q) for i,q in lines],'t':t,'err':err,'coupon':coupon})
@require_POST
def cart_update(request,pk):
    cart=_cart(request)
    try: q=int(request.POST.get('qty',0))
    except ValueError: q=0
    if q<=0: cart.pop(str(pk),None)
    elif q<=20 and str(pk) in cart: cart[str(pk)]=q
    request.session.modified=True; return redirect('cart')
@require_POST
def cart_coupon(request):
    request.session['coupon']=request.POST.get('code','').strip(); return redirect('cart')
@login_required
def checkout(request):
    cart=_cart(request)
    if request.method=='POST':
        try:
            o=place_order(request.user,cart,request.POST.get('address',''),request.POST.get('instructions',''),request.POST.get('method',''),request.session.get('coupon',''))
        except OrderError as e: messages.error(request,str(e)); return redirect('cart')
        request.session['cart']={}; request.session.pop('coupon',None)
        if o.payment.method=='online': messages.info(request,'No gateway configured: payment is pending manual confirmation. Not marked as paid.' if True else '')
        return redirect('order_detail',o.pk)
    if not cart: return redirect('cart')
    return render(request,'orders/checkout.html',{'address':request.user.address})
@login_required
def order_list(request):
    return render(request,'orders/list.html',{'orders':Order.objects.filter(customer=request.user)})
@login_required
def order_detail(request,pk):
    o=get_object_or_404(Order,pk=pk)
    u=request.user
    ok=o.customer_id==u.pk or o.restaurant.owner_id==u.pk or o.delivery_partner_id==u.pk or u.role in('admin','kitchen','delivery') or u.is_superuser
    if not ok: return render(request,'orders/denied.html',status=403)
    return render(request,'orders/detail.html',{'o':o,'flow':Order.STATUSES[:7]})
@login_required
@require_POST
def order_status(request,pk):
    o=get_object_or_404(Order,pk=pk)
    try: change_status(o,request.user,request.POST.get('status',''))
    except OrderError as e: messages.error(request,str(e))
    else: messages.success(request,'Order updated.')
    return redirect(request.POST.get('next') or 'order_detail' if False else 'order_detail',o.pk)
