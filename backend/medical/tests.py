from django.test import TestCase
from django.utils import timezone
from core.models import CustomUser
from .models import Medicine, Doctor, Prescription, Appointment


class MedicineModelTest(TestCase):
    """
    Test cases for Medicine model.
    """
    def test_create_medicine(self):
        medicine = Medicine.objects.create(
            name='Aspirin',
            description='Pain reliever',
            price=5.99,
            stock_quantity=100,
            requires_prescription=False
        )
        self.assertEqual(medicine.name, 'Aspirin')
        self.assertEqual(medicine.price, 5.99)
        self.assertFalse(medicine.requires_prescription)

    def test_medicine_with_prescription_requirement(self):
        medicine = Medicine.objects.create(
            name='Antibiotics',
            description='Prescription antibiotic',
            price=15.99,
            stock_quantity=50,
            requires_prescription=True
        )
        self.assertTrue(medicine.requires_prescription)


class DoctorModelTest(TestCase):
    """
    Test cases for Doctor model.
    """
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            email='doctor@test.com',
            password='testpass123',
            first_name='John',
            last_name='Doe'
        )

    def test_create_doctor(self):
        doctor = Doctor.objects.create(
            user=self.user,
            specialization='CARDIOLOGIST',
            license_number='LIC123456',
            experience_years=10
        )
        self.assertEqual(doctor.user, self.user)
        self.assertEqual(doctor.specialization, 'CARDIOLOGIST')
        self.assertFalse(doctor.is_verified)

    def test_doctor_str_representation(self):
        doctor = Doctor.objects.create(
            user=self.user,
            specialization='GENERAL',
            license_number='LIC789012'
        )
        self.assertIn('Dr.', str(doctor))


class PrescriptionModelTest(TestCase):
    """
    Test cases for Prescription model.
    """
    def setUp(self):
        self.patient = CustomUser.objects.create_user(
            email='patient@test.com',
            password='testpass123'
        )

    def test_create_prescription(self):
        prescription = Prescription.objects.create(
            patient=self.patient,
            status='PENDING'
        )
        self.assertEqual(prescription.patient, self.patient)
        self.assertEqual(prescription.status, 'PENDING')

    def test_prescription_verification(self):
        admin_user = CustomUser.objects.create_user(
            email='admin@test.com',
            password='testpass123',
            is_staff=True
        )
        prescription = Prescription.objects.create(
            patient=self.patient,
            status='VERIFIED',
            verified_by=admin_user
        )
        self.assertEqual(prescription.verified_by, admin_user)
        self.assertEqual(prescription.status, 'VERIFIED')


class AppointmentModelTest(TestCase):
    """
    Test cases for Appointment model.
    """
    def setUp(self):
        self.doctor_user = CustomUser.objects.create_user(
            email='doctor@test.com',
            password='testpass123'
        )
        self.patient = CustomUser.objects.create_user(
            email='patient@test.com',
            password='testpass123'
        )
        self.doctor = Doctor.objects.create(
            user=self.doctor_user,
            specialization='GENERAL',
            license_number='LIC123456'
        )

    def test_create_appointment(self):
        future_date = timezone.now() + timezone.timedelta(days=1)
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=future_date,
            status='SCHEDULED'
        )
        self.assertEqual(appointment.doctor, self.doctor)
        self.assertEqual(appointment.patient, self.patient)
        self.assertEqual(appointment.status, 'SCHEDULED')

    def test_appointment_completion(self):
        future_date = timezone.now() + timezone.timedelta(days=1)
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=future_date,
            status='SCHEDULED'
        )
        appointment.status = 'COMPLETED'
        appointment.digital_prescription = 'Take medicine twice daily'
        appointment.completed_at = timezone.now()
        appointment.save()

        self.assertEqual(appointment.status, 'COMPLETED')
        self.assertIsNotNone(appointment.digital_prescription)
