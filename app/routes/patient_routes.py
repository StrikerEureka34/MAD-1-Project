"""
Patient Routes - Dashboard, Book Appointments, View Records
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from datetime import datetime, timedelta
from app import database
from app.models import Patient, Doctor, Department, Appointment, MedicalRecord, DoctorSchedule

patient_bp = Blueprint('patient', __name__)


def patient_required(f):
    """Decorator to require patient role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'patient':
            flash('Access denied. Patient access required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def get_current_patient():
    """Get current logged in patient's profile"""
    return Patient.query.filter_by(user_id=current_user.id).first()


@patient_bp.route('/dashboard')
@login_required
@patient_required
def dashboard():
    """Patient dashboard"""
    patient = get_current_patient()
    
    if not patient:
        flash('Patient profile not found.', 'error')
        return redirect(url_for('auth.logout'))
    
    # Statistics
    stats = {
        'total_appointments': Appointment.query.filter_by(patient_id=patient.id).count(),
        'upcoming_appointments': Appointment.query.filter_by(patient_id=patient.id, status='Scheduled').filter(
            Appointment.appointment_date > datetime.now()
        ).count(),
        'completed_appointments': Appointment.query.filter_by(patient_id=patient.id, status='Completed').count(),
        'medical_records': MedicalRecord.query.filter_by(patient_id=patient.id).count()
    }
    
    # Upcoming appointments
    upcoming = Appointment.query.filter_by(patient_id=patient.id, status='Scheduled').filter(
        Appointment.appointment_date > datetime.now()
    ).order_by(Appointment.appointment_date).limit(5).all()
    
    # Recent records
    recent_records = MedicalRecord.query.filter_by(patient_id=patient.id).order_by(
        MedicalRecord.record_date.desc()
    ).limit(3).all()
    
    # Get all departments for display
    departments = Department.query.all()
    
    return render_template('patient/dashboard.html', 
                         patient=patient, 
                         stats=stats, 
                         upcoming_appointments=upcoming,
                         recent_records=recent_records,
                         departments=departments)


@patient_bp.route('/appointments')
@login_required
@patient_required
def appointments():
    """View all patient's appointments"""
    patient = get_current_patient()
    status_filter = request.args.get('status', 'all')
    
    query = Appointment.query.filter_by(patient_id=patient.id)
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    appointments = query.order_by(Appointment.appointment_date.desc()).all()
    
    return render_template('patient/appointments.html', 
                         appointments=appointments, 
                         status_filter=status_filter)


@patient_bp.route('/appointments/book', methods=['GET', 'POST'])
@login_required
@patient_required
def book_appointment():
    """Book new appointment - Multi-step booking flow"""
    patient = get_current_patient()
    departments = Department.query.all()
    
    if request.method == 'POST':
        doctor_id = request.form.get('doctor_id')
        date_str = request.form.get('appointment_date')
        time_str = request.form.get('appointment_time')
        reason = request.form.get('reason', '').strip()
        
        # Backend validation
        errors = []
        if not doctor_id:
            errors.append('Please select a doctor.')
        if not date_str:
            errors.append('Please select an appointment date.')
        if not time_str:
            errors.append('Please select an appointment time.')
        
        if errors:
            for err in errors:
                flash(err, 'error')
            return render_template('patient/book_appointment.html', departments=departments)
        
        # Combine date and time
        try:
            appointment_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
        except ValueError:
            flash('Invalid date or time format.', 'error')
            return render_template('patient/book_appointment.html', departments=departments)
        
        # Validate future date
        if appointment_datetime < datetime.now():
            flash('Please select a future date and time.', 'error')
            return render_template('patient/book_appointment.html', departments=departments)
        
        # Check for double booking
        existing = Appointment.query.filter_by(
            doctor_id=int(doctor_id),
            appointment_date=appointment_datetime,
            status='Scheduled'
        ).first()
        
        if existing:
            flash('This time slot is already booked. Please select another.', 'error')
            return render_template('patient/book_appointment.html', departments=departments)
        
        # Create appointment
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=int(doctor_id),
            appointment_date=appointment_datetime,
            reason=reason,
            status='Scheduled'
        )
        database.session.add(appointment)
        database.session.commit()
        
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('patient.appointments'))
    
    return render_template('patient/book_appointment.html', departments=departments)


@patient_bp.route('/api/departments/<int:dept_id>/doctors')
@login_required
@patient_required
def get_department_doctors(dept_id):
    """Get doctors for a specific department"""
    doctors = Doctor.query.filter_by(department_id=dept_id).all()
    return jsonify([{
        'id': d.id,
        'name': d.user.full_name,
        'specialization': d.specialization,
        'qualification': d.qualification,
        'experience': d.experience,
        'fee': d.consultation_fee,
        'available_days': d.available_days
    } for d in doctors])


@patient_bp.route('/api/doctors/<int:doctor_id>/details')
@login_required
@patient_required
def get_doctor_details(doctor_id):
    """Get detailed doctor information"""
    doctor = Doctor.query.get_or_404(doctor_id)
    schedules = DoctorSchedule.query.filter_by(doctor_id=doctor_id, is_active=True).all()
    
    return jsonify({
        'id': doctor.id,
        'name': doctor.user.full_name,
        'department': doctor.department.name,
        'specialization': doctor.specialization,
        'qualification': doctor.qualification,
        'experience': doctor.experience,
        'phone': doctor.phone,
        'fee': doctor.consultation_fee,
        'schedules': [s.to_dict() for s in schedules]
    })


@patient_bp.route('/api/doctors/<int:doctor_id>/slots')
@login_required
@patient_required
def get_doctor_slots(doctor_id):
    """Get available time slots for a doctor on a specific date"""
    date_str = request.args.get('date')
    if not date_str:
        return jsonify({'error': 'Date required'}), 400
    
    try:
        selected_date = datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        return jsonify({'error': 'Invalid date format'}), 400
    
    # Get day of week (0=Monday)
    day_of_week = selected_date.weekday()
    
    # Get doctor's schedule for this day
    schedule = DoctorSchedule.query.filter_by(
        doctor_id=doctor_id,
        day_of_week=day_of_week,
        is_active=True
    ).first()
    
    if not schedule:
        return jsonify({'slots': [], 'message': 'Doctor not available on this day'})
    
    # Generate time slots
    slots = []
    start = datetime.strptime(schedule.start_time, '%H:%M')
    end = datetime.strptime(schedule.end_time, '%H:%M')
    slot_duration = timedelta(minutes=schedule.slot_duration)
    
    current_slot = start
    while current_slot < end:
        slot_time = current_slot.strftime('%H:%M')
        slot_datetime = datetime.combine(selected_date.date(), current_slot.time())
        
        # Check if slot is already booked
        booked = Appointment.query.filter_by(
            doctor_id=doctor_id,
            appointment_date=slot_datetime,
            status='Scheduled'
        ).first()
        
        # Check if slot is in the past
        is_past = slot_datetime < datetime.now()
        
        slots.append({
            'time': slot_time,
            'display_time': current_slot.strftime('%I:%M %p'),
            'available': not booked and not is_past,
            'status': 'past' if is_past else ('booked' if booked else 'available')
        })
        
        current_slot += slot_duration
    
    return jsonify({'slots': slots})


@patient_bp.route('/appointments/<int:id>/cancel', methods=['POST'])
@login_required
@patient_required
def cancel_appointment(id):
    """Cancel appointment"""
    patient = get_current_patient()
    appointment = Appointment.query.filter_by(id=id, patient_id=patient.id).first_or_404()
    
    if appointment.status == 'Completed':
        flash('Cannot cancel a completed appointment.', 'error')
    else:
        appointment.status = 'Cancelled'
        database.session.commit()
        flash('Appointment cancelled successfully.', 'info')
    
    return redirect(url_for('patient.appointments'))


@patient_bp.route('/doctors')
@login_required
@patient_required
def view_doctors():
    """View all doctors"""
    department_id = request.args.get('department', type=int)
    departments = Department.query.all()
    
    if department_id:
        doctors = Doctor.query.filter_by(department_id=department_id).all()
    else:
        doctors = Doctor.query.all()
    
    return render_template('patient/doctors.html', 
                         doctors=doctors, 
                         departments=departments,
                         selected_department=department_id)


@patient_bp.route('/records')
@login_required
@patient_required
def medical_records():
    """View patient's medical records"""
    patient = get_current_patient()
    records = MedicalRecord.query.filter_by(patient_id=patient.id).order_by(
        MedicalRecord.record_date.desc()
    ).all()
    
    return render_template('patient/records.html', records=records)


@patient_bp.route('/records/<int:id>')
@login_required
@patient_required
def view_record(id):
    """View single medical record"""
    patient = get_current_patient()
    record = MedicalRecord.query.filter_by(id=id, patient_id=patient.id).first_or_404()
    
    return render_template('patient/view_record.html', record=record)


@patient_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@patient_required
def profile():
    """View and update patient profile"""
    patient = get_current_patient()
    
    if request.method == 'POST':
        patient.user.full_name = request.form.get('full_name', '').strip()
        patient.date_of_birth = request.form.get('dob', '')
        patient.gender = request.form.get('gender', '')
        patient.blood_group = request.form.get('blood_group', '')
        patient.phone = request.form.get('phone', '').strip()
        patient.address = request.form.get('address', '').strip()
        patient.emergency_contact = request.form.get('emergency_contact', '').strip()
        
        database.session.commit()
        flash('Profile updated successfully!', 'success')
    
    return render_template('patient/profile.html', patient=patient)
