from django.urls import path
from . import views

app_name = "ai_analysis"

urlpatterns = [
    path("", views.analyse_ia, name="analyse"),
    path("analyse/", views.analyse_image, name="analyse_image"),
]