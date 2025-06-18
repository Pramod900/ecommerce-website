from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = "admin_panel"

urlpatterns = [
    path('', views.custom_admin_dashboard, name='admin_dashboard'),
    path('admin-edit-profile/', views.admin_edit_profile, name="admin_edit_profile"),
    path('admin-orders/', views.admin_orders, name='admin_orders'),
    path('admin-order-detail/<int:id>/', views.admin_order_detail, name='admin_order_detail'),
    path('admin-products/', views.admin_products, name='admin_products'),
    path('get-subcategories/', views.get_subcategories, name='get_subcategories'),
    path('create-category/', views.create_category, name='create_category'),
    path('create-subcategory/', views.create_subcategory, name='create_subcategory'),
    path('add-new-product/', views.add_new_product, name="add_new_product"),
    path('admin-edit-product/<int:id>/', views.admin_edit_product, name="admin_edit_product"),
    path('admin-delete-product/', views.delete_product, name="admin_delete_product"),
    path('admin-users/', views.admin_users, name='admin_users'),
    path('admin-add-user/', views.admin_add_user, name='admin_add_user'),
    path('admin-add-groups/', views.admin_add_groups, name='admin_add_groups'),
    path('admin-edit-user/', views.admin_edit_user, name="admin_edit_user"),
    path('admin-user-delete/', views.admin_user_delete, name="admin_user_delete"),

] 

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)