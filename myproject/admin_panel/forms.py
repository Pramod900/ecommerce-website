from django import forms
from django.contrib.auth.models import User
from user.models import Products, SubCategory, Category



class AddProductForm(forms.ModelForm):
    class Meta:
        model = Products
        fields = ['name', 'price', 'in_stock', 'category', 'sub_category', 'description', 'image']
        labels = {
            'name': 'Product Name',
            'price': 'Price',
            'in_stock': 'Stock Quantity',
            'category': 'Category',
            'sub_category': 'Subcategory',
            'description': 'Description',
            'image': 'Upload Image',
        }
        widgets = {
            'name': forms.TextInput(attrs={'required': True}),
            'price': forms.NumberInput(attrs={'required': True})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(is_active=True)

        self.fields['sub_category'].queryset = SubCategory.objects.none()
        if 'category' in self.data:
            try:
                category_id = int(self.data.get('category'))
                self.fields['sub_category'].queryset = SubCategory.objects.filter(category_id=category_id, is_active=True).order_by('name')
            except (ValueError, TypeError):
                pass

        elif self.instance.pk and self.instance.category:
            self.fields['sub_category'].queryset = self.instance.category.sub_categories.filter(is_active=True)




