from django.urls import path
from . import views
from .views import CustomLoginView
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'user'

urlpatterns = [
    path('', views.index, name='index'),
    # path('categorywise-products/', views.index, name='categorywise_products'),
    # path('subcategorywise-products/', views.index, name='subcategorywise_products'),

    path('register/', views.registration_view, name='register'),
    path('profile/<int:id>/', views.user_profile_view, name='profile'),
    path('edit-profile/', views.edit_profile_view, name='edit_profile'),

    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='user:index'), name='logout'),
    path('forget-password/', views.forget_password, name='forget_password'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('reset-password/', views.reset_password, name='reset_password'),

    path('item-detail/<int:id>/', views.item_detail, name='item_detail'),
    path('address/<int:id>/', views.address, name='address'),

    path('create/checkout-session/<int:id>/', views.create_checkout_session, name='create_checkout_session'),
    path('success/', views.payment_success_view, name='success'),
    path('cancel/', views.payment_cancel_view, name='cancel'),
    path('receipt/<int:id>/', views.payment_receipt_view, name='receipt'),
    path('generate-receipt-pdf/<int:id>/', views.generate_receipt_pdf, name='generate_receipt_pdf'),

    path('sync-cart/', views.sync_cart, name='sync_cart'),
    path('cart-items-display-cart-page/', views.display_item_in_cart, name='cart_items_display_cart_page'),
    path('delete-cart-item-cart-page/', views.delete_item_from_cart, name='delete_cart_item_cart_page'),
    path('add-cart-item-in-db/', views.add_cart_item_in_db, name='add_cart_item_in_db'),
    path('remove-cart-item-in-db/', views.remove_cart_item_in_db, name='remove_cart_item_in_db'),
    path('get-cart-items-from-db/', views.get_cart_items_from_db, name='get_cart_items_from_db'),
    
    path('add-item-in-my-orders/', views.add_item_in_my_orders_view, name='add_item_in_my_orders'),
    path('cancel-order/', views.cancel_order_view, name="cancel_order"),

]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
