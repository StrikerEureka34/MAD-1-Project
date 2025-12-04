"""
Admin Routes - Dashboard, Manage Doctors, Patients, Departments
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app import database, password_hasher
from app.models import User, Doctor, Patient, Department, Appointment, MedicalRecord

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with statistics"""
    stats = {
        'total_doctors': Doctor.query.count(),
        'total_patients': Patient.query.count(),
        'total_appointments': Appointment.query.count(),
        'total_departments': Department.query.count(),
        'pending_appointments': Appointment.query.filter_by(status='Scheduled').count(),
        'completed_appointments': Appointment.query.filter_by(status='Completed').count()
    }
    
    recent_appointments = Appointment.query.order_by(Appointment.created_at.desc()).limit(5).all()
    recent_patients = Patient.query.order_by(Patient.id.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html', 
                         stats=stats, 
                         recent_appointments=recent_appointments,
                         recent_patients=recent_patients)


@admin_bp.route('/doctors')
@login_required
@admin_required
def manage_doctors():
    """List all doctors with search and filter"""
    search = request.args.get('search', '').strip()
    department_id = request.args.get('department', type=int)
    
    query = Doctor.query
    
    if department_id:
        query = query.filter_by(department_id=department_id)
    
    doctors = query.all()
    
    # Filter by search term (name or specialization)
    if search:
        search_lower = search.lower()
        doctors = [d for d in doctors if search_lower in d.user.full_name.lower() or 
                   (d.specialization and search_lower in d.specialization.lower())]
    
    departments = Department.query.all()
    return render_template('admin/doctors.html', doctors=doctors, departments=departments)


@admin_bp.route('/doctors/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_doctor():
    """Add new doctor"""
    departments = Department.query.all()
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        full_name = request.form.get('full_name', '').strip()
        department_id = request.form.get('department_id')
        specialization = request.form.get('specialization', '').strip()
        qualification = request.form.get('qualification', '').strip()
        experience = request.form.get('experience', '').strip()
        phone = request.form.get('phone', '').strip()
        fee = request.form.get('consultation_fee', 100)
        
        # Validation
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'error')
            return render_template('admin/add_doctor.html', departments=departments)
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('admin/add_doctor.html', departments=departments)
        
        # Create user
        hashed_password = password_hasher.generate_password_hash(password).decode('utf-8')
        user = User(
            username=username,
            email=email,
            password=hashed_password,
            role='doctor',
            full_name=full_name
        )
        database.session.add(user)
        database.session.flush()
        
        # Create doctor profile
        doctor = Doctor(
            user_id=user.id,
            department_id=int(department_id),
            specialization=specialization,
            qualification=qualification,
            experience=experience,
            phone=phone,
            consultation_fee=float(fee) if fee else 100.0
        )
        database.session.add(doctor)
        database.session.commit()
        
        flash(f'Doctor {full_name} added successfully!', 'success')
        return redirect(url_for('admin.manage_doctors'))
    
    return render_template('admin/add_doctor.html', departments=departments)


@admin_bp.route('/doctors/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_doctor(id):
    """Edit doctor details"""
    doctor = Doctor.query.get_or_404(id)
    departments = Department.query.all()
    
    if request.method == 'POST':
        doctor.user.full_name = request.form.get('full_name', '').strip()
        doctor.user.email = request.form.get('email', '').strip()
        doctor.department_id = int(request.form.get('department_id'))
        doctor.specialization = request.form.get('specialization', '').strip()
        doctor.qualification = request.form.get('qualification', '').strip()
        doctor.experience = request.form.get('experience', '').strip()
        doctor.phone = request.form.get('phone', '').strip()
        doctor.consultation_fee = float(request.form.get('consultation_fee', 100))
        
        database.session.commit()
        flash('Doctor updated successfully!', 'success')
        return redirect(url_for('admin.manage_doctors'))
    
    return render_template('admin/edit_doctor.html', doctor=doctor, departments=departments)


@admin_bp.route('/doctors/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_doctor(id):
    """Delete doctor"""
    doctor = Doctor.query.get_or_404(id)
    user = doctor.user
    
    database.session.delete(doctor)
    database.session.delete(user)
    database.session.commit()
    
    flash('Doctor deleted successfully!', 'success')
    return redirect(url_for('admin.manage_doctors'))


@admin_bp.route('/patients')
@login_required
@admin_required
def manage_patients():
    """List all patients with search and filter"""
    search = request.args.get('search', '').strip()
    blood_group = request.args.get('blood_group', '').strip()
    gender = request.args.get('gender', '').strip()
    
    query = Patient.query
    
    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    
    if gender:
        query = query.filter_by(gender=gender)
    
    patients = query.all()
    
    # Filter by search term (name, email, or phone)
    if search:
        search_lower = search.lower()
        patients = [p for p in patients if 
                   search_lower in p.user.full_name.lower() or 
                   search_lower in p.user.email.lower() or
                   (p.phone and search_lower in p.phone)]
    
    return render_template('admin/patients.html', patients=patients)


@admin_bp.route('/patients/view/<int:id>')
@login_required
@admin_required
def view_patient(id):
    """View patient details"""
    patient = Patient.query.get_or_404(id)
    appointments = Appointment.query.filter_by(patient_id=id).order_by(Appointment.appointment_date.desc()).all()
    records = MedicalRecord.query.filter_by(patient_id=id).order_by(MedicalRecord.record_date.desc()).all()
    return render_template('admin/view_patient.html', patient=patient, appointments=appointments, records=records)


@admin_bp.route('/patients/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_patient(id):
    """Delete patient"""
    patient = Patient.query.get_or_404(id)
    user = patient.user
    
    # Delete related records
    Appointment.query.filter_by(patient_id=id).delete()
    MedicalRecord.query.filter_by(patient_id=id).delete()
    
    database.session.delete(patient)
    database.session.delete(user)
    database.session.commit()
    
    flash('Patient deleted successfully!', 'success')
    return redirect(url_for('admin.manage_patients'))


@admin_bp.route('/departments')
@login_required
@admin_required
def manage_departments():
    """List all departments"""
    departments = Department.query.all()
    return render_template('admin/departments.html', departments=departments)


@admin_bp.route('/departments/add', methods=['POST'])
@login_required
@admin_required
def add_department():
    """Add new department"""
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    
    if Department.query.filter_by(name=name).first():
        flash('Department already exists.', 'error')
    else:
        dept = Department(name=name, description=description)
        database.session.add(dept)
        database.session.commit()
        flash(f'Department {name} added successfully!', 'success')
    
    return redirect(url_for('admin.manage_departments'))


@admin_bp.route('/departments/edit/<int:id>', methods=['POST'])
@login_required
@admin_required
def edit_department(id):
    """Edit department"""
    dept = Department.query.get_or_404(id)
    dept.name = request.form.get('name', '').strip()
    dept.description = request.form.get('description', '').strip()
    database.session.commit()
    flash('Department updated successfully!', 'success')
    return redirect(url_for('admin.manage_departments'))


@admin_bp.route('/departments/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_department(id):
    """Delete department"""
    dept = Department.query.get_or_404(id)
    
    if dept.doctors:
        flash('Cannot delete department with assigned doctors.', 'error')
    else:
        database.session.delete(dept)
        database.session.commit()
        flash('Department deleted successfully!', 'success')
    
    return redirect(url_for('admin.manage_departments'))


@admin_bp.route('/appointments')
@login_required
@admin_required
def manage_appointments():
    """View all appointments"""
    appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
    return render_template('admin/appointments.html', appointments=appointments)
