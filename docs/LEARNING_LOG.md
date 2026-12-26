# NEXUS ERP — Daily Engineering & Learning Log

---

## Day 1 (Dec 21, 2026) — Custom User Model, Migrations, Django Admin & Python Layers

### 1. What We Built Today
- Configured the `accounts` app in `config/settings.py` (`INSTALLED_APPS` and `AUTH_USER_MODEL = "accounts.User"`).
- Created a custom `User` model in `accounts/models.py` inheriting from `AbstractUser` with email-based login and role-based choices (`ADMIN`, `MANAGER`, `CASHIER`).
- Debugged `ImproperlyConfigured` in `accounts/apps.py` after renaming the folder from `account` to `accounts` (`AccountsConfig.name = "accounts"`).
- Generated the initial migration blueprint (`accounts/migrations/0001_initial.py`) and applied all migrations to create database tables.
- Customized Django Admin in `accounts/admin.py` using `@admin.register(User)` and `CustomUserAdmin(UserAdmin)`.
- Created a superuser and verified the `ERP Profile` fields in the browser at `/admin/`.
- Connected the local repository to GitHub (`jamaludheenum/Nexus-ERP`).

---

### 2. Commands Learned

| Command | Meaning |
| :--- | :--- |
| `python manage.py makemigrations` | Compares `models.py` with existing migration files and generates a Python blueprint for table changes (does not touch the DB yet). |
| `python manage.py migrate` | Reads unapplied migration blueprints and runs SQL to create/update database tables. |
| `python manage.py createsuperuser` | Creates an administrator account (`is_superuser=True`, `is_staff=True`) via CLI. |
| `python manage.py runserver` | Starts Django's local development web server on `http://127.0.0.1:8000/`. |
| `git branch -M main` | Renames the local default branch to `main`. |
| `git remote add origin <URL>` | Links the local repo to the remote GitHub repository named `origin`. |
| `git push -u origin main` | Pushes local commits to GitHub and sets `origin/main` as the default upstream branch. |

---

### 3. Understanding the 3 Engineering Layers

When reading Django code, separate what belongs to **Python**, **Django**, and **Django Admin**:

#### A. Python Layer (Language Mechanics)
- **Inheritance:** `class User(AbstractUser)` and `class CustomUserAdmin(UserAdmin)` reuse existing parent classes instead of rewriting authentication and password hashing from scratch.
- **Relative Imports (`from .models import User`):** The `.` means "the current package (`accounts/`)". Equivalent to `from accounts.models import User`, without hardcoding the app name.
- **Decorators (`@admin.register(User)`):** A cleaner syntax that wraps/registers `CustomUserAdmin` to manage `User` (conceptually equivalent to `admin.site.register(User, CustomUserAdmin)`).
- **Single-Element Tuple (`("email",)`):** Python requires a trailing comma for a 1-item tuple. `("email")` without a comma is just a string.
- **Tuple Concatenation (`UserAdmin.fieldsets + (...)`):** Combines Django's default `UserAdmin` sections with our custom `"ERP Profile"` section without overwriting the built-in fields.
- **Dictionary inside a Tuple:** `("ERP Profile", {"fields": ("role", "phone_number")})` pairs a section title string with a dictionary mapping `"fields"` to a tuple of field names.

#### B. Django Layer (Framework & Database)
- **`AUTH_USER_MODEL = "accounts.User"`:** Must be set *before* the very first `migrate`, because built-in apps (`admin`, `sessions`) create foreign keys pointing to the user table.
- **`models.TextChoices`:** Enforces valid database choices (`ADMIN`, `MANAGER`, `CASHIER`) at the schema/validation level.
- **`USERNAME_FIELD = "email"`:** Switches authentication to email while keeping `REQUIRED_FIELDS = ["username"]` for `AbstractUser` compatibility.
- **Why `makemigrations` + `migrate`?** `migrate` only reads migration files; without `makemigrations` first, Django has no blueprint to apply model changes to the database.

#### C. Django Admin Layer (Internal Management UI)
- **`UserAdmin` vs `admin.ModelAdmin`:** Always inherit `UserAdmin` for user models so passwords are hashed properly and permission widgets work out of the box.

| Admin Attribute | Layer / Origin | Purpose (Does NOT create DB columns) |
| :--- | :--- | :--- |
| `@admin.register(User)` | Django Admin | Registers `CustomUserAdmin` for the `User` model. |
| `model = User` | Django Admin | Links the admin class to the `User` model. |
| `list_display` | Django Admin | Controls which columns appear in the Admin list table. |
| `list_filter` | Django Admin | Adds a clickable filter sidebar (e.g., filter by `role`). |
| `ordering` | Django Admin | Sets default sort order (e.g., `("email",)` ascending, `("-email",)` descending). |
| `fieldsets` | Django Admin | Controls form sections on the **Change / Edit User** page. |
| `add_fieldsets` | Django Admin | Controls form sections on the **Add / Create User** page. |

---

### 4. Architectural Note for NEXUS ERP
Currently `User` still inherits `username` from `AbstractUser` (`REQUIRED_FIELDS = ["username"]` and `list_display` includes `"username"`). If we ever remove `username` (`username = None`) in the future, we must also update `list_display` and custom user creation/change forms together so Django Admin does not reference a deleted field.

---

### 5. Self-Check & Interview Revision Questions
1. What is the difference between `list_display` and `list_filter`?
2. Why do we inherit `class CustomUserAdmin(UserAdmin):` instead of `admin.ModelAdmin`?
3. What is the difference between `fieldsets` and `add_fieldsets`?
4. What does `UserAdmin.fieldsets + (("ERP Profile", {"fields": ("role", "phone_number")}),)` do in Python?
5. If we remove `username` from `User`, what happens to `list_display = ("email", "username", "role")`?
6. Why isn't running `python manage.py migrate` alone enough after adding a new field to `models.py`?


---

## Day 2 (Dec 22, 2026) — Secrets Management (`.env`) & PostgreSQL in Docker

### 1. What We Built Today
- Created `.env` (private local secrets) and `.env.example` (safe placeholder template for GitHub).
- Replaced hardcoded `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` in `config/settings.py` using `django-environ`.
- Created `docker-compose.yml` to run **PostgreSQL 16 (`postgres:16-alpine`)** inside a Docker container with persistent volume storage (`postgres_data`).
- Switched `DATABASES` in `config/settings.py` from SQLite (`db.sqlite3`) to PostgreSQL (`django.db.backends.postgresql`).
- Ran `python manage.py migrate` and `createsuperuser` against the new PostgreSQL database.

### 2. Commands Learned

| Command | Meaning |
| :--- | :--- |
| `python manage.py check` | Runs Django's built-in diagnostic check on settings and models without starting the server. |
| `docker ps` | Lists currently running Docker containers, their status, and port mappings. |
| `docker compose up -d` | Reads `docker-compose.yml`, pulls images if needed, creates volumes/networks, and starts containers in detached (background) mode. |

### 3. Core Concepts & Engineering Decisions
1. **Why `.env` + `.env.example`?**
   `.env` holds real passwords and keys and is blocked by `.gitignore`. `.env.example` is committed to GitHub with dummy values so teammates/interviewers know which variables are required.
2. **Why `env = environ.Env(DEBUG=(bool, False))`?**
   `.env` stores plain text. In Python, the string `"False"` is truthy (`bool("False") == True`). Defining `(bool, False)` tells `django-environ` to cast `"True"`/`"False"` properly and default to `False` safely in production.
3. **Why PostgreSQL instead of SQLite?**
   SQLite locks the entire database file on writes, failing under concurrent cashiers. PostgreSQL supports **row-level locking** (`select_for_update`) and strict ACID transactions needed for ERP inventory.
4. **Why a Docker `volume` (`postgres_data`)?**
   Docker containers are disposable—without a volume mapped to `/var/lib/postgresql/data`, deleting/recreating the container would wipe all database records.

### 4. Self-Check & Interview Revision Questions (For Day 5 Review)
1. Why is `DEBUG=(bool, False)` important when reading `.env` in Python?
2. What is the difference between `.env` and `.env.example` in a Git repository?
3. What happens to your PostgreSQL data if you delete a Docker container that has **no** volume attached?


---

## Day 3 (Dec 23, 2026) — Django REST Framework, Middleware, CORS & Swagger UI

### 1. What We Built Today
- Added `corsheaders.middleware.CorsMiddleware` right above `CommonMiddleware` in `config/settings.py`.
- Configured `REST_FRAMEWORK` (`DEFAULT_SCHEMA_CLASS: drf_spectacular.openapi.AutoSchema`), `SPECTACULAR_SETTINGS`, and `CORS_ALLOWED_ORIGINS` in `config/settings.py`.
- Wired OpenAPI Schema (`/api/schema/`) and interactive Swagger UI (`/api/docs/`) in `config/urls.py`.

### 2. Core Concepts & Engineering Decisions
1. **Middleware Pipeline & Ordering:**
   Django processes `MIDDLEWARE` top-to-bottom on incoming requests like security checkpoints. `CorsMiddleware` must sit **above** `CommonMiddleware` so cross-origin headers are applied before Django processes redirects or normal responses.
2. **OpenAPI Schema (`/api/schema/`) vs Swagger UI (`/api/docs/`):**
   `SpectacularAPIView` generates the machine-readable OpenAPI JSON/YAML spec from our DRF views; `SpectacularSwaggerView(url_name='schema')` reads that spec and renders an interactive browser UI to test endpoints.
3. **Why `.as_view()` in `urls.py`?**
   `SpectacularAPIView` and `SpectacularSwaggerView` are Python classes (Class-Based Views), while Django's `path()` expects a callable function. `.as_view()` converts the class into a callable view function.
4. **Why `CORS_ALLOWED_ORIGINS`?**
   Browsers block a React frontend on `localhost:3000`/`5173` from calling an API on `localhost:8000` unless Django explicitly whitelists those frontend origins.

### 3. Self-Check & Interview Revision Questions (For Day 5 Review)
1. What is Django Middleware, and why must `CorsMiddleware` come before `CommonMiddleware`?
2. What is the difference between `/api/schema/` and `/api/docs/`?
3. Why do Class-Based Views require `.as_view()` inside `urlpatterns`?


---

## Day 4 (Dec 26, 2026) — JWT Authentication, Serializers, RBAC & Swagger Testing

### 1. What We Built Today
- Installed `djangorestframework-simplejwt` and recorded it in `requirements.txt`.
- Configured `DEFAULT_AUTHENTICATION_CLASSES` (`JWTAuthentication`), `DEFAULT_PERMISSION_CLASSES` (`IsAuthenticated` — Deny-by-Default), and `SIMPLE_JWT` token lifetimes (`60 mins` access, `1 day` refresh) in `config/settings.py`.
- Wired `/api/accounts/token/` (`TokenObtainPairView`) and `/api/accounts/token/refresh/` (`TokenRefreshView`).
- Created `accounts/serializers.py` (`UserSerializer` using `ModelSerializer` with `read_only_fields` and password excluded).
- Created `accounts/permissions.py` (`IsAdmin`, `IsManagerOrAdmin` inheriting `BasePermission`).
- Created `accounts/views.py` (`CurrentUserView`, `AdminOnlyCheckView`) and `accounts/urls.py`, connected via `include('accounts.urls')` in `config/urls.py`.
- Verified `401 Unauthorized` without token, logged in via `POST /api/accounts/token/`, authorized Swagger UI with Bearer token, and verified `200 OK` on `/api/accounts/me/` and `/api/accounts/admin-check/`.

### 2. Core Concepts & Engineering Decisions
1. **Views vs Tokens (`TokenObtainPairView` vs `access`/`refresh`):**
   `TokenObtainPairView` and `TokenRefreshView` are the API endpoints (doors). `access` (short-lived, sent in `Authorization: Bearer <token>` on every API call) and `refresh` (longer-lived, used only at `/token/refresh/` to issue a new `access` token) are the tokens returned in JSON.
2. **Deny-by-Default Security (`IsAuthenticated`):**
   Setting `DEFAULT_PERMISSION_CLASSES` globally to `IsAuthenticated` locks every endpoint automatically so developers can never accidentally expose private ERP routes.
3. **Why DRF Serializers (`ModelSerializer`)?**
   Translates Python model instances to/from JSON while enforcing a field whitelist (`fields`) and protecting sensitive columns like `password` and `role` (`read_only_fields`).
4. **Custom RBAC (`BasePermission`):**
   `has_permission(self, request, view)` returns `True`/`False`; returning `False` triggers `HTTP 403 Forbidden`. Checking `or request.user.is_superuser` ensures CLI-created superusers aren't locked out if their `role` defaulted to `CASHIER`.
5. **HTTP `405` vs `401` vs `403`:**
   - `405 Method Not Allowed`: Wrong HTTP verb (e.g., `GET` on a `POST`-only login URL).
   - `401 Unauthorized`: Missing or invalid credentials/token.
   - `403 Forbidden`: Logged in (`401` passed), but lacks the required role permission.

### 3. Self-Check & Interview Revision Questions (For Day 5 Review)
1. What is the difference between `access` and `refresh` tokens, and why is the `access` token short-lived?
2. What is the difference between HTTP `401 Unauthorized` and `403 Forbidden`?
3. Why shouldn't a `UserSerializer` return all model fields (`__all__`) or allow `role` to be writable on `/me/`?
4. In `config/urls.py`, what does `include('accounts.urls')` do?
