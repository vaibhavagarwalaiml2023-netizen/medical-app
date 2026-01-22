# Health Companion - API Documentation

## Base URL
```
Development: http://localhost:8000
Production: https://api.healthcompanion.in
```

---

## Authentication Endpoints

### 1. Register User
**POST** `/register/`

**Request:**
```json
{
  "email": "patient@example.com",
  "password": "SecurePass123",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response:** 
- Success: 302 Redirect to health_profile
- Error: 400 (email exists, password too weak)

---

### 2. Login
**POST** `/login/`

**Request:**
```json
{
  "email": "patient@example.com",
  "password": "SecurePass123"
}
```

**Response:**
- Success: 302 Redirect to dashboard
- Error: 400 (invalid credentials)

---

### 3. Logout
**POST** `/logout/`

**Response:**
- Success: 302 Redirect to login page

---

## Health Profile Endpoints

### 1. Create/Update Health Profile
**GET/POST** `/health-profile/`

**POST Request Body:**
```json
{
  "condition_type": "heart",
  "heart_stage": "stage2",
  "heart_subtype": "Coronary Artery Disease",
  "current_symptoms": "Chest pain, shortness of breath",
  "medication_list": "Aspirin 100mg daily",
  "blood_pressure": "140/90",
  "weight_kg": 75.5,
  "height_cm": 175,
  "allergies": "Penicillin"
}
```

**Response (201 Created/200 OK):**
```json
{
  "id": "uuid",
  "user": "user_id",
  "condition_type": "heart",
  "age": 45,
  "bmi": 24.65,
  "created_at": "2026-01-22T10:30:00Z",
  "updated_at": "2026-01-22T10:30:00Z"
}
```

---

## Questionnaire Endpoints

### 1. Submit Questionnaire
**GET/POST** `/questionnaire/`

**POST Request Body:**
```json
{
  "vegetarian": true,
  "allergic_foods": "Shellfish, nuts",
  "disliked_foods": "Liver, mushrooms",
  "exercise_frequency": "moderate",
  "sleep_hours": 7,
  "stress_level": 6,
  "digestive_issues": "Occasional bloating",
  "sleep_quality": "good",
  "medication_side_effects": "Mild nausea in morning"
}
```

**Response (302 Redirect):**
- Redirects to `/generating-report/{questionnaire_id}/`
- Questionnaire saved to database
- Subscription checked for access

---

## AI Report Generation

### 1. Generate AI Report
**POST** `/api/generate-report/`

**Request:**
```json
{
  "questionnaire_id": "uuid"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "report_id": "uuid"
}
```

**Error Response (403):**
```json
{
  "success": false,
  "error": "Subscription required"
}
```

**Backend Process:**
1. Fetches questionnaire data
2. Gathers health profile information
3. Sends comprehensive prompt to Gemini API
4. Parses AI response (JSON format)
5. Generates HTML versions
6. Saves AIResponse to database
7. Returns report ID

---

## Report Endpoints

### 1. View Report Details
**GET** `/report/{report_id}/`

**Response (200 OK):**
```html
Complete HTML page with:
- Patient information
- Diet chart (HTML table)
- Exercise schedule (HTML table)
- Medical precautions (formatted HTML)
- Download/Print buttons
```

---

### 2. Download Report
**GET** `/report/{report_id}/download/`

**Response (200 OK):**
```json
{
  "diet_chart": { /* JSON object */ },
  "exercise_schedule": { /* JSON object */ },
  "medical_precautions": { /* JSON object */ },
  "generated_at": "2026-01-22T10:30:00Z"
}
```

**Error (403):**
```json
{
  "error": "Subscription required"
}
```

---

## Dashboard Endpoints

### 1. View Dashboard
**GET** `/dashboard/`

**Response (200 OK):**
```html
Dashboard with:
- Subscription status
- Trial timer (if applicable)
- Report list
- Quick action buttons
- Statistics cards
```

---

## Subscription Endpoints

### 1. View Payment Plans
**GET** `/payment/`

**Response (200 OK):**
```html
Payment page with pricing cards:
- Daily: ₹5
- Monthly: ₹100
- Yearly: ₹1000
```

---

### 2. Select Plan
**POST** `/payment/`

**Request:**
```json
{
  "tier": "monthly"
}
```

**Response (302 Redirect):**
- Redirects to `/payment/gateway/{tier}/`

---

### 3. Payment Gateway
**GET/POST** `/payment/gateway/{tier}/`

**GET Response (200 OK):**
```html
Razorpay payment form with:
- Amount display
- Payment button
- Order details
```

**POST Response (302 Redirect):**
- Success: `/payment/success/`
- Failure: `/payment/failed/`

---

### 4. Payment Success
**GET** `/payment/success/`

**Response (200 OK):**
```html
Success page with:
- Confirmation message
- Subscription details
- Next steps
```

**Database Updates:**
- Subscription.tier = selected tier
- Subscription.payment_status = 'completed'
- Subscription.end_date = calculated based on tier
- Subscription.is_active = True

---

### 5. Payment Failed
**GET** `/payment/failed/`

**Response (200 OK):**
```html
Error page with:
- Retry button
- Common issues
- Support contact info
```

---

## API Helper Endpoints

### 1. Check Free Trial Status
**GET** `/api/check-free-trial/`

**Response (200 OK):**
```json
{
  "is_trial_available": true,
  "time_remaining": 86400
}
```

**Response (200 OK) - Trial Expired:**
```json
{
  "is_trial_available": false,
  "time_remaining": 0
}
```

---

### 2. Get Subscription Status
**GET** `/api/subscription-status/`

**Response (200 OK):**
```json
{
  "tier": "monthly",
  "is_active": true,
  "is_expired": false,
  "end_date": "2026-02-22T10:30:00Z",
  "days_remaining": 31,
  "is_free_trial_available": false
}
```

---

## Error Codes

| Code | Message | Solution |
|------|---------|----------|
| 400 | Bad Request | Check request format |
| 401 | Unauthorized | Login required |
| 403 | Forbidden | Subscription required / No permission |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Try again later |

---

## Authentication

All protected endpoints require:
- User must be logged in (session cookie)
- CSRF token for POST requests

**CSRF Token:**
```html
{% csrf_token %}
<!-- or get from cookie -->
<meta name="csrf-token" content="{{ csrf_token }}">
```

**JavaScript Header:**
```javascript
'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
```

---

## Rate Limiting

API endpoints are rate-limited:
- 100 requests per hour (unauthenticated)
- 1000 requests per hour (authenticated)

---

## Data Formats

### Condition Types
```
- "heart"
- "cancer"
```

### Heart Stages
```
- "stage1" (No Symptoms)
- "stage2" (Mild Symptoms)
- "stage3" (Moderate Symptoms)
- "stage4" (Severe Symptoms)
```

### Cancer Stages
```
- "stage0" (In Situ)
- "stage1" (Early)
- "stage2" (Localized)
- "stage3" (Advanced)
- "stage4" (Metastatic)
```

### Exercise Frequencies
```
- "never"
- "rarely" (1-2 times/week)
- "moderate" (3-4 times/week)
- "frequent" (5-6 times/week)
- "daily"
```

### Sleep Quality
```
- "poor"
- "fair"
- "good"
- "excellent"
```

### Subscription Tiers
```
- "free" (24-hour trial)
- "daily" (₹5/day)
- "monthly" (₹100/month)
- "yearly" (₹1000/year)
```

---

## Example Requests

### 1. Complete User Flow

```bash
# 1. Register
curl -X POST http://localhost:8000/register/ \
  -d "email=user@example.com&password=SecurePass123&first_name=John&last_name=Doe"

# 2. Login
curl -X POST http://localhost:8000/login/ \
  -d "email=user@example.com&password=SecurePass123" \
  -c cookies.txt

# 3. Create Health Profile
curl -X POST http://localhost:8000/health-profile/ \
  -b cookies.txt \
  -d "condition_type=heart&current_symptoms=Chest pain"

# 4. Submit Questionnaire
curl -X POST http://localhost:8000/questionnaire/ \
  -b cookies.txt \
  -d "stress_level=6&sleep_hours=7&exercise_frequency=moderate"

# 5. Generate Report (async)
curl -X POST http://localhost:8000/api/generate-report/ \
  -b cookies.txt \
  -d "questionnaire_id={uuid}"

# 6. View Report
curl -X GET http://localhost:8000/report/{report_id}/ \
  -b cookies.txt

# 7. Check Subscription
curl -X GET http://localhost:8000/api/subscription-status/ \
  -b cookies.txt
```

---

## Webhook Integration (Future)

For admin notifications:
```
POST /webhooks/subscription-renewal/
POST /webhooks/trial-expiring/
POST /webhooks/payment-failed/
```

---

## Rate Limiting Response

**429 Too Many Requests:**
```json
{
  "error": "Rate limit exceeded",
  "retry_after": 60
}
```

---

## Version Information

- API Version: v1.0.0
- Django: 4.2.8
- Python: 3.10+
- Last Updated: January 2026

---

**For questions or support, contact: api-support@healthcompanion.in**
