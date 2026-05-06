from django.urls import path
from . import views

urlpatterns = [
    path('', views.contact_support, name='contact_support'),
]