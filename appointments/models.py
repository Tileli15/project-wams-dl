from django.db import models
from patients.models import Patient
from django.contrib.auth.models import User
from datetime import date

class Appointment(models.Model):
    STATUS_CHOICES = [
        ("SCHEDULED", "Planifié"),
        ("DONE", "Terminé"),
        ("CANCELLED", "Annulé"),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="appointments",
    )

    doctor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="doctor_appointments",
    )

    date = models.DateField()
    time = models.TimeField()

    reason = models.CharField(max_length=255, blank=True)

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="SCHEDULED",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-time"]

def __str__(self):
    return f"{self.patient} - {self.date} {self.time}"
    
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test

from .models import Appointment
from .forms import AppointmentForm
from patients.models import Patient


def is_doctor(user):
    return user.is_authenticated and user.groups.filter(name="doctors").exists()


# قائمة كل المواعيد
@login_required
def appointment_list(request):
    appointments = Appointment.objects.select_related("patient", "doctor")
    return render(request, "rendezvous/appointment_list.html", {"appointments": appointments})


# إنشاء موعد جديد (يمكن للطبيب والسكرتيرة)
@login_required
def appointment_create(request, patient_pk=None):
    if patient_pk:
        patient = get_object_or_404(Patient, pk=patient_pk)
    else:
        patient = None

    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save()
            # بعد الحفظ نرجع إلى صفحة المريض إن أعطي patient_pk
            if patient:
                return redirect("patients:detail", pk=patient.pk)
            return redirect("rendezvous:list")
    else:
        initial = {}
        if patient:
            initial["patient"] = patient
        form = AppointmentForm(initial=initial)

    return render(
        request,
        "rendezvous/appointment_form.html",
        {"form": form, "patient": patient},
    )


# تعديل موعد (يمكن للجميع تعديل التفاصيل ما عدا الحالة)
@login_required
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    if request.method == "POST":
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            return redirect("rendezvous:list")
    else:
        form = AppointmentForm(instance=appointment)

    return render(
        request,
        "rendezvous/appointment_form.html",
        {"form": form, "appointment": appointment},
    )


# تغيير الحالة – للطبيب فقط
@user_passes_test(is_doctor)
def appointment_change_status(request, pk, status):
    appointment = get_object_or_404(Appointment, pk=pk)

    if status not in ["SCHEDULED", "DONE", "CANCELLED"]:
        return redirect("rendezvous:list")

    appointment.status = status
    appointment.save()

    # لو جاي من صفحة المريض
    if "next" in request.GET:
        return redirect(request.GET["next"])

    return redirect("rendezvous:list")


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    records = patient.records.all().order_by("-date")  # كما عندك

    rdv_count = patient.appointments.count()
    rdv_today = patient.appointments.filter(date__exact=date.today()).count()  # لو حبيت

    return render(
        request,
        "patients/patient_detail.html",
        {
            "patient": patient,
            "records": records,
            "rdv_count": rdv_count,
            "rdv_today": rdv_today,
        },
    )
