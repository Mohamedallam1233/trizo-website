"""
Shopping cart functionality.
"""
from decimal import Decimal
from django.conf import settings
from .models import Product


class Cart:
    """Shopping cart class to manage cart operations."""
    
    def __init__(self, request):
        """Initialize the cart."""
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart
    
    def add(self, product, quantity=1, size='', override_quantity=False):
        """Add a product to the cart or update its quantity."""
        # استخدام product_id + size كمفتاح فريد
        cart_key = f"{product.id}_{size}" if size else str(product.id)

        if cart_key not in self.cart:
            self.cart[cart_key] = {
                'product_id': product.id,
                'quantity': 0,
                'price': str(product.get_price),
                'size': size
            }

        if override_quantity:
            self.cart[cart_key]['quantity'] = quantity
        else:
            self.cart[cart_key]['quantity'] += quantity

        if size:
            self.cart[cart_key]['size'] = size

        self.save()

    def save(self):
        """Save the cart to session."""
        self.session.modified = True

    def remove(self, product, size=''):
        """Remove a product from the cart."""
        # استخدام نفس المفتاح الفريد
        cart_key = f"{product.id}_{size}" if size else str(product.id)
        if cart_key in self.cart:
            del self.cart[cart_key]
            self.save()

    def __iter__(self):
        """Iterate over items in the cart."""
        # جمع كل product_ids الفريدة
        product_ids = set()
        for item in self.cart.values():
            product_ids.add(item.get('product_id'))

        products = Product.objects.filter(id__in=product_ids)
        products_dict = {product.id: product for product in products}

        cart = self.cart.copy()

        for cart_key, item in cart.items():
            product_id = item.get('product_id')
            if product_id in products_dict:
                item['product'] = products_dict[product_id]
                item['price'] = Decimal(item['price'])
                item['total_price'] = item['price'] * item['quantity']
                item['cart_key'] = cart_key
                yield item
    
    def __len__(self):
        """Count all items in the cart."""
        return sum(item['quantity'] for item in self.cart.values())
    
    def get_total_price(self):
        """Calculate total price of all items in cart."""
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())
    
    def clear(self):
        """Remove cart from session."""
        del self.session[settings.CART_SESSION_ID]
        self.save()