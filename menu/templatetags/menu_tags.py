from django import template
from menu.utils import get_menu_tree

register = template.Library()


@register.inclusion_tag('menu/menu.html', takes_context=True)
def draw_menu(context, menu_name):
    request = context.get('request')
    current_url = request.path if request else ''

    # Получаем полный текущий URL для точного сравнения
    if request:
        current_url = request.build_absolute_uri()
    else:
        current_url = ''

    menu_tree = get_menu_tree(menu_name, current_url)

    return {
        'menu_tree': menu_tree,
        'menu_name': menu_name,
        'current_url': current_url
    }
