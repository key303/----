from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """用户表：存储学生、医生和管理员信息"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # student, doctor, admin
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.now)
    is_active = db.Column(db.Boolean, default=True)
    
    # 关系
    health_profile = db.relationship('HealthProfile', backref='user', lazy=True, uselist=False)
    appointments_as_student = db.relationship('Appointment', foreign_keys='Appointment.student_id', backref='student', lazy=True)
    appointments_as_doctor = db.relationship('Appointment', foreign_keys='Appointment.doctor_id', backref='doctor', lazy=True)

class HealthProfile(db.Model):
    """健康档案表：存储学生的健康信息"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # 基本信息
    blood_type = db.Column(db.String(10))
    height = db.Column(db.Float)
    weight = db.Column(db.Float)
    allergies = db.Column(db.Text)  # 过敏史
    medical_history = db.Column(db.Text)  # 既往病史
    family_history = db.Column(db.Text)  # 家族病史
    medications = db.Column(db.Text)  # 当前用药
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

class Appointment(db.Model):
    """预约表：存储预约信息"""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, completed, cancelled
    symptoms = db.Column(db.Text)  # 症状描述
    diagnosis = db.Column(db.Text)  # 诊断结果
    prescription = db.Column(db.Text)  # 处方
    notes = db.Column(db.Text)  # 备注
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

class HealthRecord(db.Model):
    """健康记录表：存储就诊记录"""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    record_type = db.Column(db.String(20))  # consultation, checkup, emergency
    description = db.Column(db.Text)
    diagnosis = db.Column(db.Text)
    treatment = db.Column(db.Text)
    date = db.Column(db.DateTime, default=datetime.now)
    
    created_at = db.Column(db.DateTime, default=datetime.now)

class AiDiagLog(db.Model):
    """AI诊断日志表：存储AI诊断记录"""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    symptoms = db.Column(db.Text)  # 症状描述
    ai_analysis = db.Column(db.Text)  # AI分析结果
    risk_level = db.Column(db.String(20))  # risk_level: high, medium, low
    suggestions = db.Column(db.Text)  # 建议
    model_used = db.Column(db.String(50))  # 使用的模型
    date = db.Column(db.DateTime, default=datetime.now)

class DiseaseKnowledge(db.Model):
    """疾病知识库表：存储疾病知识"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))  # 呼吸系统、消化系统等
    description = db.Column(db.Text)
    symptoms = db.Column(db.Text)
    causes = db.Column(db.Text)
    prevention = db.Column(db.Text)
    treatment = db.Column(db.Text)
    emergency_care = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

class Consultation(db.Model):
    """在线咨询表：存储在线咨询记录"""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text)
    is_ai_answered = db.Column(db.Boolean, default=False)  # 是否由AI回答
    status = db.Column(db.String(20), default='pending')  # pending, answered
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)