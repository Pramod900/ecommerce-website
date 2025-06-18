from django.shortcuts import render, redirect, get_object_or_404
import json, calendar
from django.db.models.functions import TruncMonth, TruncWeek, TruncDay
from django.db.models import Sum, Count, F
from user.models import OrderDetail, Products, SubCategory, Category
from django.contrib.auth.models import User
from django.utils.timezone import now
from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Q
from django.template.loader import render_to_string
from django.http import JsonResponse
from .forms import AddProductForm
from django.contrib import messages
from django.utils.text import slugify
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from user.forms import RegistrationForm, UserProfileForm
from user.models import Profile
import datetime
from django.contrib.auth.decorators import login_required
from .decorators import staff_required

# For admin 
@staff_required
def custom_admin_dashboard(request):
    today = now()
    #For this month
    total_users_this_month = User.objects.filter(date_joined__year=today.year, date_joined__month=today.month).count() 
    total_orders_this_month = OrderDetail.objects.filter(created_on__year=today.year, created_on__month=today.month).count() 
    total_revenue_this_month = OrderDetail.objects.filter(created_on__year=today.year, created_on__month=today.month, has_paid=True).annotate(product_price=F('product__price')).aggregate(total=Sum('product_price'))['total'] or 0 
    total_revenue_this_month *= 80
    total_products_this_month = Products.objects.filter(created_at__year=today.year, created_at__month=today.month).count()

    #For all time
    total_users = User.objects.count()
    total_orders = OrderDetail.objects.count()
    total_revenue = OrderDetail.objects.filter(has_paid=True).annotate(product_price=F('product__price')).aggregate(total=Sum('product_price'))['total'] or 0
    total_revenue *= 80
    total_products = Products.objects.count()

    #For this month in percentage
    total_users_percentage = round((total_users_this_month / total_users) * 100, 2) if total_users > 0 else 0
    total_orders_percentage = round((total_orders_this_month / total_orders) * 100, 2) if total_orders > 0 else 0
    total_revenue_percentage = round((total_revenue_this_month / total_revenue) * 100, 2) if total_revenue > 0 else 0
    total_products_percentage = round((total_products_this_month / total_products) * 100, 2) if total_products > 0 else 0

    #recent activities
    recent_orders = OrderDetail.objects.all().order_by('-updated_on')[:5]
    recent_users = User.objects.filter(is_staff=False).order_by('-date_joined')[:4]
    
    # For sales graph(monthly)
    monthly_sales = OrderDetail.objects.filter(has_paid=True, updated_on__year=today.year).annotate(month=TruncMonth('updated_on')).values('month').annotate(total=Count('id')).order_by("month")
    weekly_sales = OrderDetail.objects.filter(has_paid=True, updated_on__gte=today - datetime.timedelta(weeks=12)).annotate(week=TruncWeek('updated_on')).values('week').annotate(total=Count('id')).order_by('week')
    daily_sales = OrderDetail.objects.filter(has_paid=True, updated_on__gte=today - datetime.timedelta(days=30)).annotate(day=TruncDay('updated_on')).values('day').annotate(total=Count('id')).order_by('day')
    context = {
        'MEDIA_URL': settings.MEDIA_URL,
        'total_users_this_month': total_users_this_month,
        'total_orders_this_month': total_orders_this_month,
        'total_revenue_this_month': total_revenue_this_month,
        'total_products_this_month': total_products_this_month,
        'total_users_percentage': total_users_percentage,
        'total_orders_percentage': total_orders_percentage,
        'total_revenue_percentage': total_revenue_percentage,
        'total_products_percentage': total_products_percentage,
        'recent_orders': recent_orders,
        'recent_users': recent_users,
        'monthly_sales_values': json.dumps([item['total'] for item in monthly_sales]),
        'monthly_sales_categories': json.dumps([calendar.month_name[item['month'].month] for item in monthly_sales]),
        'weekly_sales_values': json.dumps([item['total'] for item in weekly_sales]),
        'weekly_sales_categories': json.dumps([f"Week {item['week'].isocalendar()[1]} ({item['week'].year})" for item in weekly_sales]),
        'daily_sales_values': json.dumps([item['total'] for item in daily_sales]),
        'daily_sales_categories': json.dumps([item['day'].strftime('%d %b') for item in daily_sales]),
    }
    return render(request, 'admin_panel/admin_dashboard.html', context)

@login_required
@staff_required
def admin_edit_profile(request):
    profile_instance, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile_instance)
        if profile_form.is_valid():
            profile = profile_form.save()
            
            user = request.user
            user.first_name = profile_form.cleaned_data.get('first_name', user.first_name)
            user.last_name = profile_form.cleaned_data.get('last_name', user.last_name)
            user.username = profile_form.cleaned_data.get('username', user.username)
            user.save()
            
            messages.success(request, 'Profile updated successfully!')
            return redirect('admin_panel:admin_dashboard')
    else:
        initial_data = {
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'username': request.user.username
        }
        profile_form = UserProfileForm(instance=profile_instance, initial=initial_data)
    
    return render(request, 'admin_panel/admin_edit_profile.html', {'profile': profile_form})


# All Orders in admin panel
@staff_required
def admin_orders(request):
    orders = OrderDetail.objects.all().order_by('-updated_on')
    data = request.GET.get('search_data')
    if data:
        orders = orders.filter(Q(id__icontains=data) | Q(user__user_profile__first_name__icontains=data) | Q(user__email__icontains=data))
    paginator = Paginator(orders, 20)
    page = request.GET.get('page')
    orders = paginator.get_page(page)
    context = {
        'orders': orders,
    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        html = render_to_string('admin_panel/admin_order_table_body.html', context)
        return JsonResponse({'html': html})
    return render(request, 'admin_panel/admin_orders.html', context)


# Order Details in admin panel
@staff_required
def admin_order_detail(request, id):
    order = get_object_or_404(OrderDetail, id=id)
    shipping_price = 200
    total_price = shipping_price + order.amount
    context = {
        'order': order,
        'shipping_price': shipping_price,
        'total_price': total_price,
    }
    return render(request, 'admin_panel/admin_order_detail.html', context)


# All products in admin panel
@staff_required
def admin_products(request):
    products = Products.objects.all().order_by('-updated_at')
    data = request.GET.get('search_data')
    if data:
        products = products.filter(name__icontains=data)
    paginator = Paginator(products, 20)
    page = request.GET.get('page')
    products = paginator.get_page(page)
    context = {
        'products': products,
        'MEDIA_URL': settings.MEDIA_URL,
    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        html = render_to_string('admin_panel/admin_product_table_body.html', context)
        return JsonResponse({'html': html})
    return render(request, 'admin_panel/admin_products.html', context)


@staff_required
def get_subcategories(request):    
    category_id = request.GET.get('category_id')
    if not category_id:
        return JsonResponse({'subcategories': []})

    try:
        category_id = int(category_id)
        subcategories = SubCategory.objects.filter(category_id=category_id, is_active=True).values('id', 'name').order_by('name')
        return JsonResponse({'subcategories': list(subcategories)})
    except ValueError:
        return JsonResponse({'subcategories': []})


# To create a new category
@staff_required
def create_category(request):
    data = json.loads(request.body)
    name = data.get('name')
    if not name:
        return JsonResponse({'success': False, 'error': 'Name is required'})

    try:
        category = Category.objects.create(
            name=name,
            slug=slugify(name),
        )
        return JsonResponse({'success': True, 'id': category.id, 'name': category.name})
    
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


# To create a new subcategory
@staff_required
def create_subcategory(request):
    data = json.loads(request.body)
    name = data.get('name')
    category_id = data.get('categoryId')

    if not name:
        return JsonResponse({'success': False, 'error': 'Name is required'})
    
    if not category_id:
        return JsonResponse({'success': False, 'error': 'Category ID is required'})
    
    try:
        category = Category.objects.get(id=category_id)
        subcategory = SubCategory.objects.create(
            category=category,
            name=name,
            slug=slugify(f"{category.name}-{name}")
        )
        return JsonResponse({
            'success': True,
            'id': subcategory.id,
            'name': subcategory.name
        })
    except Category.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Category not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@staff_required
def add_new_product(request):
    if request.method == 'POST':
        form = AddProductForm(request.POST, request.FILES)
        if form.is_valid():
            category = form.cleaned_data.get('category')
            sub_category = form.cleaned_data.get('sub_category')
            if category and sub_category and sub_category.category != category:
                form.add_error('sub_category', 'Selected subcategory does not belong to the selected category.')
            else:
                form.save()
                messages.success(request, 'Product added successfully!')
                return redirect('admin_panel:add_new_product')
    else:
        form = AddProductForm()


    context = {
        'form': form,
    }
    return render(request, 'admin_panel/admin_add_new_product.html', context)


@staff_required
def admin_edit_product(request, id):
    product = get_object_or_404(Products, pk=id)
    if request.method == 'POST':
        form = AddProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            category = form.cleaned_data.get('category')
            sub_category = form.cleaned_data.get('sub_category')
            if category and sub_category and sub_category.category != category:
                form.add_error('sub_category', 'Selected subcategory does not belong to the selected category.')
            else:
                form.save()
                messages.success(request, 'Product updated successfully!')
                return redirect('admin_panel:admin_products')
            
    else:
        form = AddProductForm(instance=product)
    
    context = {
        'form': form,
        'product': product,
    }
    return render(request, 'admin_panel/admin_edit_product.html', context)


# To delete product from admin panel
@require_POST
@csrf_protect
@staff_required
def delete_product(request):    
    data = json.loads(request.body)
    product_id = data.get('product_id')
    if not product_id:
        return JsonResponse({'error': 'Missing product id'}, status=400)
    
    try:
        product = Products.objects.get(pk=product_id)
        product.delete()
        return JsonResponse({'success': True})
    except Products.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# Show all users in Users tab
@staff_required
def admin_users(request):
    users = User.objects.all().order_by('-last_login')
    data = request.POST.get('search_data')
    if data:
        users = users.filter(Q(username__icontains=data) | Q(first_name__icontains=data) | Q(email__icontains=data))
    paginator = Paginator(users, 20)
    page = request.GET.get('page')
    users = paginator.get_page(page)
    context = {
        'users': users,
    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        html = render_to_string('admin_panel/admin_users_table_body.html', context)
        return JsonResponse({'html': html})
    return render(request, 'admin_panel/admin_users.html', context)


# delete user from admin
@staff_required
@require_POST
def admin_user_delete(request):
    try:
        try:
            data = json.loads(request.body)
            user_ids = data.get('user_ids', [])
        except json.JsonDecodeError:
            return JsonResponse({
                'success': False,
                'message': 'Invalid request data format'
            }, status=400)


        if not user_ids:
            return JsonResponse({
                'success': False,
                'message': 'No users selected for deletion'
            }, status=400)
        
        if str(request.user.id) in user_ids:
            return JsonResponse({
                'success': False,
                'message': 'You cannot delete your own account'
            }, status=400)
        user_ids = [int(id) for id in user_ids]
        deleted_count, _ = User.objects.filter(id__in=user_ids).delete()
        return JsonResponse({'success': True, 'message': f'Successfully deleted {deleted_count} user(s)'})
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'An error occured'
        }, status=500)


@staff_required
def admin_add_user(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        profile_form = UserProfileForm(request.POST)
        if form.is_valid() and profile_form.is_valid():
            user = form.save(commit=False)
            user.is_staff = form.cleaned_data.get('is_staff', False)
            user.is_active = form.cleaned_data.get('is_active', True)
            user.is_superuser = form.cleaned_data.get('is_superuser', False)
            user.save()

            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            return redirect('admin_panel:admin_users')
    else:
        form = RegistrationForm()
        profile_form = UserProfileForm()
    return render(request, 'admin_panel/admin_add_user.html', {'form': form, 'profile_form': profile_form})

@staff_required
def admin_add_groups(request):
    return render(request, 'admin_panel/admin_add_groups.html')

@staff_required
def admin_edit_user(request):
    return render(request, 'admin_panel/admin_edit_user.html')