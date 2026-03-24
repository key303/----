from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, Appointment, User, Consultation, HealthRecord
from datetime import datetime

bp = Blueprint('doctor', __name__, url_prefix='/doctor')

@bp.route('/home')
@login_required
def home():
    """医生主页"""
    if current_user.role != 'doctor':
        return "权限不足", 403
    appts = Appointment.query.filter_by(doctor_id=current_user.id).all()
    return render_template('doctor_home.html', appts=appts)

@bp.route('/appointment/<int:appt_id>', methods=['GET', 'POST'])
@login_required
def handle_appointment(appt_id):
    """处理预约"""
    if current_user.role != 'doctor':
        return "权限不足", 403
    
    appt = Appointment.query.get_or_404(appt_id)
    
    if appt.doctor_id != current_user.id:
        return "权限不足", 403
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'confirm':
            appt.status = 'confirmed'
            flash('预约已确认')
        elif action == 'complete':
            appt.status = 'completed'
            appt.diagnosis = request.form.get('diagnosis', '')
            appt.prescription = request.form.get('prescription', '')
            appt.notes = request.form.get('notes', '')
            
            # 创建健康记录
            record = HealthRecord(
                student_id=appt.student_id,
                doctor_id=current_user.id,
                record_type='consultation',
                description=appt.symptoms,
                diagnosis=appt.diagnosis,
                treatment=appt.prescription
            )
            db.session.add(record)
            flash('就诊已完成')
        elif action == 'cancel':
            appt.status = 'cancelled'
            flash('预约已取消')
        
        db.session.commit()
        return redirect(url_for('doctor.home'))
    
    return render_template('doctor_appointment.html', appt=appt)

@bp.route('/consultations')
@login_required
def consultations():
    """查看咨询列表"""
    if current_user.role != 'doctor':
        return "权限不足", 403
    
    consultations = Consultation.query.filter_by(status='pending').all()
    return render_template('doctor_consultations.html', consultations=consultations)

@bp.route('/consultation/<int:consultation_id>', methods=['GET', 'POST'])
@login_required
def reply_consultation(consultation_id):
    """回复咨询"""
    if current_user.role != 'doctor':
        return "权限不足", 403
    
    consultation = Consultation.query.get_or_404(consultation_id)
    
    if request.method == 'POST':
        answer = request.form.get('answer', '')
        
        if not answer:
            flash('请输入回复内容')
            return redirect(url_for('doctor.reply_consultation', consultation_id=consultation_id))
        
        consultation.answer = answer
        consultation.doctor_id = current_user.id
        consultation.status = 'answered'
        consultation.updated_at = datetime.now()
        
        db.session.commit()
        flash('回复已发送')
        return redirect(url_for('doctor.consultations'))
    
    return render_template('doctor_reply_consultation.html', consultation=consultation)