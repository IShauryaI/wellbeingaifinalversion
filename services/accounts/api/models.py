from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email: str, password: str, role: str = "patient") -> "User":
        user = self.model(email=email.strip().lower(), role=role)
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    class Role(models.TextChoices):
        PATIENT = "patient"
        PHARMA_REP = "pharma_rep"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PATIENT)
    created_at = models.DateTimeField(auto_now_add=True)
    objects = UserManager()
    USERNAME_FIELD = "email"


class Company(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="company")
    company_name = models.CharField(max_length=255)
    company_type = models.CharField(max_length=100)
    registration_number = models.CharField(max_length=100)
    company_address = models.TextField()
    contact_number = models.CharField(max_length=20)
    website_url = models.CharField(max_length=255, blank=True)
    company_description = models.TextField(blank=True)


class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reviews")
    medicine_name = models.CharField(max_length=100)
    condition = models.CharField(max_length=200, blank=True)
    duration = models.CharField(max_length=100, blank=True)
    dosage = models.CharField(max_length=100, blank=True)
    age = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MaxValueValidator(120)])
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    review_text = models.TextField(max_length=5000)
    side_effects_text = models.TextField(max_length=5000, blank=True)
    would_recommend = models.BooleanField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
