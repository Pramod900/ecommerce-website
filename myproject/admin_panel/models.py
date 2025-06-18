from django.db import models
from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    is_verified = models.BooleanField(default=False)
    phone = models.CharField(max_length=20, blank=True)

    class Meta:
        permissions = [
            ('view_dashboard', 'Can view admin dashboard'),
            ('manage_users', 'Can manage users'),
            ('manage_products', 'Can manage products'),
            ('manage_orders', 'Can manage orders'),
        ]

class AdminRole(models.Model):
    name = models.CharField(max_length=100, unique=True)
    group = models.OneToOneField(Group, on_delete=models.CASCADE)
    description = models.TextField(blank=True)
    dashboard_access = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class RoleTypes:
        SUPER_ADMIN = 'Super Admin'
        CONTENT_MANAGER = 'Content Manager'
        SALES_ADMIN = 'Sales Admin'

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.group_id:
            group = Group.objects.create(name=self.name)
            self.group = group

        super().save(*args, **kwargs)

class AdminLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username if self.user else 'System'} - {self.action}"