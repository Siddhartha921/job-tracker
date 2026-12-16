# applications/tests.py

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .matching import match_resume
from .models import Application

User = get_user_model()


class ApplicationAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(username="owner", password="TestPass12345")
        cls.other = User.objects.create_user(username="other", password="TestPass12345")

    def setUp(self):
        self.client.force_authenticate(user=self.owner)
        self.app = Application.objects.create(
            user=self.owner, company_name="Acme", role_title="Backend Developer"
        )

    def test_list_requires_login(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(reverse("application-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_returns_only_own_applications(self):
        Application.objects.create(user=self.other, company_name="Other Co", role_title="Dev")
        response = self.client.get(reverse("application-list"))
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["company_name"], "Acme")

    def test_create_sets_owner_from_request(self):
        payload = {"company_name": "Beta", "role_title": "Engineer"}
        response = self.client.post(reverse("application-list"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created = Application.objects.get(pk=response.data["id"])
        self.assertEqual(created.user, self.owner)

    def test_other_users_application_returns_404(self):
        other_app = Application.objects.create(user=self.other, company_name="X", role_title="Y")
        response = self.client.get(reverse("application-detail", args=[other_app.pk]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_status_change_creates_history(self):
        self.app.status = Application.Status.APPLIED
        self.app.save()
        changes = list(self.app.status_changes.values_list("old_status", "new_status"))
        self.assertEqual(changes, [("", "saved"), ("saved", "applied")])

    def test_saving_without_status_change_adds_no_history(self):
        self.app.notes = "Followed up by email"
        self.app.save()
        self.assertEqual(self.app.status_changes.count(), 1)

    def test_status_filter(self):
        self.app.status = Application.Status.INTERVIEW
        self.app.save()
        response = self.client.get(reverse("application-list"), {"status": "interview"})
        self.assertEqual(response.data["count"], 1)
        response = self.client.get(reverse("application-list"), {"status": "offer"})
        self.assertEqual(response.data["count"], 0)

    def test_search_matches_company_name(self):
        response = self.client.get(reverse("application-list"), {"search": "acme"})
        self.assertEqual(response.data["count"], 1)


class DashboardTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="dash", password="TestPass12345")
        self.client.force_authenticate(user=self.user)

    def test_counts_and_response_rate(self):
        for status_value in ["applied", "applied", "interview", "rejected", "saved", "withdrawn"]:
            Application.objects.create(
                user=self.user, company_name="C", role_title="R", status=status_value
            )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.data["counts"]["applied"], 2)
        self.assertEqual(response.data["applied_pool"], 4)
        self.assertEqual(response.data["responses"], 1)
        self.assertEqual(response.data["response_rate"], 25.0)

    def test_empty_dashboard_has_zero_rate(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.data["response_rate"], 0.0)


class ResumeUploadTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cv", password="TestPass12345")
        self.client.force_authenticate(user=self.user)

    def test_missing_file_returns_400(self):
        response = self.client.post(reverse("resume"), {}, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_rejects_non_pdf_extension(self):
        upload = SimpleUploadedFile("resume.txt", b"hello", content_type="text/plain")
        response = self.client.post(reverse("resume"), {"file": upload}, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_rejects_fake_pdf(self):
        upload = SimpleUploadedFile("resume.pdf", b"not a real pdf", content_type="application/pdf")
        response = self.client.post(reverse("resume"), {"file": upload}, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class MatchingTests(SimpleTestCase):
    def test_full_match(self):
        result = match_resume("Python Django REST", "Python and Django")
        self.assertEqual(result["match_percent"], 100.0)

    def test_partial_match_lists_missing_keywords(self):
        result = match_resume("Python developer", "Python React PostgreSQL")
        self.assertEqual(result["matched"], ["python"])
        self.assertEqual(result["missing"], ["postgresql", "react"])
        self.assertEqual(result["match_percent"], 33.3)

    def test_empty_job_description_gives_zero(self):
        result = match_resume("Python developer", "")
        self.assertEqual(result["match_percent"], 0.0)