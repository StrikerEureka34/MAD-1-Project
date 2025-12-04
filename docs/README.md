# CureWell Clinic Management System

## 📋 Project Overview

**CureWell** is a comprehensive Clinic/Hospital Management System built using Python Flask framework. It provides a complete solution for managing hospital operations including patient registration, doctor management, appointment scheduling, and medical records management. The system features a modern, dark-themed responsive UI with role-based access control for administrators, doctors, and patients.

---

## 📋 For Detailed Demo Instructions

**See: `docs/DEMO_GUIDE.md`** for complete step-by-step demo instructions with:
- Requirements checklist with file references
- Demo scripts for each stakeholder
- Code snippets to show during presentation
- All operations walkthrough

---

## 🏗️ Project Architecture

```
CureWell_24F1001524/
│
├── run.py                          # Application entry point
├── requirements.txt                # Python dependencies
├── clinic.db                       # SQLite database (auto-generated)
│
├── app/                            # Main application package
│   ├── __init__.py                 # App factory & configuration
│   ├── models.py                   # Database models (ORM)
│   │
│   ├── routes/                     # Blueprint route handlers
│   │   ├── __init__.py
│   │   ├── auth_routes.py          # Authentication (login/register/logout)
│   │   ├── admin_routes.py         # Admin dashboard & management
│   │   ├── doctor_routes.py        # Doctor portal & features
│   │   ├── patient_routes.py       # Patient portal & features
│   │   └── api_routes.py           # RESTful API endpoints
│   │
│   ├── static/                     # Static assets
│   │   ├── css/
│   │   │   └── style.css           # Custom dark theme styles
│   │   └── js/
│   │       └── script.js           # Client-side JavaScript
│   │
│   └── templates/                  # Jinja2 HTML templates
│       ├── base.html               # Base layout template
│       ├── login.html              # Login page
│       ├── register.html           # Patient registration page
│       │
│       ├── admin/                  # Admin portal templates
│       │   ├── dashboard.html
│       │   ├── doctors.html
│       │   ├── add_doctor.html
│       │   ├── edit_doctor.html
│       │   ├── patients.html
│       │   ├── view_patient.html
│       │   ├── departments.html
│       │   └── appointments.html
│       │
│       ├── doctor/                 # Doctor portal templates
│       │   ├── dashboard.html
│       │   ├── appointments.html
│       │   ├── patients.html
│       │   ├── view_patient.html
│       │   ├── records.html
│       │   ├── add_record.html
│       │   ├── edit_record.html
│       │   ├── profile.html
│       │   └── schedule.html
│       │
│       └── patient/                # Patient portal templates
│           ├── dashboard.html
│           ├── appointments.html
│           ├── book_appointment.html
│           ├── doctors.html
│           ├── records.html
│           ├── view_record.html
│           └── profile.html
│
└── docs/                           # Documentation
    └── README.md                   # This file
```

---

## 🔧 Technologies Used

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.x | Programming Language |
| **Flask** | 3.0.0 | Web Framework |
| **Flask-SQLAlchemy** | 3.1.1 | ORM (Object Relational Mapper) |
| **Flask-Login** | 0.6.3 | User Session Management |
| **Flask-Bcrypt** | 1.0.1 | Password Hashing |
| **Werkzeug** | 3.0.1 | WSGI Utilities |
| **SQLite** | - | Database (file-based) |

### Frontend
| Technology | Purpose |
|------------|---------|
| **Bootstrap 5.3.2** | CSS Framework & Components |
| **Bootstrap Icons 1.11.1** | Icon Library |
| **Chart.js 4.4.1** | Data Visualization |
| **Jinja2** | Templating Engine |
| **Custom CSS** | Dark Theme Styling |
| **Vanilla JavaScript** | Client-side Interactivity |

---

## 📊 Database Schema

### Entity Relationship

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│    User      │       │  Department  │       │   Doctor     │
├──────────────┤       ├──────────────┤       ├──────────────┤
│ id (PK)      │       │ id (PK)      │       │ id (PK)      │
│ username     │       │ name         │       │ user_id (FK) │───────┐
│ email        │       │ description  │       │ department_id│───────┤
│ password     │       │ created_at   │       │ specialization│      │
│ role         │       └──────────────┘       │ qualification│       │
│ full_name    │              │               │ experience   │       │
│ created_at   │              │               │ phone        │       │
│ is_active    │              └───────────────│ available_days│      │
└──────────────┘                              │ consultation_fee│    │
       │                                      └──────────────┘       │
       │                                             │               │
       │                                             │               │
       ▼                                             │               │
┌──────────────┐                                     │               │
│   Patient    │                                     │               │
├──────────────┤                                     │               │
│ id (PK)      │                                     │               │
│ user_id (FK) │─────────────────────────────────────┘               │
│ date_of_birth│                                                     │
│ gender       │        ┌──────────────┐                             │
│ blood_group  │        │ Appointment  │                             │
│ address      │        ├──────────────┤                             │
│ phone        │        │ id (PK)      │                             │
│ emergency_   │        │ patient_id(FK)│◄────────────────────────────┤
│   contact    │        │ doctor_id(FK) │◄───────────────────────────┘
└──────────────┘        │ appointment_  │
                        │   date        │
                        │ status        │
                        │ reason        │        ┌──────────────────┐
                        │ notes         │        │ DoctorSchedule   │
                        │ created_at    │        ├──────────────────┤
                        └──────────────┘        │ id (PK)          │
                                                │ doctor_id (FK)   │
┌──────────────┐                                │ day_of_week      │
│MedicalRecord │                                │ start_time       │
├──────────────┤                                │ end_time         │
│ id (PK)      │                                │ slot_duration    │
│ patient_id   │                                │ is_active        │
│ doctor_id    │                                └──────────────────┘
│ record_date  │
│ diagnosis    │
│ symptoms     │
│ treatment    │
│ prescription │
│ notes        │
└──────────────┘
```

### Model Descriptions

| Model | Description |
|-------|-------------|
| **User** | Base user account with authentication details and role (admin/doctor/patient) |
| **Department** | Hospital departments (Cardiology, Neurology, etc.) |
| **Doctor** | Doctor profile linked to User, contains medical credentials |
| **Patient** | Patient profile linked to User, contains personal health info |
| **Appointment** | Booking records between patients and doctors |
| **MedicalRecord** | Clinical records with diagnosis, treatment, prescriptions |
| **DoctorSchedule** | Weekly availability schedule for doctors |

---

## 🔐 Role-Based Access Control

### User Roles

| Role | Access Level | Capabilities |
|------|--------------|--------------|
| **Admin** | Full System Access | Manage doctors, patients, departments, view all appointments |
| **Doctor** | Medical Access | View own patients, manage appointments, create medical records |
| **Patient** | Personal Access | Book appointments, view own records, update profile |

### Access Control Implementation

```python
# Role-based decorators in routes
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def doctor_required(f):
    # Similar implementation for doctor role

def patient_required(f):
    # Similar implementation for patient role
```

---

## 📁 File Connections & Flow

### 1. Application Entry Point

```
run.py
    │
    ├── Imports create_app() from app/__init__.py
    │
    └── Starts Flask development server on port 5000
```

### 2. Application Factory Pattern

```
app/__init__.py
    │
    ├── Creates Flask application instance
    ├── Configures database (SQLite)
    ├── Initializes extensions:
    │   ├── SQLAlchemy (database)
    │   ├── Flask-Login (auth_manager)
    │   └── Flask-Bcrypt (password_hasher)
    │
    ├── Registers Blueprints:
    │   ├── auth_bp → /
    │   ├── admin_bp → /admin
    │   ├── doctor_bp → /doctor
    │   ├── patient_bp → /patient
    │   └── api_bp → /api
    │
    └── Calls seed_initial_data() → Populates demo data
```

### 3. Models Layer

```
app/models.py
    │
    ├── Defines database schema using SQLAlchemy ORM
    │
    ├── User → Base authentication model
    │   ├── Relationships: doctor_profile, patient_profile
    │   └── Implements UserMixin for Flask-Login
    │
    ├── Department → Hospital departments
    │   └── Relationships: doctors[]
    │
    ├── Doctor → Medical staff profiles
    │   └── Relationships: appointments[], medical_records[], schedules[]
    │
    ├── Patient → Patient profiles
    │   └── Relationships: appointments[], medical_records[]
    │
    ├── Appointment → Booking records
    │
    ├── MedicalRecord → Clinical records
    │
    └── DoctorSchedule → Availability slots
```

### 4. Route Blueprints

#### Authentication Routes (`auth_routes.py`)
```
/                    → index()           → Redirect to login/dashboard
/login               → login()           → User authentication
/register            → register()        → New patient registration
/logout              → logout()          → Session termination
```

#### Admin Routes (`admin_routes.py`)
```
/admin/dashboard          → dashboard()           → Admin statistics
/admin/doctors            → manage_doctors()      → List doctors
/admin/doctors/add        → add_doctor()          → Create doctor
/admin/doctors/edit/<id>  → edit_doctor()         → Update doctor
/admin/doctors/delete/<id>→ delete_doctor()       → Remove doctor
/admin/patients           → manage_patients()     → List patients
/admin/patients/view/<id> → view_patient()        → Patient details
/admin/patients/delete/<id>→ delete_patient()     → Remove patient
/admin/departments        → manage_departments()  → List departments
/admin/departments/add    → add_department()      → Create department
/admin/departments/edit   → edit_department()     → Update department
/admin/departments/delete → delete_department()   → Remove department
/admin/appointments       → manage_appointments() → All appointments
```

#### Doctor Routes (`doctor_routes.py`)
```
/doctor/dashboard              → dashboard()           → Doctor home
/doctor/appointments           → appointments()        → My appointments
/doctor/appointments/<id>/complete → complete_appointment()
/doctor/appointments/<id>/cancel   → cancel_appointment()
/doctor/patients               → my_patients()         → My patients list
/doctor/patients/<id>          → view_patient()        → Patient history
/doctor/records                → medical_records()     → My records
/doctor/records/add            → add_record()          → New record
/doctor/records/edit/<id>      → edit_record()         → Update record
/doctor/profile                → profile()             → My profile
/doctor/schedule               → schedule()            → Availability
```

#### Patient Routes (`patient_routes.py`)
```
/patient/dashboard             → dashboard()           → Patient home
/patient/appointments          → appointments()        → My appointments
/patient/appointments/book     → book_appointment()    → Book new
/patient/appointments/<id>/cancel → cancel_appointment()
/patient/doctors               → view_doctors()        → Browse doctors
/patient/records               → medical_records()     → My records
/patient/records/<id>          → view_record()         → Record detail
/patient/profile               → profile()             → My profile

# AJAX API endpoints for booking
/patient/api/departments/<id>/doctors → get_department_doctors()
/patient/api/doctors/<id>/details     → get_doctor_details()
/patient/api/doctors/<id>/slots       → get_doctor_slots()
```

#### RESTful API Routes (`api_routes.py`)
```
# Departments
GET    /api/departments           → List all departments
GET    /api/departments/<id>      → Get department
POST   /api/departments           → Create department (Admin)
PUT    /api/departments/<id>      → Update department (Admin)
DELETE /api/departments/<id>      → Delete department (Admin)

# Doctors
GET    /api/doctors               → List doctors
GET    /api/doctors/<id>          → Get doctor

# Patients
GET    /api/patients              → List patients (Admin/Doctor)
GET    /api/patients/<id>         → Get patient

# Appointments
GET    /api/appointments          → List appointments (role-based)
POST   /api/appointments          → Create appointment
PUT    /api/appointments/<id>     → Update appointment
DELETE /api/appointments/<id>     → Cancel appointment

# Medical Records
GET    /api/records               → List records (role-based)
POST   /api/records               → Create record (Doctor)
PUT    /api/records/<id>          → Update record (Doctor)
DELETE /api/records/<id>          → Delete record (Admin/Doctor)

# Statistics
GET    /api/stats                 → System stats (Admin)
```

### 5. Template Hierarchy

```
base.html (Master Template)
    │
    ├── Contains: Navbar, Flash Messages, Footer
    ├── Loads: Bootstrap CSS/JS, Chart.js, Custom CSS/JS
    │
    └── Extended by all other templates:
        │
        ├── login.html
        ├── register.html
        │
        ├── admin/
        │   ├── dashboard.html
        │   ├── doctors.html
        │   ├── patients.html
        │   └── ...
        │
        ├── doctor/
        │   ├── dashboard.html
        │   ├── appointments.html
        │   └── ...
        │
        └── patient/
            ├── dashboard.html
            ├── book_appointment.html
            └── ...
```

### 6. Static Assets Flow

```
static/css/style.css
    │
    ├── CSS Variables (Dark Theme Colors)
    ├── Component Styles (Cards, Buttons, Forms, Tables)
    ├── Page-specific Styles (Login, Dashboard, Booking)
    └── Responsive Design (@media queries)

static/js/script.js
    │
    ├── DOM Ready Initialization
    ├── Form Validation (Login, Registration)
    ├── Bootstrap Components (Tooltips, Alerts)
    └── Utility Functions (Date formatting, Confirmations)
```

---

## ✅ Requirements Met

### Core Functional Requirements

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| User Authentication | ✅ | Flask-Login with Bcrypt password hashing |
| Role-based Access Control | ✅ | Admin, Doctor, Patient roles with decorators |
| Patient Registration | ✅ | Self-registration with profile creation |
| Doctor Management | ✅ | Admin can CRUD doctors |
| Department Management | ✅ | Admin can CRUD departments |
| Appointment Booking | ✅ | Multi-step booking with slot selection |
| Appointment Management | ✅ | Schedule, Complete, Cancel appointments |
| Medical Records | ✅ | Doctors create, patients view records |
| Profile Management | ✅ | Users can update their profiles |
| Dashboard Statistics | ✅ | Role-specific statistics and insights |

### Technical Requirements

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| MVC Architecture | ✅ | Models, Routes (Controllers), Templates (Views) |
| Database ORM | ✅ | SQLAlchemy with relationship mapping |
| Template Engine | ✅ | Jinja2 with template inheritance |
| Responsive Design | ✅ | Bootstrap 5 with custom CSS |
| RESTful API | ✅ | Full CRUD operations via JSON API |
| Form Validation | ✅ | Server-side + Client-side validation |
| Flash Messages | ✅ | Success, Error, Info notifications |
| Session Management | ✅ | Flask-Login sessions |
| Password Security | ✅ | Bcrypt hashing |
| CSRF Protection | ✅ | Flask-WTF implicit protection |

### Additional Features

| Feature | Status | Description |
|---------|--------|-------------|
| Demo Data Seeding | ✅ | Auto-populates sample data on first run |
| Doctor Scheduling | ✅ | Weekly availability with time slots |
| Real-time Slot Availability | ✅ | AJAX-based slot checking |
| Dark Theme UI | ✅ | Modern cyberpunk-inspired design |
| Chart Visualizations | ✅ | Chart.js integration |
| Responsive Navigation | ✅ | Mobile-friendly navbar |
| Print Styles | ✅ | CSS for printing records |

---

## 🚀 How to Run

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

```bash
# 1. Navigate to project directory
cd CureWell_24F1001524

# 2. Create virtual environment (recommended)
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the application
python run.py
```

### Access the Application

Open your browser and navigate to: **http://localhost:5000**

### Demo Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Doctor | dr_smith | doctor123 |
| Patient | patient1 | patient123 |

---

## 📱 Application Screenshots

### Login Page
- Clean login interface with demo credential cards
- Click on credential cards to auto-fill login form

### Admin Dashboard
- Statistics cards (Doctors, Patients, Appointments, Departments)
- Recent appointments and patients lists
- Quick access to management features

### Patient Booking Flow
- Step 1: Select Department
- Step 2: Choose Doctor
- Step 3: Pick Date & Time Slot
- Step 4: Confirm Appointment

### Doctor Portal
- Today's appointments
- Patient medical history
- Create/Edit medical records
- Manage weekly schedule

---

## 🔄 Data Flow Example

### Appointment Booking Flow

```
1. Patient logs in
   └─► auth_routes.py → login()
       └─► Validates credentials using User model
       └─► Creates session using Flask-Login
       └─► Redirects to patient.dashboard

2. Patient clicks "Book Appointment"
   └─► patient_routes.py → book_appointment()
       └─► Renders book_appointment.html with departments

3. Patient selects department (AJAX)
   └─► patient_routes.py → get_department_doctors()
       └─► Queries Doctor model filtered by department_id
       └─► Returns JSON list of doctors

4. Patient selects doctor (AJAX)
   └─► patient_routes.py → get_doctor_details()
       └─► Queries Doctor and DoctorSchedule models
       └─► Returns doctor info with schedule

5. Patient selects date (AJAX)
   └─► patient_routes.py → get_doctor_slots()
       └─► Generates time slots from DoctorSchedule
       └─► Checks Appointment model for booked slots
       └─► Returns available/booked slots

6. Patient submits booking (POST)
   └─► patient_routes.py → book_appointment()
       └─► Validates input
       └─► Creates new Appointment record
       └─► Commits to database
       └─► Flashes success message
       └─► Redirects to appointments list
```

---

## 🛡️ Security Features

1. **Password Hashing**: All passwords are hashed using Bcrypt
2. **Session Security**: Flask-Login manages secure sessions
3. **Role Verification**: Decorators verify user roles on protected routes
4. **Input Validation**: Server-side validation on all forms
5. **SQL Injection Prevention**: SQLAlchemy ORM parameterized queries
6. **CSRF Protection**: Flask's built-in CSRF protection

---

## 📄 API Documentation

### Response Format
All API endpoints return JSON in this format:

```json
{
    "success": true,
    "data": { ... },
    "message": "Optional message"
}
```

### Error Response
```json
{
    "success": false,
    "error": "Error description"
}
```

### Authentication
Most API endpoints require authentication. Include session cookie from login.

---

## 🎨 UI/UX Features

- **Dark Theme**: Cyberpunk-inspired color scheme
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Accessibility**: High contrast colors, readable fonts
- **Loading States**: Spinners and disabled states during operations
- **Form Feedback**: Real-time validation with visual indicators
- **Toast Notifications**: Auto-dismissing flash messages
- **Icon Integration**: Bootstrap Icons throughout the interface

---

## 📝 Future Enhancements

- [ ] Email notifications for appointments
- [ ] Password reset functionality
- [ ] Advanced search and filtering
- [ ] Report generation (PDF)
- [ ] Multi-language support
- [ ] Payment integration
- [ ] Video consultation feature
- [ ] Mobile app (React Native/Flutter)

---

## 👨‍💻 Author

**Student ID**: 24F1001524

---

## 📜 License

This project is created for educational purposes as part of coursework.

---

*Last Updated: December 2024*
