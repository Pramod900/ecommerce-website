from django.shortcuts import render, redirect, get_object_or_404
from .forms import RegistrationForm, UserProfileForm, ForgetPasswordEmailForm, OTPForm, ResetPassword
from django.contrib.auth.views import LoginView
from django.contrib.auth.forms import AuthenticationForm
from django import forms
from django.contrib.auth.models import User
from .models import Profile, PasswordResetOTP, Products, OrderDetail, StoreCartItemsModel, Address
from django.contrib import messages
import random
from django.utils import timezone
from django.core.paginator import Paginator
from django.template.loader import render_to_string
from django.http import JsonResponse, HttpResponse
from django.conf import settings
import stripe
from django.core.mail import EmailMessage
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from weasyprint import HTML
import json
from django.urls import reverse
from django.db import transaction
from django.core.cache import cache


 
# Search, Pagination, Index page
def index(request):
    items = Products.objects.select_related('category', 'sub_category').all().order_by('-updated_at')

    category_id = request.GET.get('categoryId')
    subcategory_id = request.GET.get('subcategoryId')
    if category_id:
        items = items.filter(category__id=category_id)

    if subcategory_id:
        items = items.filter(sub_category__id=subcategory_id)

    data = request.GET.get('search-bar')
    if data != '' and data is not None:
        items = items.filter(name__icontains=data)

    paginator = Paginator(items, 12)
    page = request.GET.get('page')
    sorted_items = paginator.get_page(page)

    context = {
        'sorted_items' : sorted_items,
        'STRIPE_PUBLISHABLE_KEY': settings.STRIPE_PUBLISHABLE_KEY,
        'MEDIA_URL': settings.MEDIA_URL
    }

    # ajax response
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'user/products.html', context)
    
    return render(request, 'user/index.html', context)


def categorywise_products(request):
    """Products will be shown according to their categories"""
    pass


# For registration 
def registration_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)
            return redirect('user:login')
    else:
        form = RegistrationForm()
    return render(request, 'user/register.html', {'form' : form})


# User Profile View
def user_profile_view(request):
    return render(request, 'user/profile.html')


@login_required
def edit_profile_view(request):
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
            return redirect('user:index')
    else:
        initial_data = {
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'username': request.user.username
        }
        profile_form = UserProfileForm(instance=profile_instance, initial=initial_data)
    
    return render(request, 'user/edit_profile.html', {'profile': profile_form})


# For login
class LoginFieldChange(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class' : 'w-full'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class' : 'w-full'}))


class CustomLoginView(LoginView):
    template_name = 'user/login.html'
    authentication_form = LoginFieldChange


# Generating an OTP
def generate_otp(user):
    PasswordResetOTP.objects.get(user=user).delete()
    otp = str(random.randint(100000, 999999))
    expires_at = timezone.now() + timezone.timedelta(minutes=1)
    otp_form = PasswordResetOTP(user=user, otp=otp, expires_at=expires_at)
    otp_form.save()
    return otp


# For Forget password
def forget_password(request):
    cache_key = f"otp_attempts_{request.session.session_key}"
    attempts = cache.get(cache_key, 0)
    if attempts >= 5:
        messages.error(request, 'Too many failed attempts. Please try again after 5 minutes.')
        return render(request, 'user/forget_password.html', {'form': ForgetPasswordEmailForm(), 'rate_limited': True})
    if request.method == 'POST':
        form = ForgetPasswordEmailForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            try:
                user = get_object_or_404(User, username=username)
                otp = generate_otp(user)
                
                try:
                    email_msg = EmailMessage(
                        subject="Password Reset OTP",
                        body=f'''
                            <h3 style="color: #2563eb;">Password Reset Request</h3>
                            <p>Your OTP code is: <strong>{otp}</strong></p>
                            <p style="color: #6b7280;">This code is valid for 10 minutes.</p>
                            <hr>
                            <p style="font-size: 0.9em; color: #6b7280;">
                                If you didn't request this password reset, please ignore this email.
                            </p>
                        ''',
                        from_email="Your App Name <pramodjangir604@gmail.com>",
                        to=[user.email],
                    )
                    email_msg.content_subtype = "html" 
                    email_msg.send()
                    
                    messages.success(request, "OTP has been sent to your email address!")
                    return redirect('user:verify_otp')
                
                except Exception as e:
                    messages.error(request, f"Failed to send email: {str(e)}")
                    return redirect('user:forget_password')

            except User.DoesNotExist:
                messages.warning(request, 'No account found with this username')
        else:
            messages.warning(request, 'Please enter a valid username...')
    else:
        form = ForgetPasswordEmailForm()

    return render(request, 'user/forget_password.html', {'form': form})


# For OTP varifacation
def verify_otp(request):
    cache_key = f"otp_attempts_{request.session.session_key}"
    attempts = cache.get(cache_key, 0)
    if attempts >= 5:
        cache.set(cache_key, attempts, timeout=120)
        return redirect('user:forget_password')
    if request.method == 'POST':
        form = OTPForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data['otp']
            try:
                otp_from_db = PasswordResetOTP.objects.get(otp=otp)
                if timezone.now() > otp_from_db.expires_at:
                    cache.set(cache_key, attempts + 1, timeout=120)
                    messages.error(request, 'OTP has expired!')
                    return redirect('user:forget_password')
                else:
                    request.session['reset_user_id'] = otp_from_db.user.id
                    otp_from_db.delete()
                    cache.delete(cache_key)
                    return redirect('user:reset_password')
            except PasswordResetOTP.DoesNotExist:
                cache.set(cache_key, attempts + 1, timeout=120)
                return redirect('user:verify_otp')
    else:
        form = OTPForm()
    return render(request, 'user/verify_otp.html', {'form' : form})


# Reset the password view
def reset_password(request):
    if 'reset_user_id' not in request.session:
        return redirect('user:forget_password')

    user = get_object_or_404(User, id=request.session['reset_user_id'])
    if request.method == 'POST':
        form = ResetPassword(request.POST)
        if form.is_valid():
            try:
                data = form.cleaned_data['confirm_new_password']
                user.set_password(data)
                user.save()
                PasswordResetOTP.objects.filter(user=user).delete()
                del request.session['reset_user_id']
                messages.success(request, 'Password reset successfully!')
                return redirect('user:login')
            except Exception as e:
                messages.error(request, 'An error occurred while resetting your password. Please try again.')
    else:
        form = ResetPassword()
    return render(request, 'user/reset_password.html', {'form' : form})


# Address Item View
@login_required
def address(request, id):
    item = get_object_or_404(Products, id=id)
    states = Address._meta.get_field('state').choices

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        mobile = request.POST.get('mobile')
        flat_house = request.POST.get('flat_house')
        city = request.POST.get('city')
        pincode = request.POST.get('pincode')
        state = request.POST.get('state')

        try:
            Address.objects.create(
                user = request.user,
                full_name=full_name,
                mobile=mobile,
                flat_house_apartment_no=flat_house,
                city=city,
                pincode=pincode,
                state=state,
            )
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)

    context = {
        'states': states,
        'item': item,
        'item_id': item.id,
        'item_email': request.user.email,
        'STRIPE_PUBLISHABLE_KEY': settings.STRIPE_PUBLISHABLE_KEY
    }

    return render(request, 'user/address.html', context)


# Cart Items View
@login_required
def display_item_in_cart(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        cart_ids = data.get('cart_ids', [])
        items = Products.objects.filter(id__in=cart_ids)
        html = render_to_string('user/cart_items_snippet.html', {'items' : items, 'MEDIA_ROOT': settings.MEDIA_ROOT})
        return JsonResponse({'html' : html})
    return render(request, 'user/cart_items_display.html')


def item_detail(request, id):
    item = get_object_or_404(Products, id=id)
    context = {
        'item': item, 
        'STRIPE_PUBLISHABLE_KEY': settings.STRIPE_PUBLISHABLE_KEY,
        'MEDIA_URL': settings.MEDIA_URL,
    }
    return render(request, 'user/detail.html', context)


@login_required
def create_checkout_session(request, id):
    if request.method == 'POST':
        stripe.api_key = settings.STRIPE_SECRET_KEY
        data = json.loads(request.body)
        customer_email = data.get('email', '')
        product = get_object_or_404(Products, pk=id)
        price = product.price * 100 
        try:
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'unit_amount': price,
                        'product_data': {
                            'name': product.name,
                        },
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url='http://localhost:8000/success/?session_id={CHECKOUT_SESSION_ID}',
                cancel_url='http://localhost:8000/cancel/',
                customer_email=customer_email,
                metadata = {
                    'product_id': str(product.id),
                    'user_id': request.user.id,
                }
            )
            return JsonResponse({'id': session.id})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Invalid request'}, status=400)


# @login_required
def payment_success_view(request):
    stripe.api_key = settings.STRIPE_SECRET_KEY
    session_id = request.GET.get('session_id')
    
    if not session_id:
        return render(request, 'user/payment_success.html', {'error': 'Session ID not found!'})

    try:
        session = stripe.checkout.Session.retrieve(session_id)
        if session.payment_status == 'paid':
            product_id = session.metadata.get('product_id')
            user_id = session.metadata.get('user_id')
            customer_email = session.customer_email
            payment_intent = session.payment_intent

 
            product = get_object_or_404(Products, id=product_id)
            order = OrderDetail.objects.create(
                customer_email=customer_email,
                product=product,
                user=request.user if request.user.is_authenticated else None,
                amount=product.price,
                stripe_payment_intent=payment_intent,
                has_paid=True,
                no_of_items=1
            )
            return render(request, 'user/payment_success.html', {
                'session': session,
                'order': order,
                'order_id': order.id
            })
        else:
            return render(request, 'user/payment_success.html', {'error': 'Payment was not successful.'})
    
    except Exception as e:
        return render(request, 'user/payment_success.html', {'error': str(e)})


@login_required
def payment_cancel_view(request):
    return render(request, 'user/payment_failed.html')


@login_required
def add_item_in_my_orders_view(request):
    orders = OrderDetail.objects.filter(user=request.user, has_paid=True).order_by('-created_on')
    return render(request, 'user/total_orders.html', {'orders': orders})


@login_required
def cancel_order_view(request):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = json.loads(request.body)
        order_id = data.get('order_id')
        OrderDetail.objects.filter(id=order_id).delete()
        return JsonResponse({'message': 'Order was canceled successfully.'})
    return JsonResponse({'error': 'Invalid request'}, status=400)
    

@login_required
def payment_receipt_view(request, id):
    order = get_object_or_404(OrderDetail, pk=id)
    address = Address.objects.filter(user=request.user).first()

    context = {
        'order': order,
        'address': address,
    }
    return render(request, 'user/download_receipt.html', context)


@login_required
def generate_receipt_pdf(request, id):
    order = get_object_or_404(OrderDetail, id=id)

    if order.customer_email != request.user.email:
        return HttpResponse("Unauthorized", status=401)
    address = Address.objects.filter(user=request.user).first()

    html_string = render_to_string('user/download_receipt.html',{
        'order': order,
        'address': address,
    })
 
    html = HTML(string=html_string)
    pdf_file = html.write_pdf()

    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=receipt_{order.id}.pdf'
    return response


# Adding Cart Items in database
@require_POST
@login_required
def add_cart_item_in_db(request):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = json.loads(request.body)
        user = request.user
        item_id = data.get('item_id')
        product_obj = get_object_or_404(Products, id=item_id)
        StoreCartItemsModel.objects.create(user=user, product=product_obj)
        return JsonResponse({'message': 'Item saved successfully'})
    return JsonResponse({'error': 'Invalid request'}, status=400)


@require_POST
@login_required
def remove_cart_item_in_db(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = json.loads(request.body)
        user = request.user
        item_id = data.get('item_id')
        try:
            product_obj = get_object_or_404(Products, id=item_id)
            StoreCartItemsModel.objects.filter(user=user, product=product_obj).delete()
            return JsonResponse({'message': 'Item deleted successfully'})
        except Products.DoesNotExist:
            return JsonResponse({'error': 'Products not found'}, status=404)
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def get_cart_items_from_db(request):
    if request.method == 'GET' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentication required'}, status=403)
        try:
            products = StoreCartItemsModel.objects.filter(user=request.user).values('product')
            return JsonResponse(list(products), safe=False)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
@require_POST
def sync_cart(request):
    try:
        data = json.loads(request.body)
        current_items = set(str(item['product']) for item in data.get('items', []))

        with transaction.atomic():
            db_items = StoreCartItemsModel.objects.filter(user=request.user)
            db_item_ids = set(str(item.product_id) for item in db_items)

            to_add = current_items - db_item_ids
            for product_id in to_add:
                try:
                    product = Products.objects.get(id=product_id)
                    StoreCartItemsModel.objects.create(user=request.user, product=product)
                except Products.DoesNotExist:
                    continue

            to_remove = db_item_ids - current_items
            if to_remove:
                db_items.filter(product_id__in=to_remove).delete()
            
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
        
        
# To delete cart items          
@login_required
@require_POST
def delete_item_from_cart(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            data = json.loads(request.body)
            item_id = data.get('item_id', [])
            product_obj = Products.objects.get(id=item_id)
            user = request.user
            StoreCartItemsModel.objects.get(user=user, product=product_obj).delete()

            html = render_to_string('user/cart_items_snippet.html', {'product_obj':product_obj})
            return JsonResponse({'html' : html})
        except Exception as e:
            return JsonResponse({'error' : str(e)}, status=400)

    return JsonResponse({'error':'Invalid Request'}, status=400)