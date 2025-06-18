from .models import Category, Products, SubCategory

def dropdown_elements(request):
    categories = Category.objects.filter(is_active=True).prefetch_related('sub_categories')
    context = {
        'categories': categories
    }
    return context