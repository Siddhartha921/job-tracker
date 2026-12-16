# applications/serializers.py

from datetime import date

from rest_framework import serializers

from .models import Application, StatusChange


class StatusChangeSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusChange
        fields = ["old_status", "new_status", "changed_at"]
        read_only_fields = fields


class ApplicationSerializer(serializers.ModelSerializer):
    status_changes = StatusChangeSerializer(many=True, read_only=True)

    class Meta:
        model = Application
        fields = [
            "id",
            "company_name",
            "role_title",
            "job_url",
            "job_description",
            "status",
            "applied_on",
            "notes",
            "created_at",
            "updated_at",
            "status_changes",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_applied_on(self, value):
        if value and value > date.today():
            raise serializers.ValidationError("The applied date cannot be in the future.")
        return value