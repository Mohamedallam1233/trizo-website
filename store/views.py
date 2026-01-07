"""
Views for the Trizo store application.
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Q
from django.http import JsonResponse

from .models import Product, Category, Order, OrderItem
from .cart import Cart
from .forms import CheckoutForm


def home(request):
    """Home page view."""
    featured_products = Product.objects.filter(is_featured=True, is_active=True)[:8]
    categories = Category.objects.filter(is_active=True)[:6]
    new_arrivals = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    
    context = {
        'featured_products': featured_products,
        'categories': categories,
        'new_arrivals': new_arrivals,
    }
    return render(request, 'store/home.html', context)


def product_list(request):
    """Display all products."""
    products = Product.objects.filter(is_active=True)
    category_slug = request.GET.get('category')
    search_query = request.GET.get('q')
    
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug, is_active=True)
        products = products.filter(category=category)
    
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    context = {
        'products': products,
        'search_query': search_query,
    }
    return render(request, 'store/product_list.html', context)


def product_detail(request, slug):
    """Display single product details."""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(id=product.id)[:4]
    
    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'store/product_detail.html', context)


def category_products(request, slug):
    """Display products by category."""
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = Product.objects.filter(category=category, is_active=True)
    
    context = {
        'category': category,
        'products': products,
    }
    return render(request, 'store/category_products.html', context)


@require_POST
def cart_add(request, product_id):
    """Add product to cart."""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    
    quantity = int(request.POST.get('quantity', 1))
    size = request.POST.get('size', '')
    
    cart.add(product=product, quantity=quantity, size=size)
    messages.success(request, f'تمت إضافة {product.name} إلى السلة')
    
    return redirect('store:cart_detail')


@require_POST
def cart_remove(request, product_id):
    """Remove product from cart."""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)

    # الحصول على المقاس من الـ POST data
    size = request.POST.get('size', '')

    cart.remove(product, size=size)
    
    messages.success(request, 'تم حذف المنتج من السلة')
    return redirect('store:cart_detail')


def cart_detail(request):
    """Display cart contents."""
    cart = Cart(request)
    return render(request, 'store/cart.html', {'cart': cart})


def checkout(request):
    """Checkout process."""
    cart = Cart(request)
    
    if len(cart) == 0:
        messages.warning(request, 'السلة فارغة')
        return redirect('store:product_list')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.total_price = cart.get_total_price() + 70
            order.save()
            
            # Create order items
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    size=item['size'],
                    quantity=item['quantity'],
                    price=item['price']
                )
            
            # Clear the cart
            cart.clear()
            
            messages.success(request, f'تم إنشاء الطلب بنجاح! رقم الطلب: {order.id}')
            return redirect('store:order_success', order_id=order.id)
    else:
        form = CheckoutForm()
    
    context = {
        'form': form,
        'cart': cart,
        'total_with_fees':int(cart.get_total_price()) + 70
    }
    return render(request, 'store/checkout.html', context)


def order_success(request, order_id):
    """Order success page."""
    order = get_object_or_404(Order, id=order_id)
    context = {'order': order}
    return render(request, 'store/order_success.html', context)


def size_guide(request):
    """Size guide calculator page."""
    return render(request, 'store/size_guide.html')


def calculate_size(request):
    """AJAX endpoint to calculate size."""
    if request.method == 'POST':
        try:
            weight = float(request.POST.get('weight', 0))
            height = request.POST.get('height', '')
            clothing_type = request.POST.get('clothing_type', 'sweatshirt')

            # Convert height to float if provided
            height_value = float(height) if height else None

            # Calculate size
            size = get_size(weight, height_value, clothing_type)

            return JsonResponse({
                'success': True,
                'size': size,
                'weight': weight,
                'height': height_value,
                'clothing_type': clothing_type
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })

    return JsonResponse({'success': False, 'error': 'Invalid request method'})


def get_size(weight, height=None, clothing_type="sweatshirt"):
    """
    Returns the size based on weight and optionally height.

    Parameters:
    - weight: وزن الشخص (كجم)
    - height: طول الشخص (سم) - مطلوب للبناطيل
    - clothing_type: "pants" أو "sweatshirt"

    Returns:
    - size: المقاس المناسب
    """

    if clothing_type.lower() == "pants":
        if height is None:
            return "يجب إدخال الطول للبناطيل"

        if 40 <= weight <= 58 and 150 <= height <= 165:
            return "L"
        elif 60 <= weight <= 80 and 165 <= height <= 185:
            return "XL"
        elif 80 <= weight <= 120 and 175 <= height <= 195:
            return "XXL"
        else:
            return " تواصل معنا"

    elif clothing_type.lower() == "sweatshirt":
        if 45 <= weight <= 70:
            return "L"
        elif 70 < weight <= 90:
            return "XL"
        elif 90 < weight <= 130:
            return "XXL"
        else:
            return "تواصل معنا"

    else:
        return "نوع ملابس غير صحيح"