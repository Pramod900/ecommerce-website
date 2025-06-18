from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

# Profile

def user_image_path(instance, filename):
    return f'user/{instance.user.username}/{filename}'

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="user_profile")
    first_name = models.CharField(max_length=50, default="Your Name")
    last_name = models.CharField(max_length=50)
    mobile_number = models.CharField(max_length=15, blank=True)
    image = models.ImageField(upload_to=user_image_path, null=True, blank=True, default='defaults/user_icon.png')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.first_name} {self.last_name}'
    
    class Meta:
        db_table = 'profile'



#For Password Reset OTP
class PasswordResetOTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def __str__(self):
        return self.user.username

    class Meta:
        db_table = 'password_reset_otp'
        verbose_name = 'Password Reset OTP Table'
        verbose_name_plural = 'Password Reset OTP Table'

#Category
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(blank=True, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'category'
        ordering = ['name']
        
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
    
#SubCategory
class SubCategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="sub_categories")
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(blank=True, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('category', 'name')
        db_table = 'sub_category'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.category.name}-{self.name}")
            self.slug = base_slug
            counter = 1
            while SubCategory.objects.filter(slug=self.slug).exists():
                self.slug = slugify(f"{base_slug}-{counter}")
                counter += 1

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.category.name}: {self.name}"
    


#Products Model
def product_image_path(instance, filename):
    return f"products_images/{instance.name.replace(" ", "_")}/{filename}"

class Products(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(max_length=1000, blank=True)
    price = models.IntegerField()
    image = models.ImageField(upload_to=product_image_path, null=True, blank=True, default="defaults/nia.jpg")
    total_sales_amount = models.IntegerField(default=0)
    total_sales = models.IntegerField(default=0)
    in_stock = models.IntegerField(default=0)
    category = models.ForeignKey(Category, related_name="product_category", on_delete=models.SET_NULL, null=True, blank=True)
    sub_category = models.ForeignKey(SubCategory, related_name="product_sub_category", on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.name

    class Meta:
        db_table = 'products'
        verbose_name = 'Products Table'
        verbose_name_plural = 'Products Table'


#Address Model
class Address(models.Model):
    state_choices = [
        ('AP', 'Andhra Pradesh'),
        ('AR', 'Arunachal Pradesh'),
        ('AS', 'Assam'),
        ('BR', 'Bihar'),
        ('CG', 'Chhattisgarh'),
        ('GA', 'Goa'),
        ('GJ', 'Gujarat'),
        ('HR', 'Haryana'),
        ('HP', 'Himachal Pradesh'),
        ('JH', 'Jharkhand'),
        ('KA', 'Karnataka'),
        ('KL', 'Kerala'),
        ('MP', 'Madhya Pradesh'),
        ('MH', 'Maharashtra'),
        ('MN', 'Manipur'),
        ('ML', 'Meghalaya'),
        ('MZ', 'Mizoram'),
        ('NL', 'Nagaland'),
        ('OD', 'Odisha'),
        ('PB', 'Punjab'),
        ('RJ', 'Rajasthan'),
        ('SK', 'Sikkim'),
        ('TN', 'Tamil Nadu'),
        ('TS', 'Telangana'),
        ('TR', 'Tripura'),
        ('UP', 'Uttar Pradesh'),
        ('UK', 'Uttarakhand'),
        ('WB', 'West Bengal'),
        ('AN', 'Andaman and Nicobar Islands'),
        ('CH', 'Chandigarh'),
        ('DN', 'Dadra and Nagar Haveli and Daman and Diu'),
        ('DL', 'Delhi'),
        ('JK', 'Jammu and Kashmir'),
        ('LA', 'Ladakh'),
        ('LD', 'Lakshadweep'),
        ('PY', 'Puducherry'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_address")
    full_name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    flat_house_apartment_no = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    pincode = models.CharField(max_length=15)
    state = models.CharField(max_length=2, choices=state_choices)

    def __str__(self):
        return self.full_name
    
    
    class Meta:
        db_table = 'address'
        verbose_name = 'Address Table'
        verbose_name_plural = 'Address Table'

# For orders
class OrderDetail(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_order")
    customer_email = models.EmailField()
    product = models.ForeignKey(Products, on_delete=models.CASCADE)
    amount = models.IntegerField()
    stripe_payment_intent = models.CharField(max_length=200, null=True, blank=True)
    no_of_items = models.PositiveIntegerField(null=True, blank=True)
    has_paid = models.BooleanField(default=False)
    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.stripe_payment_intent

    class Meta:
        db_table = 'order_detail'
        verbose_name = 'Order Details Table'
        verbose_name_plural = 'Order Details Table'

# Store cart data
class StoreCartItemsModel(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Products, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'store_cart_item'
        verbose_name = 'Cart Table'
        verbose_name_plural = 'Cart Table'




