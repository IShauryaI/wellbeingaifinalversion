from datetime import timedelta

import jwt
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from rest_framework.test import APITestCase

from api.models import Review, User

COMPANY = {"company_name": "Acme", "company_type": "Maker", "registration_number": "1", "company_address": "1 St", "contact_number": "555"}


class AccountTests(APITestCase):
    def setUp(self):
        cache.clear()

    def join(self, email="a@example.com", **extra):
        return self.client.post("/auth/register", {"email": email, "password": "a-long-passphrase", **extra}, format="json")

    def use(self, response):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + response.data["access_token"])

    def test_register_then_log_in(self):
        self.assertEqual(self.join("A@Example.com ").status_code, 201)
        answer = self.client.post("/auth/login", {"email": "a@example.com", "password": "a-long-passphrase"}, format="json")
        self.assertEqual(answer.status_code, 200)
        self.use(answer)
        self.assertEqual(self.client.get("/auth/me").data, {"email": "a@example.com", "is_pharma_rep": False})
        self.assertNotIn("a-long-passphrase", User.objects.get().password)

    def test_refuses_repeats_and_weak_passwords(self):
        self.join()
        again = self.join()
        self.assertEqual((again.status_code, again.data["error"]), (400, "Email already registered"))
        self.assertEqual(self.client.post("/auth/register", {"email": "b@example.com", "password": "password"}, format="json").status_code, 400)

    def test_login_does_not_reveal_which_emails_exist(self):
        self.join()
        answers = [self.client.post("/auth/login", {"email": e, "password": "wrong"}, format="json") for e in ("a@example.com", "no@example.com")]
        self.assertEqual([a.status_code for a in answers], [401, 401])
        self.assertEqual(answers[0].data, answers[1].data)

    def test_too_many_logins_are_slowed_down(self):
        codes = [self.client.post("/auth/login", {"email": "x@example.com", "password": "x"}, format="json").status_code for _ in range(12)]
        self.assertEqual(codes[-1], 429)

    def test_roles(self):
        patient, company = self.join(), self.join("c@example.com", is_pharma_rep=True, **COMPANY)
        review = {"medicine_name": "X", "rating": 5, "review_text": "Good", "age": 30}
        self.use(patient)
        self.assertEqual(self.client.post("/medicine/review", review, format="json").status_code, 201)
        self.assertEqual(self.client.post("/medicine/review", {**review, "rating": 6}, format="json").status_code, 400)
        self.assertEqual(self.client.get("/medicine/reviews").status_code, 403)
        self.use(company)
        self.assertEqual(self.client.post("/medicine/review", review, format="json").status_code, 403)
        found = self.client.get("/medicine/reviews")
        self.assertEqual(found.data[0]["medicine_name"], "X")
        self.assertNotIn("user", found.data[0])
        self.assertEqual(self.client.get("/medicine/insights").data, [])  # One review could identify someone

    def test_a_company_account_needs_company_details(self):
        self.assertEqual(self.join(is_pharma_rep=True).status_code, 400)
        self.assertEqual(User.objects.count(), 0)

    def test_bad_tokens_and_reviews(self):
        self.join()
        now = timezone.now()
        for secret, end in (("wrong" * 10, now + timedelta(hours=1)), (settings.JWT_SECRET, now - timedelta(seconds=1))):
            token = jwt.encode({"sub": str(User.objects.get().pk), "role": "patient", "exp": end}, secret, algorithm="HS256")
            self.client.credentials(HTTP_AUTHORIZATION="Bearer " + token)
            self.assertEqual(self.client.get("/auth/me").status_code, 401)
        self.client.credentials()
        self.assertEqual(self.client.post("/medicine/review", {}, format="json").status_code, 401)
        self.assertEqual(Review.objects.count(), 0)
