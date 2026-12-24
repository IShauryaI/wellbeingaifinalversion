from django.urls import path

from api import views

urlpatterns = [
    path("health", views.health),
    path("auth/register", views.Register.as_view()),
    path("auth/login", views.Login.as_view()),
    path("auth/me", views.Me.as_view()),
    path("medicine/review", views.AddReview.as_view()),
    path("medicine/reviews", views.Reviews.as_view()),
    path("medicine/insights", views.Insights.as_view()),
]
