from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from api.models import Company, Review, User


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(validators=[validate_password])
    is_pharma_rep = serializers.BooleanField(default=False)

    def validate_email(self, value: str) -> str:
        value = value.strip().lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        exclude = ["id", "user"]


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        exclude = ["user"]
        read_only_fields = ["created_at"]


@transaction.atomic
def create_account(data: dict, company_data: dict | None) -> User:
    role = User.Role.PHARMA_REP if company_data is not None else User.Role.PATIENT
    user = User.objects.create_user(data["email"], data["password"], role)
    if company_data is not None:
        Company.objects.create(user=user, **company_data)
    return user
