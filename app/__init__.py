import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

database = SQLAlchemy()
auth_manager = LoginManager()
password_hasher = Bcrypt()

def create_app():
    clinic_app = Flask(__name__)
    
    base_directory = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    clinic_app.config['SECRET_KEY'] = 'curewell-clinic-secret-2024'
    clinic_app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(base_directory, "clinic.db")}'
    clinic_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    database.init_app(clinic_app)
    auth_manager.init_app(clinic_app)
    password_hasher.init_app(clinic_app)
    
    auth_manager.login_view = 'auth.login'
    auth_manager.login_message_category = 'info'
    
    from app.models import User
    
    @auth_manager.user_loader
    def fetch_user(account_id):
        return User.query.get(int(account_id))
    
    from app.routes.auth_routes import auth_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.doctor_routes import doctor_bp
    from app.routes.patient_routes import patient_bp
    from app.routes.api_routes import api_bp
    
    clinic_app.register_blueprint(auth_bp)
    clinic_app.register_blueprint(admin_bp, url_prefix='/admin')
    clinic_app.register_blueprint(doctor_bp, url_prefix='/doctor')
    clinic_app.register_blueprint(patient_bp, url_prefix='/patient')
    clinic_app.register_blueprint(api_bp, url_prefix='/api')
    
    with clinic_app.app_context():
        database.create_all()
        seed_initial_data()
    
    return clinic_app


def seed_initial_data():
    from app.models import User, Department, Doctor, Patient, Appointment, MedicalRecord, DoctorSchedule
    
    if User.query.first():
        return
    
    medical_departments = [
        Department(name='Cardiology', description='Heart and cardiovascular system care'),
        Department(name='Neurology', description='Brain and nervous system disorders'),
        Department(name='Orthopedics', description='Bone, joint, and muscle treatment'),
        Department(name='Pediatrics', description='Medical care for infants and children'),
        Department(name='Dermatology', description='Skin, hair, and nail conditions'),
        Department(name='General Medicine', description='Primary healthcare and diagnostics'),
    ]
    for dept in medical_departments:
        database.session.add(dept)
    database.session.commit()
    
    admin_account = User(
        username='admin',
        email='admin@curewell.com',
        password=password_hasher.generate_password_hash('admin123').decode('utf-8'),
        role='admin',
        full_name='System Administrator'
    )
    database.session.add(admin_account)
    
    physician_list = [
        ('dr_smith', 'Dr. John Smith', 'john.smith@curewell.com', 1, 'MD, FACC', '15 years'),
        ('dr_johnson', 'Dr. Sarah Johnson', 'sarah.j@curewell.com', 2, 'MD, PhD', '12 years'),
        ('dr_williams', 'Dr. Michael Williams', 'michael.w@curewell.com', 3, 'MD, FAAOS', '10 years'),
        ('dr_brown', 'Dr. Emily Brown', 'emily.b@curewell.com', 4, 'MD, FAAP', '8 years'),
        ('dr_davis', 'Dr. Robert Davis', 'robert.d@curewell.com', 5, 'MD, FAAD', '14 years'),
        ('dr_miller', 'Dr. Jessica Miller', 'jessica.m@curewell.com', 6, 'MD', '6 years'),
    ]
    
    for login_name, display_name, mail, dept_num, degree, years in physician_list:
        physician_account = User(
            username=login_name,
            email=mail,
            password=password_hasher.generate_password_hash('doctor123').decode('utf-8'),
            role='doctor',
            full_name=display_name
        )
        database.session.add(physician_account)
        database.session.flush()
        
        physician_profile = Doctor(
            user_id=physician_account.id,
            department_id=dept_num,
            qualification=degree,
            experience=years,
            phone='555-0100',
            specialization=Department.query.get(dept_num).name
        )
        database.session.add(physician_profile)
    
    registered_patients = [
        ('patient1', 'Alice Thompson', 'alice.t@email.com', '1985-03-15', 'Female', 'O+', '123 Oak Street'),
        ('patient2', 'Bob Martinez', 'bob.m@email.com', '1978-07-22', 'Male', 'A+', '456 Maple Avenue'),
        ('patient3', 'Carol White', 'carol.w@email.com', '1990-11-08', 'Female', 'B+', '789 Pine Road'),
        ('patient4', 'David Lee', 'david.l@email.com', '1965-01-30', 'Male', 'AB-', '321 Cedar Lane'),
        ('patient5', 'Eva Garcia', 'eva.g@email.com', '1995-06-12', 'Female', 'A-', '654 Birch Court'),
        ('patient6', 'Frank Wilson', 'frank.w@email.com', '1972-09-18', 'Male', 'B-', '987 Elm Drive'),
        ('patient7', 'Grace Kim', 'grace.k@email.com', '1988-04-25', 'Female', 'AB+', '147 Willow Way'),
        ('patient8', 'Henry Chen', 'henry.c@email.com', '1955-12-03', 'Male', 'O-', '258 Spruce Lane'),
        ('patient9', 'Iris Patel', 'iris.p@email.com', '1999-02-14', 'Female', 'A+', '369 Aspen Court'),
        ('patient10', 'James Brown', 'james.b@email.com', '1982-08-07', 'Male', 'B+', '741 Redwood Blvd'),
    ]
    
    for login_name, display_name, mail, birth_date, sex, blood, home_address in registered_patients:
        patient_account = User(
            username=login_name,
            email=mail,
            password=password_hasher.generate_password_hash('patient123').decode('utf-8'),
            role='patient',
            full_name=display_name
        )
        database.session.add(patient_account)
        database.session.flush()
        
        patient_profile = Patient(
            user_id=patient_account.id,
            date_of_birth=birth_date,
            gender=sex,
            blood_group=blood,
            address=home_address,
            phone='555-0200',
            emergency_contact='555-0300'
        )
        database.session.add(patient_profile)
    
    database.session.commit()
    
    from datetime import datetime, timedelta
    
    booking_list = [
        (1, 1, datetime.now() + timedelta(days=1, hours=9), 'Scheduled', 'Regular heart checkup'),
        (2, 2, datetime.now() + timedelta(days=1, hours=10), 'Scheduled', 'Headache follow-up'),
        (3, 3, datetime.now() + timedelta(days=2, hours=11), 'Scheduled', 'Knee pain consultation'),
        (4, 4, datetime.now() + timedelta(days=2, hours=14), 'Scheduled', 'Child vaccination'),
        (5, 5, datetime.now() + timedelta(days=3, hours=9), 'Scheduled', 'Skin rash treatment'),
        (6, 6, datetime.now() + timedelta(days=3, hours=15), 'Scheduled', 'General checkup'),
        (7, 1, datetime.now() + timedelta(days=4, hours=10), 'Scheduled', 'ECG test'),
        (8, 2, datetime.now() + timedelta(days=4, hours=11), 'Scheduled', 'Migraine assessment'),
        (9, 3, datetime.now() + timedelta(days=5, hours=14), 'Scheduled', 'Back pain evaluation'),
        (10, 4, datetime.now() + timedelta(days=5, hours=16), 'Scheduled', 'Fever and cold'),
        (1, 6, datetime.now().replace(hour=10, minute=0), 'Booked', 'Blood pressure check'),
        (2, 1, datetime.now().replace(hour=11, minute=30), 'Booked', 'Chest pain evaluation'),
        (3, 2, datetime.now().replace(hour=14, minute=0), 'Booked', 'Dizziness symptoms'),
        (1, 1, datetime.now() - timedelta(days=5), 'Completed', 'Initial consultation'),
        (2, 2, datetime.now() - timedelta(days=10), 'Completed', 'Brain scan review'),
        (3, 3, datetime.now() - timedelta(days=7), 'Completed', 'X-ray follow-up'),
        (4, 4, datetime.now() - timedelta(days=15), 'Completed', 'Growth assessment'),
        (5, 5, datetime.now() - timedelta(days=20), 'Completed', 'Allergy testing'),
        (6, 6, datetime.now() - timedelta(days=12), 'Completed', 'Annual physical'),
        (7, 1, datetime.now() - timedelta(days=30), 'Completed', 'Heart murmur checkup'),
        (8, 2, datetime.now() - timedelta(days=25), 'Completed', 'Memory assessment'),
        (9, 3, datetime.now() - timedelta(days=3), 'Cancelled', 'Surgery consultation'),
        (10, 5, datetime.now() - timedelta(days=2), 'Cancelled', 'Acne treatment'),
    ]
    
    for pt_id, doc_id, visit_time, visit_status, visit_reason in booking_list:
        visit = Appointment(
            patient_id=pt_id,
            doctor_id=doc_id,
            appointment_date=visit_time,
            status=visit_status,
            reason=visit_reason
        )
        database.session.add(visit)
    
    clinical_notes = [
        (1, 1, 'Annual Health Checkup', 'Blood pressure slightly elevated', 'Lifestyle modifications recommended', 'Lisinopril 10mg daily'),
        (2, 2, 'Migraine Consultation', 'Chronic tension headaches, sensitivity to light', 'MRI ordered, stress management therapy', 'Sumatriptan 50mg as needed'),
        (3, 3, 'Knee Osteoarthritis', 'Joint pain, stiffness in morning', 'Physical therapy, weight management', 'Ibuprofen 400mg, Glucosamine supplement'),
        (4, 4, 'Pediatric Wellness Visit', 'Routine immunization checkup', 'All vaccines administered per schedule', 'Vitamin D drops'),
        (5, 5, 'Contact Dermatitis', 'Red itchy rash on forearms', 'Avoid allergen, apply topical cream', 'Hydrocortisone cream 1%'),
        (6, 6, 'Annual Physical Exam', 'General fatigue, mild weight gain', 'Thyroid function test ordered', 'Levothyroxine 25mcg'),
        (7, 1, 'Arrhythmia Follow-up', 'Irregular heartbeat, occasional palpitations', 'Continue monitoring, ECG scheduled', 'Metoprolol 25mg twice daily'),
        (8, 2, 'Chronic Headache Review', 'Persistent headaches 3x per week', 'Trigger diary recommended', 'Propranolol 40mg daily'),
        (1, 6, 'Hypertension Management', 'BP readings consistently elevated', 'Low sodium diet, exercise plan', 'Amlodipine 5mg daily'),
        (2, 1, 'Cardiac Stress Test', 'Shortness of breath on exertion', 'Normal stress test results', 'Continue current medications'),
    ]
    
    for pt_id, doc_id, finding, complaints, care_plan, medication in clinical_notes:
        health_record = MedicalRecord(
            patient_id=pt_id,
            doctor_id=doc_id,
            diagnosis=finding,
            symptoms=complaints,
            treatment=care_plan,
            prescription=medication,
            record_date=datetime.now() - timedelta(days=5)
        )
        database.session.add(health_record)
    
    database.session.commit()
    
    all_physicians = Doctor.query.all()
    weekly_availability = [
        [(0, '08:00', '16:00', 30), (1, '08:00', '16:00', 30), (2, '08:00', '16:00', 30), (3, '08:00', '16:00', 30), (4, '08:00', '16:00', 30)],
        [(0, '09:00', '17:00', 45), (1, '09:00', '17:00', 45), (2, '09:00', '17:00', 45), (3, '09:00', '17:00', 45)],
        [(0, '10:00', '18:00', 30), (2, '10:00', '18:00', 30), (4, '10:00', '18:00', 30)],
        [(0, '09:00', '15:00', 20), (1, '09:00', '15:00', 20), (2, '09:00', '15:00', 20), (3, '09:00', '15:00', 20), (4, '09:00', '15:00', 20)],
        [(1, '11:00', '19:00', 30), (3, '11:00', '19:00', 30), (5, '11:00', '19:00', 30)],
        [(0, '08:00', '18:00', 15), (1, '08:00', '18:00', 15), (2, '08:00', '18:00', 15), (3, '08:00', '18:00', 15), (4, '08:00', '18:00', 15), (5, '08:00', '14:00', 15)],
    ]
    
    for position, physician in enumerate(all_physicians):
        if position < len(weekly_availability):
            for weekday, start_hour, end_hour, slot_mins in weekly_availability[position]:
                time_slot = DoctorSchedule(
                    doctor_id=physician.id,
                    day_of_week=weekday,
                    start_time=start_hour,
                    end_time=end_hour,
                    slot_duration=slot_mins,
                    is_active=True
                )
                database.session.add(time_slot)
    
    database.session.commit()
    print("Initial clinic data loaded successfully!")
