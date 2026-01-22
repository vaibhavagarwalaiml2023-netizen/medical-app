from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import timedelta
import uuid

class User(AbstractUser):
    """Extended User model with health profile data"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    
    class Meta:
        db_table = 'auth_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.first_name} {self.last_name}" if self.first_name else self.email


class HealthProfile(models.Model):
    """Patient's health and medical information"""
    CONDITION_CHOICES = [
        ('heart', 'Heart Disease'),
        ('cancer', 'Cancer'),
    ]
    
    HEART_STAGES = [
        ('stage1', 'Stage 1 - No Symptoms'),
        ('stage2', 'Stage 2 - Mild Symptoms'),
        ('stage3', 'Stage 3 - Moderate Symptoms'),
        ('stage4', 'Stage 4 - Severe Symptoms'),
    ]
    
    CANCER_STAGES = [
        ('stage0', 'Stage 0 - In Situ'),
        ('stage1', 'Stage 1 - Early'),
        ('stage2', 'Stage 2 - Localized'),
        ('stage3', 'Stage 3 - Advanced'),
        ('stage4', 'Stage 4 - Metastatic'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='health_profile')
    condition_type = models.CharField(max_length=10, choices=CONDITION_CHOICES)
    
    # Heart-specific fields
    heart_stage = models.CharField(max_length=20, choices=HEART_STAGES, null=True, blank=True)
    heart_subtype = models.CharField(max_length=100, null=True, blank=True, 
                                     help_text="e.g., Coronary Artery Disease, Heart Failure")
    
    # Cancer-specific fields
    cancer_type = models.CharField(max_length=100, null=True, blank=True, 
                                   help_text="e.g., Breast, Lung, Colon")
    cancer_stage = models.CharField(max_length=20, choices=CANCER_STAGES, null=True, blank=True)
    
    # Common fields
    current_symptoms = models.TextField(help_text="Describe current symptoms")
    medication_list = models.TextField(blank=True, null=True, help_text="Current medications")
    blood_pressure = models.CharField(max_length=20, blank=True, null=True, 
                                     help_text="e.g., 120/80")
    weight_kg = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0)])
    height_cm = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0)])
    
    allergies = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'health_profile'
        verbose_name = 'Health Profile'
        verbose_name_plural = 'Health Profiles'

    def __str__(self):
        return f"{self.user.email} - {self.condition_type}"

    @property
    def age(self):
        if self.user.date_of_birth:
            return (timezone.now().date() - self.user.date_of_birth).days // 365
        return None

    @property
    def bmi(self):
        if self.weight_kg and self.height_cm:
            height_m = self.height_cm / 100
            return round(self.weight_kg / (height_m ** 2), 2)
        return None


class Questionnaire(models.Model):
    """Patient's questionnaire responses for AI analysis"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    health_profile = models.ForeignKey(HealthProfile, on_delete=models.CASCADE, 
                                       related_name='questionnaires')
    
    # Dietary habits
    vegetarian = models.BooleanField(default=False)
    allergic_foods = models.TextField(blank=True, null=True)
    disliked_foods = models.TextField(blank=True, null=True)
    
    # Lifestyle
    exercise_frequency = models.CharField(max_length=20, choices=[
        ('never', 'Never'),
        ('rarely', 'Rarely (1-2 times/week)'),
        ('moderate', 'Moderate (3-4 times/week)'),
        ('frequent', 'Frequent (5-6 times/week)'),
        ('daily', 'Daily'),
    ])
    sleep_hours = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(24)])
    stress_level = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    
    # Additional health questions
    digestive_issues = models.TextField(blank=True, null=True)
    sleep_quality = models.CharField(max_length=20, choices=[
        ('poor', 'Poor'),
        ('fair', 'Fair'),
        ('good', 'Good'),
        ('excellent', 'Excellent'),
    ])
    medication_side_effects = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'questionnaire'
        verbose_name = 'Questionnaire'
        verbose_name_plural = 'Questionnaires'
        ordering = ['-created_at']

    def __str__(self):
        return f"Questionnaire - {self.health_profile.user.email} - {self.created_at.strftime('%Y-%m-%d')}"


class AIResponse(models.Model):
    """Stores AI-generated health reports"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    questionnaire = models.OneToOneField(Questionnaire, on_delete=models.CASCADE, 
                                         related_name='ai_response')
    
    # AI Response Data (stored as JSON)
    diet_chart = models.JSONField(help_text="Structured diet plan from AI")
    exercise_schedule = models.JSONField(help_text="Exercise recommendations")
    medical_precautions = models.JSONField(help_text="Medical guidelines and precautions")
    
    # HTML versions for easy display
    diet_chart_html = models.TextField(blank=True, null=True)
    exercise_schedule_html = models.TextField(blank=True, null=True)
    medical_precautions_html = models.TextField(blank=True, null=True)
    
    # Metadata
    ai_model = models.CharField(max_length=50, default='gemini-pro')
    confidence_score = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ai_response'
        verbose_name = 'AI Response'
        verbose_name_plural = 'AI Responses'
        ordering = ['-created_at']

    def __str__(self):
        return f"AI Report - {self.questionnaire.health_profile.user.email}"


class Subscription(models.Model):
    """Payment and subscription management"""
    TIER_CHOICES = [
        ('free', 'Free (1 day)'),
        ('daily', '₹5/Day'),
        ('monthly', '₹100/Month'),
        ('yearly', '₹1000/Year'),
    ]
    
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='subscription')
    tier = models.CharField(max_length=20, choices=TIER_CHOICES, default='free')
    
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    # Payment tracking
    last_payment_date = models.DateTimeField(null=True, blank=True)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    razorpay_order_id = models.CharField(max_length=100, unique=True, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, unique=True, blank=True, null=True)
    
    # Auto-renewal
    auto_renew = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'subscription'
        verbose_name = 'Subscription'
        verbose_name_plural = 'Subscriptions'

    def __str__(self):
        return f"{self.user.email} - {self.tier}"

    @property
    def is_expired(self):
        if self.end_date:
            return timezone.now() > self.end_date
        return False

    @property
    def is_free_trial_available(self):
        """Check if user is still within 1-day free trial"""
        time_since_creation = timezone.now() - self.start_date
        return time_since_creation < timedelta(days=1) and self.tier == 'free'

    @property
    def days_remaining(self):
        if self.end_date:
            remaining = (self.end_date - timezone.now()).days
            return max(0, remaining)
        return None

    def get_renewal_date(self):
        """Calculate next renewal date based on tier"""
        from datetime import timedelta
        
        if self.tier == 'daily':
            return self.start_date + timedelta(days=1)
        elif self.tier == 'monthly':
            return self.start_date + timedelta(days=30)
        elif self.tier == 'yearly':
            return self.start_date + timedelta(days=365)
        return None


class AccessLog(models.Model):
    """Track user access for audit and analytics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='access_logs')
    access_type = models.CharField(max_length=50, choices=[
        ('login', 'Login'),
        ('questionnaire_start', 'Questionnaire Started'),
        ('questionnaire_complete', 'Questionnaire Completed'),
        ('dashboard_view', 'Dashboard View'),
        ('report_view', 'Report View'),
        ('payment_attempt', 'Payment Attempt'),
    ])
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'access_log'
        verbose_name = 'Access Log'
        verbose_name_plural = 'Access Logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', '-timestamp']),
            models.Index(fields=['access_type', '-timestamp']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.access_type} - {self.timestamp}"
