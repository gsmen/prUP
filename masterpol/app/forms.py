from django import forms
from .models import Partner, Order, OrderItem, Product


class PartnerForm(forms.ModelForm):
    """Форма для добавления партнера"""
    class Meta:
        model = Partner
        fields = [
            'type', 'name', 'legal_address', 'inn',
            'director', 'email', 'phone', 'sales_places'
        ]
        widgets = {
            'type': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ООО "Название"'}),
            'legal_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'г. Москва, ул. ...'}),
            'inn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1234567890'}),
            'director': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иванов И.И.'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'info@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (495) 123-45-67'}),
            'sales_places': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class OrderForm(forms.ModelForm):
    """Форма для создания заявки"""
    class Meta:
        model = Order
        fields = ['partner', 'status']
        widgets = {
            'partner': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }


class OrderItemForm(forms.ModelForm):
    """Форма для позиции заявки (продукт + количество)"""
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }