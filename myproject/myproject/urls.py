# from django.contrib import admin
from django.urls import path,include, re_path, reverse_lazy
from django.views.generic.base import RedirectView

urlpatterns = [
    path('admin/', include('admin_panel.urls')),
    path('', include('user.urls')),
    re_path(r'^.*$', RedirectView.as_view(url=reverse_lazy('user:index'), permanent=True)),
]
