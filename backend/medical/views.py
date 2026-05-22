from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Medicine, Doctor, Prescription, Appointment
from .serializers import (
    MedicineSerializer, DoctorSerializer,
    PrescriptionSerializer, AppointmentSerializer, AppointmentCompleteSerializer
)

class MedicineViewSet(viewsets.ModelViewSet):
    queryset = Medicine.objects.all()
    serializer_class = MedicineSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class PrescriptionViewSet(viewsets.ModelViewSet):
    queryset = Prescription.objects.all()
    serializer_class = PrescriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user)

class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user)

    @action(detail=True, methods=['post'], serializer_class=AppointmentCompleteSerializer)
    def complete_appointment(self, request, pk=None):
        appointment = self.get_object()
        
        if not hasattr(request.user, 'doctor_profile') or appointment.doctor != request.user.doctor_profile:
            return Response(
                {'detail': 'You do not have permission to complete this appointment.'}, 
                status=status.HTTP_403_FORBIDDEN
            )
            
        if appointment.status != 'SCHEDULED':
            return Response(
                {'detail': 'Only scheduled appointments can be completed.'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            appointment.status = 'COMPLETED'
            appointment.digital_prescription = serializer.validated_data.get('digital_prescription')
            appointment.save()
            return Response(AppointmentSerializer(appointment).data)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)