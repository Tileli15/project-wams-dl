# patients/urls.py
from django.urls import path
from . import views

app_name = "patients"
"""""
urlpatterns = [
    # واجهة الطبيب
    path("", views.patient_list, name="list"),
    path("new/", views.patient_create, name="create"),
    path("<int:pk>/", views.patient_detail, name="detail"),
    path("<int:pk>/edit/", views.patient_edit, name="edit"),

    # واجهة السكرتيرة
    path("sec/", views.patient_list_sec, name="list_sec"),
    path("sec/new/", views.patient_create, name="create_sec"),
    path("sec/<int:pk>/", views.patient_detail, name="detail_sec"),
    path("sec/<int:pk>/edit/", views.patient_edit, name="edit_sec"),
]
"""
from django.urls import path
from . import views

app_name = "patients"

urlpatterns = [
    path("<int:pk>/record/<int:record_pk>/delete/", views.record_delete, name="record_delete"),
    path("<int:pk>/record/<int:record_pk>/edit/", views.record_edit, name="record_edit"),
    path("", views.patient_list, name="list"),
    path("secretary/", views.patient_list_sec, name="list_sec"),
    path("create/", views.patient_create, name="create"),
    path("<int:pk>/edit/", views.patient_edit, name="edit"),
    path("<int:pk>/", views.patient_detail, name="detail"),
    path("<int:pk>/sec/", views.patient_detail, name="detail_sec"),
    path("<int:pk>/add-record/", views.add_medical_record, name="add_record"),
    path("<int:pk>/delete/", views.patient_delete, name="delete"), 
]