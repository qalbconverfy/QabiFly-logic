from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MedicineViewSet, DoctorViewSet, PrescriptionViewSet, AppointmentViewSet

router = DefaultRouter()
router.register(r'medicines', MedicineViewSet, basename='medicine')
router.register(r'doctors', DoctorViewSet, basename='doctor')
router.register(r'prescriptions', PrescriptionViewSet, basename='prescription')
router.register(r'appointments', AppointmentViewSet, basename='appointment')

urlpatterns = [
    path('', include(router.urls)),
]
