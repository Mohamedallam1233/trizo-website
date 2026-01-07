# from django import template
#
# register = template.Library()
#
# @register.filter
# def split(value, sep=','):
#     return [v.strip() for v in value.split(sep)]
"""
Custom template tags and filters for Trizo store.
"""
from django import template

register = template.Library()


@register.filter(name='split')
def split(value, arg):
    """
    Split a string by a delimiter.
    Usage: {{ "S,M,L,XL"|split:"," }}
    """
    if value:
        return value.split(arg)
    return []