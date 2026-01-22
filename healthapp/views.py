"""
Django Views for Health Application
Handles questionnaire, AI integration, dashboard, and payment logic
"""

import json
import logging
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods, require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db import transaction
from django.conf import settings

from .models import (
    User, HealthProfile, Questionnaire, AIResponse, 
    Subscription, AccessLog
)
from .services import GeminiHealthAdvisor
from .forms import QuestionnaireForm, HealthProfileForm  # Will create these

logger = logging.getLogger(__name__)


# ==================== Authentication Views ====================

@require_http_methods(["GET", "POST"])
def register(request):
    """User registration view"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        if User.objects.filter(email=email).exists():
            return render(request, 'register.html', {'error': 'Email already exists'})
        
        user = User.objects.create_user(
            email=email,
            username=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        
        # Create subscription record (free tier by default)
        Subscription.objects.create(user=user, tier='free')
        
        # Log access
        AccessLog.objects.create(
            user=user,
            access_type='login',
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        # Log user in
        login(request, user)
        return redirect('health_profile')
    
    return render(request, 'register.html')


@require_http_methods(["GET", "POST"])
def login_view(request):
    """User login view"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            login(request, user)
            
            # Log access
            AccessLog.objects.create(
                user=user,
                access_type='login',
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    
    return render(request, 'login.html')


@login_required
def logout_view(request):
    """User logout"""
    logout(request)
    return redirect('login')


# ==================== Questionnaire & Health Profile ====================

@login_required
@require_http_methods(["GET", "POST"])
def health_profile(request):
    """Create or update health profile"""
    try:
        health_profile = request.user.health_profile
        is_edit = True
    except HealthProfile.DoesNotExist:
        health_profile = None
        is_edit = False
    
    if request.method == 'POST':
        form = HealthProfileForm(request.POST, instance=health_profile)
        if form.is_valid():
            health_profile = form.save(commit=False)
            health_profile.user = request.user
            health_profile.save()
            return redirect('questionnaire')
    else:
        form = HealthProfileForm(instance=health_profile)
    
    return render(request, 'health_profile.html', {
        'form': form,
        'is_edit': is_edit
    })


@login_required
@require_http_methods(["GET", "POST"])
def questionnaire(request):
    """Multi-step questionnaire form"""
    
    # Check if user has health profile
    if not hasattr(request.user, 'health_profile'):
        return redirect('health_profile')
    
    # Log questionnaire start
    AccessLog.objects.create(
        user=request.user,
        access_type='questionnaire_start',
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )
    
    if request.method == 'POST':
        form = QuestionnaireForm(request.POST)
        if form.is_valid():
            questionnaire = form.save(commit=False)
            questionnaire.health_profile = request.user.health_profile
            questionnaire.save()
            
            # Log questionnaire completion
            AccessLog.objects.create(
                user=request.user,
                access_type='questionnaire_complete',
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            # Generate AI response
            return redirect('generating_report', questionnaire_id=questionnaire.id)
    else:
        form = QuestionnaireForm()
    
    return render(request, 'questionnaire.html', {'form': form})


# ==================== AI Report Generation ====================

@login_required
def generating_report(request, questionnaire_id):
    """Loading page while generating AI report"""
    questionnaire = get_object_or_404(
        Questionnaire,
        id=questionnaire_id,
        health_profile__user=request.user
    )
    
    return render(request, 'generating_report.html', {
        'questionnaire_id': questionnaire_id
    })


@login_required
@require_http_methods(["POST"])
@transaction.atomic
def generate_ai_report(request):
    """
    API endpoint to generate AI report using Gemini
    Called asynchronously from frontend
    """
    questionnaire_id = request.POST.get('questionnaire_id')
    
    try:
        questionnaire = get_object_or_404(
            Questionnaire,
            id=questionnaire_id,
            health_profile__user=request.user
        )
        
        # Check if report already exists
        if hasattr(questionnaire, 'ai_response'):
            return JsonResponse({
                'success': True,
                'report_id': str(questionnaire.ai_response.id)
            })
        
        # Prepare data for Gemini
        health_profile = questionnaire.health_profile
        
        health_data = {
            'condition_type': health_profile.condition_type,
            'heart_stage': health_profile.heart_stage,
            'heart_subtype': health_profile.heart_subtype,
            'cancer_type': health_profile.cancer_type,
            'cancer_stage': health_profile.cancer_stage,
            'current_symptoms': health_profile.current_symptoms,
            'medication_list': health_profile.medication_list,
            'allergies': health_profile.allergies,
            'age': health_profile.age,
            'bmi': health_profile.bmi,
        }
        
        questionnaire_data = {
            'vegetarian': questionnaire.vegetarian,
            'allergic_foods': questionnaire.allergic_foods,
            'disliked_foods': questionnaire.disliked_foods,
            'exercise_frequency': questionnaire.exercise_frequency,
            'sleep_hours': questionnaire.sleep_hours,
            'stress_level': questionnaire.stress_level,
            'digestive_issues': questionnaire.digestive_issues,
            'sleep_quality': questionnaire.sleep_quality,
            'medication_side_effects': questionnaire.medication_side_effects,
        }
        
        # Call Gemini API
        advisor = GeminiHealthAdvisor()
        ai_response_data = advisor.generate_health_report(health_data, questionnaire_data)
        
        # Generate HTML versions
        diet_html = advisor.generate_diet_chart_html(ai_response_data.get('diet_chart', {}))
        exercise_html = advisor.generate_exercise_html(ai_response_data.get('exercise_schedule', {}))
        precautions_html = advisor.generate_precautions_html(ai_response_data.get('medical_precautions', {}))
        
        # Save to database
        ai_response = AIResponse.objects.create(
            questionnaire=questionnaire,
            diet_chart=ai_response_data.get('diet_chart', {}),
            exercise_schedule=ai_response_data.get('exercise_schedule', {}),
            medical_precautions=ai_response_data.get('medical_precautions', {}),
            diet_chart_html=diet_html,
            exercise_schedule_html=exercise_html,
            medical_precautions_html=precautions_html,
            ai_model='gemini-pro',
            confidence_score=0.95  # Default confidence
        )
        
        logger.info(f"Successfully generated AI report for questionnaire {questionnaire_id}")
        
        return JsonResponse({
            'success': True,
            'report_id': str(ai_response.id)
        })
    
    except Exception as e:
        logger.error(f"Error generating AI report: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Failed to generate report. Please try again.'
        }, status=500)


# ==================== Dashboard & Reports ====================

@login_required
def dashboard(request):
    """User dashboard with reports and subscription status"""
    
    # Log dashboard access
    AccessLog.objects.create(
        user=request.user,
        access_type='dashboard_view',
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )
    
    # Check subscription status and free trial
    subscription = request.user.subscription
    is_free_trial_available = subscription.is_free_trial_available
    is_subscribed = subscription.tier != 'free' or is_free_trial_available
    
    # If on free trial but expired, redirect to payment
    if not is_free_trial_available and subscription.tier == 'free':
        return redirect('payment')
    
    # Get user's latest questionnaires and reports
    questionnaires = request.user.health_profile.questionnaires.all() if hasattr(request.user, 'health_profile') else []
    
    # Get AI responses
    ai_responses = AIResponse.objects.filter(
        questionnaire__health_profile__user=request.user
    ).order_by('-created_at')
    
    context = {
        'subscription': subscription,
        'is_free_trial_available': is_free_trial_available,
        'is_subscribed': is_subscribed,
        'questionnaires': questionnaires,
        'ai_responses': ai_responses,
        'days_remaining': subscription.days_remaining,
    }
    
    return render(request, 'dashboard.html', context)


@login_required
def report_detail(request, report_id):
    """View detailed AI-generated report"""
    
    # Log report view
    AccessLog.objects.create(
        user=request.user,
        access_type='report_view',
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )
    
    ai_response = get_object_or_404(
        AIResponse,
        id=report_id,
        questionnaire__health_profile__user=request.user
    )
    
    # Check subscription access
    subscription = request.user.subscription
    if not subscription.is_free_trial_available and subscription.tier == 'free':
        return redirect('payment')
    
    context = {
        'report': ai_response,
        'health_profile': ai_response.questionnaire.health_profile,
        'created_date': ai_response.created_at,
    }
    
    return render(request, 'report_detail.html', context)


@login_required
def download_report(request, report_id):
    """Download report as PDF"""
    ai_response = get_object_or_404(
        AIResponse,
        id=report_id,
        questionnaire__health_profile__user=request.user
    )
    
    # Check subscription access
    subscription = request.user.subscription
    if not subscription.is_free_trial_available and subscription.tier == 'free':
        return JsonResponse({'error': 'Subscription required'}, status=403)
    
    # Here you would generate a PDF
    # For now, return as JSON
    response_data = {
        'diet_chart': ai_response.diet_chart,
        'exercise_schedule': ai_response.exercise_schedule,
        'medical_precautions': ai_response.medical_precautions,
        'generated_at': ai_response.created_at.isoformat(),
    }
    
    return JsonResponse(response_data)


# ==================== Payment & Subscription ====================

@login_required
@require_http_methods(["GET", "POST"])
@login_required
@require_http_methods(["GET", "POST"])
def payment(request):
    """Payment page for subscription tiers"""
    
    # Log payment attempt
    if request.method == 'POST':
        AccessLog.objects.create(
            user=request.user,
            access_type='payment_attempt',
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
    
    subscription = request.user.subscription
    
    if request.method == 'POST':
        tier = request.POST.get('tier')
        
        if tier not in ['daily', 'monthly', 'yearly']:
            return render(request, 'payment.html', {
                'error': 'Invalid tier selected',
                'subscription': subscription
            })
        
        # Redirect to payment gateway
        return redirect('payment_gateway', tier=tier)
    
    context = {
        'subscription': subscription,
        'tiers': [
            {'name': 'Daily', 'key': 'daily', 'price': '₹5', 'duration': '1 Day'},
            {'name': 'Monthly', 'key': 'monthly', 'price': '₹100', 'duration': '30 Days'},
            {'name': 'Yearly', 'key': 'yearly', 'price': '₹1000', 'duration': '365 Days'},
        ]
    }
    
    return render(request, 'payment.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def payment_gateway(request, tier):
    """Payment gateway - works with or without Razorpay keys"""
    
    try:
        subscription = request.user.subscription
    except:
        # Create subscription if it doesn't exist
        subscription, created = Subscription.objects.get_or_create(user=request.user)
    
    # Define pricing
    pricing = {
        'daily': {'amount': 500, 'duration_days': 1, 'display': '₹5'},
        'monthly': {'amount': 10000, 'duration_days': 30, 'display': '₹100'},
        'yearly': {'amount': 100000, 'duration_days': 365, 'display': '₹1000'},
    }
    
    if tier not in pricing:
        return redirect('payment')
    
    tier_info = pricing[tier]
    
    if request.method == 'POST':
        # Check if this is a demo payment or real Razorpay payment
        payment_id = request.POST.get('razorpay_payment_id')
        demo_payment = request.POST.get('demo_payment')
        
        # Accept both demo and real payments
        if payment_id or demo_payment:
            try:
                # Update subscription
                subscription.tier = tier
                subscription.last_payment_date = timezone.now()
                subscription.payment_status = 'completed'
                subscription.razorpay_payment_id = payment_id or f"DEMO_{int(timezone.now().timestamp())}"
                subscription.razorpay_order_id = request.POST.get('razorpay_order_id') or f"ORDER_{request.user.id}_{int(timezone.now().timestamp())}"
                subscription.is_active = True
                subscription.end_date = timezone.now() + timedelta(days=tier_info['duration_days'])
                subscription.save()
                
                # Log access
                AccessLog.objects.create(
                    user=request.user,
                    access_type='payment_success',
                    ip_address=get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')
                )
                
                payment_method = "Demo" if demo_payment else "Razorpay"
                logger.info(f"✅ Payment successful ({payment_method}) for user {request.user.email} - Tier: {tier}")
                return redirect('payment_success')
            except Exception as e:
                logger.error(f"❌ Error processing payment: {str(e)}", exc_info=True)
                return redirect('payment_failed')
        else:
            logger.warning(f"❌ Payment data missing for user {request.user.email}")
            return redirect('payment_failed')
    
    # Check if Razorpay is configured
    has_razorpay = bool(settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_SECRET and 
                       settings.RAZORPAY_KEY_ID != 'your-razorpay-key-id' and
                       settings.RAZORPAY_KEY_SECRET != 'your-razorpay-secret-key')
    
    context = {
        'tier': tier,
        'amount': tier_info['amount'],
        'amount_display': tier_info['display'],
        'razorpay_key': settings.RAZORPAY_KEY_ID,
        'user_email': request.user.email,
        'user_phone': request.user.phone_number or '+91 9876543210',
        'order_id': f"ORDER_{request.user.id}_{int(timezone.now().timestamp())}",
        'has_razorpay': has_razorpay,  # Pass flag to template
    }
    
    return render(request, 'payment_gateway.html', context)


@login_required
def payment_success(request):
    """Payment success page"""
    return render(request, 'payment_success.html')


@login_required
def payment_failed(request):
    """Payment failed page"""
    return render(request, 'payment_failed.html')


# ==================== Helper Functions ====================

def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


# ==================== API Endpoints ====================

@login_required
@require_http_methods(["GET"])
def api_check_free_trial(request):
    """Check if user has free trial remaining"""
    subscription = request.user.subscription
    return JsonResponse({
        'is_trial_available': subscription.is_free_trial_available,
        'time_remaining': (subscription.start_date + timedelta(days=1) - timezone.now()).total_seconds() if subscription.is_free_trial_available else 0,
    })


@login_required
@require_http_methods(["GET"])
def api_subscription_status(request):
    """Get subscription status"""
    subscription = request.user.subscription
    return JsonResponse({
        'tier': subscription.tier,
        'is_active': subscription.is_active,
        'is_expired': subscription.is_expired,
        'end_date': subscription.end_date.isoformat() if subscription.end_date else None,
        'days_remaining': subscription.days_remaining,
        'is_free_trial_available': subscription.is_free_trial_available,
    })
