from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import render, redirect
from .forms import RegisterForm
def register(request):
    f=RegisterForm(request.POST or None)
    if request.method=='POST' and f.is_valid():
        u=f.save(commit=False); u.role=f.cleaned_data['role']; u.save()
        login(request,u); messages.success(request,'Welcome to CraveX!'); return redirect('dashboard')
    return render(request,'accounts/register.html',{'form':f})
