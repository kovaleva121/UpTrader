from django.db import connection


def get_menu_tree(menu_name, current_url):
    """
    Получает древовидную структуру меню с одним запросом к БД
    и определяет активные пункты
    """
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id, name, named_url, explicit_url, parent_id, order
            FROM menu_menuitem
            WHERE menu_name = %s
            ORDER BY order, name
        """, [menu_name])

        rows = cursor.fetchall()

    # Преобразуем в словари
    items = []
    for row in rows:
        items.append({
            'id': row[0],
            'name': row[1],
            'named_url': row[2],
            'explicit_url': row[3],
            'parent_id': row[4],
            'order': row[5],
            'url': get_url_from_row(row[2], row[3]),
            'children': [],
            'is_active': False,
            'is_expanded': False
        })

    # Строим дерево
    tree = []
    item_dict = {}

    for item in items:
        item_dict[item['id']] = item

    for item in items:
        if item['parent_id'] is None:
            tree.append(item)
        else:
            parent = item_dict.get(item['parent_id'])
            if parent:
                parent['children'].append(item)

    # Определяем активный пункт и разворачиваем родителей
    active_item = find_active_item(tree, current_url)
    if active_item:
        mark_ancestors_expanded(active_item, item_dict)

    return tree


def get_url_from_row(named_url, explicit_url):
    """Вспомогательная функция для получения URL"""
    from django.urls import reverse, NoReverseMatch
    if named_url:
        try:
            return reverse(named_url)
        except NoReverseMatch:
            return explicit_url or '#'
    return explicit_url or '#'


def find_active_item(tree, current_url):
    """Находит активный пункт меню по текущему URL"""
    for item in tree:
        if item['url'] == current_url:
            item['is_active'] = True
            return item
        if item['children']:
            active_child = find_active_item(item['children'], current_url)
            if active_child:
                item['is_expanded'] = True
                return active_child
    return None


def mark_ancestors_expanded(active_item, item_dict):
    """Размечает всех предков активного пункта как развернутые"""
    current = active_item
    while current and current.get('parent_id'):
        parent = item_dict.get(current['parent_id'])
        if parent:
            parent['is_expanded'] = True
            current = parent
        else:
            break
