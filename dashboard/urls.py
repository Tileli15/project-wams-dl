from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("doctor/", views.doctor_home, name="doctor_home"),
    path("account/edit/", views.edit_account, name="edit_account"),
    path("account/delete/", views.delete_account, name="delete_account"),
    path("secretary/", views.secretary_home, name="secretary_home"),
    path("secretary/account/edit/", views.secretary_edit_account, name="secretary_edit_account"),
    path("secretary/account/delete/", views.secretary_delete_account, name="secretary_delete_account"),
]