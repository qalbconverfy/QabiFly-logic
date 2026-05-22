# Education & Medical Apps - Integration & Setup Guide

## Overview

This guide provides complete setup, migration, and deployment instructions for the new **education** and **medical** apps integrated into the QabiFly modular monolith platform.

---

## Prerequisites

- Django 5.0+
- Django REST Framework (DRF)
- PostgreSQL database
- Python 3.9+
- Pillow (for image handling)

---

## Installation & Configuration

### 1. Verify Apps are Registered

Check that both apps are in `INSTALLED_APPS` in `backend/qabifly/settings.py`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'core',
    'education',  # ✓ Added
    'medical',    # ✓ Added
]
```

### 2. Verify URLs are Registered

Check that both apps are included in `backend/qabifly/urls.py`:

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('core.urls')),
    path('api/education/', include('education.urls')),      # ✓ Added
    path('api/medical/', include('medical.urls')),          # ✓ Added
]
```

### 3. Database Migrations

```bash
# Create migrations for education app
python manage.py makemigrations education

# Create migrations for medical app
python manage.py makemigrations medical

# Apply all migrations
python manage.py migrate

# Verify migrations
python manage.py showmigrations education
python manage.py showmigrations medical
```

### 4. Create Superuser (if not exists)

```bash
python manage.py createsuperuser
```

### 5. Run Development Server

```bash
python manage.py runserver
```

Access the API at: `http://localhost:8000/api/`

---

## Static/Media Files Configuration

### For Local Development

Ensure `settings.py` has:

```python
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
```

Add to `urls.py` for development:

```python
from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

### For Production (Docker)

Ensure volumes are mounted in `docker-compose.yml`:

```yaml
volumes:
  - ./backend/media:/app/media
```

---

## Database Schema

### Education App Tables

```
┌─────────────────────────────────────┐
│ education_course                    │
├─────────────────────────────────────┤
│ id (BigAutoField, PK)               │
│ title (CharField, UNIQUE)           │
│ description (TextField)             │
│ instructor_id (FK → CustomUser)     │
│ thumbnail (ImageField)              │
│ category (CharField)                │
│ price (DecimalField)                │
│ created_at (DateTimeField)          │
│ updated_at (DateTimeField)          │
│ is_active (BooleanField)            │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ education_lecture                   │
├─────────────────────────────────────┤
│ id (BigAutoField, PK)               │
│ course_id (FK → Course)             │
│ title (CharField)                   │
│ description (TextField)             │
│ youtube_url (URLField)              │
│ is_live (BooleanField)              │
│ scheduled_at (DateTimeField)        │
│ duration_minutes (IntegerField)     │
│ order (IntegerField)                │
│ created_at (DateTimeField)          │
│ updated_at (DateTimeField)          │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ education_enrollment                │
├─────────────────────────────────────┤
│ id (BigAutoField, PK)               │
│ student_id (FK → CustomUser)        │
│ course_id (FK → Course)             │
│ enrolled_at (DateTimeField)         │
│ is_completed (BooleanField)         │
│ completed_at (DateTimeField)        │
│ progress_percentage (FloatField)    │
│ UNIQUE(student_id, course_id)       │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ education_certificate               │
├─────────────────────────────────────┤
│ id (BigAutoField, PK)               │
│ student_id (FK → CustomUser)        │
│ course_id (FK → Course)             │
│ certificate_id (UUIDField, UNIQUE)  │
│ issued_at (DateTimeField)           │
│ valid_until (DateTimeField)         │
│ UNIQUE(student_id, course_id)       │
└─────────────────────────────────────┘
```

### Medical App Tables

```
┌─────────────────────────────────────┐
│ medical_medicine                    │
├─────────────────────────────────────┤
│ id (BigAutoField, PK)               │
│ name (CharField, UNIQUE)            │
│ description (TextField)             │
│ price (DecimalField)                │
│ stock_quantity (IntegerField)       │
│ requires_prescription (BooleanField)│
│ manufacturer (CharField)            │
│ expiry_date (DateField)             │
│ dosage (CharField)                  │
│ created_at (DateTimeField)          │
│ updated_at (DateTimeField)          │
│ is_available (BooleanField)         │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ medical_doctor                      │
├─────────────────────────────────────┤
│ id (BigAutoField, PK)               │
│ user_id (OneToOne → CustomUser)     │
│ specialization (CharField)          │
│ license_number (CharField, UNIQUE)  │
│ phone_number (CharField)            │
│ clinic_address (TextField)          │
│ experience_years (IntegerField)     │
│ is_verified (BooleanField)          │
│ created_at (DateTimeField)          │
│ updated_at (DateTimeField)          │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ medical_prescription                │
├─────────────────────────────────────┤
│ id (BigAutoField, PK)               │
│ patient_id (FK → CustomUser)        │
│ image (ImageField)                  │
│ status (CharField)                  │
│ verified_by_id (FK → CustomUser)    │
│ rejection_reason (TextField)        │
│ uploaded_at (DateTimeField)         │
│ verified_at (DateTimeField)         │
│ expiry_date (DateField)             │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ medical_appointment                 │
├─────────────────────────────────────┤
│ id (BigAutoField, PK)               │
│ doctor_id (FK → Doctor)             │
│ patient_id (FK → CustomUser)        │
│ appointment_date (DateTimeField)    │
│ status (CharField)                  │
│ digital_prescription (TextField)    │
│ consultation_notes (TextField)      │
│ consultation_fee (DecimalField)     │
│ created_at (DateTimeField)          │
│ completed_at (DateTimeField)        │
│ cancellation_reason (TextField)     │
└─────────────────────────────────────┘
```

---

## Admin Panel Configuration

Both apps include comprehensive Django Admin configurations.

### Access Admin Panel

1. Navigate to: `http://localhost:8000/admin/`
2. Login with superuser credentials
3. All models are registered and ready to use

### Education Admin Features
- **Courses**: Manage course information, instructor assignment
- **Lectures**: Add/edit lectures with YouTube URL and scheduling
- **Enrollments**: Track student progress
- **Certificates**: View issued certificates

### Medical Admin Features
- **Medicines**: Add/update inventory, set prescriptions
- **Doctors**: Verify and manage doctor profiles
- **Prescriptions**: Review and verify patient prescriptions
- **Appointments**: Track appointment status

---

## Testing

### Run Tests

```bash
# Test education app
python manage.py test education

# Test medical app
python manage.py test medical

# Run all tests with verbose output
python manage.py test education medical --verbosity=2

# Generate coverage report
pip install coverage
coverage run --source='education,medical' manage.py test education medical
coverage report
coverage html  # Creates htmlcov/index.html
```

### Test Fixtures (Optional)

Create `education/fixtures/initial_data.json` for test data:

```json
[
  {
    "model": "core.customuser",
    "pk": 1,
    "fields": {
      "email": "instructor@test.com",
      "first_name": "John",
      "last_name": "Instructor",
      "password": "hashed_password"
    }
  },
  {
    "model": "education.course",
    "pk": 1,
    "fields": {
      "title": "Python Basics",
      "description": "Learn Python from scratch",
      "instructor": 1,
      "category": "PROGRAMMING",
      "price": "99.99",
      "is_active": true
    }
  }
]
```

Load fixtures:
```bash
python manage.py loaddata education/fixtures/initial_data.json
```

---

## Docker Deployment

### Dockerfile Configuration

Ensure your `backend/Dockerfile` includes both apps:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Run migrations
RUN python manage.py migrate

# Collect static files
RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "qabifly.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### Docker Compose Configuration

Update `docker-compose.yml`:

```yaml
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DEBUG=False
      - DATABASE_URL=postgresql://user:password@db:5432/qabifly
      - SECRET_KEY=your_secret_key
    volumes:
      - ./backend/media:/app/media
      - ./backend/static:/app/static
    depends_on:
      - db
      - redis

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=qabifly
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine

volumes:
  postgres_data:
```

Deploy:
```bash
docker-compose up -d
docker-compose exec backend python manage.py migrate
```

---

## Performance Optimization

### Database Indexes

Both apps include strategic database indexes:

**Education App:**
```python
# Indexes on:
# - Course: instructor, category, is_active
# - Lecture: course, is_live
# - Enrollment: student, course, is_completed
# - Certificate: student, course, certificate_id
```

**Medical App:**
```python
# Indexes on:
# - Medicine: requires_prescription, is_available
# - Doctor: is_verified, specialization
# - Prescription: patient, status
# - Appointment: doctor, patient, status, appointment_date
```

### Query Optimization

All ViewSets implement optimal querysets:

```python
# Education
Course.objects.select_related('instructor').prefetch_related('lectures')
Enrollment.objects.select_related('student', 'course')

# Medical
Doctor.objects.select_related('user')
Appointment.objects.select_related('doctor', 'doctor__user', 'patient')
```

### Caching Strategy (Optional)

Add to `settings.py`:

```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

---

## Security Considerations

### Authentication & Permissions

- All sensitive endpoints require `IsAuthenticated` permission
- Doctors can only modify their own appointments
- Patients can only see their own data
- Staff-only operations include medicine management and prescription verification

### File Upload Security

```python
# Prescription images limited to 5MB
# Stored in secure directory outside web root
# Access controlled through DRF permissions
```

### CORS Configuration

Ensure `settings.py` has proper CORS setup:

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
    "https://qabifly.com",
]

CORS_ALLOW_CREDENTIALS = True
```

---

## Monitoring & Logging

### Django Logging Configuration

Add to `settings.py`:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/var/log/django/error.log',
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'ERROR',
        },
        'education': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
        },
        'medical': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
        },
    },
}
```

---

## API Rate Limiting (Optional)

Add to `settings.py`:

```python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour'
    }
}
```

---

## Troubleshooting

### Migration Errors

```bash
# Clear all migrations and restart (⚠️ Dev only)
python manage.py migrate education zero
python manage.py migrate medical zero
python manage.py makemigrations
python manage.py migrate

# Check migration status
python manage.py showmigrations
```

### Permission Denied Errors

```bash
# Ensure user has proper permissions
python manage.py shell

from core.models import CustomUser
user = CustomUser.objects.get(email='user@example.com')
user.is_staff = True  # For admin operations
user.save()
```

### Image Upload Issues

```bash
# Ensure media directory exists and is writable
mkdir -p backend/media/prescriptions
mkdir -p backend/media/course_thumbnails
chmod 755 backend/media
```

### Database Connection Issues

```bash
# Test database connection
python manage.py dbshell

# Check migrations
python manage.py migrate --plan
```

---

## Production Deployment Checklist

- [ ] Set `DEBUG=False` in settings
- [ ] Update `ALLOWED_HOSTS` with production domain
- [ ] Set strong `SECRET_KEY`
- [ ] Configure PostgreSQL production database
- [ ] Set up Redis for caching/sessions
- [ ] Configure SSL/HTTPS
- [ ] Set up static/media file serving (CloudFront/S3)
- [ ] Configure CORS for production domain
- [ ] Set up monitoring and logging
- [ ] Run `python manage.py check --deploy`
- [ ] Create database backups strategy
- [ ] Set up CI/CD pipeline

---

## API Documentation Links

- **Education App**: See [education/EDUCATION_API.md](./education/EDUCATION_API.md)
- **Medical App**: See [medical/MEDICAL_API.md](./medical/MEDICAL_API.md)

---

## Support & Troubleshooting

For API-specific issues, refer to the detailed documentation in each app's API file.

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2024-03-15 | Initial release with education and medical apps |

---

