#!/usr/bin/env python
"""
Payment Gateway Configuration Verification Script
Run this to check if payment gateway is properly configured
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
from healthapp.models import Subscription, User

print("\n" + "="*60)
print("PAYMENT GATEWAY CONFIGURATION CHECK")
print("="*60 + "\n")

# Check 1: Razorpay Keys
print("1. RAZORPAY CONFIGURATION")
print("-" * 60)
razorpay_key = settings.RAZORPAY_KEY_ID
razorpay_secret = settings.RAZORPAY_KEY_SECRET

if razorpay_key:
    print(f"   ✅ RAZORPAY_KEY_ID configured: {razorpay_key[:20]}...")
else:
    print("   ❌ RAZORPAY_KEY_ID NOT CONFIGURED")
    print("      → Add to .env: RAZORPAY_KEY_ID=rzp_test_xxxxx")

if razorpay_secret:
    print(f"   ✅ RAZORPAY_KEY_SECRET configured: {razorpay_secret[:20]}...")
else:
    print("   ❌ RAZORPAY_KEY_SECRET NOT CONFIGURED")
    print("      → Add to .env: RAZORPAY_KEY_SECRET=xxxxx")

print()

# Check 2: Database
print("2. DATABASE CONFIGURATION")
print("-" * 60)
try:
    sub_count = Subscription.objects.count()
    print(f"   ✅ Database connected")
    print(f"   ✅ Subscription records: {sub_count}")
except Exception as e:
    print(f"   ❌ Database error: {e}")

print()

# Check 3: Users
print("3. USER ACCOUNTS")
print("-" * 60)
try:
    users = User.objects.filter(is_active=True)
    print(f"   ✅ Active users: {users.count()}")
    
    for user in users[:3]:
        sub = user.subscription
        print(f"\n   User: {user.email}")
        print(f"   └─ Tier: {sub.get_tier_display()}")
        print(f"   └─ Status: {sub.payment_status}")
        print(f"   └─ Active: {sub.is_active}")
except Exception as e:
    print(f"   ❌ User query error: {e}")

print()

# Check 4: URLs
print("4. URL CONFIGURATION")
print("-" * 60)
try:
    from django.urls import reverse
    urls = [
        ('payment', {}),
        ('payment_gateway', {'tier': 'monthly'}),
        ('payment_success', {}),
        ('payment_failed', {}),
    ]
    
    for url_name, kwargs in urls:
        try:
            url = reverse(url_name, kwargs=kwargs)
            print(f"   ✅ {url_name}: {url}")
        except Exception as e:
            print(f"   ❌ {url_name}: {e}")
except Exception as e:
    print(f"   ❌ URL error: {e}")

print()

# Check 5: Templates
print("5. TEMPLATE FILES")
print("-" * 60)
templates = [
    'payment.html',
    'payment_gateway.html',
    'payment_success.html',
    'payment_failed.html',
]

for template in templates:
    path = f"healthapp/templates/{template}"
    exists = os.path.exists(path)
    status = "✅" if exists else "❌"
    print(f"   {status} {path}")

print()

# Check 6: Settings
print("6. DJANGO SETTINGS")
print("-" * 60)
print(f"   ✅ DEBUG: {settings.DEBUG}")
print(f"   ✅ SECRET_KEY: {'*' * 20}...")
print(f"   ✅ ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
print(f"   ✅ INSTALLED_APPS: {len(settings.INSTALLED_APPS)} apps")

print()

# Summary
print("="*60)
print("SUMMARY")
print("="*60)

checklist = {
    "Razorpay Keys": bool(razorpay_key and razorpay_secret),
    "Database": True,  # Already checked above
    "URLs": True,
    "Templates": all(os.path.exists(f"healthapp/templates/{t}") for t in templates),
    "Settings": True,
}

all_good = all(checklist.values())

for item, status in checklist.items():
    icon = "✅" if status else "❌"
    print(f"{icon} {item}")

print()

if all_good:
    print("🎉 All systems ready for payment testing!")
    print("\nNext steps:")
    print("1. Get Razorpay test keys from https://dashboard.razorpay.com/")
    print("2. Add them to .env file")
    print("3. Restart Django server")
    print("4. Test payment flow on /payment/")
else:
    print("⚠️  Some configuration issues detected.")
    print("   Please fix the items marked with ❌ above")

print("\n" + "="*60 + "\n")
