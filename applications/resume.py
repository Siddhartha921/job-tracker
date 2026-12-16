# applications/resume.py

from django.conf import settings
from django.core.exceptions import ValidationError
from pypdf import PdfReader
from pypdf.errors import PdfReadError

PDF_HEADER = b"%PDF-"


def validate_resume_file(uploaded_file):
    max_bytes = settings.RESUME_MAX_SIZE_BYTES
    if uploaded_file.size > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise ValidationError(f"Resume must be {max_mb} MB or smaller.")

    if not uploaded_file.name.lower().endswith(".pdf"):
        raise ValidationError("Only PDF files are allowed.")

    # Check the real content, not just the name
    header = uploaded_file.read(len(PDF_HEADER))
    uploaded_file.seek(0)
    if header != PDF_HEADER:
        raise ValidationError("This file is not a valid PDF.")


def extract_text(uploaded_file):
    uploaded_file.seek(0)
    try:
        reader = PdfReader(uploaded_file)
        pages = [page.extract_text() or "" for page in reader.pages]
    except PdfReadError:
        raise ValidationError("This PDF could not be read.")

    text = "\n".join(pages).strip()
    if not text:
        raise ValidationError(
            "No readable text found. Scanned PDFs are not supported."
        )
    return text