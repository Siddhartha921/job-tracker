# accounts/views.py

from rest_framework import generics
from rest_framework.permissions import AllowAny

from .serializers import RegisterSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    # Anyone can register, so override the project-wide IsAuthenticated default
    permission_classes = [AllowAny]