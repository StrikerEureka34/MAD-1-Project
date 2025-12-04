"""
API Routes - RESTful API for Hospital Management System
Supports GET, POST, PUT, DELETE operations
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import database
from app.models import Department, Doctor, Patient, Appointment, MedicalRecord

api_bp = Blueprint('api', __name__)


# ============ DEPARTMENT API ============

@api_bp.route('/departments', methods=['GET'])
def get_departments():
    """Get all departments"""
    departments = Department.query.all()
    return jsonify({
        'success': True,
        'data': [dept.to_dict() for dept in departments]
    })


@api_bp.route('/departments/<int:id>', methods=['GET'])
def get_department(id):
    """Get single department"""
    dept = Department.query.get_or_404(id)
    return jsonify({
        'success': True,
        'data': dept.to_dict()
    })


@api_bp.route('/departments', methods=['POST'])
@login_required
def create_department():
    """Create new department (Admin only)"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    dept = Department(
        name=data.get('name'),
        description=data.get('description', '')
    )
    database.session.add(dept)
    database.session.commit()
    
    return jsonify({
        'success': True,
        'data': dept.to_dict(),
        'message': 'Department created successfully'
    }), 201


@api_bp.route('/departments/<int:id>', methods=['PUT'])
@login_required
def update_department(id):
    """Update department (Admin only)"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    dept = Department.query.get_or_404(id)
    data = request.get_json()
    
    dept.name = data.get('name', dept.name)
    dept.description = data.get('description', dept.description)
    database.session.commit()
    
    return jsonify({
        'success': True,
        'data': dept.to_dict(),
        'message': 'Department updated successfully'
    })


@api_bp.route('/departments/<int:id>', methods=['DELETE'])
@login_required
def delete_department(id):
    """Delete department (Admin only)"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    dept = Department.query.get_or_404(id)
    
    if dept.doctors:
        return jsonify({
            'success': False,
            'error': 'Cannot delete department with assigned doctors'
        }), 400
    
    database.session.delete(dept)
    database.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Department deleted successfully'
    })


# ============ DOCTOR API ============

@api_bp.route('/doctors', methods=['GET'])
def get_doctors():
    """Get all doctors, optionally filtered by department"""
    dept_id = request.args.get('department_id', type=int)
    
    if dept_id:
        doctors = Doctor.query.filter_by(department_id=dept_id).all()
    else:
        doctors = Doctor.query.all()
    
    return jsonify({
        'success': True,
        'data': [doc.to_dict() for doc in doctors]
    })


@api_bp.route('/doctors/<int:id>', methods=['GET'])
def get_doctor(id):
    """Get single doctor"""
    doctor = Doctor.query.get_or_404(id)
    return jsonify({
        'success': True,
        'data': doctor.to_dict()
    })


# ============ PATIENT API ============

@api_bp.route('/patients', methods=['GET'])
@login_required
def get_patients():
    """Get all patients (Admin/Doctor only)"""
    if current_user.role not in ['admin', 'doctor']:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    patients = Patient.query.all()
    return jsonify({
        'success': True,
        'data': [p.to_dict() for p in patients]
    })


@api_bp.route('/patients/<int:id>', methods=['GET'])
@login_required
def get_patient(id):
    """Get single patient"""
    patient = Patient.query.get_or_404(id)
    
    # Patients can only view their own profile
    if current_user.role == 'patient':
        current_patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not current_patient or current_patient.id != id:
            return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    return jsonify({
        'success': True,
        'data': patient.to_dict()
    })


# ============ APPOINTMENT API ============

@api_bp.route('/appointments', methods=['GET'])
@login_required
def get_appointments():
    """Get appointments based on user role"""
    if current_user.role == 'admin':
        appointments = Appointment.query.all()
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        appointments = Appointment.query.filter_by(doctor_id=doctor.id).all() if doctor else []
    else:
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        appointments = Appointment.query.filter_by(patient_id=patient.id).all() if patient else []
    
    return jsonify({
        'success': True,
        'data': [appt.to_dict() for appt in appointments]
    })


@api_bp.route('/appointments', methods=['POST'])
@login_required
def create_appointment():
    """Create new appointment"""
    data = request.get_json()
    
    # Get patient
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient:
            return jsonify({'success': False, 'error': 'Patient profile not found'}), 400
        patient_id = patient.id
    else:
        patient_id = data.get('patient_id')
    
    from datetime import datetime
    try:
        appt_date = datetime.strptime(data.get('appointment_date'), '%Y-%m-%d %H:%M')
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': 'Invalid date format'}), 400
    
    appointment = Appointment(
        patient_id=patient_id,
        doctor_id=data.get('doctor_id'),
        appointment_date=appt_date,
        reason=data.get('reason', ''),
        status='Scheduled'
    )
    database.session.add(appointment)
    database.session.commit()
    
    return jsonify({
        'success': True,
        'data': appointment.to_dict(),
        'message': 'Appointment created successfully'
    }), 201


@api_bp.route('/appointments/<int:id>', methods=['PUT'])
@login_required
def update_appointment(id):
    """Update appointment status"""
    appointment = Appointment.query.get_or_404(id)
    data = request.get_json()
    
    appointment.status = data.get('status', appointment.status)
    appointment.notes = data.get('notes', appointment.notes)
    database.session.commit()
    
    return jsonify({
        'success': True,
        'data': appointment.to_dict(),
        'message': 'Appointment updated successfully'
    })


@api_bp.route('/appointments/<int:id>', methods=['DELETE'])
@login_required
def delete_appointment(id):
    """Delete/Cancel appointment"""
    appointment = Appointment.query.get_or_404(id)
    
    appointment.status = 'Cancelled'
    database.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Appointment cancelled successfully'
    })


# ============ MEDICAL RECORDS API ============

@api_bp.route('/records', methods=['GET'])
@login_required
def get_records():
    """Get medical records based on user role"""
    if current_user.role == 'admin':
        records = MedicalRecord.query.all()
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        records = MedicalRecord.query.filter_by(doctor_id=doctor.id).all() if doctor else []
    else:
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        records = MedicalRecord.query.filter_by(patient_id=patient.id).all() if patient else []
    
    return jsonify({
        'success': True,
        'data': [r.to_dict() for r in records]
    })


@api_bp.route('/records', methods=['POST'])
@login_required
def create_record():
    """Create new medical record (Doctor only)"""
    if current_user.role != 'doctor':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return jsonify({'success': False, 'error': 'Doctor profile not found'}), 400
    
    data = request.get_json()
    
    record = MedicalRecord(
        patient_id=data.get('patient_id'),
        doctor_id=doctor.id,
        diagnosis=data.get('diagnosis', ''),
        symptoms=data.get('symptoms', ''),
        treatment=data.get('treatment', ''),
        prescription=data.get('prescription', ''),
        notes=data.get('notes', '')
    )
    database.session.add(record)
    database.session.commit()
    
    return jsonify({
        'success': True,
        'data': record.to_dict(),
        'message': 'Medical record created successfully'
    }), 201


@api_bp.route('/records/<int:id>', methods=['PUT'])
@login_required
def update_record(id):
    """Update medical record (Doctor only)"""
    if current_user.role != 'doctor':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    record = MedicalRecord.query.filter_by(id=id, doctor_id=doctor.id).first_or_404()
    
    data = request.get_json()
    record.diagnosis = data.get('diagnosis', record.diagnosis)
    record.symptoms = data.get('symptoms', record.symptoms)
    record.treatment = data.get('treatment', record.treatment)
    record.prescription = data.get('prescription', record.prescription)
    record.notes = data.get('notes', record.notes)
    
    database.session.commit()
    
    return jsonify({
        'success': True,
        'data': record.to_dict(),
        'message': 'Medical record updated successfully'
    })


@api_bp.route('/records/<int:id>', methods=['DELETE'])
@login_required
def delete_record(id):
    """Delete medical record (Admin/Doctor only)"""
    if current_user.role not in ['admin', 'doctor']:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    record = MedicalRecord.query.get_or_404(id)
    database.session.delete(record)
    database.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Medical record deleted successfully'
    })


# ============ STATISTICS API ============

@api_bp.route('/stats', methods=['GET'])
@login_required
def get_stats():
    """Get system statistics (Admin only)"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    stats = {
        'total_departments': Department.query.count(),
        'total_doctors': Doctor.query.count(),
        'total_patients': Patient.query.count(),
        'total_appointments': Appointment.query.count(),
        'scheduled_appointments': Appointment.query.filter_by(status='Scheduled').count(),
        'completed_appointments': Appointment.query.filter_by(status='Completed').count(),
        'cancelled_appointments': Appointment.query.filter_by(status='Cancelled').count(),
        'total_records': MedicalRecord.query.count()
    }
    
    return jsonify({
        'success': True,
        'data': stats
    })
