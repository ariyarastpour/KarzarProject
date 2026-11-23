from django.urls import path
from . import views

urlpatterns = [
    path('', views.LandingView.as_view(), name='landing'),
    path('verify/', views.VerifyView.as_view(), name='verify'),
    path('verify-otp/', views.VerifyOTPView.as_view(), name='verify_otp'),
    path('sign/', views.SignView.as_view(), name='sign'),
]