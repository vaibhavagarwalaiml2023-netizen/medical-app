# Testing Guide - Health Companion

## Unit Testing Setup

### Install Testing Dependencies
```bash
pip install pytest pytest-django pytest-cov faker factory-boy
```

### Run Tests
```bash
# Run all tests
pytest

# Run specific test file
pytest healthapp/tests/test_models.py

# Run with coverage
pytest --cov=healthapp

# Run specific test
pytest healthapp/tests/test_views.py::test_user_registration
```

---

## Manual Testing Scenarios

### Scenario 1: Complete User Journey

#### Step 1: Registration
```
URL: http://localhost:8000/register/
1. Fill form:
   - First Name: John
   - Last Name: Doe
   - Email: john@example.com
   - Password: TestPass123
2. Click "Create Account"
3. Expected: Redirect to health profile page
4. Verify: User created in database
   - python manage.py shell
   - from healthapp.models import User
   - User.objects.get(email='john@example.com')
```

#### Step 2: Health Profile
```
URL: http://localhost:8000/health-profile/
1. Select Condition: Heart
2. Heart Stage: Stage 2
3. Heart Subtype: Coronary Artery Disease
4. Symptoms: Chest pain, shortness of breath
5. Medication: Aspirin 100mg daily
6. Blood Pressure: 140/90
7. Weight: 75.5 kg
8. Height: 175 cm
9. Allergies: Penicillin
10. Click "Save Profile"
11. Expected: Redirect to questionnaire
```

#### Step 3: Questionnaire
```
URL: http://localhost:8000/questionnaire/

STEP 1: Dietary
- Vegetarian: No
- Allergic Foods: Shellfish
- Disliked Foods: Liver
- Next

STEP 2: Lifestyle
- Exercise: Moderate (3-4 times/week)
- Sleep Hours: 7
- Sleep Quality: Good
- Stress Level: 6
- Next

STEP 3: Health
- Digestive Issues: None
- Medication Side Effects: Mild nausea
- Submit

Expected: Redirect to generating report page
Report generation in background
```

#### Step 4: AI Report Generation
```
URL: http://localhost:8000/generating-report/{uuid}/

1. Wait for loading animation
2. Progress bar fills
3. After 30 seconds: Redirect to report page
4. View generated recommendations:
   - Diet chart
   - Exercise schedule
   - Medical precautions
```

#### Step 5: Dashboard
```
URL: http://localhost:8000/dashboard/

1. Check trial timer (should show ~24 hours)
2. View report in list
3. Click "View" to see full report
4. Verify trial countdown updating every second
```

#### Step 6: Payment Flow
```
URL: http://localhost:8000/payment/

Wait for timer to expire OR click "Upgrade Plan"

PAYMENT SELECTION:
- Choose: Monthly (₹100)
- Click: "Choose Plan"
- Redirect to payment gateway

RAZORPAY PAYMENT (Test Mode):
- Amount: ₹100 displayed
- Click: "Pay with Razorpay"
- Card Number: 4111 1111 1111 1111
- Expiry: 12/25
- CVV: 123
- Click: "Submit"
- Expected: Redirect to success page

VERIFY:
- Check subscription status
- Verify tier changed to "monthly"
- Verify end_date is 30 days from now
- Access report should be allowed
```

---

### Scenario 2: Free Trial Countdown

#### Test Timer Functionality
```javascript
// Open browser console (F12) on dashboard
// Timer should countdown every second

// Test timer value
var timer = new TrialTimer();
timer.init();

// Should display HH:MM:SS format
// Should add "text-danger" class when < 1 hour remaining
// Should call handleTrialExpired() when 0
```

#### Test Trial Expiration Redirect
```
1. Create new user account
2. Wait until 24 hours in database
   - Manually update: healthapp.models.Subscription
   - Set start_date to 24+ hours ago
3. Refresh dashboard
4. Expected: Show paywall message instead of timer
5. Verify redirect to payment when accessing reports
```

---

### Scenario 3: Subscription Access Control

#### Test Free User Cannot Access Reports
```python
# 1. Create subscription with tier='free' and expired trial
subscription.tier = 'free'
subscription.start_date = timezone.now() - timedelta(days=2)
subscription.save()

# 2. Try to access report
# Expected: Redirect to payment page
```

#### Test Paid User Can Access Reports
```python
# 1. Create subscription with tier='monthly' and active
subscription.tier = 'monthly'
subscription.end_date = timezone.now() + timedelta(days=30)
subscription.is_active = True
subscription.save()

# 2. Access report
# Expected: Full report displayed
```

---

### Scenario 4: Admin Panel Testing

#### Access Admin
```
URL: http://localhost:8000/admin/
Login with superuser account

VERIFY:
1. Can see HealthProfile admin
   - List all profiles
   - Filter by condition_type
   - Search by user email
   
2. Can see Questionnaire admin
   - List all questionnaires
   - See submission dates
   - Filter by exercise_frequency

3. Can see AIResponse admin
   - List all reports
   - View confidence scores
   - See timestamps

4. Can see Subscription admin
   - List all subscriptions
   - Filter by tier
   - Filter by payment_status
   - View expiration dates

5. Can see AccessLog admin
   - View user access history
   - See login timestamps
   - Filter by access_type

6. Can manage Users
   - Create test users
   - Edit user details
   - View last login times
```

---

### Scenario 5: Form Validation

#### Questionnaire Validation
```
STEP 1 - Try to proceed without data:
- Click "Next"
- Expected: Form shows validation errors
- All required fields highlighted

STEP 2 - Valid data:
- Fill all fields correctly
- Click "Next"
- Expected: Proceed to Step 2

STEP 3 - Test number boundaries:
- Sleep hours: Try 0 and 24 (should accept)
- Try -1 and 25 (should reject)
- Stress level: Try 1-10 (should work)
- Try 0 and 11 (should reject)
```

#### Health Profile Validation
```
CONDITION TYPE:
- Select "heart"
- Heart fields appear
- Select "cancer"
- Cancer fields appear
- Both field sets should be mutually exclusive

PHYSICAL METRICS:
- Weight: Try negative (should fail)
- Height: Try 0 (should fail)
- Both: Try decimals (should work)
```

---

### Scenario 6: API Endpoint Testing

#### Using curl
```bash
# Test Check Free Trial
curl -H "Cookie: sessionid=YOUR_SESSION" \
  http://localhost:8000/api/check-free-trial/

# Test Subscription Status
curl -H "Cookie: sessionid=YOUR_SESSION" \
  http://localhost:8000/api/subscription-status/

# Test Generate Report
curl -X POST \
  -H "Cookie: sessionid=YOUR_SESSION" \
  -d "questionnaire_id=YOUR_UUID&csrfmiddlewaretoken=TOKEN" \
  http://localhost:8000/api/generate-report/
```

#### Using Postman
```
1. Import API collection
2. Set environment variables:
   - base_url: http://localhost:8000
   - session_id: (from browser cookie)
3. Run test suite
4. Verify all endpoints respond correctly
```

---

### Scenario 7: Responsive Design Testing

#### Mobile Testing
```
Chrome DevTools (F12):
1. Toggle Device Toolbar (Ctrl+Shift+M)
2. Test devices:
   - iPhone 12 (390x844)
   - iPad (768x1024)
   - Android (412x915)

Verify:
- Navigation menu collapses
- Forms stack vertically
- Buttons are touchable (48px minimum)
- Text is readable without zoom
- Images scale properly
```

#### Desktop Testing
```
Test screen sizes:
- 1920x1080 (Full HD)
- 1366x768 (HD)
- 1024x768 (Tablet)

Verify:
- Layout aligns properly
- Columns align
- Modals centered
- No horizontal scrolling
```

---

### Scenario 8: Accessibility Testing

#### Keyboard Navigation
```
1. Disable mouse
2. Use Tab to navigate
3. Verify:
   - All buttons reachable
   - Form fields accessible
   - Links have focus indicator
   - Logical tab order

4. Test skip links:
   - Press Tab immediately
   - "Skip to main content" should appear
   - Focus should jump to main
```

#### Screen Reader Testing
```
1. Install NVDA (free) or JAWS
2. Enable screen reader
3. Verify:
   - Page title read correctly
   - Form labels associated
   - Error messages announced
   - Navigation structure clear
   - Images have alt text
```

#### Color Contrast
```
1. Use WebAIM Contrast Checker
2. Check:
   - Text on background
   - Button text color
   - Links vs text
   - Status badges

All should meet WCAG AA standards
```

---

### Scenario 9: Error Handling

#### Test 404 Errors
```
URL: http://localhost:8000/nonexistent/
Expected: 404 page with helpful message
```

#### Test Login Required
```
1. Logout
2. Try to access protected page:
   http://localhost:8000/dashboard/
Expected: Redirect to login page
```

#### Test Payment Error
```
1. Go to payment gateway
2. Use invalid test card
3. Expected: Redirect to payment failed page
4. Verify: Can retry payment
```

---

### Scenario 10: Performance Testing

#### Load Testing
```bash
# Using Apache Bench
ab -n 100 -c 10 http://localhost:8000/

# Using Locust
pip install locust

# Create locustfile.py
# Run: locust -f locustfile.py
```

#### Database Query Performance
```python
# Enable Django debug toolbar
pip install django-debug-toolbar

# In settings.py:
INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']

# Access any page and check:
# - Number of queries
# - Query time
# - Template render time
```

---

## Test Data Generation

### Create Test Users
```python
from django.contrib.auth import get_user_model
from healthapp.models import HealthProfile, Questionnaire, Subscription

User = get_user_model()

# Create test user
user = User.objects.create_user(
    email='test@example.com',
    password='TestPass123',
    first_name='Test',
    last_name='User'
)

# Create health profile
profile = HealthProfile.objects.create(
    user=user,
    condition_type='heart',
    heart_stage='stage2',
    heart_subtype='CAD',
    current_symptoms='Chest pain',
    weight_kg=75,
    height_cm=175
)

# Create subscription
sub = Subscription.objects.create(
    user=user,
    tier='free'
)

# Create questionnaire
q = Questionnaire.objects.create(
    health_profile=profile,
    vegetarian=False,
    exercise_frequency='moderate',
    sleep_hours=7,
    stress_level=6
)
```

---

## Continuous Integration

### GitHub Actions Workflow
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    - uses: actions/setup-python@v2
      with:
        python-version: 3.10
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        pytest --cov=healthapp
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

---

## Testing Checklist

- [ ] User can register
- [ ] User can login/logout
- [ ] Health profile creation
- [ ] Questionnaire submission
- [ ] AI report generation
- [ ] Dashboard displays correctly
- [ ] Trial timer countdown works
- [ ] Free trial redirect after 24h
- [ ] Payment processing works
- [ ] Subscription updates
- [ ] Report access control
- [ ] Admin panel works
- [ ] API endpoints respond
- [ ] Mobile responsive
- [ ] Keyboard navigation works
- [ ] Form validation works
- [ ] Error pages display
- [ ] Static files load
- [ ] Emails send (if configured)
- [ ] Database queries optimized

---

## Performance Benchmarks

**Target Metrics:**
- Homepage load: < 2 seconds
- Dashboard load: < 3 seconds
- API response: < 200ms
- AI report generation: < 60 seconds
- Database queries: < 10 per page

**Measure using:**
- Django Debug Toolbar
- Google PageSpeed Insights
- WebPageTest
- Apache Bench

---

## Security Testing

### OWASP Top 10 Testing

```
1. Injection - SQL injection prevention ✅
2. Broken Authentication - Session security ✅
3. Sensitive Data - HTTPS ready ✅
4. XML External Entities - N/A (no XML)
5. Access Control - Permission checks ✅
6. Security Misconfiguration - Review settings ✅
7. XSS - Template escaping ✅
8. Insecure Deserialization - N/A
9. Broken Components - Keep deps updated ✅
10. Insufficient Logging - Logging configured ✅
```

---

**Happy Testing! 🧪**
