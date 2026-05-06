from django.contrib import admin
from .models import Patient, MedicalRecord

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "phone", "created_at")
    search_fields = ("first_name", "last_name", "phone")

@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ("patient", "title", "category", "date")
    list_filter = ("category",)
    search_fields = ("patient__first_name", "patient__last_name", "title")