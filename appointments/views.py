from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils.dateparse import parse_date

from .models import Appointment
from .forms import AppointmentForm
from patients.models import Patient


def is_doctor(user):
    return user.is_authenticated and user.profile.role == "doctor"

def is_secretary(user):
    return user.is_authenticated and user.profile.role == "secretary"


def appointment_list_doctor(request):
    appointments = Appointment.objects.select_related("patient", "doctor").order_by("-date", "-time")

    date_str = request.GET.get("date")
    if date_str:
        parsed = parse_date(date_str)
        if parsed:
            appointments = appointments.filter(date=parsed)

    status = request.GET.get("status")
    if status in ["SCHEDULED", "DONE", "CANCELLED"]:
        appointments = appointments.filter(status=status)

    return render(request, "appointments/appointment_list_doctor.html", {"appointments": appointments})


@login_required
def appointment_list_secretary(request):
    appointments = Appointment.objects.select_related("patient", "doctor").order_by("-date", "-time")

    date_str = request.GET.get("date")
    if date_str:
        parsed = parse_date(date_str)
        if parsed:
            appointments = appointments.filter(date=parsed)

    status = request.GET.get("status")
    if status in ["SCHEDULED", "DONE", "CANCELLED"]:
        appointments = appointments.filter(status=status)

    return render(request, "appointments/appointment_list_secretary.html", {"appointments": appointments})


@login_required
def appointment_create(request, patient_pk=None):
    if patient_pk:
        patient = get_object_or_404(Patient, pk=patient_pk)
    else:
        patient = None

    # تحديد الـ template والـ redirect حسب الدور
    role = request.user.profile.role
    if role == "doctor":
        template = "appointments/appointment_form.html"
        redirect_url = "appointments:list"
    else:
        template = "appointments/appointment_form_secretary.html"
        redirect_url = "appointments:list_secretary"

    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            if patient:
                return redirect("patients:detail", pk=patient.pk)
            return redirect(redirect_url)
    else:
        initial = {}
        if patient:
            initial["patient"] = patient
        form = AppointmentForm(initial=initial)

    return render(request, template, {"form": form, "patient": patient})


@login_required
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    role = request.user.profile.role
    if role == "doctor":
        template = "appointments/appointment_form.html"
        redirect_url = "appointments:list"
    else:
        template = "appointments/appointment_form_secretary.html"
        redirect_url = "appointments:list_secretary"

    if request.method == "POST":
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            return redirect(redirect_url)
    else:
        form = AppointmentForm(instance=appointment)

    return render(request, template, {"form": form, "appointment": appointment})


def appointment_change_status(request, pk, status):
    appointment = get_object_or_404(Appointment, pk=pk)

    if status not in ["SCHEDULED", "DONE", "CANCELLED"]:
        return redirect("appointments:list")

    appointment.status = status
    appointment.save()

    if "next" in request.GET:
        return redirect(request.GET["next"])

    # redirect حسب الدور
    role = request.user.profile.role
    if role == "doctor":
        return redirect("appointments:list")
    else:
        return redirect("appointments:list_secretary")
    
@login_required
def appointment_delete(request, pk):
    # السكرتيرة غير مسموح لها بالحذف
    if request.user.profile.role != "doctor":
        return redirect("appointments:list_secretary")
    
    appointment = get_object_or_404(Appointment, pk=pk)
    
    if request.method == 'POST':
        appointment.delete()
        return redirect("appointments:list")
    
    return redirect("appointments:list")