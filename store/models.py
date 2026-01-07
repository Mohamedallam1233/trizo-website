"""
Models for the Trizo store application.
"""
from django.db import models
from django.utils.text import slugify
from django.urls import reverse


class Category(models.Model):
    """Product category model."""
    name = models.CharField(max_length=200, verbose_name='اسم الفئة')
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name='الرابط')
    description = models.TextField(blank=True, verbose_name='الوصف')
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name='الصورة')
    is_active = models.BooleanField(default=True, verbose_name='نشط')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'فئة'
        verbose_name_plural = 'الفئات'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('store:category_products', args=[self.slug])


class Product(models.Model):
    """Product model."""
    SIZE_CHOICES = [
        ('XS', 'XS'),
        ('S', 'S'),
        ('M', 'M'),
        ('L', 'L'),
        ('XL', 'XL'),
        ('XXL', 'XXL'),
    ]

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='الفئة')
    name = models.CharField(max_length=200, verbose_name='اسم المنتج')
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name='الرابط')
    description = models.TextField(verbose_name='الوصف')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='السعر')
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name='سعر مخفض')
    image = models.ImageField(upload_to='products/', verbose_name='الصورة الرئيسية')
    stock = models.PositiveIntegerField(default=0, verbose_name='الكمية المتوفرة')
    available_sizes = models.CharField(max_length=100, blank=True, verbose_name='المقاسات المتاحة', 
                                       help_text='مثال: S,M,L,XL')
    is_featured = models.BooleanField(default=False, verbose_name='منتج مميز')
    is_active = models.BooleanField(default=True, verbose_name='نشط')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'منتج'
        verbose_name_plural = 'المنتجات'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('store:product_detail', args=[self.slug])

    @property
    def get_price(self):
        """Return the active price (discount if available, otherwise regular price)."""
        if self.discount_price:
            return self.discount_price
        return self.price

    @property
    def discount_percentage(self):
        """Calculate discount percentage."""
        if self.discount_price and self.price > self.discount_price:
            return int(((self.price - self.discount_price) / self.price) * 100)
        return 0


class ProductImage(models.Model):
    """Additional product images."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name='المنتج')
    image = models.ImageField(upload_to='products/gallery/', verbose_name='الصورة')
    alt_text = models.CharField(max_length=200, blank=True, verbose_name='نص بديل')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإضافة')

    class Meta:
        verbose_name = 'صورة إضافية'
        verbose_name_plural = 'صور إضافية'

    def __str__(self):
        return f'{self.product.name} - صورة {self.id}'


class Order(models.Model):
    """Customer order model."""
    STATUS_CHOICES = [
        ('pending', 'قيد الانتظار'),
        ('confirmed', 'تم التأكيد'),
        ('processing', 'قيد التجهيز'),
        ('shipped', 'تم الشحن'),
        ('delivered', 'تم التوصيل'),
        ('cancelled', 'ملغي'),
    ]
    EGYPT_GOVERNORATES = [
        ('القاهرة', 'القاهرة'),
        ('الإسكندرية', 'الإسكندرية'),
        ('بورسعيد', 'بورسعيد'),
        ('السويس', 'السويس'),
        ('دمياط', 'دمياط'),
        ('الدقهلية', 'الدقهلية'),
        ('الشرقية', 'الشرقية'),
        ('القليوبية', 'القليوبية'),
        ('كفر الشيخ', 'كفر الشيخ'),
        ('الغربية', 'الغربية'),
        ('المنوفية', 'المنوفية'),
        ('البحيرة', 'البحيرة'),
        ('الإسماعيلية', 'الإسماعيلية'),
        ('الجيزة', 'الجيزة'),
        ('بني سويف', 'بني سويف'),
        ('الفيوم', 'الفيوم'),
        ('المنيا', 'المنيا'),
        ('أسيوط', 'أسيوط'),
        ('سوهاج', 'سوهاج'),
        ('قنا', 'قنا'),
        ('أسوان', 'أسوان'),
        ('الأقصر', 'الأقصر'),
        ('البحر الأحمر', 'البحر الأحمر'),
        ('الوادي الجديد', 'الوادي الجديد'),
        ('مطروح', 'مطروح'),
        ('شمال سيناء', 'شمال سيناء'),
        ('جنوب سيناء', 'جنوب سيناء'),
    ]

    # Customer information
    full_name = models.CharField(max_length=200, verbose_name='الاسم الكامل')
    # email = models.EmailField(verbose_name='البريد الإلكتروني')
    phone = models.CharField(max_length=20, verbose_name='رقم الهاتف')
    # goverment = models.CharField(max_length=100, verbose_name='المحافظة' )
    goverment = models.CharField( max_length=100, choices=EGYPT_GOVERNORATES, verbose_name='المحافظة')
    city = models.CharField(max_length=100, verbose_name='المدينة')
    address = models.TextField(verbose_name='العنوان')
    # postal_code = models.CharField(max_length=20, blank=True, verbose_name='الرمز البريدي')
    
    # Order information
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='الحالة')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='المجموع الكلي')
    notes = models.TextField(blank=True, verbose_name='ملاحظات')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الطلب')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'طلب'
        verbose_name_plural = 'الطلبات'
        ordering = ['-created_at']

    def __str__(self):
        return f'طلب #{self.id} - {self.full_name}'


class OrderItem(models.Model):
    """Order item model."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='الطلب')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='المنتج')
    size = models.CharField(max_length=10, blank=True, verbose_name='المقاس')
    quantity = models.PositiveIntegerField(default=1, verbose_name='الكمية')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='السعر')

    class Meta:
        verbose_name = 'منتج في الطلب'
        verbose_name_plural = 'منتجات الطلبات'

    def __str__(self):
        return f'{self.product.name} x {self.quantity}'

    @property
    def total_price(self):
        """Calculate total price for this item."""
        return self.price * self.quantity