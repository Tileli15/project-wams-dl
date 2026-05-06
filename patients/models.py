from django.db import models


class Patient(models.Model):
    GENDER_CHOICES = [
        ("M", "Homme"),
        ("F", "Femme"),
    ]

    BLOOD_GROUP_CHOICES = [
        ("A+", "A+"), ("A-", "A-"),
        ("B+", "B+"), ("B-", "B-"),
        ("AB+", "AB+"), ("AB-", "AB-"),
        ("O+", "O+"), ("O-", "O-"),
    ]

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        null=True,
        blank=True,
    )
    blood_group = models.CharField(
        max_length=3,
        choices=BLOOD_GROUP_CHOICES,
        null=True,
        blank=True,
    )

    phone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)

    photo = models.ImageField(
        upload_to="patients_photos/",
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class MedicalRecord(models.Model):
    CATEGORY_CHOICES = [
        ("consultation", "Consultation"),
        ("radiography", "Radiographie"),
        ("blood_test", "Bilan sanguin"),
        ("prescription", "Ordonnance"),
        ("other", "Autre"),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="records",
    )
    date = models.DateTimeField(auto_now_add=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    attachment = models.FileField(
        upload_to="medical_files/",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.patient} - {self.title} ({self.category})"