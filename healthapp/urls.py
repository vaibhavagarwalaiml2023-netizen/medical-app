"""
URL Configuration for Health Application
"""

from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Health Profile & Questionnaire
    path('health-profile/', views.health_profile, name='health_profile'),
    path('questionnaire/', views.questionnaire, name='questionnaire'),
    
    # AI Report Generation
    path('generating-report/<uuid:questionnaire_id>/', views.generating_report, name='generating_report'),
    path('api/generate-report/', views.generate_ai_report, name='generate_ai_report'),
    
    # Dashboard & Reports
    path('dashboard/', views.dashboard, name='dashboard'),
    path('report/<uuid:report_id>/', views.report_detail, name='report_detail'),
    path('report/<uuid:report_id>/download/', views.download_report, name='download_report'),
    
    # Payment & Subscription
    path('payment/', views.payment, name='payment'),
    path('payment/gateway/<str:tier>/', views.payment_gateway, name='payment_gateway'),
    path('payment/success/', views.payment_success, name='payment_success'),
    path('payment/failed/', views.payment_failed, name='payment_failed'),
    
    # API Endpoints
    path('api/check-free-trial/', views.api_check_free_trial, name='api_check_free_trial'),
    path('api/subscription-status/', views.api_subscription_status, name='api_subscription_status'),
]
