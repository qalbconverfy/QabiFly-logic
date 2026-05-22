from rest_framework import serializers
from .models import Course, Lecture, Enrollment, Certificate
from core.models import CustomUser

class UserMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'full_name']

class LectureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lecture
        fields = '__all__'

class CourseDetailSerializer(serializers.ModelSerializer):
    instructor = UserMinimalSerializer(read_only=True)
    lectures = LectureSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = '__all__'

class CourseListSerializer(serializers.ModelSerializer):
    instructor = UserMinimalSerializer(read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'instructor', 'thumbnail', 'category', 'price', 'is_active']

class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = '__all__'

class CertificateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certificate
        fields = '__all__'