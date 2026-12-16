# Job Application Tracker

A full-stack app for tracking job applications. Users can log their applications, watch how each one moves through the hiring process, see summary statistics on a dashboard, and check how well their resume matches a job description.

## Features

- **Accounts:** register and log in with JWT tokens. Each user sees only their own data.
- **Applications:** create, view, edit, and delete applications, with search, a status filter, sorting, and pagination.
- **Status history:** every status change is recorded automatically, so each application has a timeline.
- **Dashboard:** counts per status, plus a response rate calculated on the server.
- **Resume upload:** upload a PDF (5 MB maximum). The text is extracted and stored for matching.
- **Resume match:** compare a resume with a job description by keyword. The result shows the match percentage, matched keywords, and missing keywords.
- **API documentation:** an interactive Swagger page at `/api/docs/`.

## Tech stack

- **Backend:** Python, Django 5.2, Django REST Framework, djangorestframework-simplejwt, drf-spectacular, pypdf
- **Database:** PostgreSQL
- **Frontend:** React, Vite, axios

## Project structure

```
job-tracker/
├── config/          Project settings and root URL routing
├── accounts/        Registration
├── applications/    Models, serializers, views, status history, resume, matching, tests
├── frontend/        React app (Vite)
├── requirements.txt
└── .env.example     Template for environment variables
```

## Setup

### Backend

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. Install the dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and fill in the values. Generate a secret key with Django's `get_random_secret_key()` function. Never commit `.env`.

4. Create a PostgreSQL database named `job_tracker_db`, then apply the migrations:

   ```powershell
   python manage.py migrate
   ```

5. Start the server:

   ```powershell
   python manage.py runserver
   ```

The API runs at `http://127.0.0.1:8000/api/`, and the docs are at `http://127.0.0.1:8000/api/docs/`.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173/`.

## Running the tests

```powershell
python manage.py test applications
```

The applications test suite covers ownership rules, status history, filters and search, dashboard calculations, resume upload validation, and keyword matching.

## API overview

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/accounts/register/` | Create an account |
| POST | `/api/token/` | Log in and receive tokens |
| POST | `/api/token/refresh/` | Get a new access token |
| GET, POST | `/api/applications/` | List (with filters) or create applications |
| GET, PUT, PATCH, DELETE | `/api/applications/{id}/` | View, update, or delete one application |
| GET | `/api/applications/{id}/match/` | Keyword match against the stored resume |
| GET | `/api/applications/dashboard/` | Status counts and response rate |
| GET, POST | `/api/resume/` | View the current resume or upload a new PDF |

All endpoints except registration and login require a token in the `Authorization: Bearer <token>` header.

## Design decisions

- **Ownership is enforced in the queryset.** Every view filters by the logged-in user, so other users' records return 404 and their existence isn't revealed.
- **Status history is recorded in `save()`.** The model compares the stored status with the new one and writes a history row inside the same database transaction.
- **Money-like and counting logic lives on the server.** The dashboard and match calculations happen in Django, so the frontend only displays them.
- **One resume per user.** A one-to-one relationship keeps matching simple.
- **Uploaded files are not public.** They're stored under `media/`, which Django doesn't serve.

## Limitations

- **Keyword matching is simple.** It checks whether words appear anywhere in the resume and doesn't understand context or synonyms.
- **Scanned PDFs aren't supported.** Only PDFs with selectable text can be read.
- **Replaced resume files stay on disk.** Old PDFs aren't deleted when a new one is uploaded.
- **Tokens are stored in `localStorage`.** Any script running on the page could read them. An HTTP-only cookie would be safer.
- **The list endpoint makes one extra query per application** to load its status history. This could be optimized with `prefetch_related`.
- **Frontend tests aren't included.**

## Security notes

- Secrets (the Django secret key and database password) are read from environment variables. They're never written in code.
- `.env`, `media/`, and the virtual environment are excluded by `.gitignore`.
- Passwords are validated with Django's built-in rules and stored as hashes.
- Uploaded files are checked for size, extension, and PDF header before they're saved.