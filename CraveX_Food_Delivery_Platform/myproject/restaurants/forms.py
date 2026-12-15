from django import forms
from .models import Restaurant, MenuItem, Category
class RestaurantForm(forms.ModelForm):
    class Meta: model=Restaurant; fields=['name','cuisine','area','description','image_url','min_order','delivery_fee']
class MenuItemForm(forms.ModelForm):
    class Meta: model=MenuItem; fields=['category','name','description','price','is_veg','available','prep_time','image_url']
    def __init__(self,*a,restaurant=None,**k):
        super().__init__(*a,**k)
        if restaurant: self.fields['category'].queryset=Category.objects.filter(restaurant=restaurant)
    def clean_price(self):
        p=self.cleaned_data['price']
        if p<=0: raise forms.ValidationError('Price must be positive.')
        return p
class CategoryForm(forms.ModelForm):
    class Meta: model=Category; fields=['name']
