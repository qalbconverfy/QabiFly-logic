from django.contrib import admin
from .models import Medicine, Prescription, Doctor, Appointment


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'stock_quantity', 'requires_prescription', 'is_available', 'created_at']
    list_filter = ['requires_prescription', 'is_available', 'created_at']
    search_fields = ['name', 'description', 'manufacturer']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Medicine Information', {
            'fields': ('name', 'description', 'manufacturer', 'dosage')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'stock_quantity')
        }),
        ('Medical Details', {
            'fields': ('requires_prescription', 'expiry_date')
        }),
        ('Status', {
            'fields': ('is_available',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialization', 'license_number', 'experience_years', 'is_verified', 'created_at']
    list_filter = ['specialization', 'is_verified', 'experience_years']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'license_number']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Professional Details', {
            'fields': ('specialization', 'license_number', 'experience_years')
        }),
        ('Contact & Location', {
            'fields': ('phone_number', 'clinic_address')
        }),
        ('Verification', {
            'fields': ('is_verified',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ['patient', 'status', 'verified_by', 'uploaded_at', 'verified_at']
    list_filter = ['status', 'uploaded_at', 'verified_at']
    search_fields = ['patient__email', 'verified_by__email']
    readonly_fields = ['uploaded_at', 'verified_at']
    fieldsets = (
        ('Prescription Information', {
            'fields': ('patient', 'image')
        }),
        ('Verification', {
            'fields': ('status', 'verified_by', 'rejection_reason')
        }),
        ('Validity', {
            'fields': ('expiry_date',)
        }),
        ('Timestamps', {
            'fields': ('uploaded_at', 'verified_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'patient', 'appointment_date', 'status', 'created_at']
    list_filter = ['status', 'appointment_date', 'created_at']
    search_fields = ['doctor__user__email', 'patient__email']
    readonly_fields = ['created_at', 'completed_at']
    fieldsets = (
        ('Appointment Details', {
            'fields': ('doctor', 'patient', 'appointment_date')
        }),
        ('Consultation', {
            'fields': ('consultation_fee', 'digital_prescription', 'consultation_notes')
        }),
        ('Status', {
            'fields': ('status', 'cancellation_reason')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )
