# applications/urls.py

from django.urls import path

from .views import (
    ApplicationDetailView,
    ApplicationListCreateView,
    ApplicationMatchView,
    DashboardView,
    ResumeView,
)

urlpatterns = [
    path("applications/", ApplicationListCreateView.as_view(), name="application-list"),
    path("applications/<int:pk>/", ApplicationDetailView.as_view(), name="application-detail"),
    path("applications/<int:pk>/match/", ApplicationMatchView.as_view(), name="application-match"),
    path("applications/dashboard/", DashboardView.as_view(), name="dashboard"),
    path("resume/", ResumeView.as_view(), name="resume"),
]