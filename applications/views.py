# applications/views.py

from django.core.exceptions import ValidationError
from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .matching import match_resume
from .models import Application, Resume
from .resume import extract_text, validate_resume_file
from .serializers import ApplicationSerializer


class ApplicationPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50


class ApplicationListCreateView(generics.ListCreateAPIView):
    serializer_class = ApplicationSerializer
    pagination_class = ApplicationPagination
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["company_name", "role_title", "notes"]
    ordering_fields = ["created_at", "applied_on", "company_name", "status"]
    ordering = ["-created_at"]

    def get_queryset(self):
        # Only the logged-in user's applications
        queryset = Application.objects.filter(user=self.request.user)

        # Optional filter: ?status=interview
        status_value = self.request.query_params.get("status")
        if status_value:
            queryset = queryset.filter(status=status_value)

        return queryset

    def perform_create(self, serializer):
        # Attach the logged-in user as the owner
        serializer.save(user=self.request.user)


class ApplicationDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ApplicationSerializer

    def get_queryset(self):
        # Same ownership filter, so other users' rows return 404
        return Application.objects.filter(user=self.request.user)


class DashboardView(APIView):
    def get(self, request):
        user_apps = Application.objects.filter(user=request.user)

        # One query: a count for each status that appears in the data
        rows = user_apps.values("status").annotate(count=Count("id"))

        # Start every status at 0, then fill in the real counts
        counts = {choice.value: 0 for choice in Application.Status}
        for row in rows:
            counts[row["status"]] = row["count"]

        # Applied pool: reached "applied" or later, excluding saved and withdrawn
        applied_statuses = [
            Application.Status.APPLIED,
            Application.Status.INTERVIEW,
            Application.Status.OFFER,
            Application.Status.REJECTED,
        ]
        applied_pool = sum(counts[status_.value] for status_ in applied_statuses)

        # Responses: interview or offer
        responses = counts[Application.Status.INTERVIEW] + counts[Application.Status.OFFER]

        # Avoid dividing by zero for a new user
        response_rate = round(responses / applied_pool * 100, 1) if applied_pool else 0.0

        return Response({
            "counts": counts,
            "applied_pool": applied_pool,
            "responses": responses,
            "response_rate": response_rate,
        })


class ResumeView(APIView):
    def get(self, request):
        resume = Resume.objects.filter(user=request.user).first()
        if resume is None:
            return Response(
                {"detail": "No resume uploaded yet."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response({
            "original_name": resume.original_name,
            "uploaded_at": resume.uploaded_at,
            "text_length": len(resume.extracted_text),
        })

    def post(self, request):
        uploaded = request.FILES.get("file")
        if uploaded is None:
            return Response(
                {"file": ["No file was sent."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            validate_resume_file(uploaded)
            text = extract_text(uploaded)
        except ValidationError as exc:
            return Response(
                {"file": exc.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # One resume per user: create it, or replace the existing one
        Resume.objects.update_or_create(
            user=request.user,
            defaults={
                "file": uploaded,
                "original_name": uploaded.name,
                "extracted_text": text,
            },
        )

        return Response(
            {"detail": "Resume uploaded.", "text_length": len(text)},
            status=status.HTTP_201_CREATED,
        )


class ApplicationMatchView(APIView):
    def get(self, request, pk):
        # Returns 404 if the application doesn't exist or belongs to someone else
        application = get_object_or_404(Application, pk=pk, user=request.user)

        resume = Resume.objects.filter(user=request.user).first()
        if resume is None:
            return Response(
                {"detail": "Upload a resume before checking a match."},
                status=status.HTTP_404_NOT_FOUND,
            )

        result = match_resume(resume.extracted_text, application.job_description)
        return Response(result)