from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """
    Allows template to get a value from a dictionary using a variable key.
    Used for retrieving a LeaveBalance object from balance_map using employee PK.
    """
    return dictionary.get(key)