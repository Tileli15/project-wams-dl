from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from .models import Profile


def login(request):
    if request.method == "POST":
        role = request.POST.get("role")
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            profile = Profile.objects.filter(user=user, role=role).first()
            if profile:
                auth_login(request, user)
                if role == "doctor":
                    return redirect("dashboard:doctor_home")
                else:
                    return redirect("dashboard:secretary_home")
            else:
             error = "Cet utilisateur n'a pas ce rôle."
        else:
            error = "Nom d'utilisateur ou mot de passe incorrect."

        return render(request, "accounts/login.html", {"error": error})

    return render(request, "accounts/login.html")


def logout_view(request):
    auth_logout(request)
    return redirect("accounts:login")


def create_account(request):
    if request.method == "POST":
        role      = request.POST.get("role")
        username  = request.POST.get("username", "").strip()
        password  = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        error = None

        if not username or not password:
            error = "Veuillez remplir tous les champs."
        elif password != password2:
            error = "Les mots de passe ne correspondent pas."
        elif User.objects.filter(username=username).exists():
            error = "Ce nom d'utilisateur existe déjà."
        elif role not in ["doctor", "secretary"]:
            error = "Rôle invalide."

        if error:
            return render(request, "accounts/create_account.html", {"error": error, "role": role})

        user = User.objects.create_user(username=username, password=password)
        Profile.objects.create(user=user, role=role)

        return redirect("accounts:login")

    return render(request, "accounts/create_account.html")