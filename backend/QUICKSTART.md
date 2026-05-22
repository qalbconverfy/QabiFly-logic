# QabiFly Education & Medical Apps - Quick Start Guide

## Table of Contents
1. [Authentication](#authentication)
2. [Education App Examples](#education-app-examples)
3. [Medical App Examples](#medical-app-examples)
4. [Common Workflows](#common-workflows)

---

## Authentication

All requests require the `Authorization: Bearer <token>` header (except public endpoints).

### Get Authentication Token

```bash
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

Use access token in all subsequent requests:
```bash
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

---

## Education App Examples

### 1. Create a Course (Instructor)

**Request:**
```bash
curl -X POST http://localhost:8000/api/education/courses/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Advanced Python Programming",
    "description": "Master Python with advanced concepts including decorators, generators, and async programming",
    "category": "PROGRAMMING",
    "price": "199.99",
    "thumbnail": "file:///path/to/thumbnail.jpg"
  }'
```

**Response (201 Created):**
```json
{
  "id": 5,
  "title": "Advanced Python Programming",
  "description": "Master Python with advanced concepts...",
  "instructor": {
    "id": 1,
    "email": "instructor@example.com",
    "first_name": "John",
    "last_name": "Doe"
  },
  "category": "PROGRAMMING",
  "price": "199.99",
  "is_active": true,
  "created_at": "2024-03-15T10:30:00Z",
  "updated_at": "2024-03-15T10:30:00Z"
}
```

---

### 2. Add Lectures to Course

**Request:**
```bash
curl -X POST http://localhost:8000/api/education/lectures/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "course": 5,
    "title": "Decorators in Python",
    "description": "Learn how to create and use decorators",
    "youtube_url": "https://www.youtube.com/watch?v=9bP0cN0dFmY",
    "is_live": false,
    "duration_minutes": 45,
    "order": 1
  }'
```

**Response (201 Created):**
```json
{
  "id": 15,
  "course": 5,
  "title": "Decorators in Python",
  "description": "Learn how to create and use decorators",
  "youtube_url": "https://www.youtube.com/watch?v=9bP0cN0dFmY",
  "is_live": false,
  "scheduled_at": null,
  "duration_minutes": 45,
  "order": 1,
  "created_at": "2024-03-15T10:35:00Z",
  "updated_at": "2024-03-15T10:35:00Z"
}
```

---

### 3. Browse and Enroll in Course (Student)

**List all courses:**
```bash
curl -X GET "http://localhost:8000/api/education/courses/?category=PROGRAMMING" \
  -H "Content-Type: application/json"
```

**Get course details:**
```bash
curl -X GET http://localhost:8000/api/education/courses/5/ \
  -H "Content-Type: application/json"
```

**Enroll in course:**
```bash
curl -X POST http://localhost:8000/api/education/enrollments/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "course": 5
  }'
```

**Response (201 Created):**
```json
{
  "id": 42,
  "student": 10,
  "student_email": "student@example.com",
  "course": 5,
  "course_title": "Advanced Python Programming",
  "enrolled_at": "2024-03-15T11:00:00Z",
  "is_completed": false,
  "completed_at": null,
  "progress_percentage": 0.0
}
```

---

### 4. Track Student Progress

**Get my enrollments:**
```bash
curl -X GET http://localhost:8000/api/education/enrollments/my_enrollments/ \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "count": 3,
  "results": [
    {
      "id": 42,
      "student": 10,
      "student_email": "student@example.com",
      "course": 5,
      "course_title": "Advanced Python Programming",
      "enrolled_at": "2024-03-15T11:00:00Z",
      "is_completed": false,
      "progress_percentage": 50.0
    },
    {
      "id": 41,
      "student": 10,
      "course": 3,
      "course_title": "Web Development Basics",
      "enrolled_at": "2024-02-01T09:00:00Z",
      "is_completed": true,
      "completed_at": "2024-03-10T15:30:00Z",
      "progress_percentage": 100.0
    }
  ]
}
```

---

### 5. Complete Course & Get Certificate

**Mark course as completed:**
```bash
curl -X POST http://localhost:8000/api/education/enrollments/42/mark_completed/ \
  -H "Authorization: Bearer $TOKEN"
```

**Response (200 OK):**
```json
{
  "message": "Course marked as completed.",
  "enrollment": {
    "id": 42,
    "student": 10,
    "course": 5,
    "is_completed": true,
    "completed_at": "2024-03-15T14:30:00Z",
    "progress_percentage": 100.0
  },
  "certificate": {
    "id": 25,
    "student": 10,
    "student_email": "student@example.com",
    "course": 5,
    "course_title": "Advanced Python Programming",
    "certificate_id": "550e8400-e29b-41d4-a716-446655440000",
    "issued_at": "2024-03-15T14:30:00Z",
    "valid_until": null
  },
  "certificate_created": true
}
```

---

### 6. View Course Statistics

**Get course enrollment stats:**
```bash
curl -X GET http://localhost:8000/api/education/courses/5/statistics/ \
  -H "Content-Type: application/json"
```

**Response:**
```json
{
  "course_id": 5,
  "course_title": "Advanced Python Programming",
  "total_enrollments": 156,
  "completed_enrollments": 45,
  "completion_rate": 28.85,
  "total_lectures": 12
}
```

---

## Medical App Examples

### 1. Browse Doctors by Specialty

**List all verified doctors:**
```bash
curl -X GET http://localhost:8000/api/medical/doctors/ \
  -H "Content-Type: application/json"
```

**Filter by specialization:**
```bash
curl -X GET "http://localhost:8000/api/medical/doctors/?specialization=CARDIOLOGIST" \
  -H "Content-Type: application/json"
```

**Response:**
```json
{
  "count": 25,
  "results": [
    {
      "id": 1,
      "user_name": "Dr. John Doe",
      "user_email": "dr.john@example.com",
      "specialization": "CARDIOLOGIST",
      "experience_years": 15,
      "is_verified": true
    },
    {
      "id": 3,
      "user_name": "Dr. Sarah Smith",
      "user_email": "dr.sarah@example.com",
      "specialization": "CARDIOLOGIST",
      "experience_years": 8,
      "is_verified": true
    }
  ]
}
```

---

### 2. View Doctor Details

```bash
curl -X GET http://localhost:8000/api/medical/doctors/1/ \
  -H "Content-Type: application/json"
```

**Response:**
```json
{
  "id": 1,
  "user": {
    "id": 5,
    "email": "dr.john@example.com",
    "full_name": "Dr. John Doe",
    "phone_number": "9876543210"
  },
  "specialization": "CARDIOLOGIST",
  "license_number": "LIC123456789",
  "phone_number": "9876543210",
  "clinic_address": "123 Medical Center, Cardiology Wing",
  "experience_years": 15,
  "is_verified": true,
  "appointment_count": 8,
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-03-15T10:00:00Z"
}
```

---

### 3. Book an Appointment

**Request:**
```bash
curl -X POST http://localhost:8000/api/medical/appointments/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "doctor": 1,
    "appointment_date": "2024-04-10T14:00:00Z",
    "consultation_fee": "50.00"
  }'
```

**Response (201 Created):**
```json
{
  "id": 89,
  "doctor": 1,
  "doctor_name": "Dr. John Doe",
  "doctor_specialization": "CARDIOLOGIST",
  "patient": 10,
  "patient_email": "patient@example.com",
  "appointment_date": "2024-04-10T14:00:00Z",
  "status": "SCHEDULED",
  "digital_prescription": null,
  "consultation_notes": null,
  "consultation_fee": "50.00",
  "created_at": "2024-03-15T12:00:00Z",
  "completed_at": null,
  "cancellation_reason": null
}
```

---

### 4. Upload Prescription (Patient)

**Request:**
```bash
curl -X POST http://localhost:8000/api/medical/prescriptions/ \
  -H "Authorization: Bearer $TOKEN" \
  -F "image=@prescription.jpg" \
  -F "expiry_date=2024-04-15"
```

**Response (201 Created):**
```json
{
  "id": 42,
  "patient": 10,
  "patient_email": "patient@example.com",
  "image": "https://example.com/media/prescriptions/prescription_2024_03_15.jpg",
  "status": "PENDING",
  "verified_by": null,
  "verified_by_name": null,
  "rejection_reason": null,
  "uploaded_at": "2024-03-15T12:15:00Z",
  "verified_at": null,
  "expiry_date": "2024-04-15"
}
```

---

### 5. Browse Medicines

**List all available medicines:**
```bash
curl -X GET http://localhost:8000/api/medical/medicines/ \
  -H "Content-Type: application/json"
```

**Filter by prescription requirement:**
```bash
curl -X GET "http://localhost:8000/api/medical/medicines/?requires_prescription=false&in_stock=true" \
  -H "Content-Type: application/json"
```

**Search medicines:**
```bash
curl -X GET "http://localhost:8000/api/medical/medicines/?search=aspirin" \
  -H "Content-Type: application/json"
```

**Response:**
```json
{
  "count": 150,
  "results": [
    {
      "id": 1,
      "name": "Aspirin 500mg",
      "description": "Effective pain reliever and anti-inflammatory",
      "price": "5.99",
      "stock_quantity": 500,
      "requires_prescription": false,
      "manufacturer": "Generic Pharma",
      "expiry_date": "2025-12-31",
      "dosage": "500mg",
      "is_available": true,
      "created_at": "2024-01-10T10:00:00Z",
      "updated_at": "2024-01-20T15:00:00Z"
    }
  ]
}
```

---

### 6. Doctor Completes Appointment

**Request (Doctor only):**
```bash
curl -X POST http://localhost:8000/api/medical/appointments/89/complete_appointment/ \
  -H "Authorization: Bearer $DOCTOR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "digital_prescription": "Take Lisinopril 5mg once daily. Follow up after 2 weeks.",
    "consultation_notes": "Patient shows improved heart condition. Continue current medications."
  }'
```

**Response (200 OK):**
```json
{
  "message": "Appointment completed successfully.",
  "appointment": {
    "id": 89,
    "doctor": 1,
    "doctor_name": "Dr. John Doe",
    "patient": 10,
    "patient_email": "patient@example.com",
    "appointment_date": "2024-04-10T14:00:00Z",
    "status": "COMPLETED",
    "digital_prescription": "Take Lisinopril 5mg once daily. Follow up after 2 weeks.",
    "consultation_notes": "Patient shows improved heart condition. Continue current medications.",
    "consultation_fee": "50.00",
    "created_at": "2024-03-15T12:00:00Z",
    "completed_at": "2024-04-10T14:30:00Z",
    "doctor_details": { ... }
  }
}
```

---

### 7. Cancel Appointment (Patient)

**Request:**
```bash
curl -X POST http://localhost:8000/api/medical/appointments/89/cancel/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "cancellation_reason": "Schedule conflict - unable to attend"
  }'
```

**Response (200 OK):**
```json
{
  "message": "Appointment cancelled successfully.",
  "appointment": {
    "id": 89,
    "status": "CANCELLED",
    "cancellation_reason": "Schedule conflict - unable to attend",
    ...
  }
}
```

---

### 8. Verify Prescription (Admin/Staff)

**Request:**
```bash
curl -X POST http://localhost:8000/api/medical/prescriptions/42/verify/ \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

**Response (200 OK):**
```json
{
  "message": "Prescription verified successfully.",
  "prescription": {
    "id": 42,
    "status": "VERIFIED",
    "verified_by": 1,
    "verified_by_name": "Admin User",
    "verified_at": "2024-03-15T13:00:00Z",
    ...
  }
}
```

---

### 9. Reject Prescription (Admin/Staff)

**Request:**
```bash
curl -X POST http://localhost:8000/api/medical/prescriptions/42/reject/ \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "rejection_reason": "Image quality too blurry - please resubmit"
  }'
```

**Response (200 OK):**
```json
{
  "message": "Prescription rejected.",
  "prescription": {
    "id": 42,
    "status": "REJECTED",
    "rejection_reason": "Image quality too blurry - please resubmit",
    "verified_by": 1,
    "verified_at": "2024-03-15T13:00:00Z",
    ...
  }
}
```

---

## Common Workflows

### Workflow 1: Student Learning Path

1. **Search for courses**
   ```bash
   GET /api/education/courses/?category=PROGRAMMING&search=python
   ```

2. **Enroll in course**
   ```bash
   POST /api/education/enrollments/
   Body: {"course": 5}
   ```

3. **View course lectures**
   ```bash
   GET /api/education/lectures/?course_id=5
   ```

4. **Track progress**
   ```bash
   GET /api/education/enrollments/my_enrollments/
   ```

5. **Complete and get certificate**
   ```bash
   POST /api/education/enrollments/42/mark_completed/
   ```

---

### Workflow 2: Patient Healthcare Journey

1. **Browse doctors**
   ```bash
   GET /api/medical/doctors/?specialization=GENERAL
   ```

2. **Book appointment**
   ```bash
   POST /api/medical/appointments/
   Body: {"doctor": 1, "appointment_date": "2024-04-10T14:00:00Z"}
   ```

3. **Upload prescription if needed**
   ```bash
   POST /api/medical/prescriptions/
   Body: multipart form with image
   ```

4. **View upcoming appointments**
   ```bash
   GET /api/medical/appointments/upcoming/
   ```

5. **View appointment details & prescription**
   ```bash
   GET /api/medical/appointments/89/
   ```

---

### Workflow 3: Doctor Consultation

1. **View profile**
   ```bash
   GET /api/medical/doctors/my_profile/
   ```

2. **Check upcoming appointments**
   ```bash
   GET /api/medical/doctors/1/upcoming_appointments/
   ```

3. **Complete appointment with prescription**
   ```bash
   POST /api/medical/appointments/89/complete_appointment/
   Body: {"digital_prescription": "...", "consultation_notes": "..."}
   ```

4. **View statistics**
   ```bash
   GET /api/medical/doctors/1/statistics/
   ```

---

### Workflow 4: Admin/Staff Tasks

1. **Add medicine to inventory**
   ```bash
   POST /api/medical/medicines/
   Body: medicine details
   ```

2. **Check low stock**
   ```bash
   GET /api/medical/medicines/low_stock/
   ```

3. **Verify prescriptions**
   ```bash
   GET /api/medical/prescriptions/pending/
   POST /api/medical/prescriptions/{id}/verify/
   ```

4. **View all system data**
   - Education: Admin panel at `/admin/`
   - Medical: Admin panel at `/admin/`

---

## Error Handling

### Example: Course Not Found

```bash
curl -X GET http://localhost:8000/api/education/courses/999/
```

**Response (404 Not Found):**
```json
{
  "detail": "Not found."
}
```

---

### Example: Unauthorized Doctor Modifying Lecture

```bash
curl -X PUT http://localhost:8000/api/education/lectures/1/ \
  -H "Authorization: Bearer $OTHER_INSTRUCTOR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title"}'
```

**Response (403 Forbidden):**
```json
{
  "detail": "Only the course instructor can edit lectures."
}
```

---

### Example: Invalid Appointment Date

```bash
curl -X POST http://localhost:8000/api/medical/appointments/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "doctor": 1,
    "appointment_date": "2020-04-10T14:00:00Z"
  }'
```

**Response (400 Bad Request):**
```json
{
  "appointment_date": ["Appointment date must be in the future."]
}
```

---

## Testing with Postman

### Import Collection

Create a Postman collection with these requests:

```json
{
  "info": {
    "name": "QabiFly Education & Medical",
    "description": "API collection for testing"
  },
  "item": [
    {
      "name": "Get Courses",
      "request": {
        "method": "GET",
        "url": "{{baseUrl}}/education/courses/"
      }
    },
    {
      "name": "Create Enrollment",
      "request": {
        "method": "POST",
        "url": "{{baseUrl}}/education/enrollments/",
        "body": {"course": 5}
      }
    }
  ]
}
```

Set `{{baseUrl}}` = `http://localhost:8000/api`

---

## Rate Limiting

Be aware that production instances may have rate limiting:

```
Anonymous: 100 requests/hour
Authenticated: 1000 requests/hour
```

---

## Next Steps

1. Read the full [Education API Documentation](./education/EDUCATION_API.md)
2. Read the full [Medical API Documentation](./medical/MEDICAL_API.md)
3. Follow the [Integration Guide](./INTEGRATION_GUIDE.md) for setup
4. Explore the Django Admin at `/admin/`

---

