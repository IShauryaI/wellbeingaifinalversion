from django.contrib.auth.hashers import check_password, make_password
from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from rest_framework import status
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from api.models import Review, User
from api.serializers import CompanySerializer, RegisterSerializer, ReviewSerializer, create_account
from api.tokens import make_token

SMALLEST_GROUP = 5
NO_ACCOUNT = make_password(None)


class HasRole(BasePermission):
    message = "Your account cannot use this."

    def has_permission(self, request, view) -> bool:
        return getattr(request.user, "role", None) == view.role


def signed_in(user: User) -> dict:
    return {"access_token": make_token(user), "is_pharma_rep": user.role == User.Role.PHARMA_REP}


def health(request):
    return JsonResponse({"status": "ok"})


class Register(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        account = RegisterSerializer(data=request.data)
        account.is_valid(raise_exception=True)
        company = None
        if account.validated_data["is_pharma_rep"]:
            fields = {k: v for k, v in request.data.items() if v is not None}
            company = CompanySerializer(data=fields)
            company.is_valid(raise_exception=True)
        user = create_account(account.validated_data, company.validated_data if company else None)
        return Response(signed_in(user), status.HTTP_201_CREATED)


class Login(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        email, password = str(request.data.get("email", "")).strip().lower(), str(request.data.get("password", ""))
        user = User.objects.filter(email=email).first()
        # The same work and the same answer either way, so nobody can test which emails exist.
        if not check_password(password, user.password if user else NO_ACCOUNT) or user is None:
            return Response({"error": "Wrong email or password", "code": "INVALID_PASSWORD"}, status.HTTP_401_UNAUTHORIZED)
        return Response(signed_in(user))


class Me(APIView):
    def get(self, request):
        return Response({"email": request.user.email, "is_pharma_rep": request.user.role == User.Role.PHARMA_REP})


class AddReview(APIView):
    permission_classes = [HasRole]
    role = User.Role.PATIENT

    def post(self, request):
        fields = {k: v for k, v in request.data.items() if v is not None}
        review = ReviewSerializer(data=fields)
        review.is_valid(raise_exception=True)
        review.save(user=request.user)
        return Response({"message": "Review added successfully"}, status.HTTP_201_CREATED)


class Reviews(APIView):
    """Company accounts can read reviews, but never who wrote them."""

    permission_classes = [HasRole]
    role = User.Role.PHARMA_REP

    def get(self, request):
        return Response(ReviewSerializer(Review.objects.order_by("-created_at")[:500], many=True).data)


class Insights(APIView):
    permission_classes = [HasRole]
    role = User.Role.PHARMA_REP

    def get(self, request):
        groups = Review.objects.values("medicine_name").annotate(
            reviews=Count("id"), average_rating=Avg("rating"), would_recommend=Count("id", filter=Q(would_recommend=True))
        )
        return Response(list(groups.filter(reviews__gte=SMALLEST_GROUP).order_by("-reviews")))
