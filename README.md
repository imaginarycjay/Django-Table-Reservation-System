# 🍽️ Django Table Reservation System

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.14+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.1+-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18+-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Status](https://img.shields.io/badge/Status-Completed%20100%25-brightgreen?style=for-the-badge)]()

**InfoSys 22 — Assignment #1: Django Table Reservation System**  
**By: Christian James J. Perez - 4 BS-InfoSys-A**
*Backend Architecture: ERD $\rightarrow$ Models $\rightarrow$ Forms $\rightarrow$ Views $\rightarrow$ URLs*

</div>

---

## 📖 Table of Contents
- [📌 Project Overview](#-project-overview)
- [⚙️ Database & Environment Setup (PostgreSQL)](#-database--environment-setup-postgresql)
- [🚀 Running the Application](#-running-the-application)
- [🏛️ ERD & Data Models](#️-erd--data-models)
- [📁 Project Structure](#-project-structure)
- [🌐 URL Routing & API Endpoints](#-url-routing--api-endpoints)
- [✅ Deliverables & Requirements Checklist](#-deliverables--requirements-checklist)
  - [A. models.py Checklist](#a-modelspy-checklist)
  - [B. forms.py Checklist](#b-formspy-checklist)
  - [C. views.py Checklist](#c-viewspy-checklist)
  - [D. urls.py Checklist](#d-urlspy-checklist)
  - [Functional Requirements Checklist](#functional-requirements-checklist)
  - [Minimum Completion Standard](#minimum-completion-standard)

---

## 📌 Project Overview
This project implements the core backend application structure of a **Table Reservation System** using Django and PostgreSQL, directly translating the assignment ERD into a coherent backend workflow.

It strictly adheres to the backend scope:
- **Included:** `models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, and `migrations/`.
- **Excluded:** Custom frontend templates, CSS frameworks, JavaScript, and deployment overhead.
- **Landing Page Integration:** Accessing the root URL (`/`) automatically routes to the default Django Admin panel (`/admin/`) with custom application branding, while the API directory is served at `/api/`.

---

## ⚙️ Database & Environment Setup (PostgreSQL)

Follow these steps to set up the environment and PostgreSQL database on **Ubuntu / WSL**:
If you use **Windows** figure out in your own, I'm not a windows user.

### 1. Clone & Activate Virtual Environment
```bash
# Clone the repository
git clone https://github.com/imaginarycjay/Django-Table-Reservation-System.git
cd django_table_reservation_system

# Create and activate virtual environment
python3 -m venv <virtname>
source <virtname>/bin/activate

# Install required dependencies
pip install django psycopg2-binary
```

### 2. Configure PostgreSQL Database
Ensure PostgreSQL is running on your system, then create the database and user:

```bash
# Start PostgreSQL service (if not running)
sudo service postgresql start

# Access PostgreSQL as superuser
sudo -u postgres psql
```

Inside the PostgreSQL prompt (`psql`), run:
```sql
-- Create role / user (replace with your desired username and password)
CREATE USER <your_username> WITH PASSWORD '<your_password>';

-- Grant CREATEDB and SUPERUSER privileges
ALTER USER <your_username> CREATEDB SUPERUSER;

-- Create the project database
CREATE DATABASE table_reservation_db OWNER <your_username>;

-- Exit psql
\q
```

### 3. Database Settings Configuration
Update your `config/settings.py` with your matching database credentials:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'table_reservation_db',
        'USER': '<your_username>',
        'PASSWORD': '<your_password>',
        'HOST': '127.0.0.1',
        'PORT': '5432',
    }
}
```

---

## 🚀 Running the Application

### 1. Run Migrations
Apply the initial schema migrations to PostgreSQL:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 2. Create an Admin / Superuser
```bash
python manage.py createsuperuser
```

### 3. Run Automated Tests
Execute the complete test suite to verify models, forms, validations, and views:
```bash
python manage.py test
```

### 4. Start Development Server
```bash
python manage.py runserver
```

Open your browser at:
- **Landing Page / Admin Portal:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/) (Redirects to Admin Login & Dashboard)
- **API Directory:** [http://127.0.0.1:8000/api/](http://127.0.0.1:8000/api/)

---

## 🏛️ ERD & Data Models

The system consists of **7 core models**:

```
[Customer] 1 ──── ∞ [Reservation] ∞ ──── 1 [Table] ∞ ──── 1 [TableCategory]
                           │
                           ├──── 1..∞ [Payment]
                           ├──── 1..∞ [AuditLog]
                           └──── ∞ ──── 1 [ReservationStatus]
```

1. **`Customer`**: Stores customer profiles (`first_name`, `last_name`, `email` [unique], `phone` [unique]).
2. **`TableCategory`**: Table types (`name` [unique], `description`).
3. **`Table`**: Reservable tables with capacity and location (`category` [FK], `table_number` [unique], `capacity`, `location`, `is_active`).
4. **`ReservationStatus`**: Lookup table for reservation statuses (`name` [unique], `description`, `is_active`).
5. **`Reservation`**: Core booking records (`customer` [FK], `table` [FK], `reservation_date`, `start_time`, `end_time`, `guests`, `status` [FK], `notes`).
6. **`Payment`**: Financial records linked to reservations (`reservation` [FK], `amount`, `payment_method`, `payment_status`, `paid_at`, `transaction_ref` [unique]).
7. **`AuditLog`**: Tracks actions performed on reservations (`reservation` [FK], `action`, `performed_by`, `action_time`, `details`).

---

## 📁 Project Structure

```
django_table_reservation_system/
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py          # PostgreSQL & App Configuration
│   ├── urls.py              # Root Routing
│   └── wsgi.py
├── reservation_app/
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── 0001_initial.py  # Generated Database Migrations
│   ├── __init__.py
│   ├── admin.py             # Django Admin registration & custom branding
│   ├── apps.py
│   ├── forms.py             # ModelForms & business validations
│   ├── models.py            # 7 Core Models & constraints
│   ├── tests.py             # Automated unit tests (100% pass)
│   ├── urls.py              # Application routing with <int:pk>
│   └── views.py             # View controllers, audit logging & filters
├── manage.py
├── .gitignore
└── README.md
```

---

## 🌐 URL Routing & API Endpoints

All endpoints use `app_name = 'reservation_app'` for namespacing:

| Resource | HTTP Method | URL Pattern | View Name | Description |
| :--- | :--- | :--- | :--- | :--- |
| **Root** | `GET` | `/` | `index` | Redirects to Django Admin |
| **API Index** | `GET` | `/api/` | `api-root` | API directory of all endpoints |
| **Customers** | `GET` | `/customers/` | `customer-list` | List all customers |
| | `POST` | `/customers/add/` | `customer-create` | Create a new customer |
| | `GET` | `/customers/<int:pk>/` | `customer-detail` | Retrieve customer details |
| | `POST/PUT` | `/customers/<int:pk>/edit/` | `customer-update` | Update customer |
| | `POST/DELETE` | `/customers/<int:pk>/delete/` | `customer-delete` | Delete customer |
| **Categories** | `GET` | `/table-categories/` | `table-category-list` | List all categories |
| | `POST` | `/table-categories/add/` | `table-category-create` | Create category |
| | `GET` | `/table-categories/<int:pk>/` | `table-category-detail` | Retrieve category details |
| | `POST/PUT` | `/table-categories/<int:pk>/edit/` | `table-category-update` | Update category |
| | `POST/DELETE`| `/table-categories/<int:pk>/delete/`| `table-category-delete` | Delete category |
| **Tables** | `GET` | `/tables/` | `table-list` | List all tables |
| | `POST` | `/tables/add/` | `table-create` | Create a table |
| | `GET` | `/tables/<int:pk>/` | `table-detail` | Retrieve table details |
| | `POST/PUT` | `/tables/<int:pk>/edit/` | `table-update` | Update table |
| | `POST/DELETE` | `/tables/<int:pk>/delete/` | `table-delete` | Delete table |
| **Statuses** | `GET` | `/reservation-statuses/` | `reservation-status-list` | List all statuses |
| | `POST` | `/reservation-statuses/add/` | `reservation-status-create` | Create status |
| | `POST/PUT` | `/reservation-statuses/<int:pk>/edit/` | `reservation-status-update` | Update status |
| | `POST/DELETE`| `/reservation-statuses/<int:pk>/delete/`| `reservation-status-delete` | Delete status |
| **Reservations**| `GET` | `/reservations/` | `reservation-list` | List reservations (filterable by `?customer=` and `?date=`) |
| | `POST` | `/reservations/add/` | `reservation-create` | Create reservation (auto logs to `AuditLog`) |
| | `GET` | `/reservations/<int:pk>/` | `reservation-detail` | Retrieve reservation details |
| | `POST/PUT` | `/reservations/<int:pk>/edit/` | `reservation-update` | Update reservation (auto logs to `AuditLog`) |
| | `POST/DELETE`| `/reservations/<int:pk>/cancel/` | `reservation-cancel` | Cancel reservation (auto logs to `AuditLog`) |
| **Payments** | `GET` | `/payments/` | `payment-list` | List payments (filterable by `?reservation=`) |
| | `POST` | `/payments/add/` | `payment-create` | Create payment record |
| | `GET` | `/payments/<int:pk>/` | `payment-detail` | Retrieve payment details |
| | `POST/PUT` | `/payments/<int:pk>/edit/` | `payment-update` | Update payment record |
| **Audit Logs** | `GET` | `/audit-logs/` | `audit-log-list` | List audit logs (filterable by `?reservation=`) |
| | `GET` | `/audit-logs/<int:pk>/` | `audit-log-detail` | Retrieve specific audit log |

---

## ✅ Deliverables & Requirements Checklist

### **A. models.py Checklist**
- [x] Create the `Customer` model.
- [x] Create the `TableCategory` model.
- [x] Create the `Table` model.
- [x] Create the `ReservationStatus` model.
- [x] Create the `Reservation` model.
- [x] Create the `Payment` model.
- [x] Create the `AuditLog` model.
- [x] Use appropriate Django model field types.
- [x] Define all required `ForeignKey`, `OneToOneField`, or other relationships based on the ERD.
- [x] Apply appropriate `unique=True` constraints where required.
- [x] Apply appropriate `null` and `blank` settings.
- [x] Include `created_at` and `updated_at` fields where specified.
- [x] Implement meaningful `__str__()` methods for appropriate models.
- [x] Configure sensible model ordering where applicable.
- [x] Ensure the models successfully generate Django migrations.
- [x] Successfully run database migrations without errors.

---

### **B. forms.py Checklist**
- [x] Create a `CustomerForm`.
- [x] Create a `TableCategoryForm`.
- [x] Create a `TableForm`.
- [x] Create a `ReservationStatusForm`.
- [x] Create a `ReservationForm`.
- [x] Create a `PaymentForm`.
- [x] Include only appropriate editable fields in each form.
- [x] Exclude system-generated fields such as IDs and timestamps.
- [x] Add appropriate labels where necessary.
- [x] Add appropriate widgets for reservation date, start time, end time, and numeric inputs.
- [x] Implement form validation where necessary.
- [x] Validate that the number of guests is positive (`guests > 0`).
- [x] Validate that the reservation end time is later than the start time (`end_time > start_time`).
- [x] Validate that a selected table can accommodate the specified number of guests (`guests <= table.capacity`).
- [x] Ensure invalid form submissions return validation errors rather than saving incorrect data.
- [x] AuditLog records created programmatically on reservation actions.

---

### **C. views.py Checklist**

#### Customer
- [x] Customer list view.
- [x] Customer detail view.
- [x] Customer create view.
- [x] Customer update view.
- [x] Customer delete view.

#### Table Category
- [x] Table category list view.
- [x] Table category detail view.
- [x] Table category create view.
- [x] Table category update view.
- [x] Table category delete view.

#### Table
- [x] Table list view.
- [x] Table detail view.
- [x] Table create view.
- [x] Table update view.
- [x] Table delete view.

#### Reservation Status
- [x] Reservation status list view.
- [x] Reservation status create view.
- [x] Reservation status update view.
- [x] Reservation status delete view.

#### Reservation
- [x] Reservation list view.
- [x] Reservation detail view.
- [x] Reservation create view.
- [x] Reservation update view.
- [x] Reservation delete/cancel view.
- [x] Provide filtering or retrieval of reservations by customer (`?customer=<id>`).
- [x] Provide filtering or retrieval of reservations by reservation date (`?date=YYYY-MM-DD`).
- [x] Prevent logically invalid reservations where applicable.
- [x] Create an audit record when important reservation actions occur.

#### Payment
- [x] Payment list view.
- [x] Payment detail view.
- [x] Payment create view.
- [x] Payment update view.
- [x] Support retrieving payments associated with a reservation (`?reservation=<id>`).

#### Audit Log
- [x] Audit log list view.
- [x] Audit log detail view.
- [x] Allow audit logs to be filtered by reservation (`?reservation=<id>`).

---

### **D. urls.py Checklist**
- [x] Create application-level `urls.py`.
- [x] Define `app_name` for URL namespacing (`app_name = 'reservation_app'`).
- [x] Provide named routes for all required views.
- [x] Create customer routes.
- [x] Create table-category routes.
- [x] Create table routes.
- [x] Create reservation-status routes.
- [x] Create reservation routes.
- [x] Create payment routes.
- [x] Create audit-log routes.
- [x] Use meaningful URL names.
- [x] Use appropriate path converters such as `<int:pk>`.
- [x] Avoid duplicate or conflicting URL patterns.

---

### **Functional Requirements Checklist**
- [x] A customer can be created.
- [x] A customer can have multiple reservations.
- [x] A table category can contain multiple tables.
- [x] A table can be assigned to a table category.
- [x] A reservation can be associated with one customer.
- [x] A reservation can be associated with one table.
- [x] A reservation can be assigned a valid reservation status.
- [x] A reservation records its date, start time, end time, and number of guests.
- [x] A reservation cannot accept an invalid guest count.
- [x] A reservation cannot have an end time earlier than or equal to its start time.
- [x] A reservation cannot exceed the capacity of the selected table.
- [x] A payment can be associated with a reservation.
- [x] Payment status can be recorded.
- [x] Important reservation activities can generate audit-log records.
- [x] Records can be created through Django forms.
- [x] Records can be retrieved through views.
- [x] Records can be updated.
- [x] Records can be deleted or cancelled where appropriate.
- [x] Every implemented view has a corresponding named URL.

---

### **Minimum Completion Standard**
- [x] **Pipeline Connection:** $\text{ERD} \rightarrow \text{Models} \rightarrow \text{Forms} \rightarrow \text{Views} \rightarrow \text{URLs}$ fully connected.
- [x] **Zero Django Errors:** Loaded without model, migration, form, view, or URL configuration errors.
- [x] **Migrations Evidence:** `reservation_app.0001_initial` applied successfully to PostgreSQL.
- [x] **Test Verification:** All automated test cases passed (`Ran 9 tests ... OK`).
