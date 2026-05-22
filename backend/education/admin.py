from django.contrib import admin
from .models import Course, Lecture, Enrollment, Certificate


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'instructor', 'category', 'price', 'is_active', 'created_at']
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['title', 'description', 'instructor__email']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Course Information', {
            'fields': ('title', 'description', 'instructor', 'thumbnail', 'category', 'price')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Lecture)
class LectureAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'is_live', 'scheduled_at', 'order', 'created_at']
    list_filter = ['is_live', 'course', 'created_at']
    search_fields = ['title', 'course__title']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Lecture Information', {
            'fields': ('course', 'title', 'description', 'youtube_url', 'duration_minutes', 'order')
        }),
        ('Live Status', {
            'fields': ('is_live', 'scheduled_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'is_completed', 'progress_percentage', 'enrolled_at']
    list_filter = ['is_completed', 'enrolled_at', 'course']
    search_fields = ['student__email', 'course__title']
    readonly_fields = ['enrolled_at', 'completed_at']
    fieldsets = (
        ('Enrollment Information', {
            'fields': ('student', 'course', 'progress_percentage')
        }),
        ('Status', {
            'fields': ('is_completed', 'enrolled_at', 'completed_at')
        }),
    )


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'certificate_id', 'issued_at', 'valid_until']
    list_filter = ['issued_at', 'course']
    search_fields = ['student__email', 'course__title', 'certificate_id']
    readonly_fields = ['certificate_id', 'issued_at']
    fieldsets = (
        ('Certificate Information', {
            'fields': ('student', 'course', 'certificate_id')
        }),
        ('Validity', {
            'fields': ('issued_at', 'valid_until')
        }),
    )
