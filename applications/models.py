# applications/models.py

from django.conf import settings
from django.db import models, transaction


class Application(models.Model):
    class Status(models.TextChoices):
        SAVED = "saved", "Saved"
        APPLIED = "applied", "Applied"
        INTERVIEW = "interview", "Interview"
        OFFER = "offer", "Offer"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="applications",
    )
    company_name = models.CharField(max_length=200)
    role_title = models.CharField(max_length=200)
    job_url = models.URLField(blank=True)
    job_description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SAVED,
    )
    applied_on = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.role_title} at {self.company_name}"

    def save(self, *args, **kwargs):
        # Read the stored status before overwriting it
        old_status = None
        if self.pk:
            old_status = (
                Application.objects.filter(pk=self.pk)
                .values_list("status", flat=True)
                .first()
            )

        # Save both writes together, or neither
        with transaction.atomic():
            super().save(*args, **kwargs)
            if old_status != self.status:
                StatusChange.objects.create(
                    application=self,
                    old_status=old_status or "",
                    new_status=self.status,
                )


class StatusChange(models.Model):
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="status_changes",
    )
    old_status = models.CharField(
        max_length=20,
        choices=Application.Status.choices,
        blank=True,
    )
    new_status = models.CharField(
        max_length=20,
        choices=Application.Status.choices,
    )
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["changed_at"]
        verbose_name_plural = "status changes"

    def __str__(self):
        return f"{self.application}: {self.old_status or 'new'} -> {self.new_status}"


class Resume(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="resume",
    )
    # Stored under MEDIA_ROOT/resumes/, which is not served publicly
    file = models.FileField(upload_to="resumes/")
    original_name = models.CharField(max_length=255)
    extracted_text = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Resume of {self.user}"