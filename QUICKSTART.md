# Quick Start Guide - Health Companion

## 5-Minute Setup

### Step 1: Setup Environment (2 min)
```bash
cd c:\Users\vaibh\OneDrive\Fukkstack\apphospital

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### Step 2: Configure (2 min)
```bash
# Copy and edit .env file
copy .env.example .env

# Edit .env with your keys:
# - GOOGLE_GEMINI_API_KEY=your-key-here
# - RAZORPAY_KEY_ID=your-key-here
# - RAZORPAY_KEY_SECRET=your-secret-here
```

### Step 3: Initialize Database (1 min)
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### Step 4: Run Server
```bash
python manage.py runserver
```

Visit: `http://localhost:8000`

---

## Key Workflows

### 1. User Registration & First Day Free

```
User Registration
    ↓
Automatic Subscription Created (tier='free')
    ↓
24-Hour Free Trial Started
    ↓
Timer Starts Countdown (JavaScript)
    ↓
After 24 Hours → Redirect to Payment
    ↓
User Selects Plan & Pays via Razorpay
    ↓
Subscription Activated
```

### 2. Health Report Generation

```
User Creates Health Profile
    ↓
Completes Multi-Step Questionnaire
    ↓
Click Submit
    ↓
Backend Sends Data to Gemini API
    ↓
AI Generates Structured JSON Response
    ↓
Convert to HTML for Display
    ↓
Save in Database
    ↓
Display Report on Dashboard
```

### 3. Payment Process

```
User Clicks "Choose Plan"
    ↓
Select Daily/Monthly/Yearly
    ↓
Redirect to Razorpay Gateway
    ↓
User Enters Payment Details
    ↓
Razorpay Processes Payment
    ↓
Callback to Our Server
    ↓
Update Subscription Status
    ↓
Redirect to Success Page
```

---

## Testing the App

### Test Account Credentials
```
Email: test@example.com
Password: TestPass123
```

### Test Payment (Razorpay)
```
Card: 4111 1111 1111 1111
Expiry: 12/25
CVV: 123
```

### Test Gemini API
Edit `healthapp/services.py` and test:
```python
from healthapp.services import GeminiHealthAdvisor

advisor = GeminiHealthAdvisor()
health_data = {
    'condition_type': 'heart',
    'current_symptoms': 'Chest pain'
}
questionnaire_data = {
    'vegetarian': True,
    'stress_level': 5
}

report = advisor.generate_health_report(health_data, questionnaire_data)
print(report)
```

---

## Admin Access

URL: `http://localhost:8000/admin/`

You can manage:
- Users and profiles
- Questionnaires
- AI responses
- Subscriptions
- Payment records

---

## Important API Keys

### Get Google Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create new API key
3. Add to `.env` file

### Get Razorpay Keys
1. Sign up at [Razorpay](https://razorpay.com/)
2. Go to Dashboard → Settings → API Keys
3. Copy Key ID and Secret
4. Add to `.env` file

---

## Common Commands

```bash
# Run development server
python manage.py runserver

# Create migrations for model changes
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# Access Django shell
python manage.py shell

# Create admin user
python manage.py createsuperuser

# Collect static files (production)
python manage.py collectstatic

# Run tests
python manage.py test

# See all URLs
python manage.py show_urls
```

---

## File Structure Quick Reference

```
Core Logic:
- models.py          → Database models
- views.py           → View functions
- services.py        → Gemini API integration
- forms.py           → Django forms

Templates:
- base.html          → Base template
- questionnaire.html → Multi-step form
- dashboard.html     → Main dashboard
- payment.html       → Payment selection
- report_detail.html → Report display

Static:
- css/styles.css     → All styling
- js/app.js          → Frontend logic (timers, forms)

Configuration:
- settings.py        → Django settings
- urls.py            → URL routing
```

---

## Deployment Checklist

Before going live:

- [ ] Set DEBUG=False in settings
- [ ] Generate new SECRET_KEY
- [ ] Configure ALLOWED_HOSTS
- [ ] Setup PostgreSQL database
- [ ] Configure email backend
- [ ] Setup SSL/HTTPS
- [ ] Collect static files
- [ ] Configure Razorpay production keys
- [ ] Setup monitoring/logging
- [ ] Create backup strategy
- [ ] Test payment flow end-to-end
- [ ] Test free trial countdown
- [ ] Review HIPAA compliance checklist

---

## Need Help?

1. Check [README.md](README.md) for detailed documentation
2. Review Django docs: https://docs.djangoproject.com/
3. Review Bootstrap docs: https://getbootstrap.com/docs/
4. Test Gemini API: https://ai.google.dev/
5. Razorpay docs: https://razorpay.com/docs/

---

**Good luck! 🚀**
