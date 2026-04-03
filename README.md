# Finance Dashboard Backend

A backend API for a finance dashboard application built using Django and Django REST Framework. It supports user authentication, role based access control, financial record management, and dashboard summary endpoints.

---

## Tech Stack

- Python 3
- Django 4.2
- Django REST Framework
- JWT Authentication (via `djangorestframework-simplejwt`)
- SQLite (default Django database, no setup needed)
- `python-dotenv` for environment config

---

## Setup Instructions

### 1. Clone the project and navigate into it

```bash
cd finance-backend
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate   # on Mac/Linux
venv\Scripts\activate      # on Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. (Optional) Create a superuser / admin

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

Server runs at `http://localhost:8000`

---

## Assumptions Made

- SQLite is used for simplicity. In a real production setup this would be replaced with PostgreSQL or similar.
- Roles are fixed: `viewer`, `analyst`, `admin`. There is no dynamic role creation.
- Viewers can log in and see their own records but cannot create or update anything.
- Analysts can view records and access dashboard insights but cannot delete records.
- Admins have full access including managing users and deleting records (soft delete).
- Deleting a user just deactivates their account (status = inactive), data is not removed.
- Deleting a record does a soft delete (`is_deleted = True`), data stays in the database.
- All amounts must be positive numbers.

---

## Roles and Permissions

| Action                    | Viewer | Analyst | Admin |
|---------------------------|--------|---------|-------|
| Register / Login          | YES    | YES     | YES   |
| View own records          | YES    | YES     | YES   |
| View all records          | NO     | NO      | YES   |
| Create record             | NO     | YES     | YES   |
| Update record             | NO     | YES     | YES   |
| Delete record             | NO     | NO      | YES   |
| View dashboard summary    | YES    | YES     | YES   |
| View category breakdown   | NO     | YES     | YES   |
| View monthly/weekly trends| NO     | YES     | YES   |
| Manage users              | NO     | NO      | YES   |

---

## API Endpoints

### Auth

| Method | Endpoint                    | Description              | Auth Required |
|--------|-----------------------------|--------------------------|---------------|
| POST   | `/api/auth/register/`       | Register a new user      | No            |
| POST   | `/api/auth/login/`          | Login and get tokens     | No            |
| POST   | `/api/auth/logout/`         | Logout (blacklist token) | Yes           |
| GET    | `/api/auth/me/`             | Get current user info    | Yes           |
| POST   | `/api/auth/token/refresh/`  | Refresh access token     | No            |

### User Management (Admin only)

| Method | Endpoint              | Description                    |
|--------|-----------------------|--------------------------------|
| GET    | `/api/users/`         | List all users                 |
| GET    | `/api/users/<id>/`    | Get a specific user            |
| PUT    | `/api/users/<id>/`    | Update user role or status     |
| DELETE | `/api/users/<id>/`    | Deactivate a user              |

### Financial Records

| Method | Endpoint               | Description                            |
|--------|------------------------|----------------------------------------|
| GET    | `/api/records/`        | List records (own for non-admins)      |
| POST   | `/api/records/`        | Create a record (analyst/admin only)   |
| GET    | `/api/records/<id>/`   | Get a single record                    |
| PUT    | `/api/records/<id>/`   | Update a record (analyst/admin only)   |
| DELETE | `/api/records/<id>/`   | Soft delete a record (admin only)      |

#### Filtering records
You can filter using query params:
- `?type=income` or `?type=expense`
- `?category=food`
- `?date_from=2024-01-01&date_to=2024-12-31`

### Dashboard

| Method | Endpoint                          | Description                     | Min Role |
|--------|-----------------------------------|---------------------------------|----------|
| GET    | `/api/dashboard/summary/`         | Total income, expense, balance  | Viewer   |
| GET    | `/api/dashboard/categories/`      | Category wise totals            | Analyst  |
| GET    | `/api/dashboard/trends/monthly/`  | Monthly income vs expense trend | Analyst  |
| GET    | `/api/dashboard/trends/weekly/`   | Weekly trend (last 8 weeks)     | Analyst  |
| GET    | `/api/dashboard/recent/`          | Last 10 transactions            | Viewer   |

---

## Sample Requests

### Register
```json
POST /api/auth/register/
{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "secret123",
    "role": "analyst"
}
```

### Login
```json
POST /api/auth/login/
{
    "email": "john@example.com",
    "password": "secret123"
}
```

### Create a Financial Record
```json
POST /api/records/
Authorization: Bearer <access_token>

{
    "amount": 5000.00,
    "type": "income",
    "category": "salary",
    "record_date": "2024-03-15",
    "notes": "March salary"
}
```

---

## Project Structure

```
finance-backend/
├── finance_backend/       # main project settings and config
│   ├── settings.py
│   └── urls.py
├── users/                 # user auth and management
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── permissions.py
│   ├── urls.py            # auth urls
│   └── user_urls.py       # user management urls
├── records/               # financial records
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
├── dashboard/             # summary and analytics
│   ├── views.py
│   └── urls.py
├── manage.py
├── requirements.txt
└── finance.db             # sqlite database (auto created)
```
