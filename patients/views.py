from datetime import date

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import Patient, MedicalRecord
from .forms import PatientForm, MedicalRecordForm
from appointments.models import Appointment


@login_required
def patient_list(request):
    q = request.GET.get("q", "").strip()
    patients = Patient.objects.all().order_by("last_name", "first_name")
    if q:
        patients = patients.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )
    return render(
        request,
        "patients/patient_list_doctor.html",
        {"patients": patients, "q": q},
    )


@login_required
def patient_list_sec(request):
    q = request.GET.get("q", "").strip()
    patients = Patient.objects.all().order_by("last_name", "first_name")
    if q:
        patients = patients.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )
    return render(
        request,
        "patients/patient_list_secretary.html",
        {"patients": patients, "q": q},
    )


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    # تقسيم السجلات الطبية حسب النوع (للطبيب)
    consultations = patient.records.filter(
        category="consultation"
    ).order_by("-date")
    radiographies = patient.records.filter(
        category="radiography"
    ).order_by("-date")
    bilans = patient.records.filter(
        category="blood_test"
    ).order_by("-date")
    ordonnances = patient.records.filter(
        category="prescription"
    ).order_by("-date")
    autres = patient.records.filter(
        category="other"
    ).order_by("-date")

    rdv_count = patient.appointments.count()
    rdv_today = patient.appointments.filter(date=date.today()).count()
    total_records = (
        consultations.count() + radiographies.count() +
        bilans.count() + ordonnances.count() + autres.count()
    )

    role = request.user.profile.role
    if role == "doctor":
        template = "patients/patient_detail_doctor.html"
    else:
        template = "patients/patient_detail_secretary.html"

    return render(
        request,
        template,
        {
            "patient": patient,
            "consultations": consultations,
            "radiographies": radiographies,
            "bilans": bilans,
            "ordonnances": ordonnances,
            "autres": autres,
            "rdv_count": rdv_count,
            "rdv_today": rdv_today,
            "total_records": total_records,
        },
    )


@login_required
def patient_create(request):
    role = request.user.profile.role

    if request.method == "POST":
        form = PatientForm(request.POST, request.FILES)
        if form.is_valid():
            patient = form.save()
            if role == "doctor":
                return redirect("patients:detail", pk=patient.pk)
            else:
                return redirect("patients:detail_sec", pk=patient.pk)
    else:
        form = PatientForm()

    if role == "doctor":
        template = "patients/create_doctor.html"
    else:
        template = "patients/create_secretary.html"

    return render(request, template, {"form": form})


@login_required
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    role = request.user.profile.role

    if request.method == "POST":
        form = PatientForm(request.POST, request.FILES, instance=patient)
        if form.is_valid():
            form.save()
            if role == "doctor":
                return redirect("patients:detail", pk=patient.pk)
            else:
                return redirect("patients:detail_sec", pk=patient.pk)
    else:
        form = PatientForm(instance=patient)

    if role == "doctor":
        template = "patients/patient_edit_doctor.html"
    else:
        template = "patients/patient_edit_secretary.html"

    return render(
        request,
        template,
        {
            "patient": patient,
            "form": form,
        },
    )


@login_required
def add_medical_record(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    # منع السكرتيرة من إضافة ملف طبي
    if request.user.profile.role != "doctor":
        return redirect("patients:detail_sec", pk=pk)

    if request.method == "POST":
        form = MedicalRecordForm(request.POST, request.FILES)
        if form.is_valid():
            record = form.save(commit=False)
            record.patient = patient
            record.save()
            return redirect("patients:detail", pk=pk)
    else:
        form = MedicalRecordForm()

    return render(
        request,
        "patients/medical_record_form.html",
        {
            "patient": patient,
            "form": form,
        },
    )

@login_required
def patient_delete(request, pk):
    if request.user.profile.role != "doctor":
        return redirect("patients:list_sec")

    patient = get_object_or_404(Patient, pk=pk)

    if request.method == "POST":
        patient.delete()
        return redirect("patients:list")

    return redirect("patients:list")

@login_required
def record_delete(request, pk, record_pk):
    if request.user.profile.role != "doctor":
        return redirect("patients:detail", pk=pk)
    record = get_object_or_404(MedicalRecord, pk=record_pk, patient__pk=pk)
    if request.method == "POST":
        record.delete()
    return redirect("patients:detail", pk=pk)

@login_required
def record_edit(request, pk, record_pk):
    if request.user.profile.role != "doctor":
        return redirect("patients:detail", pk=pk)
    patient = get_object_or_404(Patient, pk=pk)
    record = get_object_or_404(MedicalRecord, pk=record_pk, patient=patient)
    if request.method == "POST":
        form = MedicalRecordForm(request.POST, request.FILES, instance=record)
        if form.is_valid():
            form.save()
            return redirect("patients:detail", pk=pk)
    else:
        form = MedicalRecordForm(instance=record)
    return render(request, "patients/medical_record_form.html", {"patient": patient, "form": form, "record": record})