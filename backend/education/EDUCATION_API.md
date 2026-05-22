# Education App - Complete API Documentation

## Overview
The Education App provides a comprehensive Learning Management System (LMS) for the QabiFly platform. It enables instructors to create and manage courses, lectures, and handle student enrollments with automatic certificate generation upon completion.

## Models

### 1. Course
Represents educational courses offered on the platform.

**Fields:**
- `id` (BigAutoField): Primary key
- `title` (CharField): Unique course title (max 255 chars)
- `description` (TextField): Detailed course description
- `instructor` (ForeignKey): Reference to CustomUser (the course creator)
- `thumbnail` (ImageField): Course cover image
- `category` (CharField): PROGRAMMING, DATA_SCIENCE, WEB_DEVELOPMENT, MOBILE_DEVELOPMENT, BUSINESS, DESIGN, LANGUAGES, OTHER
- `price` (DecimalField): Course price (max 10 digits, 2 decimals)
- `created_at` (DateTimeField): Auto-generated creation timestamp
- `updated_at` (DateTimeField): Auto-updated modification timestamp
- `is_active` (BooleanField): Soft delete flag (default: True)

---

### 2. Lecture
Represents individual lectures within a course.

**Fields:**
- `id` (BigAutoField): Primary key
- `course` (ForeignKey): Reference to Course
- `title` (CharField): Lecture title (max 255 chars)
- `description` (TextField): Optional lecture description
- `youtube_url` (URLField): YouTube video link
- `is_live` (BooleanField): Live stream indicator
- `scheduled_at` (DateTimeField): Live stream scheduled time
- `duration_minutes` (IntegerField): Video duration in minutes (optional)
- `order` (IntegerField): Lecture sequence order (default: 0)
- `created_at` (DateTimeField): Auto-generated timestamp
- `updated_at` (DateTimeField): Auto-updated timestamp

---

### 3. Enrollment
Represents student enrollment in courses.

**Fields:**
- `id` (BigAutoField): Primary key
- `student` (ForeignKey): Reference to CustomUser (the student)
- `course` (ForeignKey): Reference to Course
- `enrolled_at` (DateTimeField): Enrollment timestamp
- `is_completed` (BooleanField): Completion status
- `completed_at` (DateTimeField): Completion timestamp (nullable)
- `progress_percentage` (FloatField): Course progress (0-100)

**Constraints:**
- Unique constraint on (student, course) - student can't enroll twice in same course

---

### 4. Certificate
Represents completion certificates for courses.

**Fields:**
- `id` (BigAutoField): Primary key
- `student` (ForeignKey): Reference to CustomUser
- `course` (ForeignKey): Reference to Course
- `certificate_id` (UUIDField): Unique certificate identifier (auto-generated)
- `issued_at` (DateTimeField): Certificate issuance timestamp
- `valid_until` (DateTimeField): Certificate expiry date (optional)

**Constraints:**
- Unique constraint on (student, course) - one cert per student-course pair

---

## API Endpoints

### Course Endpoints

#### 1. List Courses
```
GET /api/education/courses/
```

**Query Parameters:**
- `category` (optional): Filter by category
- `search`: Search in title/description
- `ordering`: Sort by field

**Response:**
```json
{
  "count": 10,
  "next": "...",
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "Python Basics",
      "description": "Learn Python from scratch",
      "instructor_name": "John Doe",
      "category": "PROGRAMMING",
      "price": "99.99",
      "is_active": true,
      "lecture_count": 12,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

**Permissions:** Anyone (no authentication required)

---

#### 2. Retrieve Course Details
```
GET /api/education/courses/{id}/
```

**Response:**
```json
{
  "id": 1,
  "title": "Python Basics",
  "description": "Learn Python from scratch",
  "instructor": {
    "id": 5,
    "email": "instructor@example.com",
    "first_name": "John",
    "last_name": "Doe"
  },
  "thumbnail": "https://example.com/thumbnail.jpg",
  "category": "PROGRAMMING",
  "price": "99.99",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-20T15:45:00Z",
  "is_active": true,
  "lectures": [
    {
      "id": 1,
      "course": 1,
      "title": "Introduction to Python",
      "youtube_url": "https://youtube.com/watch?v=...",
      "is_live": false,
      "scheduled_at": null,
      "duration_minutes": 45,
      "order": 1,
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z"
    }
  ],
  "enrollment_count": 125
}
```

**Permissions:** Anyone (no authentication required)

---

#### 3. Create Course
```
POST /api/education/courses/
Content-Type: application/json

{
  "title": "Advanced Python",
  "description": "Deep dive into Python",
  "thumbnail": "...",
  "category": "PROGRAMMING",
  "price": "149.99"
}
```

**Permissions:** Authenticated users (instructor role)

**Response:** (201 Created)
```json
{
  "id": 2,
  "title": "Advanced Python",
  "instructor": { ... },
  "category": "PROGRAMMING",
  "price": "149.99",
  ...
}
```

---

#### 4. Update Course
```
PUT /api/education/courses/{id}/
PATCH /api/education/courses/{id}/
Content-Type: application/json
```

**Permissions:** Course instructor only

---

#### 5. Delete Course
```
DELETE /api/education/courses/{id}/
```

**Permissions:** Course instructor only

---

#### 6. Course Statistics
```
GET /api/education/courses/{id}/statistics/
```

**Response:**
```json
{
  "course_id": 1,
  "course_title": "Python Basics",
  "total_enrollments": 150,
  "completed_enrollments": 45,
  "completion_rate": 30.0,
  "total_lectures": 12
}
```

**Permissions:** Anyone (publicly visible)

---

#### 7. My Enrollment Status
```
GET /api/education/courses/{id}/my_enrollment/
```

**Response:**
```json
{
  "id": 10,
  "student": 5,
  "student_email": "student@example.com",
  "course": 1,
  "course_title": "Python Basics",
  "enrolled_at": "2024-02-01T08:00:00Z",
  "is_completed": false,
  "completed_at": null,
  "progress_percentage": 45.0
}
```

**Permissions:** Authenticated users

---

### Lecture Endpoints

#### 1. List Lectures
```
GET /api/education/lectures/?course_id=1
```

**Query Parameters:**
- `course_id` (optional): Filter by course

**Response:**
```json
{
  "count": 12,
  "results": [
    {
      "id": 1,
      "course": 1,
      "title": "Introduction to Python",
      "description": "Setup and basics",
      "youtube_url": "https://youtube.com/watch?v=...",
      "is_live": false,
      "scheduled_at": null,
      "duration_minutes": 45,
      "order": 1,
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

**Permissions:** Anyone

---

#### 2. Create Lecture
```
POST /api/education/lectures/
Content-Type: application/json

{
  "course": 1,
  "title": "Variables and Data Types",
  "description": "Learn about Python variables",
  "youtube_url": "https://youtube.com/watch?v=...",
  "is_live": false,
  "order": 2,
  "duration_minutes": 50
}
```

**Permissions:** Course instructor only

**Error Response (403 Forbidden):**
```json
{
  "detail": "Only the course instructor can add lectures."
}
```

---

#### 3. Update Lecture
```
PUT /api/education/lectures/{id}/
```

**Permissions:** Course instructor only

---

#### 4. Delete Lecture
```
DELETE /api/education/lectures/{id}/
```

**Permissions:** Course instructor only

---

### Enrollment Endpoints

#### 1. List Enrollments
```
GET /api/education/enrollments/
```

**Response:**
```json
{
  "count": 250,
  "results": [
    {
      "id": 1,
      "student": 5,
      "student_email": "student@example.com",
      "course": 1,
      "course_title": "Python Basics",
      "enrolled_at": "2024-02-01T08:00:00Z",
      "is_completed": false,
      "completed_at": null,
      "progress_percentage": 0.0
    }
  ]
}
```

**Permissions:** Authenticated users (see own/instructed course enrollments)

---

#### 2. Create Enrollment
```
POST /api/education/enrollments/
Content-Type: application/json

{
  "course": 1
}
```

**Permissions:** Authenticated users

**Response:** (201 Created)
```json
{
  "id": 150,
  "student": 5,
  "student_email": "student@example.com",
  "course": 1,
  "course_title": "Python Basics",
  "enrolled_at": "2024-02-15T10:00:00Z",
  "is_completed": false,
  "completed_at": null,
  "progress_percentage": 0.0
}
```

---

#### 3. Mark Course Completed
```
POST /api/education/enrollments/{enrollment_id}/mark_completed/
```

**Response:** (200 OK)
```json
{
  "message": "Course marked as completed.",
  "enrollment": {
    "id": 1,
    "student": 5,
    "course": 1,
    "enrolled_at": "2024-02-01T08:00:00Z",
    "is_completed": true,
    "completed_at": "2024-03-15T14:30:00Z",
    "progress_percentage": 100.0
  },
  "certificate": {
    "id": 10,
    "student": 5,
    "student_email": "student@example.com",
    "course": 1,
    "course_title": "Python Basics",
    "certificate_id": "550e8400-e29b-41d4-a716-446655440000",
    "issued_at": "2024-03-15T14:30:00Z",
    "valid_until": null
  },
  "certificate_created": true
}
```

**Permissions:** Authenticated users (own enrollment only)

---

#### 4. My Enrollments
```
GET /api/education/enrollments/my_enrollments/
```

**Response:** All enrollments for current user

---

#### 5. Completed Courses
```
GET /api/education/enrollments/completed_courses/
```

**Response:** Only completed enrollments for current user

---

### Certificate Endpoints

Certificates are auto-generated when marking enrollment as completed. They can be viewed but not directly created.

#### 1. View Certificate
```
GET /api/education/certificates/{certificate_id}/
```

**Response:**
```json
{
  "id": 10,
  "student": 5,
  "student_email": "student@example.com",
  "course": 1,
  "course_title": "Python Basics",
  "certificate_id": "550e8400-e29b-41d4-a716-446655440000",
  "issued_at": "2024-03-15T14:30:00Z",
  "valid_until": null
}
```

---

## Permissions & Authorization

### Course Permissions
- **List/Retrieve**: `IsAuthenticatedOrReadOnly` - Everyone can view, must be authenticated to create
- **Create**: Must be authenticated
- **Update/Delete**: `IsInstructorOrReadOnly` - Only course instructor can modify

### Lecture Permissions
- **List/Retrieve**: `IsAuthenticatedOrReadOnly` - Everyone can view
- **Create/Update/Delete**: Only course instructor can perform actions

### Enrollment Permissions
- **List**: Authenticated users see their own or courses they instruct
- **Create**: Must be authenticated
- **Custom Actions**: Owner validation on sensitive operations

### Certificate Permissions
- **View**: Must be owner or staff

---

## Error Responses

### 400 Bad Request
```json
{
  "field_name": ["Error message"]
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

---

## Usage Examples

### Instructor Workflow
1. Create course: `POST /api/education/courses/`
2. Add lectures: `POST /api/education/lectures/`
3. View enrollments: `GET /api/education/enrollments/?course__id=1`

### Student Workflow
1. Browse courses: `GET /api/education/courses/`
2. Enroll: `POST /api/education/enrollments/`
3. Track progress: `GET /api/education/enrollments/my_enrollments/`
4. Complete course: `POST /api/education/enrollments/{id}/mark_completed/`
5. Download certificate

---

## Database Queries Optimized

- Course listing includes `select_related('instructor')` and `prefetch_related('lectures')`
- Enrollments include `select_related('student', 'course')`
- Index on `instructor`, `category`, `is_active`, `student`, `course`, `is_completed`

