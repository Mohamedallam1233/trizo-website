"""
Forms for the Trizo store application.
"""
from django import forms
from .models import Order


class CheckoutForm(forms.ModelForm):
    """Form for checkout process."""

    class Meta:
        model = Order
        fields = ['full_name', 'phone', 'goverment', 'city', 'address', 'notes']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'الاسم الكامل',
                'required': True
            }),
            # 'email': forms.EmailInput(attrs={
            #     'class': 'form-control',
            #     'placeholder': 'البريد الإلكتروني',
            #     'required': True
            # }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'رقم الهاتف',
                'required': True
            }),
            'goverment': forms.Select(attrs={
                'class': 'form-control',
                # اختياري: إضافة placeholder للـ select
            }),
            # 'goverment': forms.TextInput(attrs={
            #     'class': 'form-control',
            #     'placeholder': 'المحافظة'
            # }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'المدينة',
                'required': True
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'العنوان بالتفصيل',
                'rows': 3,
                'required': True
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'ملاحظات إضافية (اختياري)',
                'rows': 3
            }),
        }
        labels = {
            'full_name': 'الاسم الكامل',
            'phone': 'رقم الهاتف',
            'address': 'العنوان',
            'city': 'المدينة',
            'goverment': 'المحافظة ',
            'notes': 'ملاحظات',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['goverment'].choices = [
                                               ('', 'اختر المحافظة')
                                           ] + list(self.fields['goverment'].choices)[1:]

        self.fields['goverment'].required = True

