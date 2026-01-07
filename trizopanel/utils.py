"""
Utility functions for trizopanel.
"""
from slugify import slugify as python_slugify


def create_slug(text):
    """
    Create a proper URL-friendly slug from Arabic or any text.
    Uses python-slugify library for better transliteration.

    Examples:
    - "تيشرتات" -> "tyshrtaat"
    - "بناطيل جينز" -> "bnatyl-jyns"
    - "Products 2024" -> "products-2024"
    """
    return python_slugify(text, max_length=200)