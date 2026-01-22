# Payment Gateway Setup Guide

## Overview

The Health Companion application includes Razorpay payment integration for subscription tier management. This guide explains how to set up and test the payment gateway.

---

## Prerequisites

✅ Application is running
✅ User is registered and logged in
✅ Virtual environment is activated

---

## Step 1: Get Razorpay Credentials

### Option A: For Testing (Free)
1. Go to https://razorpay.com/
2. Click "Sign Up" and create a free account
3. Go to Dashboard → Settings → API Keys
4. You'll see:
   - **Key ID** (starts with `rzp_test_`)
   - **Key Secret** (long string)

### Option B: For Production
1. Complete KYC verification in Razorpay dashboard
2. Switch to "Live" mode in Settings
3. Get live API keys

---

## Step 2: Configure Environment Variables

### Edit `.env` file:

```bash
# Get your keys from Razorpay dashboard
RAZORPAY_KEY_ID=rzp_test_YOUR_KEY_HERE
RAZORPAY_KEY_SECRET=YOUR_SECRET_HERE
```

### Example:
```
RAZORPAY_KEY_ID=rzp_test_1a2b3c4d5e6f7g8h
RAZORPAY_KEY_SECRET=abcdef123456789xyz
```

---

## Step 3: Restart the Application

```powershell
# Stop current server (CTRL + C)
# Then restart:
venv\Scripts\python manage.py runserver
```

---

## Step 4: Test Payment Flow

### 1. Login to Application
- Go to http://127.0.0.1:8000/login
- Use credentials from registration

### 2. Navigate to Payment
- Click "Upgrade Plan" or go to `/payment/`
- Select a subscription tier (Daily, Monthly, or Yearly)

### 3. Complete Payment
- Click "Pay" button
- Razorpay checkout modal will open
- Fill in test payment details:
  - **Card Number:** 4111 1111 1111 1111
  - **Expiry:** Any future date (e.g., 12/25)
  - **CVV:** Any 3 digits (e.g., 123)
  - **Name:** Any name

### 4. Verify Payment Success
- You should be redirected to `/payment/success/`
- Check your dashboard - subscription tier should be updated

---

## Testing Different Scenarios

### Test Different Cards

| Scenario | Card Number | Expiry | CVV | Result |
|----------|------------|--------|-----|--------|
| Success (Visa) | 4111 1111 1111 1111 | Any future | Any 3 digits | ✅ Success |
| Success (Mastercard) | 5555 5555 5555 4444 | Any future | Any 3 digits | ✅ Success |
| Insufficient Funds | 4000 0000 0000 0002 | Any future | Any 3 digits | ❌ Failed |
| Card Expired | 4000 0000 0000 0069 | 12/20 | Any 3 digits | ❌ Failed |

### Payment States

1. **Before Payment:** Subscription tier = "free"
2. **During Payment:** Show loading/processing screen
3. **After Success:** 
   - Tier updates to selected plan
   - End date calculated automatically
   - Success page displayed
4. **After Failure:**
   - Show error message
   - Offer retry option
   - Tier remains unchanged

---

## Troubleshooting

### Issue 1: "Payment button doesn't appear"
**Solution:**
- Check if logged in
- Verify Razorpay script loads: Open browser console (F12)
- Look for errors related to `checkout.razorpay.com`

### Issue 2: "Empty API Key" Error
**Solution:**
- Ensure `.env` file exists and has `RAZORPAY_KEY_ID`
- Restart Django server after editing `.env`
- Verify no quotes around values in `.env`

### Issue 3: "Razorpay modal doesn't open"
**Solution:**
- Check browser console for JavaScript errors
- Verify Razorpay CDN is accessible
- Ensure form submission is prevented (no page refresh)

### Issue 4: "Payment shows as failed but was charged"
**Solution:**
- This shouldn't happen with test mode
- Check Razorpay dashboard → Payments
- Contact Razorpay support with payment ID

### Issue 5: "Subscription not updating after payment"
**Solution:**
- Check database: Django admin → Subscriptions
- Verify payment data was saved
- Check Django logs for errors

---

## Database Check

### Via Django Admin:
1. Go to http://127.0.0.1:8000/admin/
2. Login with admin credentials (admin/admin123)
3. Navigate to "Subscriptions"
4. Check user's subscription record

### Fields to Verify:
- ✅ `tier`: Should be "daily", "monthly", or "yearly"
- ✅ `is_active`: Should be True
- ✅ `payment_status`: Should be "completed"
- ✅ `end_date`: Should be calculated correctly
- ✅ `razorpay_payment_id`: Should have payment ID
- ✅ `razorpay_order_id`: Should have order ID

---

## Development Mode vs Production

### Development (Current Setup)
```
✅ Test Razorpay keys
✅ No real money charged
✅ Test cards work
✅ Easy debugging
```

### Production Deployment
```
⚠️  Use live Razorpay keys
⚠️  Real money will be charged
⚠️  SSL/HTTPS required
⚠️  PCI compliance needed
```

---

## Security Considerations

### What We Have:
✅ CSRF protection on forms
✅ Login required for payments
✅ Secure session management
✅ HTTPS ready (configure in production)

### What to Add for Production:
- [ ] Signature verification from Razorpay
- [ ] Webhook handler for payment confirmations
- [ ] PCI compliance certification
- [ ] SSL/HTTPS enforcement
- [ ] Rate limiting on payment attempts

---

## Next Steps

1. **Test the payment flow** with all three tiers
2. **Verify database** shows updated subscription
3. **Check dashboard** reflects new subscription
4. **Test access control** - ensure non-subscribers can't access paid features

---

## Useful Links

- Razorpay Dashboard: https://dashboard.razorpay.com
- Razorpay Docs: https://razorpay.com/docs/
- Razorpay Test Cards: https://razorpay.com/docs/payments/payments/test-card-numbers/
- API Reference: https://razorpay.com/docs/api/payments/

---

## Support

For payment-related issues:
- Check Razorpay dashboard for payment logs
- Review Django logs: `python manage.py runserver` console
- Verify API keys in settings.py: `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET`
- Test with console.log in JavaScript for client-side issues

---

**Status:** Ready for Testing ✅
