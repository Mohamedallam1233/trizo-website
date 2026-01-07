'''
"""
Views for the Trizopanel admin application.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.views.decorators.http import require_POST
from datetime import datetime, timedelta

from store.models import Category, Product, ProductImage, Order, OrderItem
from .forms import (
    AdminLoginForm, CategoryForm, ProductForm,
    ProductImageForm, OrderStatusForm
)


def is_staff_user(user):
    """Check if user is staff."""
    return user.is_staff


def admin_login(request):
    """Admin login view."""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('trizopanel:dashboard')

    if request.method == 'POST':
        form = AdminLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None and user.is_staff:
                login(request, user)
                messages.success(request, f'مرحباً {username}!')
                return redirect('trizopanel:dashboard')
            else:
                messages.error(request, 'ليس لديك صلاحيات الدخول')
        else:
            messages.error(request, 'خطأ في اسم المستخدم أو كلمة المرور')
    else:
        form = AdminLoginForm()

    return render(request, 'trizopanel/login.html', {'form': form})


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def admin_logout(request):
    """Admin logout view."""
    logout(request)
    messages.success(request, 'تم تسجيل الخروج بنجاح')
    return redirect('trizopanel:login')


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def dashboard(request):
    """Admin dashboard view."""
    # Statistics
    total_products = Product.objects.count()
    active_products = Product.objects.filter(is_active=True).count()
    total_categories = Category.objects.filter(is_active=True).count()

    # Orders statistics
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    today_orders = Order.objects.filter(
        created_at__date=datetime.now().date()
    ).count()

    # Revenue statistics
    total_revenue = Order.objects.aggregate(
        total=Sum('total_price')
    )['total'] or 0

    today_revenue = Order.objects.filter(
        created_at__date=datetime.now().date()
    ).aggregate(total=Sum('total_price'))['total'] or 0

    # Recent orders
    recent_orders = Order.objects.all()[:10]

    # Low stock products
    low_stock_products = Product.objects.filter(
        stock__lte=5,
        is_active=True
    ).order_by('stock')[:10]

    context = {
        'total_products': total_products,
        'active_products': active_products,
        'total_categories': total_categories,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'today_orders': today_orders,
        'total_revenue': total_revenue,
        'today_revenue': today_revenue,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
    }
    return render(request, 'trizopanel/dashboard.html', context)


# ============= Categories Views =============

@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def category_list(request):
    """List all categories."""
    categories = Category.objects.annotate(
        product_count=Count('products')
    ).order_by('-created_at')

    context = {'categories': categories}
    return render(request, 'trizopanel/category_list.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def category_add(request):
    """Add new category."""
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'تمت إضافة الفئة "{category.name}" بنجاح')
            return redirect('trizopanel:category_list')
    else:
        form = CategoryForm()

    context = {'form': form, 'action': 'إضافة'}
    return render(request, 'trizopanel/category_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def category_edit(request, pk):
    """Edit category."""
    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f'تم تحديث الفئة "{category.name}" بنجاح')
            return redirect('trizopanel:category_list')
    else:
        form = CategoryForm(instance=category)

    context = {
        'form': form,
        'category': category,
        'action': 'تعديل'
    }
    return render(request, 'trizopanel/category_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def category_delete(request, pk):
    """Delete category."""
    category = get_object_or_404(Category, pk=pk)
    category_name = category.name
    category.delete()
    messages.success(request, f'تم حذف الفئة "{category_name}" بنجاح')
    return redirect('trizopanel:category_list')


# ============= Products Views =============

@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_list(request):
    """List all products."""
    products = Product.objects.select_related('category').all()

    # Search
    search = request.GET.get('search',"")
    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    # Filter by category
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    # Filter by status
    status = request.GET.get('status')
    if status == 'active':
        products = products.filter(is_active=True)
    elif status == 'inactive':
        products = products.filter(is_active=False)

    categories = Category.objects.all()

    context = {
        'products': products,
        'categories': categories,
        'search': search,
    }
    return render(request, 'trizopanel/product_list.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_add(request):
    """Add new product."""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'تمت إضافة المنتج "{product.name}" بنجاح')
            return redirect('trizopanel:product_list')
    else:
        form = ProductForm()

    context = {'form': form, 'action': 'إضافة'}
    return render(request, 'trizopanel/product_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_edit(request, pk):
    """Edit product."""
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'تم تحديث المنتج "{product.name}" بنجاح')
            return redirect('trizopanel:product_list')
    else:
        form = ProductForm(instance=product)

    context = {
        'form': form,
        'product': product,
        'action': 'تعديل'
    }
    return render(request, 'trizopanel/product_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def product_delete(request, pk):
    """Delete product."""
    product = get_object_or_404(Product, pk=pk)
    product_name = product.name
    product.delete()
    messages.success(request, f'تم حذف المنتج "{product_name}" بنجاح')
    return redirect('trizopanel:product_list')


# ============= Product Images Views =============

@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_images(request, product_pk):
    """Manage product images."""
    product = get_object_or_404(Product, pk=product_pk)
    images = product.images.all()

    context = {
        'product': product,
        'images': images,
    }
    return render(request, 'trizopanel/product_images.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_image_add(request, product_pk):
    """Add product image."""
    product = get_object_or_404(Product, pk=product_pk)

    if request.method == 'POST':
        form = ProductImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.product = product
            image.save()
            messages.success(request, 'تمت إضافة الصورة بنجاح')
            return redirect('trizopanel:product_images', product_pk=product.pk)
    else:
        form = ProductImageForm()

    context = {
        'form': form,
        'product': product,
    }
    return render(request, 'trizopanel/product_image_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def product_image_delete(request, pk):
    """Delete product image."""
    image = get_object_or_404(ProductImage, pk=pk)
    product_pk = image.product.pk
    image.delete()
    messages.success(request, 'تم حذف الصورة بنجاح')
    return redirect('trizopanel:product_images', product_pk=product_pk)


# ============= Orders Views =============

@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def order_list(request):
    """List all orders."""
    orders = Order.objects.all()

    # Filter by status
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)

    # Search
    search = request.GET.get('search')
    if search:
        orders = orders.filter(
            Q(full_name__icontains=search) |
            Q(phone__icontains=search) |
            Q(id__icontains=search)
        )

    # Filter by date
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    if date_from:
        orders = orders.filter(created_at__date__gte=date_from)
    if date_to:
        orders = orders.filter(created_at__date__lte=date_to)

    context = {
        'orders': orders,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'trizopanel/order_list.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def order_detail(request, pk):
    """View order details."""
    order = get_object_or_404(Order, pk=pk)
    order_items = order.items.select_related('product').all()

    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'trizopanel/order_detail.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def order_update_status(request, pk):
    """Update order status."""
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get('status')

    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
        messages.success(request, f'تم تحديث حالة الطلب إلى "{order.get_status_display()}"')
    else:
        messages.error(request, 'حالة غير صالحة')

    return redirect('trizopanel:order_detail', pk=pk)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def order_delete(request, pk):
    """Delete order."""
    order = get_object_or_404(Order, pk=pk)
    order_id = order.id
    order.delete()
    messages.success(request, f'تم حذف الطلب #{order_id} بنجاح')
    return redirect('trizopanel:order_list')

'''
"""
Views for the Trizopanel admin application.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.views.decorators.http import require_POST
from datetime import datetime, timedelta

from store.models import Category, Product, ProductImage, Order, OrderItem
from .forms import (
    AdminLoginForm, CategoryForm, ProductForm,
    ProductImageForm, OrderStatusForm
)
from .utils import create_slug  # استيراد الدالة من utils


def is_staff_user(user):
    """Check if user is staff."""
    return user.is_staff


def admin_login(request):
    """Admin login view."""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('trizopanel:dashboard')

    if request.method == 'POST':
        form = AdminLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None and user.is_staff:
                login(request, user)
                messages.success(request, f'مرحباً {username}!')
                return redirect('trizopanel:dashboard')
            else:
                messages.error(request, 'ليس لديك صلاحيات الدخول')
        else:
            messages.error(request, 'خطأ في اسم المستخدم أو كلمة المرور')
    else:
        form = AdminLoginForm()

    return render(request, 'trizopanel/login.html', {'form': form})


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def admin_logout(request):
    """Admin logout view."""
    logout(request)
    messages.success(request, 'تم تسجيل الخروج بنجاح')
    return redirect('trizopanel:login')


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def dashboard(request):
    """Admin dashboard view."""
    # Statistics
    total_products = Product.objects.count()
    active_products = Product.objects.filter(is_active=True).count()
    total_categories = Category.objects.filter(is_active=True).count()

    # Orders statistics
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    today_orders = Order.objects.filter(
        created_at__date=datetime.now().date()
    ).count()

    # Revenue statistics
    total_revenue = Order.objects.aggregate(
        total=Sum('total_price')
    )['total'] or 0

    today_revenue = Order.objects.filter(
        created_at__date=datetime.now().date()
    ).aggregate(total=Sum('total_price'))['total'] or 0

    # Recent orders
    recent_orders = Order.objects.all()[:10]

    # Low stock products
    low_stock_products = Product.objects.filter(
        stock__lte=5,
        is_active=True
    ).order_by('stock')[:10]

    context = {
        'total_products': total_products,
        'active_products': active_products,
        'total_categories': total_categories,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'today_orders': today_orders,
        'total_revenue': total_revenue,
        'today_revenue': today_revenue,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
    }
    return render(request, 'trizopanel/dashboard.html', context)


# ============= Categories Views =============

@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def category_list(request):
    """List all categories."""
    categories = Category.objects.annotate(
        product_count=Count('products')
    ).order_by('-created_at')

    context = {'categories': categories}
    return render(request, 'trizopanel/category_list.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def category_add(request):
    """Add new category."""
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            category = form.save(commit=False)
            # Generate slug if not provided
            if not category.slug:
                category.slug = create_slug(category.name)
            category.save()
            messages.success(request, f'تمت إضافة الفئة "{category.name}" بنجاح')
            return redirect('trizopanel:category_list')
    else:
        form = CategoryForm()

    context = {'form': form, 'action': 'إضافة'}
    return render(request, 'trizopanel/category_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def category_edit(request, pk):
    """Edit category."""
    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            category = form.save(commit=False)
            # Regenerate slug if name changed and slug is empty
            if not request.POST.get('slug'):
                category.slug = create_slug(category.name)
            category.save()
            messages.success(request, f'تم تحديث الفئة "{category.name}" بنجاح')
            return redirect('trizopanel:category_list')
    else:
        form = CategoryForm(instance=category)

    context = {
        'form': form,
        'category': category,
        'action': 'تعديل'
    }
    return render(request, 'trizopanel/category_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def category_delete(request, pk):
    """Delete category."""
    category = get_object_or_404(Category, pk=pk)
    category_name = category.name
    category.delete()
    messages.success(request, f'تم حذف الفئة "{category_name}" بنجاح')
    return redirect('trizopanel:category_list')


# ============= Products Views =============

@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_list(request):
    """List all products."""
    products = Product.objects.select_related('category').all()

    # Search
    search = request.GET.get('search', "")
    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    # Filter by category
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    # Filter by status
    status = request.GET.get('status')
    if status == 'active':
        products = products.filter(is_active=True)
    elif status == 'inactive':
        products = products.filter(is_active=False)

    categories = Category.objects.all()

    context = {
        'products': products,
        'categories': categories,
        'search': search,
    }
    return render(request, 'trizopanel/product_list.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_add(request):
    """Add new product."""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            # Generate slug if not provided
            if not product.slug:
                product.slug = create_slug(product.name)
            product.save()
            messages.success(request, f'تمت إضافة المنتج "{product.name}" بنجاح')
            return redirect('trizopanel:product_list')
    else:
        form = ProductForm()

    context = {'form': form, 'action': 'إضافة'}
    return render(request, 'trizopanel/product_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_edit(request, pk):
    """Edit product."""
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save(commit=False)
            # Regenerate slug if name changed and slug is empty
            if not request.POST.get('slug'):
                product.slug = create_slug(product.name)
            product.save()
            messages.success(request, f'تم تحديث المنتج "{product.name}" بنجاح')
            return redirect('trizopanel:product_list')
    else:
        form = ProductForm(instance=product)

    context = {
        'form': form,
        'product': product,
        'action': 'تعديل'
    }
    return render(request, 'trizopanel/product_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def product_delete(request, pk):
    """Delete product."""
    product = get_object_or_404(Product, pk=pk)
    product_name = product.name
    product.delete()
    messages.success(request, f'تم حذف المنتج "{product_name}" بنجاح')
    return redirect('trizopanel:product_list')


# ============= Product Images Views =============

@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_images(request, product_pk):
    """Manage product images."""
    product = get_object_or_404(Product, pk=product_pk)
    images = product.images.all()

    context = {
        'product': product,
        'images': images,
    }
    return render(request, 'trizopanel/product_images.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def product_image_add(request, product_pk):
    """Add product image."""
    product = get_object_or_404(Product, pk=product_pk)

    if request.method == 'POST':
        form = ProductImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.product = product
            image.save()
            messages.success(request, 'تمت إضافة الصورة بنجاح')
            return redirect('trizopanel:product_images', product_pk=product.pk)
    else:
        form = ProductImageForm()

    context = {
        'form': form,
        'product': product,
    }
    return render(request, 'trizopanel/product_image_form.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def product_image_delete(request, pk):
    """Delete product image."""
    image = get_object_or_404(ProductImage, pk=pk)
    product_pk = image.product.pk
    image.delete()
    messages.success(request, 'تم حذف الصورة بنجاح')
    return redirect('trizopanel:product_images', product_pk=product_pk)


# ============= Orders Views =============

@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def order_list(request):
    """List all orders."""
    orders = Order.objects.all()

    # Filter by status
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)

    # Search
    search = request.GET.get('search')
    if search:
        orders = orders.filter(
            Q(full_name__icontains=search) |
            Q(phone__icontains=search) |
            Q(id__icontains=search)
        )

    # Filter by date
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    if date_from:
        orders = orders.filter(created_at__date__gte=date_from)
    if date_to:
        orders = orders.filter(created_at__date__lte=date_to)

    context = {
        'orders': orders,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'trizopanel/order_list.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
def order_detail(request, pk):
    """View order details."""
    order = get_object_or_404(Order, pk=pk)
    order_items = order.items.select_related('product').all()

    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'trizopanel/order_detail.html', context)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def order_update_status(request, pk):
    """Update order status."""
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get('status')

    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
        messages.success(request, f'تم تحديث حالة الطلب إلى "{order.get_status_display()}"')
    else:
        messages.error(request, 'حالة غير صالحة')

    return redirect('trizopanel:order_detail', pk=pk)


@login_required(login_url='trizopanel:login')
@user_passes_test(is_staff_user, login_url='trizopanel:login')
@require_POST
def order_delete(request, pk):
    """Delete order."""
    order = get_object_or_404(Order, pk=pk)
    order_id = order.id
    order.delete()
    messages.success(request, f'تم حذف الطلب #{order_id} بنجاح')
    return redirect('trizopanel:order_list')