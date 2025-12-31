from django.urls import path
from . import views

urlpatterns = [
    # Register user and send OTP
    path('register/', views.register, name='register'),

    # Verify OTP
    path('verify-otp/', views.verify_otp, name='verify_otp'),

    # Login (only if OTP verified)
    path('login/', views.login, name='login'),
    
    path('logout/', views.logout_view, name='logout'),

    # Get user profile (protected)
    path('profile/', views.profile, name='profile'),
]
