"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from store.admin import admin_site  # Import custom admin

urlpatterns = [
    path('admin/', admin_site.urls),  # استخدم admin_site بدلاً من admin.site
    path('', include('store.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Customize admin site
admin_site.site_header = 'لوحة تحكم متجر Trizo'
admin_site.site_title = 'إدارة Trizo'
admin_site.index_title = 'مرحباً بك في لوحة التحكم'
"""
"""
URL configuration for trizo_project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from store.admin import trizo_admin_site


urlpatterns = [
    path('admin/', trizo_admin_site.urls),
    path('', include('store.urls')),
    path('panel/', include('trizopanel.urls')),  # Add this
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

