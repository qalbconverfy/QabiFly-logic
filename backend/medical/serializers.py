from rest_framework import serializers
from .models import Medicine, Doctor, Prescription, Appointment

class MedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = '__all__'

class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = '__all__'

class PrescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prescription
        fields = '__all__'
        read_only_fields = ['patient', 'status']

class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = '__all__'
        read_only_fields = ['patient', 'status', 'digital_prescription']

class AppointmentCompleteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ['digital_prescription']