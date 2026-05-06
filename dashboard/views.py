# dashboard/views.py
from datetime import date

from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils.timezone import localdate

from appointments.models import Appointment
from patients.models import Patient


@login_required
def doctor_home(request):
    today = localdate()

    qs_today = Appointment.objects.filter(
        doctor=request.user,
        date=today,
    )

    appointments_today = qs_today.count()
    consultations_done = qs_today.filter(status="DONE").count()
    total_patients = Patient.objects.count()

    if appointments_today > 0:
        activity_rate = int(consultations_done * 100 / appointments_today)
    else:
        activity_rate = 0

    next_appointments = qs_today.order_by("time")[:5]

    username = request.user.username
    if username.lower().startswith("dr_"):
        username = username[3:]
    doctor_name = username.capitalize()

    context = {
        "today": today,
        "appointments_today": appointments_today,
        "consultations_done": consultations_done,
        "total_patients": total_patients,
        "activity_rate": activity_rate,
        "next_appointments": next_appointments,
        "doctor_name": doctor_name,
    }
    return render(request, "dashbord/dashbord_doctor.html", context)


@login_required
def edit_account(request):
    user = request.user
    error = None
    success = None

    if request.method == "POST":
        new_username = request.POST.get("username", "").strip()
        new_password = request.POST.get("password", "")
        new_password2 = request.POST.get("password2", "")

        if not new_username:
            error = "Le nom d'utilisateur ne peut pas être vide."
        elif new_username != user.username and User.objects.filter(username=new_username).exists():
            error = "Ce nom d'utilisateur est déjà pris."
        elif new_password and new_password != new_password2:
            error = "Les mots de passe ne correspondent pas."
        else:
            user.username = new_username
            if new_password:
                user.set_password(new_password)
            user.save()
            success = "Compte mis à jour avec succès."

    return render(request, "dashbord/edit_account.html", {
        "user": user,
        "error": error,
        "success": success,
    })


@login_required
def delete_account(request):
    if request.method == "POST":
        user = request.user
        from django.contrib.auth import logout
        logout(request)
        user.delete()
        return redirect("accounts:login")
    return redirect("dashboard:edit_account")


@login_required
def secretary_home(request):
    from django.utils.timezone import localdate
    today = localdate()

    # إحصائيات اليوم
    appointments_today    = Appointment.objects.filter(date=today).count()
    appointments_scheduled = Appointment.objects.filter(date=today, status="SCHEDULED").count()
    appointments_cancelled = Appointment.objects.filter(date=today, status="CANCELLED").count()

    # المرضى الجدد هذا الشهر
    new_patients = Patient.objects.filter(
        created_at__year=today.year,
        created_at__month=today.month,
    ).count()

    # الحجوزات القادمة اليوم
    next_appointments = Appointment.objects.filter(
        date=today, status="SCHEDULED"
    ).select_related("patient", "doctor").order_by("time")[:5]

    username = request.user.username
    if username.lower().startswith("sec_"):
        username = username[4:]
    sec_name = username.capitalize()

    return render(request, "dashbord/dashbord_secretary.html", {
        "today": today,
        "appointments_today": appointments_today,
        "appointments_scheduled": appointments_scheduled,
        "appointments_cancelled": appointments_cancelled,
        "new_patients": new_patients,
        "next_appointments": next_appointments,
        "sec_name": sec_name,
    })


@login_required
def secretary_edit_account(request):
    user = request.user
    error = None
    success = None

    if request.method == "POST":
        new_username  = request.POST.get("username", "").strip()
        new_password  = request.POST.get("password", "")
        new_password2 = request.POST.get("password2", "")

        if not new_username:
            error = "Le nom d'utilisateur ne peut pas être vide."
        elif new_username != user.username and User.objects.filter(username=new_username).exists():
            error = "Ce nom d'utilisateur est déjà pris."
        elif new_password and new_password != new_password2:
            error = "Les mots de passe ne correspondent pas."
        else:
            user.username = new_username
            if new_password:
                user.set_password(new_password)
            user.save()
            success = "Compte mis à jour avec succès."

    return render(request, "dashbord/edit_account_secretary.html", {
        "user": user,
        "error": error,
        "success": success,
    })


@login_required
def secretary_delete_account(request):
    if request.method == "POST":
        user = request.user
        from django.contrib.auth import logout
        logout(request)
        user.delete()
        return redirect("accounts:login")
    return redirect("dashboard:secretary_edit_account")