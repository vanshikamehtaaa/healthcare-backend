# Healthcare Backend API

REST API built with Django, Django REST Framework, PostgreSQL, and JWT authentication (`djangorestframework-simplejwt`).

## Tech Stack

- Django / Django REST Framework
- PostgreSQL (Django ORM)
- `djangorestframework-simplejwt`
- `django-environ`

## Structure

```text
config/                  # Settings, URLs, WSGI/ASGI
core/                    # Exception handler, permissions, validators, pagination, health check
users/                   # Custom User model (email login) & JWT auth
patients/                # Patient model & creator-scoped CRUD
doctors/                 # Doctor model & CRUD
mappings/                # Patient-doctor mapping (unique constraint)
.env.example             # Environment variable template
postman_collection.json  # Postman collection
requirements.txt
manage.py
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Create the PostgreSQL database and update `.env` (`SECRET_KEY` and `DB_*` or `DATABASE_URL`):

```sql
CREATE DATABASE healthcare_db;
```

Run migrations and start the server:

```bash
python manage.py migrate
python manage.py runserver
```

Base URL: `http://127.0.0.1:8000`

## Tests

```bash
python manage.py test
```

Without local PostgreSQL:

```bash
SECRET_KEY=replace-with-a-32-plus-byte-test-secret-key USE_SQLITE_FOR_TESTS=true python manage.py test
```

## Endpoints

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/api/health/` | No | Health check |
| POST | `/api/auth/register/` | No | Register (`name`, `email`, `password`) |
| POST | `/api/auth/login/` | No | Login (returns JWT tokens) |
| POST | `/api/auth/token/refresh/` | No | Refresh access token |
| POST | `/api/patients/` | Yes | Create patient |
| GET | `/api/patients/` | Yes | List current user's patients |
| GET | `/api/patients/<id>/` | Yes | Get patient (owner only) |
| PUT / PATCH | `/api/patients/<id>/` | Yes | Update patient (owner only) |
| DELETE | `/api/patients/<id>/` | Yes | Delete patient (owner only) |
| POST | `/api/doctors/` | Yes | Create doctor |
| GET | `/api/doctors/` | Yes | List doctors |
| GET | `/api/doctors/<id>/` | Yes | Get doctor |
| PUT / PATCH | `/api/doctors/<id>/` | Yes | Update doctor |
| DELETE | `/api/doctors/<id>/` | Yes | Delete doctor |
| POST | `/api/mappings/` | Yes | Assign doctor to patient (`409` on duplicate) |
| GET | `/api/mappings/` | Yes | List mappings (current user's patients) |
| GET | `/api/mappings/<patient_id>/` | Yes | List doctors for a patient |
| DELETE | `/api/mappings/<id>/` | Yes | Delete mapping by mapping ID |

## Error Format

```json
{
  "success": false,
  "error": {
    "status_code": 400,
    "message": "Validation failed.",
    "details": { "email": ["A user with this email already exists."] }
  }
}
```

## Postman

Import `postman_collection.json`. Login, Create Patient, Create Doctor, and Assign Doctor to Patient automatically store `access_token`, `refresh_token`, `patient_id`, `doctor_id`, and `mapping_id`.

## cURL Examples

```bash
BASE_URL="http://127.0.0.1:8000"

# Register
curl -X POST "$BASE_URL/api/auth/register/" \
  -H "Content-Type: application/json" \
  -d '{"name":"Alice Smith","email":"alice@example.com","password":"StrongPassword!123"}'

# Login
curl -X POST "$BASE_URL/api/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"StrongPassword!123"}'

export TOKEN="<access_token>"

# Patients
curl -X POST "$BASE_URL/api/patients/" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"John Doe","age":34,"gender":"male","email":"john@example.com","phone":"+1-555-123-4567"}'
curl -H "Authorization: Bearer $TOKEN" "$BASE_URL/api/patients/"
curl -H "Authorization: Bearer $TOKEN" "$BASE_URL/api/patients/1/"
curl -X PUT "$BASE_URL/api/patients/1/" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"John Doe","age":35,"gender":"male","email":"john@example.com","phone":"+1-555-123-4567"}'
curl -X DELETE -H "Authorization: Bearer $TOKEN" "$BASE_URL/api/patients/1/"

# Doctors
curl -X POST "$BASE_URL/api/doctors/" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"Sarah Connor","specialization":"Cardiology","email":"sarah@hospital.org","phone":"+1-555-222-3333","experience_years":12,"hospital":"City General"}'
curl -H "Authorization: Bearer $TOKEN" "$BASE_URL/api/doctors/"
curl -H "Authorization: Bearer $TOKEN" "$BASE_URL/api/doctors/1/"
curl -X PUT "$BASE_URL/api/doctors/1/" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"Sarah Connor","specialization":"Interventional Cardiology","email":"sarah@hospital.org","phone":"+1-555-222-3333","experience_years":13,"hospital":"City General"}'
curl -X DELETE -H "Authorization: Bearer $TOKEN" "$BASE_URL/api/doctors/1/"

# Mappings
curl -X POST "$BASE_URL/api/mappings/" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"patient":1,"doctor":1,"notes":"Primary cardiologist"}'
curl -H "Authorization: Bearer $TOKEN" "$BASE_URL/api/mappings/"
curl -H "Authorization: Bearer $TOKEN" "$BASE_URL/api/mappings/1/"
curl -X DELETE -H "Authorization: Bearer $TOKEN" "$BASE_URL/api/mappings/1/"
```
