from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
class RegisterForm(UserCreationForm):
    role=forms.ChoiceField(choices=[c for c in User.ROLES if c[0] in ('customer','owner','delivery')])
    class Meta:
        model=User; fields=('username','email','phone','role')
