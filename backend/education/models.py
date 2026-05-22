from django.db import models
import uuid
from core.models import CustomUser

class Course(models.Model):
    CATEGORY_CHOICES = [
        ('PROGRAMMING', 'Programming'),
        ('DATA_SCIENCE', 'Data Science'),
        ('WEB_DEVELOPMENT', 'Web Development'),
        ('MOBILE_DEVELOPMENT', 'Mobile Development'),
        ('BUSINESS', 'Business'),
        ('DESIGN', 'Design'),
        ('LANGUAGES', 'Languages'),
        ('OTHER', 'Other'),
    ]
    
    title = models.CharField(max_length=255, unique=True)
    description = models.TextField()
    instructor = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='instructed_courses')
    thumbnail = models.ImageField(upload_to='course_thumbnails/', blank=True, null=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='OTHER')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class Lecture(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lectures')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    youtube_url = models.URLField()
    is_live = models.BooleanField(default=False)
    scheduled_at = models.DateTimeField(blank=True, null=True)
    duration_minutes = models.IntegerField(default=0)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.course.title} - {self.title}"

class Enrollment(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    is_completed = models.BooleanField(default=False)
    progress_percentage = models.FloatField(default=0.0)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.student.email} enrolled in {self.course.title}"

class Certificate(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='certificates')
    certificate_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    valid_until = models.DateTimeField(blank=True, null=True)