from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, Appointment, HealthRecord, User, AiDiagLog, HealthProfile, Consultation
from datetime import datetime

bp = Blueprint('student', __name__, url_prefix='/student')

@bp.route('/home')
@login_required
def home():
    """学生主页"""
    return render_template('student_home.html', user=current_user)

@bp.route('/appointment', methods=['GET', 'POST'])
@login_required
def appointment():
    """预约挂号页面"""
    doctors = User.query.filter_by(role='doctor').all()
    if request.method == 'POST':
        doctor_id = request.form['doctor_id']
        date = request.form['date']
        symptoms = request.form.get('symptoms', '')
        
        appt = Appointment(
            student_id=current_user.id,
            doctor_id=doctor_id,
            date=datetime.strptime(date, '%Y-%m-%d'),
            symptoms=symptoms
        )
        db.session.add(appt)
        db.session.commit()
        flash('预约成功，等待医生确认')
        return redirect(url_for('student.home'))
    return render_template('appointment.html', doctors=doctors)

@bp.route('/history')
@login_required
def history():
    """历史记录页面"""
    records = HealthRecord.query.filter_by(student_id=current_user.id).all()
    appts = Appointment.query.filter_by(student_id=current_user.id).all()
    ais = AiDiagLog.query.filter_by(student_id=current_user.id).all()
    return render_template('history.html', records=records, appts=appts, ais=ais)

@bp.route('/health_profile', methods=['GET', 'POST'])
@login_required
def health_profile():
    """健康档案管理页面"""
    profile = HealthProfile.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        if profile:
            # 更新现有档案
            profile.blood_type = request.form.get('blood_type', profile.blood_type)
            profile.height = float(request.form.get('height', profile.height or 0))
            profile.weight = float(request.form.get('weight', profile.weight or 0))
            profile.allergies = request.form.get('allergies', profile.allergies)
            profile.medical_history = request.form.get('medical_history', profile.medical_history)
            profile.family_history = request.form.get('family_history', profile.family_history)
            profile.medications = request.form.get('medications', profile.medications)
        else:
            # 创建新档案
            profile = HealthProfile(
                user_id=current_user.id,
                blood_type=request.form.get('blood_type', ''),
                height=float(request.form.get('height', 0)),
                weight=float(request.form.get('weight', 0)),
                allergies=request.form.get('allergies', ''),
                medical_history=request.form.get('medical_history', ''),
                family_history=request.form.get('family_history', ''),
                medications=request.form.get('medications', '')
            )
            db.session.add(profile)
        
        db.session.commit()
        flash('健康档案已更新')
        return redirect(url_for('student.health_profile'))
    
    return render_template('health_profile.html', profile=profile)

@bp.route('/consultation', methods=['GET', 'POST'])
@login_required
def consultation():
    """在线咨询页面"""
    if request.method == 'POST':
        question = request.form.get('question', '')
        
        if not question:
            flash('请输入您的问题')
            return redirect(url_for('student.consultation'))
        
        # 创建咨询记录
        consultation = Consultation(
            student_id=current_user.id,
            question=question,
            status='pending'
        )
        db.session.add(consultation)
        db.session.commit()
        
        flash('咨询已提交，医生将尽快回复')
        return redirect(url_for('student.consultation_history'))
    
    return render_template('consultation.html')

@bp.route('/consultation/history')
@login_required
def consultation_history():
    """咨询历史页面"""
    consultations = Consultation.query.filter_by(student_id=current_user.id).order_by(Consultation.created_at.desc()).all()
    return render_template('consultation_history.html', consultations=consultations)