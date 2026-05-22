# Medical App - Complete API Documentation

## Overview
The Medical App provides comprehensive healthcare services including medicine inventory, prescription management, doctor profiles, and appointment scheduling. It integrates with the core authentication system for secure patient and doctor interactions.

## Models

### 1. Medicine
Represents pharmaceutical products available on the platform.

**Fields:**
- `id` (BigAutoField): Primary key
- `name` (CharField): Unique medicine name (max 255 chars)
- `description` (TextField): Medicine details and usage
- `price` (DecimalField): Medicine price (max 10 digits, 2 decimals, min 0.01)
- `stock_quantity` (IntegerField): Available stock (min 0)
- `requires_prescription` (BooleanField): Prescription requirement flag
- `manufacturer` (CharField): Medicine manufacturer name (optional)
- `expiry_date` (DateField): Expiry date (optional)
- `dosage` (CharField): Dosage information (optional, max 100 chars)
- `created_at` (DateTimeField): Auto-generated timestamp
- `updated_at` (DateTimeField): Auto-updated timestamp
- `is_available` (BooleanField): Availability flag (default: True)

---

### 2. Doctor
Represents medical professionals on the platform.

**Fields:**
- `id` (BigAutoField): Primary key
- `user` (OneToOneField): Reference to CustomUser (unique doctor per user)
- `specialization` (CharField): GENERAL, CARDIOLOGIST, DERMATOLOGIST, PEDIATRICIAN, ORTHOPEDIC, PSYCHIATRIST, ENT, OPHTHALMOLOGIST, NEUROLOGIST, SURGEON, OTHER
- `license_number` (CharField): Unique license identifier (max 100 chars, unique)
- `phone_number` (CharField): Doctor's contact number (optional, max 20 chars)
- `clinic_address` (TextField): Clinic/practice location (optional)
- `experience_years` (IntegerField): Years of experience (min 0)
- `is_verified` (BooleanField): Verification status by admin (default: False)
- `created_at` (DateTimeField): Auto-generated timestamp
- `updated_at` (DateTimeField): Auto-updated timestamp

---

### 3. Prescription
Represents medical prescriptions from patients.

**Fields:**
- `id` (BigAutoField): Primary key
- `patient` (ForeignKey): Reference to CustomUser (patient)
- `image` (ImageField): Prescription image upload (upload_to: 'prescriptions/')
- `status` (CharField): PENDING, VERIFIED, REJECTED
- `verified_by` (ForeignKey): Reference to CustomUser (staff member, nullable)
- `rejection_reason` (TextField): Reason for rejection (optional)
- `uploaded_at` (DateTimeField): Upload timestamp
- `verified_at` (DateTimeField): Verification timestamp (nullable)
- `expiry_date` (DateField): Prescription expiry (optional)

---

### 4. Appointment
Represents doctor-patient appointments.

**Fields:**
- `id` (BigAutoField): Primary key
- `doctor` (ForeignKey): Reference to Doctor
- `patient` (ForeignKey): Reference to CustomUser
- `appointment_date` (DateTimeField): Scheduled appointment time (must be future)
- `status` (CharField): SCHEDULED, IN_PROGRESS, COMPLETED, CANCELLED, NO_SHOW
- `digital_prescription` (TextField): Prescription notes from doctor (optional)
- `consultation_notes` (TextField): Additional consultation notes (optional)
- `consultation_fee` (DecimalField): Appointment fee (max 10 digits, 2 decimals, min 0)
- `created_at` (DateTimeField): Auto-generated timestamp
- `completed_at` (DateTimeField): Completion timestamp (nullable)
- `cancellation_reason` (TextField): Reason for cancellation (optional)

---

## API Endpoints

### Medicine Endpoints

#### 1. List Medicines
```
GET /api/medical/medicines/
```

**Query Parameters:**
- `requires_prescription` (bool): Filter by prescription requirement
- `in_stock` (bool): Filter by stock availability
- `search`: Search in name/description/manufacturer
- `ordering`: Sort by `price`, `created_at`, `stock_quantity`

**Response:**
```json
{
  "count": 250,
  "next": "...",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Aspirin 500mg",
      "description": "Pain reliever and anti-inflammatory",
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

**Permissions:** Anyone (no authentication required)

---

#### 2. Retrieve Medicine
```
GET /api/medical/medicines/{id}/
```

**Permissions:** Anyone

---

#### 3. Create Medicine
```
POST /api/medical/medicines/
Content-Type: application/json

{
  "name": "Amoxicillin 500mg",
  "description": "Antibiotic for bacterial infections",
  "price": "12.99",
  "stock_quantity": 200,
  "requires_prescription": true,
  "manufacturer": "Pharma Corp",
  "expiry_date": "2025-12-31",
  "dosage": "500mg"
}
```

**Permissions:** Staff/Admin only

**Error Response (403):**
```json
{
  "detail": "Only staff members can add medicines."
}
```

---

#### 4. Update Medicine
```
PUT /api/medical/medicines/{id}/
PATCH /api/medical/medicines/{id}/
```

**Permissions:** Staff/Admin only

---

#### 5. Delete Medicine
```
DELETE /api/medical/medicines/{id}/
```

**Permissions:** Staff/Admin only

---

#### 6. Prescription Required Medicines
```
GET /api/medical/medicines/prescription_required/
```

**Response:** Only medicines that require prescription

---

#### 7. Low Stock Medicines
```
GET /api/medical/medicines/low_stock/
```

**Response:** Medicines with stock < 20 units (useful for inventory management)

---

### Doctor Endpoints

#### 1. List Verified Doctors
```
GET /api/medical/doctors/?specialization=CARDIOLOGIST
```

**Query Parameters:**
- `specialization`: Filter by specialization
- `search`: Search in name/specialization
- `ordering`: Sort by `experience_years`, `created_at`

**Response:**
```json
{
  "count": 45,
  "results": [
    {
      "id": 1,
      "user_name": "Dr. John Doe",
      "user_email": "doctor@example.com",
      "specialization": "CARDIOLOGIST",
      "experience_years": 15,
      "is_verified": true
    }
  ]
}
```

**Permissions:** Anyone (publicly visible, only verified doctors shown)

---

#### 2. Retrieve Doctor Details
```
GET /api/medical/doctors/{id}/
```

**Response:**
```json
{
  "id": 1,
  "user": {
    "id": 5,
    "email": "doctor@example.com",
    "full_name": "Dr. John Doe",
    "phone_number": "9876543210"
  },
  "specialization": "CARDIOLOGIST",
  "license_number": "LIC123456789",
  "phone_number": "9876543210",
  "clinic_address": "123 Medical Center, City",
  "experience_years": 15,
  "is_verified": true,
  "appointment_count": 25,
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-20T15:00:00Z"
}
```

**Permissions:** Anyone

---

#### 3. My Doctor Profile
```
GET /api/medical/doctors/my_profile/
```

**Response:** Current user's doctor profile (if exists)

**Permissions:** Authenticated users

**Error Response (404):**
```json
{
  "detail": "Doctor profile not found."
}
```

---

#### 4. Doctor's Upcoming Appointments
```
GET /api/medical/doctors/{id}/upcoming_appointments/
```

**Response:** List of scheduled and in-progress appointments

---

#### 5. Doctor Statistics
```
GET /api/medical/doctors/{id}/statistics/
```

**Response:**
```json
{
  "doctor_id": 1,
  "doctor_name": "Dr. John Doe",
  "total_appointments": 150,
  "completed_appointments": 120,
  "cancelled_appointments": 10,
  "completion_rate": 80.0
}
```

**Permissions:** Anyone

---

### Prescription Endpoints

#### 1. List Prescriptions
```
GET /api/medical/prescriptions/
```

**Response:**
```json
{
  "count": 100,
  "results": [
    {
      "id": 1,
      "patient": 5,
      "patient_email": "patient@example.com",
      "image": "https://example.com/prescriptions/file.jpg",
      "status": "PENDING",
      "verified_by": null,
      "verified_by_name": null,
      "rejection_reason": null,
      "uploaded_at": "2024-02-15T10:00:00Z",
      "verified_at": null,
      "expiry_date": "2024-03-15"
    }
  ]
}
```

**Permissions:** Authenticated users (patients see own, staff sees all)

---

#### 2. Upload Prescription
```
POST /api/medical/prescriptions/
Content-Type: multipart/form-data

image: <file> (max 5MB)
expiry_date: 2024-03-15 (optional)
```

**Response:** (201 Created)
```json
{
  "id": 1,
  "patient": 5,
  "patient_email": "patient@example.com",
  "image": "https://example.com/prescriptions/file.jpg",
  "status": "PENDING",
  "verified_by": null,
  "verified_by_name": null,
  "rejection_reason": null,
  "uploaded_at": "2024-02-15T10:00:00Z",
  "verified_at": null,
  "expiry_date": "2024-03-15"
}
```

**Permissions:** Authenticated users

---

#### 3. Verify Prescription
```
POST /api/medical/prescriptions/{id}/verify/
```

**Response:** (200 OK)
```json
{
  "message": "Prescription verified successfully.",
  "prescription": {
    "id": 1,
    "status": "VERIFIED",
    "verified_by": 10,
    "verified_by_name": "Admin User",
    "verified_at": "2024-02-15T11:30:00Z",
    ...
  }
}
```

**Permissions:** Staff/Admin only

---

#### 4. Reject Prescription
```
POST /api/medical/prescriptions/{id}/reject/
Content-Type: application/json

{
  "rejection_reason": "Image quality too poor"
}
```

**Response:** (200 OK)
```json
{
  "message": "Prescription rejected.",
  "prescription": {
    "id": 1,
    "status": "REJECTED",
    "rejection_reason": "Image quality too poor",
    "verified_by": 10,
    "verified_at": "2024-02-15T11:30:00Z",
    ...
  }
}
```

**Permissions:** Staff/Admin only

**Error (400):** If rejection_reason not provided

---

#### 5. Pending Prescriptions
```
GET /api/medical/prescriptions/pending/
```

**Response:** All pending prescriptions (staff only view for processing)

**Permissions:** Staff/Admin only

---

### Appointment Endpoints

#### 1. List Appointments
```
GET /api/medical/appointments/
```

**Response:**
```json
{
  "count": 50,
  "results": [
    {
      "id": 1,
      "doctor": 1,
      "doctor_name": "Dr. John Doe",
      "doctor_specialization": "CARDIOLOGIST",
      "patient": 5,
      "patient_email": "patient@example.com",
      "appointment_date": "2024-03-15T10:00:00Z",
      "status": "SCHEDULED",
      "digital_prescription": null,
      "consultation_notes": null,
      "consultation_fee": "50.00",
      "created_at": "2024-02-20T10:00:00Z",
      "completed_at": null,
      "cancellation_reason": null
    }
  ]
}
```

**Permissions:** Authenticated users (see own appointments)

---

#### 2. Book Appointment
```
POST /api/medical/appointments/
Content-Type: application/json

{
  "doctor": 1,
  "appointment_date": "2024-03-15T10:00:00Z",
  "consultation_fee": "50.00"
}
```

**Response:** (201 Created)

**Validations:**
- Appointment date must be in future
- Consultation fee must be >= 0
- Patient cannot be a doctor

**Permissions:** Authenticated non-doctor users

---

#### 3. Complete Appointment (Doctor Action)
```
POST /api/medical/appointments/{id}/complete_appointment/
Content-Type: application/json

{
  "digital_prescription": "Take Aspirin 500mg twice daily for 7 days",
  "consultation_notes": "Patient shows good progress"
}
```

**Response:** (200 OK)
```json
{
  "message": "Appointment completed successfully.",
  "appointment": {
    "id": 1,
    "doctor": 1,
    "patient": 5,
    "appointment_date": "2024-03-15T10:00:00Z",
    "status": "COMPLETED",
    "digital_prescription": "Take Aspirin 500mg twice daily for 7 days",
    "consultation_notes": "Patient shows good progress",
    "completed_at": "2024-03-15T10:45:00Z",
    "doctor_details": { ... },
    ...
  }
}
```

**Permissions:** Assigned doctor only

**Validations:**
- Appointment must be SCHEDULED or IN_PROGRESS
- Either digital_prescription or consultation_notes required

---

#### 4. Cancel Appointment (Patient Action)
```
POST /api/medical/appointments/{id}/cancel/
Content-Type: application/json

{
  "cancellation_reason": "Schedule conflict"
}
```

**Response:** (200 OK)
```json
{
  "message": "Appointment cancelled successfully.",
  "appointment": {
    "id": 1,
    "status": "CANCELLED",
    "cancellation_reason": "Schedule conflict",
    ...
  }
}
```

**Permissions:** Patient only

**Validations:**
- Cannot cancel completed appointments

---

#### 5. My Appointments
```
GET /api/medical/appointments/my_appointments/
```

**Response:** All appointments for current user (patient or doctor)

---

#### 6. Upcoming Appointments
```
GET /api/medical/appointments/upcoming/
```

**Response:** Only future appointments (SCHEDULED or IN_PROGRESS status)

---

## Permissions & Authorization

### Medicine
- **List/Retrieve**: Public access
- **Create/Update/Delete**: Staff only

### Doctor
- **List (Verified only)**: Public access
- **Retrieve**: Public access
- **Statistics**: Public access
- **My Profile**: Authenticated users
- **Upcoming Appointments**: Authenticated users (doctor only)

### Prescription
- **List**: Authenticated (patients see own, staff sees all)
- **Upload**: Authenticated users (patients only)
- **Verify/Reject**: Staff only
- **Pending**: Staff only

### Appointment
- **List**: Authenticated users (see own or if doctor)
- **Create**: Authenticated non-doctors
- **Update**: Patients only (non-sensitive fields)
- **Complete**: Assigned doctor only
- **Cancel**: Patient only

---

## Custom Permissions

### IsDoctor
Checks if user has a doctor profile

### IsOwnerOrReadOnly
Allows owners to edit their prescription/appointment

### IsDoctorOrReadOnly
Allows assigned doctor to manage appointment

---

## Error Responses

### 400 Bad Request
```json
{
  "field_name": ["Error message"]
}
```

Examples:
```json
{
  "appointment_date": ["Appointment date must be in the future."]
}
```

### 403 Forbidden
```json
{
  "detail": "Only the assigned doctor can complete this appointment."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

---

## Usage Workflows

### Patient Journey
1. **Browse Doctors**: `GET /api/medical/doctors/`
2. **View Doctor Details**: `GET /api/medical/doctors/{id}/`
3. **Book Appointment**: `POST /api/medical/appointments/`
4. **Upload Prescription**: `POST /api/medical/prescriptions/`
5. **Track Appointment**: `GET /api/medical/appointments/my_appointments/`
6. **Cancel if needed**: `POST /api/medical/appointments/{id}/cancel/`

### Doctor Workflow
1. **View My Profile**: `GET /api/medical/doctors/my_profile/`
2. **Check Upcoming**: `GET /api/medical/doctors/{id}/upcoming_appointments/`
3. **Complete Appointment**: `POST /api/medical/appointments/{id}/complete_appointment/`
4. **View Statistics**: `GET /api/medical/doctors/{id}/statistics/`

### Admin Workflow
1. **Add Medicine**: `POST /api/medical/medicines/`
2. **Review Stock**: `GET /api/medical/medicines/low_stock/`
3. **Verify Prescriptions**: `POST /api/medical/prescriptions/{id}/verify/`
4. **Reject Invalid**: `POST /api/medical/prescriptions/{id}/reject/`

---

## Database Optimizations

- Doctor list includes `select_related('user')`
- Appointment queries include `select_related('doctor', 'doctor__user', 'patient')`
- Prescription queries include `select_related('patient', 'verified_by')`
- Indexes on `doctor`, `patient`, `status`, `appointment_date`, `requires_prescription`, `is_available`

---

## File Upload

- **Prescription Images**: Max 5MB, stored in `prescriptions/` directory
- Validate file type on client side (image/* only)
- Server performs size validation

