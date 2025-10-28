"""
URL configuration for exam_system project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

# Admin site customization
admin.site.site_header = "Online Examination System Admin"
admin.site.site_title = "Exam System Admin"
admin.site.index_title = "Welcome to Exam System Administration"

urlpatterns = [
    # Admin URLs
    path('admin/', admin.site.urls),
    
    # Main app URLs
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('faq/', views.faq, name='faq'),
    path('help/', views.help_center, name='help'),
    path('privacy/', views.privacy_policy, name='privacy_policy'),
    path('terms/', views.terms_of_service, name='terms_of_service'),
    
    # App URLs
    path('accounts/', include('accounts.urls')),
    path('exams/', include('exams.urls')),
    path('student/', include('student.urls')),
    path('teacher/', include('teacher.urls')),
    path('results/', include('results.urls')),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
