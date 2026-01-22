"""
Django Admin Configuration for Health Application
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import (
    User, HealthProfile, Questionnaire, AIResponse, 
    Subscription, AccessLog
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'first_name', 'last_name', 'date_joined', 'is_active')
    list_filter = ('is_active', 'date_joined')
    search_fields = ('email', 'first_name', 'last_name')
    readonly_fields = ('date_joined', 'last_login', 'id')
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('id', 'email', 'first_name', 'last_name', 'phone_number')
        }),
        ('Medical Profile', {
            'fields': ('date_of_birth', 'profile_picture')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Important Dates', {
            'fields': ('date_joined', 'last_login')
        }),
    )


@admin.register(HealthProfile)
class HealthProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'condition_type', 'get_stage', 'age', 'bmi', 'created_at')
    list_filter = ('condition_type', 'created_at')
    search_fields = ('user__email', 'current_symptoms')
    readonly_fields = ('id', 'created_at', 'updated_at', 'age', 'bmi')
    
    fieldsets = (
        ('Patient Information', {
            'fields': ('id', 'user')
        }),
        ('Condition Details', {
            'fields': ('condition_type', 'heart_stage', 'heart_subtype', 
                      'cancer_type', 'cancer_stage', 'current_symptoms')
        }),
        ('Medical Information', {
            'fields': ('medication_list', 'allergies', 'blood_pressure')
        }),
        ('Physical Metrics', {
            'fields': ('weight_kg', 'height_cm', 'age', 'bmi')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_stage(self, obj):
        if obj.condition_type == 'heart':
            return obj.heart_stage or 'N/A'
        else:
            return obj.cancer_stage or 'N/A'
    get_stage.short_description = 'Condition Stage'


@admin.register(Questionnaire)
class QuestionnaireAdmin(admin.ModelAdmin):
    list_display = ('id', 'health_profile', 'exercise_frequency', 'sleep_quality', 'created_at')
    list_filter = ('exercise_frequency', 'sleep_quality', 'created_at')
    search_fields = ('health_profile__user__email',)
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Questionnaire', {
            'fields': ('id', 'health_profile')
        }),
        ('Dietary Information', {
            'fields': ('vegetarian', 'allergic_foods', 'disliked_foods')
        }),
        ('Lifestyle', {
            'fields': ('exercise_frequency', 'sleep_hours', 'sleep_quality', 'stress_level')
        }),
        ('Health Details', {
            'fields': ('digestive_issues', 'medication_side_effects')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AIResponse)
class AIResponseAdmin(admin.ModelAdmin):
    list_display = ('id', 'questionnaire', 'ai_model', 'confidence_score', 'created_at')
    list_filter = ('ai_model', 'created_at')
    search_fields = ('questionnaire__health_profile__user__email',)
    readonly_fields = ('id', 'created_at')
    
    fieldsets = (
        ('Response Information', {
            'fields': ('id', 'questionnaire', 'ai_model', 'confidence_score')
        }),
        ('Diet Chart', {
            'fields': ('diet_chart',),
            'classes': ('collapse',)
        }),
        ('Exercise Schedule', {
            'fields': ('exercise_schedule',),
            'classes': ('collapse',)
        }),
        ('Medical Precautions', {
            'fields': ('medical_precautions',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'tier', 'is_active', 'payment_status', 'get_status_color', 'end_date')
    list_filter = ('tier', 'is_active', 'payment_status', 'start_date')
    search_fields = ('user__email',)
    readonly_fields = ('id', 'start_date', 'razorpay_order_id', 'razorpay_payment_id')
    
    fieldsets = (
        ('Subscription Details', {
            'fields': ('id', 'user', 'tier', 'is_active')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Payment Information', {
            'fields': ('payment_status', 'last_payment_date', 'payment_method',
                      'razorpay_order_id', 'razorpay_payment_id')
        }),
        ('Renewal Settings', {
            'fields': ('auto_renew',)
        }),
    )
    
    def get_status_color(self, obj):
        color = '#28a745' if obj.is_active else '#dc3545'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            'Active' if obj.is_active else 'Inactive'
        )
    get_status_color.short_description = 'Status'


@admin.register(AccessLog)
class AccessLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'access_type', 'ip_address', 'timestamp')
    list_filter = ('access_type', 'timestamp')
    search_fields = ('user__email', 'ip_address')
    readonly_fields = ('id', 'timestamp')
    
    fieldsets = (
        ('Access Information', {
            'fields': ('id', 'user', 'access_type', 'timestamp')
        }),
        ('Request Details', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
