from django.contrib import admin
from django.urls import path
from authentication import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('forgot-password/', views.forgot_password_view, name='password_reset'),
    path('email-sent/', views.email_sent_view, name='password_reset_done'),
    
    # Shortened from 'reset-password/' to 'rp/' to prevent text-wrapping bugs
    path('rp/<str:token>/', views.reset_password_view, name='password_reset_confirm'),
    
    path('success/', views.success_view, name='password_reset_complete'),
]