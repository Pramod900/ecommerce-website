from django.urls import resolve, Resolver404


def active_tab(request):
    try:
        r_path = resolve(request.path)
        url_name = r_path.url_name

        if url_name in ['admin_dashboard']:
            return {'active_tab': 'dashboard'}
        elif url_name in ['admin_users', 'admin_add_user', 'admin_add_groups', 'admin_edit_user']:
            return {'active_tab': 'users'}
        elif url_name in ['admin_orders', 'admin_order_detail']:
            return {'active_tab': 'orders'}
        elif url_name in ['admin_products', 'admin_add_product', 'admin_edit_product']:
            return {'active_tab': 'products'}
        
    except Resolver404:
        pass
    return {'active_tab': ''}