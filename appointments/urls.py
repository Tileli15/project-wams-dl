from django.urls import path
from . import views

app_name = "appointments"

urlpatterns = [
   
    path("appointment/", views.appointment_list_doctor, name="list"),
    path("new/", views.appointment_create, name="create"),
    path("new/patient/<int:patient_pk>/", views.appointment_create, name="create_for_patient"),
    path("<int:pk>/edit/", views.appointment_edit, name="edit"),
    path("<int:pk>/status/<str:status>/", views.appointment_change_status, name="change_status"),

    path("<int:pk>/delete/", views.appointment_delete, name="delete"),

    path("sec/", views.appointment_list_secretary, name="list_sec"),
    path("sec/list/", views.appointment_list_secretary, name="list_secretary"),
    path("sec/new/", views.appointment_create, name="create_sec"),
    path("sec/new/patient/<int:patient_pk>/", views.appointment_create, name="create_for_patient_sec"),
    path("sec/<int:pk>/edit/", views.appointment_edit, name="edit_sec"),
    path("sec/<int:pk>/status/<str:status>/", views.appointment_change_status, name="change_status_sec"),
]