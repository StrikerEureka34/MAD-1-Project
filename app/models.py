from datetime import datetime
from flask_login import UserMixin
from app import database


class User(database.Model, UserMixin):
    __tablename__ = 'users'

    id = database.Column(database.Integer, primary_key=True)
    username = database.Column(database.String(50), unique=True, nullable=False)
    email = database.Column(database.String(120), unique=True, nullable=False)
    password = database.Column(database.String(255), nullable=False)
    role = database.Column(database.String(20), nullable=False)
    full_name = database.Column(database.String(100), nullable=False)
    created_at = database.Column(database.DateTime, default=datetime.utcnow)
    is_active = database.Column(database.Boolean, default=True)

    doctor_profile = database.relationship('Doctor', backref='user', uselist=False, lazy=True)
    patient_profile = database.relationship('Patient', backref='user', uselist=False, lazy=True)

    def __repr__(self):
        return f'<User {self.username}>'


class Department(database.Model):
    __tablename__ = 'departments'

    id = database.Column(database.Integer, primary_key=True)
    name = database.Column(database.String(100), unique=True, nullable=False)
    description = database.Column(database.Text)
    created_at = database.Column(database.DateTime, default=datetime.utcnow)

    doctors = database.relationship('Doctor', backref='department', lazy=True)

    def __repr__(self):
        return f'<Department {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'doctor_count': len(self.doctors)
        }


class Doctor(database.Model):
    __tablename__ = 'doctors'

    id = database.Column(database.Integer, primary_key=True)
    user_id = database.Column(database.Integer, database.ForeignKey('users.id'), nullable=False)
    department_id = database.Column(database.Integer, database.ForeignKey('departments.id'), nullable=False)
    specialization = database.Column(database.String(100))
    qualification = database.Column(database.String(200))
    experience = database.Column(database.String(50))
    phone = database.Column(database.String(20))
    available_days = database.Column(database.String(100), default='Mon,Tue,Wed,Thu,Fri')
    consultation_fee = database.Column(database.Float, default=100.0)

    appointments = database.relationship('Appointment', backref='doctor', lazy=True)
    medical_records = database.relationship('MedicalRecord', backref='doctor', lazy=True)

    def __repr__(self):
        return f'<Doctor {self.user.full_name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.user.full_name,
            'email': self.user.email,
            'department': self.department.name,
            'specialization': self.specialization,
            'qualification': self.qualification,
            'experience': self.experience,
            'phone': self.phone,
            'fee': self.consultation_fee
        }


class Patient(database.Model):
    __tablename__ = 'patients'

    id = database.Column(database.Integer, primary_key=True)
    user_id = database.Column(database.Integer, database.ForeignKey('users.id'), nullable=False)
    date_of_birth = database.Column(database.String(20))
    gender = database.Column(database.String(10))
    blood_group = database.Column(database.String(5))
    address = database.Column(database.Text)
    phone = database.Column(database.String(20))
    emergency_contact = database.Column(database.String(20))

    appointments = database.relationship('Appointment', backref='patient', lazy=True)
    medical_records = database.relationship('MedicalRecord', backref='patient', lazy=True)

    def __repr__(self):
        return f'<Patient {self.user.full_name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.user.full_name,
            'email': self.user.email,
            'dob': self.date_of_birth,
            'gender': self.gender,
            'blood_group': self.blood_group,
            'phone': self.phone,
            'address': self.address
        }


class Appointment(database.Model):
    __tablename__ = 'appointments'

    id = database.Column(database.Integer, primary_key=True)
    patient_id = database.Column(database.Integer, database.ForeignKey('patients.id'), nullable=False)
    doctor_id = database.Column(database.Integer, database.ForeignKey('doctors.id'), nullable=False)
    appointment_date = database.Column(database.DateTime, nullable=False)
    status = database.Column(database.String(20), default='Scheduled')
    reason = database.Column(database.Text)
    notes = database.Column(database.Text)
    created_at = database.Column(database.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Appointment {self.id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'patient_name': self.patient.user.full_name,
            'doctor_name': self.doctor.user.full_name,
            'department': self.doctor.department.name,
            'date': self.appointment_date.strftime('%Y-%m-%d %H:%M'),
            'status': self.status,
            'reason': self.reason
        }


class MedicalRecord(database.Model):
    __tablename__ = 'medical_records'

    id = database.Column(database.Integer, primary_key=True)
    patient_id = database.Column(database.Integer, database.ForeignKey('patients.id'), nullable=False)
    doctor_id = database.Column(database.Integer, database.ForeignKey('doctors.id'), nullable=False)
    record_date = database.Column(database.DateTime, default=datetime.utcnow)
    diagnosis = database.Column(database.String(200))
    symptoms = database.Column(database.Text)
    treatment = database.Column(database.Text)
    prescription = database.Column(database.Text)
    notes = database.Column(database.Text)

    def __repr__(self):
        return f'<MedicalRecord {self.id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'patient_name': self.patient.user.full_name,
            'doctor_name': self.doctor.user.full_name,
            'date': self.record_date.strftime('%Y-%m-%d'),
            'diagnosis': self.diagnosis,
            'symptoms': self.symptoms,
            'treatment': self.treatment,
            'prescription': self.prescription
        }


class DoctorSchedule(database.Model):
    __tablename__ = 'doctor_schedules'

    id = database.Column(database.Integer, primary_key=True)
    doctor_id = database.Column(database.Integer, database.ForeignKey('doctors.id'), nullable=False)
    day_of_week = database.Column(database.Integer, nullable=False)
    start_time = database.Column(database.String(5), nullable=False)
    end_time = database.Column(database.String(5), nullable=False)
    slot_duration = database.Column(database.Integer, default=30)
    is_active = database.Column(database.Boolean, default=True)

    doctor = database.relationship('Doctor', backref=database.backref('schedules', lazy='dynamic'))

    def to_dict(self):
        weekday_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        return {
            'id': self.id,
            'doctor_id': self.doctor_id,
            'day_of_week': self.day_of_week,
            'day_name': weekday_names[self.day_of_week],
            'start_time': self.start_time,
            'end_time': self.end_time,
            'slot_duration': self.slot_duration,
            'is_active': self.is_active
        }
