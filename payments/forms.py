from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Shopkeeper
from django.contrib.auth import get_user_model





class ShopkeeperCreationForm(UserCreationForm):
    class Meta:
        model = Shopkeeper
        fields = ("username", "business_name", "till_number", "paybill_number", "password1", "password2")
        widgets = {
            "business_name": forms.TextInput(attrs={"placeholder": "Business name"}),
            "till_number": forms.TextInput(attrs={"placeholder": "Till Number"}),
            "paybill_number": forms.TextInput(attrs={"placeholder": "Paybill Number"}),
        }


User = get_user_model()

class EditProfileForm(forms.ModelForm):
    class Meta:
        model = Shopkeeper
        fields = ['business_name', 'username', 'till_number', 'paybill_number']
        widgets = {
            'business_name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'till_number': forms.TextInput(attrs={'class': 'form-control'}),
            'paybill_number': forms.TextInput(attrs={'class': 'form-control'}),
        }