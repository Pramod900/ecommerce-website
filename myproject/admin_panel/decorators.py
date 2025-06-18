from django.contrib.auth.decorators import user_passes_test

def staff_required(func):
    def check_staff(user):
        return user.is_authenticated and user.is_staff
    
    decorated_view = user_passes_test(check_staff, login_url='/login/')(func)
    return decorated_view


