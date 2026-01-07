"""
Context processors for the store application.
"""
from .cart import Cart
from .models import Category
from .cart import Cart


def cart(request):
    """
    Make the cart available in all templates.
    """
    return {'cart': Cart(request)}

def cart_context(request):
    """Add cart to all templates."""
    return {'cart': Cart(request)}


def categories_context(request):
    """Add categories to all templates."""
    return {'categories': Category.objects.filter(is_active=True)}