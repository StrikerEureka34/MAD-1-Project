"""
Doctor Routes - Dashboard, Appointments, Patient Records
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from datetime import datetime, timedelta
from app import database
from app.models import Doctor, Patient, Appointment, MedicalRecord, DoctorSchedule

doctor_bp = Blueprint('doctor', __name__)


def doctor_required(f):
    """Decorator to require doctor role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'doctor':
            flash('Access denied. Doctor privileges required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def get_current_doctor():
    """Get current logged in doctor's profile"""
    return Doctor.query.filter_by(user_id=current_user.id).first()


@doctor_bp.route('/dashboard')
@login_required
@doctor_required
def dashboard():
    """Doctor dashboard"""
    doctor = get_current_doctor()
    
    if not doctor:
        flash('Doctor profile not found.', 'error')
        return redirect(url_for('auth.logout'))
    
    today = datetime.now().date()
    
    # Statistics
    stats = {
        'total_appointments': Appointment.query.filter_by(doctor_id=doctor.id).count(),
        'today_appointments': Appointment.query.filter_by(doctor_id=doctor.id).filter(
            database.func.date(Appointment.appointment_date) == today
        ).count(),
        'pending_appointments': Appointment.query.filter_by(doctor_id=doctor.id, status='Scheduled').count(),
        'total_patients': database.session.query(Appointment.patient_id).filter_by(doctor_id=doctor.id).distinct().count()
    }
    
    # Today's appointments
    todays_appointments = Appointment.query.filter_by(doctor_id=doctor.id).filter(
        database.func.date(Appointment.appointment_date) == today
    ).order_by(Appointment.appointment_date).all()
    
    # Upcoming appointments
    upcoming = Appointment.query.filter_by(doctor_id=doctor.id, status='Scheduled').filter(
        Appointment.appointment_date > datetime.now()
    ).order_by(Appointment.appointment_date).limit(5).all()
    
    return render_template('doctor/dashboard.html', 
                         doctor=doctor, 
                         stats=stats, 
                         todays_appointments=todays_appointments,
                         upcoming_appointments=upcoming)


@doctor_bp.route('/appointments')
@login_required
@doctor_required
def appointments():
    """View all doctor's appointments"""
    doctor = get_current_doctor()
    status_filter = request.args.get('status', 'all')
    
    query = Appointment.query.filter_by(doctor_id=doctor.id)
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    appointments = query.order_by(Appointment.appointment_date.desc()).all()
    
    return render_template('doctor/appointments.html', 
                         appointments=appointments, 
                         status_filter=status_filter)


@doctor_bp.route('/appointments/<int:id>/complete', methods=['GET', 'POST'])
@login_required
@doctor_required
def complete_appointment(id):
    """Mark appointment as completed"""
    doctor = get_current_doctor()
    appointment = Appointment.query.filter_by(id=id, doctor_id=doctor.id).first_or_404()
    
    appointment.status = 'Completed'
    if request.method == 'POST':
        appointment.notes = request.form.get('notes', '')
    database.session.commit()
    
    flash('Appointment marked as completed.', 'success')
    return redirect(request.referrer or url_for('doctor.appointments'))


@doctor_bp.route('/appointments/<int:id>/cancel', methods=['GET', 'POST'])
@login_required
@doctor_required
def cancel_appointment(id):
    """Cancel appointment"""
    doctor = get_current_doctor()
    appointment = Appointment.query.filter_by(id=id, doctor_id=doctor.id).first_or_404()
    
    appointment.status = 'Cancelled'
    database.session.commit()
    
    flash('Appointment cancelled.', 'info')
    return redirect(request.referrer or url_for('doctor.appointments'))


@doctor_bp.route('/patients')
@login_required
@doctor_required
def my_patients():
    """View all patients who have appointments with this doctor"""
    doctor = get_current_doctor()
    
    # Get unique patients
    patient_ids = database.session.query(Appointment.patient_id).filter_by(doctor_id=doctor.id).distinct().all()
    patient_ids = [p[0] for p in patient_ids]
    patients = Patient.query.filter(Patient.id.in_(patient_ids)).all()
    
    return render_template('doctor/patients.html', patients=patients)


@doctor_bp.route('/patients/<int:id>')
@login_required
@doctor_required
def view_patient(id):
    """View patient details and history"""
    doctor = get_current_doctor()
    patient = Patient.query.get_or_404(id)
    
    # Get appointments with this doctor
    appointments = Appointment.query.filter_by(
        doctor_id=doctor.id, 
        patient_id=id
    ).order_by(Appointment.appointment_date.desc()).all()
    
    # Get medical records by this doctor
    records = MedicalRecord.query.filter_by(
        doctor_id=doctor.id,
        patient_id=id
    ).order_by(MedicalRecord.record_date.desc()).all()
    
    return render_template('doctor/view_patient.html', 
                         patient=patient, 
                         appointments=appointments, 
                         records=records)


@doctor_bp.route('/records')
@login_required
@doctor_required
def medical_records():
    """View all medical records created by this doctor"""
    doctor = get_current_doctor()
    records = MedicalRecord.query.filter_by(doctor_id=doctor.id).order_by(MedicalRecord.record_date.desc()).all()
    return render_template('doctor/records.html', records=records)


@doctor_bp.route('/records/add', methods=['GET', 'POST'])
@login_required
@doctor_required
def add_record():
    """Add new medical record"""
    doctor = get_current_doctor()
    
    # Get patients who have appointments with this doctor
    patient_ids = database.session.query(Appointment.patient_id).filter_by(doctor_id=doctor.id).distinct().all()
    patient_ids = [p[0] for p in patient_ids]
    patients = Patient.query.filter(Patient.id.in_(patient_ids)).all()
    
    if request.method == 'POST':
        patient_id = request.form.get('patient_id')
        diagnosis = request.form.get('diagnosis', '').strip()
        symptoms = request.form.get('symptoms', '').strip()
        treatment = request.form.get('treatment', '').strip()
        prescription = request.form.get('prescription', '').strip()
        notes = request.form.get('notes', '').strip()
        
        record = MedicalRecord(
            patient_id=int(patient_id),
            doctor_id=doctor.id,
            diagnosis=diagnosis,
            symptoms=symptoms,
            treatment=treatment,
            prescription=prescription,
            notes=notes,
            record_date=datetime.now()
        )
        database.session.add(record)
        database.session.commit()
        
        flash('Medical record added successfully!', 'success')
        return redirect(url_for('doctor.medical_records'))
    
    return render_template('doctor/add_record.html', patients=patients)


@doctor_bp.route('/records/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@doctor_required
def edit_record(id):
    """Edit medical record"""
    doctor = get_current_doctor()
    record = MedicalRecord.query.filter_by(id=id, doctor_id=doctor.id).first_or_404()
    
    if request.method == 'POST':
        record.diagnosis = request.form.get('diagnosis', '').strip()
        record.symptoms = request.form.get('symptoms', '').strip()
        record.treatment = request.form.get('treatment', '').strip()
        record.prescription = request.form.get('prescription', '').strip()
        record.notes = request.form.get('notes', '').strip()
        
        database.session.commit()
        flash('Medical record updated successfully!', 'success')
        return redirect(url_for('doctor.medical_records'))
    
    return render_template('doctor/edit_record.html', record=record)


@doctor_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@doctor_required
def profile():
    """View and update doctor profile"""
    doctor = get_current_doctor()
    
    if request.method == 'POST':
        doctor.phone = request.form.get('phone', '').strip()
        doctor.specialization = request.form.get('specialization', '').strip()
        doctor.qualification = request.form.get('qualification', '').strip()
        doctor.experience = request.form.get('experience', '').strip()
        doctor.available_days = request.form.get('available_days', '').strip()
        doctor.consultation_fee = float(request.form.get('consultation_fee', 100))
        
        database.session.commit()
        flash('Profile updated successfully!', 'success')
    
    return render_template('doctor/profile.html', doctor=doctor)


@doctor_bp.route('/schedule', methods=['GET', 'POST'])
@login_required
@doctor_required
def schedule():
    """Manage doctor's availability schedule for next 7 days"""
    doctor = get_current_doctor()
    
    if request.method == 'POST':
        # Clear existing schedules
        DoctorSchedule.query.filter_by(doctor_id=doctor.id).delete()
        
        # Add new schedules for each day
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        day_mapping = {'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3, 'friday': 4, 'saturday': 5, 'sunday': 6}
        
        for day in days:
            is_available = request.form.get(f'{day}_available') == 'on'
            if is_available:
                start_time = request.form.get(f'{day}_start', '09:00')
                end_time = request.form.get(f'{day}_end', '17:00')
                slot_duration = int(request.form.get(f'{day}_duration', 30))
                
                schedule = DoctorSchedule(
                    doctor_id=doctor.id,
                    day_of_week=day_mapping[day],
                    start_time=start_time,
                    end_time=end_time,
                    slot_duration=slot_duration,
                    is_active=True
                )
                database.session.add(schedule)
        
        database.session.commit()
        flash('Schedule updated successfully!', 'success')
        return redirect(url_for('doctor.schedule'))
    
    # Get current schedules
    schedules = DoctorSchedule.query.filter_by(doctor_id=doctor.id, is_active=True).all()
    schedule_dict = {s.day_of_week: s for s in schedules}
    
    # Generate next 7 days for availability view
    next_7_days = []
    today = datetime.now().date()
    for i in range(7):
        day = today + timedelta(days=i)
        day_name = day.strftime('%A')
        day_of_week = day.weekday()
        schedule_for_day = schedule_dict.get(day_of_week)
        next_7_days.append({
            'date': day,
            'day_name': day_name,
            'day_of_week': day_of_week,
            'schedule': schedule_for_day
        })
    
    return render_template('doctor/schedule.html', 
                         doctor=doctor, 
                         schedules=schedule_dict,
                         next_7_days=next_7_days)
