#!/usr/bin/env python
"""Test payment processing"""

import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.utils import timezone
from datetime import timedelta
from healthapp.models import User, Subscription, AccessLog

print("\n" + "="*60)
print("PAYMENT SYSTEM TEST")
print("="*60 + "\n")

# Check users and subscriptions
users = User.objects.all()
print(f"1. Users: {users.count()}")
for user in users:
    try:
        sub = user.subscription
        status = f"✅ {sub.tier} - Active: {sub.is_active}"
    except:
        status = "❌ No subscription"
    print(f"   └─ {user.email}: {status}")

print("\n2. Testing Payment Logic...\n")

# Get first user
user = users.first()
if not user:
    print("No users found!")
    sys.exit(1)

# Test creating/updating subscription
try:
    sub, created = Subscription.objects.get_or_create(user=user)
    
    # Simulate payment
    tier = 'monthly'
    sub.tier = tier
    sub.payment_status = 'completed'
    sub.is_active = True
    sub.last_payment_date = timezone.now()
    sub.end_date = timezone.now() + timedelta(days=30)
    sub.razorpay_payment_id = 'TEST_DEMO_12345'
    sub.razorpay_order_id = f'ORDER_{user.id}'
    sub.save()
    
    print(f"✅ Payment processed for {user.email}")
    print(f"   └─ Tier: {sub.tier}")
    print(f"   └─ Status: {sub.payment_status}")
    print(f"   └─ Active: {sub.is_active}")
    print(f"   └─ End Date: {sub.end_date.strftime('%Y-%m-%d')}")
    print(f"   └─ Payment ID: {sub.razorpay_payment_id}")
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("TEST COMPLETE")
print("="*60 + "\n")
