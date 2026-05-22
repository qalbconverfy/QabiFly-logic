from django.test import TestCase
from django.utils import timezone
from core.models import CustomUser
from .models import Course, Lecture, Enrollment, Certificate


class CourseModelTest(TestCase):
    """
    Test cases for Course model.
    """
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            email='instructor@test.com',
            password='testpass123'
        )

    def test_create_course(self):
        course = Course.objects.create(
            title='Python Basics',
            description='Learn Python from scratch',
            instructor=self.user,
            category='PROGRAMMING',
            price=99.99
        )
        self.assertEqual(course.title, 'Python Basics')
        self.assertEqual(course.instructor, self.user)

    def test_course_str_representation(self):
        course = Course.objects.create(
            title='Django Advanced',
            description='Advanced Django concepts',
            instructor=self.user,
            category='WEB_DEVELOPMENT',
            price=149.99
        )
        self.assertEqual(str(course), 'Django Advanced')


class LectureModelTest(TestCase):
    """
    Test cases for Lecture model.
    """
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            email='instructor@test.com',
            password='testpass123'
        )
        self.course = Course.objects.create(
            title='Web Development',
            description='Full stack web development',
            instructor=self.user,
            category='WEB_DEVELOPMENT',
            price=199.99
        )

    def test_create_lecture(self):
        lecture = Lecture.objects.create(
            course=self.course,
            title='Introduction to HTML',
            youtube_url='https://youtube.com/watch?v=example',
            order=1
        )
        self.assertEqual(lecture.title, 'Introduction to HTML')
        self.assertEqual(lecture.course, self.course)


class EnrollmentModelTest(TestCase):
    """
    Test cases for Enrollment model.
    """
    def setUp(self):
        self.instructor = CustomUser.objects.create_user(
            email='instructor@test.com',
            password='testpass123'
        )
        self.student = CustomUser.objects.create_user(
            email='student@test.com',
            password='testpass123'
        )
        self.course = Course.objects.create(
            title='Python Basics',
            description='Learn Python',
            instructor=self.instructor,
            category='PROGRAMMING',
            price=99.99
        )

    def test_create_enrollment(self):
        enrollment = Enrollment.objects.create(
            student=self.student,
            course=self.course
        )
        self.assertEqual(enrollment.student, self.student)
        self.assertEqual(enrollment.course, self.course)
        self.assertFalse(enrollment.is_completed)

    def test_enrollment_uniqueness(self):
        """
        Test that a student cannot enroll twice in the same course.
        """
        Enrollment.objects.create(
            student=self.student,
            course=self.course
        )
        with self.assertRaises(Exception):
            Enrollment.objects.create(
                student=self.student,
                course=self.course
            )


class CertificateModelTest(TestCase):
    """
    Test cases for Certificate model.
    """
    def setUp(self):
        self.instructor = CustomUser.objects.create_user(
            email='instructor@test.com',
            password='testpass123'
        )
        self.student = CustomUser.objects.create_user(
            email='student@test.com',
            password='testpass123'
        )
        self.course = Course.objects.create(
            title='Python Basics',
            description='Learn Python',
            instructor=self.instructor,
            category='PROGRAMMING',
            price=99.99
        )

    def test_create_certificate(self):
        certificate = Certificate.objects.create(
            student=self.student,
            course=self.course
        )
        self.assertEqual(certificate.student, self.student)
        self.assertEqual(certificate.course, self.course)
        self.assertIsNotNone(certificate.certificate_id)
