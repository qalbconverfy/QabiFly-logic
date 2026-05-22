# QabiFly Authentication API Documentation

## Overview

The QabiFly platform uses phone number-based OTP authentication with JWT tokens. This provides secure, passwordless login for all user roles (Buyer, Shopkeeper, Delivery Boy, Admin).

## Authentication Flow

```
1. User submits phone number
   ↓
2. System generates 6-digit OTP
   ↓
3. OTP sent via Fast2SMS
   ↓
4. User receives OTP on phone
   ↓
5. User submits OTP
   ↓
6. System verifies OTP
   ↓
7. User logged in with JWT tokens
```

---

## API Endpoints

### 1. Send OTP

**Endpoint:** `POST /api/auth/send-otp/`

**Description:** Generate and send OTP to user's phone number

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
    "phone_number": "+919876543210"
}
```

**Request Body (Alternative Formats):**
```json
{
    "phone_number": "9876543210"
}
```
```json
{
    "phone_number": "+1 (987) 654-3210"
}
```

**Response (Success - 200):**
```json
{
    "success": true,
    "message": "OTP sent successfully",
    "otp": "123456",
    "request_id": "fast2sms_request_id_123"
}
```

**Response (Success - Production):**
```json
{
    "success": true,
    "message": "OTP sent successfully",
    "otp": null,
    "request_id": "fast2sms_request_id_123"
}
```

**Response (Rate Limited - 429):**
```json
{
    "success": false,
    "message": "Too many OTP requests. Please try again after 5 minutes."
}
```

**Response (Error - 400):**
```json
{
    "success": false,
    "message": "Invalid request",
    "errors": {
        "phone_number": [
            "Phone number must be entered in format: +999999999. Up to 15 digits allowed."
        ]
    }
}
```

**Response (Error - 500):**
```json
{
    "success": false,
    "message": "An error occurred while sending OTP. Please try again."
}
```

**Rate Limiting:** 5 OTP requests per 5 minutes per phone number

**OTP Validity:** 5 minutes

---

### 2. Verify OTP

**Endpoint:** `POST /api/auth/verify-otp/`

**Description:** Verify OTP and get JWT tokens. Creates new user if not exists.

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
    "phone_number": "+919876543210",
    "otp": "123456"
}
```

**Response (Success - 200):**
```json
{
    "success": true,
    "message": "OTP verified successfully",
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
        "id": 1,
        "phone_number": "+919876543210",
        "email": null,
        "full_name": "+919876543210",
        "role": "BUYER",
        "is_phone_verified": true,
        "is_email_verified": false,
        "profile_image": null,
        "created_at": "2026-05-20T10:30:00Z"
    }
}
```

**Response (Error - Invalid OTP - 400):**
```json
{
    "success": false,
    "message": "Invalid OTP. Please try again."
}
```

**Response (Error - OTP Expired - 400):**
```json
{
    "success": false,
    "message": "OTP expired. Please request a new OTP."
}
```

**Response (Error - Invalid Request - 400):**
```json
{
    "success": false,
    "message": "Invalid request",
    "errors": {
        "otp": [
            "OTP must contain only digits."
        ]
    }
}
```

**Response (Error - 500):**
```json
{
    "success": false,
    "message": "An error occurred during OTP verification. Please try again."
}
```

---

### 3. Health Check

**Endpoint:** `GET /api/health/`

**Description:** Check if API is running

**Response (200):**
```json
{
    "status": "healthy",
    "message": "QabiFly API is running"
}
```

---

## JWT Token Usage

After successful OTP verification, you receive two tokens:

### Access Token
- **Purpose:** Authenticate API requests
- **Lifetime:** 60 minutes (configurable)
- **Usage:** Add to `Authorization` header

### Refresh Token
- **Purpose:** Obtain new access token after expiry
- **Lifetime:** 7 days (configurable)
- **Usage:** Send to token refresh endpoint

### Using Tokens in Requests

**Request with JWT Token:**
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
     http://localhost:8000/api/user/profile/
```

**Request Header:**
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## Implementation Examples

### Python (Requests Library)

```python
import requests
import json

BASE_URL = "http://localhost:8000/api"

# Step 1: Send OTP
phone = "+919876543210"
response = requests.post(
    f"{BASE_URL}/auth/send-otp/",
    json={"phone_number": phone}
)
print(response.json())

# Step 2: Verify OTP
otp = input("Enter OTP: ")
response = requests.post(
    f"{BASE_URL}/auth/verify-otp/",
    json={
        "phone_number": phone,
        "otp": otp
    }
)
data = response.json()

if data['success']:
    access_token = data['access']
    refresh_token = data['refresh']
    user = data['user']
    
    # Step 3: Use access token for authenticated requests
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Example: Fetch user profile
    profile_response = requests.get(
        f"{BASE_URL}/user/profile/",
        headers=headers
    )
    print(profile_response.json())
```

### JavaScript (Fetch API)

```javascript
const BASE_URL = "http://localhost:8000/api";

// Step 1: Send OTP
async function sendOTP(phoneNumber) {
    const response = await fetch(`${BASE_URL}/auth/send-otp/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ phone_number: phoneNumber })
    });
    return await response.json();
}

// Step 2: Verify OTP
async function verifyOTP(phoneNumber, otp) {
    const response = await fetch(`${BASE_URL}/auth/verify-otp/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            phone_number: phoneNumber,
            otp: otp
        })
    });
    return await response.json();
}

// Step 3: Use tokens
async function fetchUserProfile(accessToken) {
    const response = await fetch(`${BASE_URL}/user/profile/`, {
        headers: {
            'Authorization': `Bearer ${accessToken}`,
            'Content-Type': 'application/json',
        }
    });
    return await response.json();
}

// Usage
(async () => {
    // Send OTP
    const sendResult = await sendOTP("+919876543210");
    console.log(sendResult);
    
    // Get OTP from user input
    const otp = prompt("Enter OTP:");
    
    // Verify OTP
    const verifyResult = await verifyOTP("+919876543210", otp);
    console.log(verifyResult);
    
    if (verifyResult.success) {
        const accessToken = verifyResult.access;
        const user = verifyResult.user;
        
        // Fetch profile
        const profile = await fetchUserProfile(accessToken);
        console.log(profile);
    }
})();
```

### cURL

```bash
# Step 1: Send OTP
curl -X POST http://localhost:8000/api/auth/send-otp/ \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "+919876543210"}'

# Step 2: Verify OTP
curl -X POST http://localhost:8000/api/auth/verify-otp/ \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "+919876543210", "otp": "123456"}'

# Step 3: Use token for authenticated request
curl -X GET http://localhost:8000/api/user/profile/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## Error Handling

### Common Error Responses

| Status | Error | Cause |
|--------|-------|-------|
| 400 | Invalid phone number format | Phone number doesn't match regex |
| 400 | Invalid OTP | OTP doesn't match stored value |
| 400 | OTP expired | OTP not found in Redis (> 5 min old) |
| 429 | Too many requests | Exceeded rate limit (5/5min) |
| 500 | Server error | Fast2SMS API down or internal error |

### Debugging

Enable DEBUG mode in `.env` to:
- Receive actual OTP in response (not in production)
- See full error messages
- View API request/response logs

```bash
# .env
DEBUG=True
```

---

## Security Considerations

1. **Phone Number Validation:** International format required (+country_code)
2. **OTP Expiry:** 5 minutes (configurable in `utils.py`)
3. **Rate Limiting:** 5 requests per 5 minutes per phone
4. **JWT Tokens:**
   - Access token: 60 minutes
   - Refresh token: 7 days
   - Signed with `SECRET_KEY`
5. **HTTPS:** Always use HTTPS in production
6. **CORS:** Configure allowed origins in settings

---

## Configuration

### Environment Variables

```bash
# .env file

# Fast2SMS API Key (required)
FAST2SMS_API_KEY=your-api-key-from-fast2sms

# Django Settings
SECRET_KEY=your-django-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.com

# Database & Redis (for OTP storage)
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
```

### Settings Configuration

**JWT Token Lifetimes** (in `settings.py`):
```python
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    # ... other settings
}
```

**OTP Settings** (in `utils.py`):
```python
# OTP generation length
length=6  # 6-digit OTP

# OTP expiry
expiry_seconds=300  # 5 minutes

# Rate limiting
max_attempts=5  # 5 OTP requests per 5 minutes
```

---

## Testing

### Unit Tests

```python
# core/tests.py
from django.test import TestCase, Client
from django.urls import reverse
from .models import CustomUser

class OTPAuthenticationTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.phone = "+919876543210"
    
    def test_send_otp(self):
        response = self.client.post(
            reverse('core:send-otp'),
            {'phone_number': self.phone},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
    
    def test_verify_otp(self):
        # First send OTP
        self.client.post(
            reverse('core:send-otp'),
            {'phone_number': self.phone},
            content_type='application/json'
        )
        
        # Then verify
        response = self.client.post(
            reverse('core:verify-otp'),
            {
                'phone_number': self.phone,
                'otp': '123456'
            },
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
```

---

## Troubleshooting

### Fast2SMS API Issues

**Error:** "SMS service not configured"
- **Solution:** Add `FAST2SMS_API_KEY` to `.env`

**Error:** "Failed to send OTP"
- **Solution:** Verify API key is correct at https://www.fast2sms.com/dashboard
- Check phone number format (must include country code)

### Redis Connection Issues

**Error:** "OTP not found / expired"
- **Solution:** Ensure Redis is running and accessible
- Check `REDIS_URL` in `.env`

### JWT Token Issues

**Error:** "Token is invalid or expired"
- **Solution:** Use refresh token to get new access token
- Check token expiry time in `SIMPLE_JWT` settings

---

## Production Deployment Checklist

- [ ] Set `DEBUG=False`
- [ ] Generate new `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Set `FAST2SMS_API_KEY`
- [ ] Configure HTTPS/SSL certificates
- [ ] Set up proper logging and monitoring
- [ ] Test OTP sending with actual phone numbers
- [ ] Enable CSRF protection
- [ ] Configure CORS origins
- [ ] Set up database backups
- [ ] Monitor Redis memory usage

---

**Last Updated:** May 2026
**Version:** 1.0.0
