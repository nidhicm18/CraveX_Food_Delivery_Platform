from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from accounts.models import User
from orders.models import Order
from .forms import RestaurantForm, MenuItemForm, CategoryForm
from .models import Restaurant, MenuItem
def home(request):
    rs=Restaurant.objects.filter(status='approved')
    popular=MenuItem.objects.filter(available=True,restaurant__status='approved').annotate(n=Count('orderitem')).order_by('-n')[:6]
    return render(request,'restaurants/home.html',{'restaurants':rs[:6],'popular':popular})
def restaurant_list(request):
    rs=Restaurant.objects.filter(status='approved'); q=request.GET.get('q','').strip()
    if q: rs=rs.filter(Q(name__icontains=q)|Q(cuisine__icontains=q)|Q(area__icontains=q)|Q(items__name__icontains=q)).distinct()
    if request.GET.get('veg'): rs=rs.filter(items__is_veg=True).distinct()
    page=Paginator(rs.order_by('name'),9).get_page(request.GET.get('page'))
    return render(request,'restaurants/list.html',{'page':page,'q':q})
def restaurant_detail(request,pk):
    r=get_object_or_404(Restaurant,pk=pk,status='approved')
    items=r.items.filter(available=True)
    if request.GET.get('veg'): items=items.filter(is_veg=True)
    return render(request,'restaurants/detail.html',{'r':r,'items':items})
@login_required
def dashboard(request):
    u=request.user; ctx={}
    if u.role=='owner':
        ctx['restaurants']=u.restaurants.all()
        ctx['orders']=Order.objects.filter(restaurant__owner=u).exclude(status__in=['delivered','cancelled','rejected']).select_related('restaurant')
        ctx['rform']=RestaurantForm()
        ctx['mforms']={r.pk:MenuItemForm(restaurant=r) for r in ctx['restaurants'].filter(status='approved')}
    elif u.role=='kitchen':
        ctx['orders']=Order.objects.filter(status__in=['placed','accepted','preparing']).order_by('created')
    elif u.role=='delivery':
        ctx['orders']=Order.objects.filter(Q(status='ready',delivery_partner__isnull=True)|Q(delivery_partner=u,status__in=['ready','picked','out'])).select_related('restaurant')
    elif u.role=='admin' or u.is_superuser:
        ctx['pending']=Restaurant.objects.filter(status='pending')
        ctx['stats']={'users':User.objects.count(),'restaurants':Restaurant.objects.filter(status='approved').count(),'orders':Order.objects.count()}
    else:
        return redirect('order_list')
    return render(request,'restaurants/dashboard.html',ctx)
@login_required
@require_POST
def restaurant_register(request):
    if request.user.role!='owner': return redirect('dashboard')
    f=RestaurantForm(request.POST)
    if f.is_valid():
        r=f.save(commit=False); r.owner=request.user; r.save(); messages.success(request,'Submitted for admin approval.')
    else: messages.error(request,'Please fix the form: '+str(f.errors.as_text()))
    return redirect('dashboard')
@login_required
@require_POST
def menu_add(request,pk):
    r=get_object_or_404(Restaurant,pk=pk,owner=request.user)
    f=MenuItemForm(request.POST,restaurant=r)
    if f.is_valid(): i=f.save(commit=False); i.restaurant=r; i.save(); messages.success(request,'Dish added.')
    else: messages.error(request,f.errors.as_text())
    return redirect('dashboard')
@login_required
@require_POST
def category_add(request,pk):
    r=get_object_or_404(Restaurant,pk=pk,owner=request.user)
    f=CategoryForm(request.POST)
    if f.is_valid() and not r.categories.filter(name=f.cleaned_data['name']).exists():
        c=f.save(commit=False); c.restaurant=r; c.save(); messages.success(request,'Category added.')
    else: messages.error(request,'Invalid or duplicate category.')
    return redirect('dashboard')
@login_required
@require_POST
def menu_toggle(request,pk):
    i=get_object_or_404(MenuItem,pk=pk,restaurant__owner=request.user)
    i.available=not i.available; i.save(update_fields=['available']); return redirect('dashboard')
@login_required
@require_POST
def menu_delete(request,pk):
    get_object_or_404(MenuItem,pk=pk,restaurant__owner=request.user).delete(); return redirect('dashboard')
@login_required
@require_POST
def restaurant_review(request,pk):
    if not (request.user.role=='admin' or request.user.is_superuser): return redirect('home')
    r=get_object_or_404(Restaurant,pk=pk); act=request.POST.get('action')
    if act in ('approve','reject'):
        r.status='approved' if act=='approve' else 'rejected'; r.save(update_fields=['status'])
        from orders.models import AuditLog
        AuditLog.objects.create(actor=request.user,action=f'{act} restaurant #{r.pk} {r.name}')
    return redirect('dashboard')
