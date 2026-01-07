'''
from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count
from .models import Category, Product, ProductImage, Order, OrderItem
from django.contrib.admin import AdminSite

# ======================================================
# Custom Admin Site (Dashboard Context)
# ======================================================
class TrizoAdminSite(AdminSite):
    site_header = '🛍️ لوحة تحكم Trizo'
    site_title = 'إدارة Trizo'
    index_title = 'مرحباً بك في لوحة التحكم'

    def each_context(self, request):
        context = super().each_context(request)

        # ✅ نفس الأسماء اللي في التمبليت بالظبط
        context['total_products'] = Product.objects.count()
        context['total_orders'] = Order.objects.count()
        context['pending_orders'] = Order.objects.filter(status='pending').count()
        context['total_categories'] = Category.objects.count()

        return context


trizo_admin_site = TrizoAdminSite(name='trizo_admin')

class ProductImageInline(admin.TabularInline):
    """Inline admin for product images."""
    model = ProductImage
    extra = 1
    fields = ['image', 'alt_text']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin configuration for Category model."""
    list_display = ['name', 'slug', 'product_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active']
    date_hierarchy = 'created_at'

    def product_count(self, obj):
        """Display number of products in category."""
        return obj.products.count()

    product_count.short_description = 'عدد المنتجات'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin configuration for Product model."""
    list_display = ['image_preview', 'name', 'category', 'price_display', 'stock', 'is_featured', 'is_active']
    list_filter = ['category', 'is_featured', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_featured', 'is_active', 'stock']
    inlines = [ProductImageInline]
    date_hierarchy = 'created_at'
    list_per_page = 20

    fieldsets = (
        ('معلومات أساسية', {
            'fields': ('category', 'name', 'slug', 'description')
        }),
        ('التسعير والمخزون', {
            'fields': ('price', 'discount_price', 'stock', 'available_sizes')
        }),
        ('الصور', {
            'fields': ('image',)
        }),
        ('إعدادات', {
            'fields': ('is_featured', 'is_active')
        }),
    )

    def image_preview(self, obj):
        """Display thumbnail of product image."""
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);" />',
                obj.image.url
            )
        return '-'

    image_preview.short_description = 'الصورة'

    def price_display(self, obj):
        """Display price with discount."""
        if obj.discount_price:
            return format_html(
                '<span style="text-decoration: line-through; color: #999; font-size: 0.9rem;">{}</span> '
                '<span style="color: #e74c3c; font-weight: bold; font-size: 1.1rem;">{} ج.م</span>',
                obj.price, obj.discount_price
            )
        return format_html('<span style="font-weight: bold;">{} ج.م</span>', obj.price)

    price_display.short_description = 'السعر'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'size', 'quantity', 'price', 'total_price']
    can_delete = False

    def total_price(self, obj):
        # ✅ حل المشكلة
        if not obj.price or not obj.quantity:
            return '-'
        return format_html('<strong>{} ج.م</strong>', obj.price * obj.quantity)

    total_price.short_description = 'المجموع'



@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin configuration for Order model."""
    list_display = ['order_number', 'full_name', 'phone', 'city', 'status_badge','status', 'total_price_display', 'created_at']
    list_filter = ['status', 'created_at', 'city']
    search_fields = ['full_name', 'phone', 'address', 'id']
    list_editable = ['status']
    readonly_fields = ['total_price', 'created_at', 'updated_at']
    inlines = [OrderItemInline]
    date_hierarchy = 'created_at'
    list_per_page = 25

    fieldsets = (
        ('معلومات العميل', {
            'fields': ('full_name',  'phone')
        }),
        ('عنوان التوصيل', {
            'fields': ('address', 'city', 'goverment')
        }),
        ('معلومات الطلب', {
            'fields': ('status', 'total_price', 'notes')
        }),
        ('التواريخ', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def order_number(self, obj):
        """Display formatted order number."""
        return format_html(
            '<span style="font-weight: bold; color: #667eea;">#{}</span>',
            obj.id
        )

    order_number.short_description = 'رقم الطلب'

    def status_badge(self, obj):
        """Display status with color badge."""
        colors = {
            'pending': '#f59e0b',
            'confirmed': '#3b82f6',
            'processing': '#8b5cf6',
            'shipped': '#06b6d4',
            'delivered': '#10b981',
            'cancelled': '#ef4444',
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background: {}; color: white; padding: 5px 12px; border-radius: 12px; font-size: 0.85rem; font-weight: 700; display: inline-block;">{}</span>',
            color, obj.get_status_display()
        )

    status_badge.short_description = 'الحالة'

    def total_price_display(self, obj):
        """Display formatted total price."""
        return format_html(
            '<span style="color: #10b981; font-weight: bold; font-size: 1.1rem;">{} ج.م</span>',
            obj.total_price
        )

    total_price_display.short_description = 'المجموع'

    actions = ['mark_as_confirmed', 'mark_as_shipped', 'mark_as_delivered', 'mark_as_cancelled']

    def mark_as_confirmed(self, request, queryset):
        """Mark selected orders as confirmed."""
        updated = queryset.update(status='confirmed')
        self.message_user(request, f'تم تأكيد {updated} طلب.')

    mark_as_confirmed.short_description = '✅ تأكيد الطلبات المحددة'

    def mark_as_shipped(self, request, queryset):
        """Mark selected orders as shipped."""
        updated = queryset.update(status='shipped')
        self.message_user(request, f'تم تحديث {updated} طلب إلى حالة "تم الشحن".')

    mark_as_shipped.short_description = '📦 تحديد كمشحون'

    def mark_as_delivered(self, request, queryset):
        """Mark selected orders as delivered."""
        updated = queryset.update(status='delivered')
        self.message_user(request, f'تم تحديث {updated} طلب إلى حالة "تم التوصيل".')

    mark_as_delivered.short_description = '✓ تحديد كمسلم'

    def mark_as_cancelled(self, request, queryset):
        """Mark selected orders as cancelled."""
        updated = queryset.update(status='cancelled')
        self.message_user(request, f'تم إلغاء {updated} طلب.')

    mark_as_cancelled.short_description = '✕ إلغاء الطلبات'


'''
from django.contrib import admin
from django.contrib.admin import AdminSite
from django.utils.html import format_html
from django.db.models import Count

from .models import Category, Product, ProductImage, Order, OrderItem


# ======================================================
# Custom Admin Site (Dashboard Context)
# ======================================================
class TrizoAdminSite(AdminSite):
    site_header = '🛍️ لوحة تحكم Trizo'
    site_title = 'إدارة Trizo'
    index_title = 'مرحباً بك في لوحة التحكم'

    def each_context(self, request):
        context = super().each_context(request)

        # ✅ نفس الأسماء اللي في التمبليت بالظبط
        context['total_products'] = Product.objects.count()
        context['total_orders'] = Order.objects.count()
        context['pending_orders'] = Order.objects.filter(status='pending').count()
        context['total_categories'] = Category.objects.count()

        return context


trizo_admin_site = TrizoAdminSite(name='trizo_admin')


# ======================================================
# Inlines
# ======================================================
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image', 'alt_text']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'size', 'quantity', 'price', 'total_price']
    can_delete = False

    def total_price(self, obj):
        if not obj.price or not obj.quantity:
            return '-'
        return format_html('<strong>{} ج.م</strong>', obj.price * obj.quantity)

    total_price.short_description = 'المجموع'


# ======================================================
# Category Admin
# ======================================================
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'product_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active']
    date_hierarchy = 'created_at'

    def product_count(self, obj):
        return obj.products.count()

    product_count.short_description = 'عدد المنتجات'


# ======================================================
# Product Admin
# ======================================================
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'image_preview', 'name', 'category',
        'price_display', 'stock', 'is_featured', 'is_active'
    ]
    list_filter = ['category', 'is_featured', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_featured', 'is_active', 'stock']
    inlines = [ProductImageInline]
    date_hierarchy = 'created_at'
    list_per_page = 20

    fieldsets = (
        ('معلومات أساسية', {
            'fields': ('category', 'name', 'slug', 'description')
        }),
        ('التسعير والمخزون', {
            'fields': ('price', 'discount_price', 'stock', 'available_sizes')
        }),
        ('الصور', {
            'fields': ('image',)
        }),
        ('إعدادات', {
            'fields': ('is_featured', 'is_active')
        }),
    )

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width:50px;height:50px;object-fit:cover;border-radius:8px;" />',
                obj.image.url
            )
        return '-'

    image_preview.short_description = 'الصورة'

    def price_display(self, obj):
        if obj.discount_price:
            return format_html(
                '<del style="color:#999">{}</del> '
                '<strong style="color:#e74c3c">{} ج.م</strong>',
                obj.price, obj.discount_price
            )
        return format_html('<strong>{} ج.م</strong>', obj.price)

    price_display.short_description = 'السعر'


# ======================================================
# Order Admin
# ======================================================
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_number', 'full_name', 'phone', 'city',
        'status_badge', 'status', 'total_price_display', 'created_at'
    ]
    list_filter = ['status']
    search_fields = ['full_name', 'phone', 'address', 'id']
    list_editable = ['status']
    readonly_fields = ['total_price', 'created_at', 'updated_at']
    inlines = [OrderItemInline]
    date_hierarchy = 'created_at'
    list_per_page = 25

    fieldsets = (
        ('معلومات العميل', {
            'fields': ('full_name', 'phone')
        }),
        ('عنوان التوصيل', {
            'fields': ('address', 'city', 'goverment')
        }),
        ('معلومات الطلب', {
            'fields': ('status', 'total_price', 'notes')
        }),
        ('التواريخ', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def order_number(self, obj):
        return format_html('<strong style="color:#667eea">#{}</strong>', obj.id)

    order_number.short_description = 'رقم الطلب'

    def status_badge(self, obj):
        colors = {
            'pending': '#f59e0b',
            'confirmed': '#3b82f6',
            'processing': '#8b5cf6',
            'shipped': '#06b6d4',
            'delivered': '#10b981',
            'cancelled': '#ef4444',
        }
        return format_html(
            '<span style="background:{};color:#fff;padding:4px 10px;border-radius:12px;font-size:12px;">{}</span>',
            colors.get(obj.status, '#6b7280'),
            obj.get_status_display()
        )

    status_badge.short_description = 'الحالة'

    def total_price_display(self, obj):
        return format_html(
            '<strong style="color:#10b981">{}</strong> ج.م',
            obj.total_price
        )

    total_price_display.short_description = 'المجموع'


# ======================================================
# Register models in custom admin site
# ======================================================
trizo_admin_site.register(Category, CategoryAdmin)
trizo_admin_site.register(Product, ProductAdmin)
trizo_admin_site.register(Order, OrderAdmin)
