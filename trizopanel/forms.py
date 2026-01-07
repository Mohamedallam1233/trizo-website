"""
Forms for the Trizopanel admin application.
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from store.models import Category, Product, ProductImage, Order


class AdminLoginForm(AuthenticationForm):
    """Custom login form with Bootstrap styling."""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'اسم المستخدم'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'كلمة المرور'
        })
    )


class CategoryForm(forms.ModelForm):
    """Form for managing categories."""
    class Meta:
        model = Category
        fields = ['name', 'slug', 'description', 'image', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'اسم الفئة'
            }),
            'slug': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'الرابط (اختياري - سيتم توليده تلقائياً)'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'وصف الفئة',
                'rows': 4
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'name': 'اسم الفئة',
            'slug': 'الرابط',
            'description': 'الوصف',
            'image': 'الصورة',
            'is_active': 'نشط',
        }


class ProductForm(forms.ModelForm):
    """Form for managing products."""
    class Meta:
        model = Product
        fields = [
            'category', 'name', 'slug', 'description', 'price', 
            'discount_price', 'image', 'stock', 'available_sizes',
            'is_featured', 'is_active'
        ]
        widgets = {
            'category': forms.Select(attrs={
                'class': 'form-control'
            }),
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'اسم المنتج'
            }),
            'slug': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'الرابط (اختياري - سيتم توليده تلقائياً)'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'وصف المنتج',
                'rows': 5
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'السعر',
                'step': '0.01'
            }),
            'discount_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'سعر مخفض (اختياري)',
                'step': '0.01'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'الكمية المتوفرة'
            }),
            'available_sizes': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'مثال: S,M,L,XL'
            }),
            'is_featured': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'category': 'الفئة',
            'name': 'اسم المنتج',
            'slug': 'الرابط',
            'description': 'الوصف',
            'price': 'السعر',
            'discount_price': 'سعر مخفض',
            'image': 'الصورة الرئيسية',
            'stock': 'الكمية المتوفرة',
            'available_sizes': 'المقاسات المتاحة',
            'is_featured': 'منتج مميز',
            'is_active': 'نشط',
        }


class ProductImageForm(forms.ModelForm):
    """Form for managing product images."""
    class Meta:
        model = ProductImage
        fields = ['image', 'alt_text']
        widgets = {
            'image': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'alt_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'نص بديل للصورة'
            }),
        }
        labels = {
            'image': 'الصورة',
            'alt_text': 'النص البديل',
        }


class OrderStatusForm(forms.ModelForm):
    """Form for updating order status."""
    class Meta:
        model = Order
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        labels = {
            'status': 'حالة الطلب',
        }
