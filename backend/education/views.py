from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db import transaction
from django.db import models
from .models import Course, Lecture, Enrollment, Certificate
from .serializers import (
    CourseDetailSerializer, CourseListSerializer, LectureSerializer,
    EnrollmentSerializer, CertificateSerializer
)


class IsInstructorOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow instructors to edit courses.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.instructor == request.user


class CourseViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Course model with comprehensive permissions and filtering.
    """
    queryset = Course.objects.select_related('instructor').prefetch_related('lectures')
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsInstructorOrReadOnly]

    def get_serializer_class(self):
        if self.action == 'list':
            return CourseListSerializer
        return CourseDetailSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        return queryset

    def perform_create(self, serializer):
        """
        Create course with current user as instructor.
        """
        serializer.save(instructor=self.request.user)

    def perform_update(self, serializer):
        """
        Update course, ensuring instructor ownership.
        """
        if self.request.user != self.get_object().instructor:
            raise permissions.PermissionDenied(
                "You do not have permission to edit this course."
            )
        serializer.save()

    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """
        Get course statistics including enrollment and completion rates.
        """
        course = self.get_object()
        total_enrollments = course.enrollments.count()
        completed_enrollments = course.enrollments.filter(is_completed=True).count()
        total_lectures = course.lectures.count()

        data = {
            'course_id': course.id,
            'course_title': course.title,
            'total_enrollments': total_enrollments,
            'completed_enrollments': completed_enrollments,
            'completion_rate': (
                (completed_enrollments / total_enrollments * 100)
                if total_enrollments > 0 else 0
            ),
            'total_lectures': total_lectures,
        }
        return Response(data)

    @action(detail=True, methods=['get'])
    def my_enrollment(self, request, pk=None):
        """
        Get current user's enrollment status for this course.
        """
        course = self.get_object()
        try:
            enrollment = course.enrollments.get(student=request.user)
            serializer = EnrollmentSerializer(enrollment)
            return Response(serializer.data)
        except Enrollment.DoesNotExist:
            return Response(
                {'detail': 'Not enrolled in this course.'},
                status=status.HTTP_404_NOT_FOUND
            )


class LectureViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Lecture model with proper permissions.
    """
    queryset = Lecture.objects.select_related('course')
    serializer_class = LectureSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        course_id = self.request.query_params.get('course_id')
        queryset = super().get_queryset()
        if course_id:
            queryset = queryset.filter(course_id=course_id)
        return queryset

    def perform_create(self, serializer):
        """
        Only course instructor can create lectures.
        """
        course = serializer.validated_data['course']
        if course.instructor != self.request.user:
            raise permissions.PermissionDenied(
                "Only the course instructor can add lectures."
            )
        serializer.save()

    def perform_update(self, serializer):
        """
        Only course instructor can update lectures.
        """
        course = self.get_object().course
        if course.instructor != self.request.user:
            raise permissions.PermissionDenied(
                "Only the course instructor can edit lectures."
            )
        serializer.save()

    def perform_destroy(self, instance):
        """
        Only course instructor can delete lectures.
        """
        if instance.course.instructor != self.request.user:
            raise permissions.PermissionDenied(
                "Only the course instructor can delete lectures."
            )
        instance.delete()


class EnrollmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Enrollment model with custom actions for course completion.
    """
    queryset = Enrollment.objects.select_related('student', 'course')
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """
        Filter enrollments: students see their own, instructors see their course enrollments.
        """
        user = self.request.user
        queryset = super().get_queryset()

        if self.action == 'list':
            # Students see their own enrollments, instructors see enrollments in their courses
            queryset = queryset.filter(
                models.Q(student=user) | models.Q(course__instructor=user)
            )
        return queryset

    def perform_create(self, serializer):
        """
        Create enrollment for the current user.
        """
        serializer.save(student=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_completed(self, request, pk=None):
        """
        Custom action to mark course as completed and auto-generate certificate.
        """
        enrollment = self.get_object()

        # Verify ownership
        if enrollment.student != request.user:
            raise permissions.PermissionDenied(
                "You can only complete your own enrollments."
            )

        with transaction.atomic():
            # Mark enrollment as completed
            enrollment.is_completed = True
            enrollment.completed_at = timezone.now()
            enrollment.progress_percentage = 100.0
            enrollment.save()

            # Auto-generate certificate
            certificate, created = Certificate.objects.get_or_create(
                student=enrollment.student,
                course=enrollment.course,
                defaults={'issued_at': timezone.now()}
            )

        serializer = EnrollmentSerializer(enrollment)
        return Response(
            {
                'message': 'Course marked as completed.',
                'enrollment': serializer.data,
                'certificate': CertificateSerializer(certificate).data,
                'certificate_created': created
            },
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['get'])
    def my_enrollments(self, request):
        """
        Get all enrollments for the current user.
        """
        enrollments = self.get_queryset().filter(student=request.user)
        serializer = self.get_serializer(enrollments, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def completed_courses(self, request):
        """
        Get all completed courses for the current user.
        """
        enrollments = self.get_queryset().filter(
            student=request.user,
            is_completed=True
        )
        serializer = self.get_serializer(enrollments, many=True)
        return Response(serializer.data)
