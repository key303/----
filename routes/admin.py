from flask import Blueprint, render_template, redirect, url_for, request, flash, send_file
from flask_login import login_required, current_user
from models import db, User, DiseaseKnowledge
from werkzeug.security import generate_password_hash
from datetime import datetime
from services import BackupService, MonitorService, AnalyticsService, get_monitor_service
from config import Config
import os

bp = Blueprint('admin', __name__, url_prefix='/admin')

@bp.route('/home')
@login_required
def home():
    """管理员主页"""
    if current_user.role != 'admin':
        return "权限不足", 403
    users = User.query.all()
    return render_template('admin_home.html', users=users)

@bp.route('/users', methods=['GET', 'POST'])
@login_required
def manage_users():
    """用户管理页面"""
    if current_user.role != 'admin':
        return "权限不足", 403
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            # 添加新用户
            username = request.form.get('username', '')
            password = request.form.get('password', '')
            role = request.form.get('role', 'student')
            email = request.form.get('email', '')
            phone = request.form.get('phone', '')
            
            if User.query.filter_by(username=username).first():
                flash('用户名已存在')
                return redirect(url_for('admin.manage_users'))
            
            user = User(
                username=username,
                password=generate_password_hash(password),
                role=role,
                email=email,
                phone=phone
            )
            db.session.add(user)
            db.session.commit()
            flash('用户添加成功')
        
        elif action == 'delete':
            # 删除用户
            user_id = request.form.get('user_id', type=int)
            user = User.query.get_or_404(user_id)
            
            if user.username == 'admin':
                flash('不能删除管理员账号')
                return redirect(url_for('admin.manage_users'))
            
            db.session.delete(user)
            db.session.commit()
            flash('用户删除成功')
        
        elif action == 'toggle_active':
            # 切换用户激活状态
            user_id = request.form.get('user_id', type=int)
            user = User.query.get_or_404(user_id)
            
            if user.username == 'admin':
                flash('不能禁用管理员账号')
                return redirect(url_for('admin.manage_users'))
            
            user.is_active = not user.is_active
            db.session.commit()
            flash('用户状态已更新')
        
        return redirect(url_for('admin.manage_users'))
    
    users = User.query.all()
    return render_template('admin_users.html', users=users)

@bp.route('/knowledge', methods=['GET', 'POST'])
@login_required
def manage_knowledge():
    """疾病知识库管理页面"""
    if current_user.role != 'admin':
        return "权限不足", 403
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            # 添加新知识
            knowledge = DiseaseKnowledge(
                name=request.form.get('name', ''),
                category=request.form.get('category', ''),
                description=request.form.get('description', ''),
                symptoms=request.form.get('symptoms', ''),
                causes=request.form.get('causes', ''),
                prevention=request.form.get('prevention', ''),
                treatment=request.form.get('treatment', ''),
                emergency_care=request.form.get('emergency_care', '')
            )
            db.session.add(knowledge)
            db.session.commit()
            flash('知识添加成功')
        
        elif action == 'delete':
            # 删除知识
            knowledge_id = request.form.get('knowledge_id', type=int)
            knowledge = DiseaseKnowledge.query.get_or_404(knowledge_id)
            db.session.delete(knowledge)
            db.session.commit()
            flash('知识删除成功')
        
        return redirect(url_for('admin.manage_knowledge'))
    
    knowledge_list = DiseaseKnowledge.query.all()
    return render_template('admin_knowledge.html', knowledge_list=knowledge_list)

@bp.route('/knowledge/<int:knowledge_id>', methods=['GET', 'POST'])
@login_required
def edit_knowledge(knowledge_id):
    """编辑疾病知识"""
    if current_user.role != 'admin':
        return "权限不足", 403
    
    knowledge = DiseaseKnowledge.query.get_or_404(knowledge_id)
    
    if request.method == 'POST':
        knowledge.name = request.form.get('name', knowledge.name)
        knowledge.category = request.form.get('category', knowledge.category)
        knowledge.description = request.form.get('description', knowledge.description)
        knowledge.symptoms = request.form.get('symptoms', knowledge.symptoms)
        knowledge.causes = request.form.get('causes', knowledge.causes)
        knowledge.prevention = request.form.get('prevention', knowledge.prevention)
        knowledge.treatment = request.form.get('treatment', knowledge.treatment)
        knowledge.emergency_care = request.form.get('emergency_care', knowledge.emergency_care)
        knowledge.updated_at = datetime.now()
        
        db.session.commit()
        flash('知识更新成功')
        return redirect(url_for('admin.manage_knowledge'))
    
    return render_template('admin_edit_knowledge.html', knowledge=knowledge)

@bp.route('/backup', methods=['GET', 'POST'])
@login_required
def backup():
    """数据备份页面"""
    if current_user.role != 'admin':
        return "权限不足", 403
    
    db_path = os.path.join(Config.BASE_DIR, 'campus_medical.db')
    backup_service = BackupService(db_path)
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'create_backup':
            description = request.form.get('description', '')
            backup_path = backup_service.create_backup(description)
            flash('备份创建成功')
            return redirect(url_for('admin.backup'))
        
        elif action == 'restore_backup':
            backup_path = request.form.get('backup_path', '')
            if backup_service.restore_backup(backup_path):
                flash('备份恢复成功')
            else:
                flash('备份恢复失败')
            return redirect(url_for('admin.backup'))
        
        elif action == 'delete_backup':
            backup_path = request.form.get('backup_path', '')
            if backup_service.delete_backup(backup_path):
                flash('备份删除成功')
            else:
                flash('备份删除失败')
            return redirect(url_for('admin.backup'))
    
    backups = backup_service.list_backups()
    return render_template('admin_backup.html', backups=backups)

@bp.route('/download_backup/<path:filename>')
@login_required
def download_backup(filename):
    """下载备份文件"""
    if current_user.role != 'admin':
        return "权限不足", 403
    
    backup_dir = os.path.join(Config.BASE_DIR, 'backups')
    return send_file(os.path.join(backup_dir, filename), as_attachment=True)

@bp.route('/export_data')
@login_required
def export_data():
    """导出数据"""
    if current_user.role != 'admin':
        return "权限不足", 403
    
    db_path = os.path.join(Config.BASE_DIR, 'campus_medical.db')
    backup_service = BackupService(db_path)
    
    export_path = os.path.join(Config.BASE_DIR, 'exports', f'export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
    os.makedirs(os.path.dirname(export_path), exist_ok=True)
    
    if backup_service.export_data(export_path):
        return send_file(export_path, as_attachment=True)
    else:
        flash('数据导出失败')
        return redirect(url_for('admin.home'))

@bp.route('/logs')
@login_required
def logs():
    """系统日志页面"""
    if current_user.role != 'admin':
        return "权限不足", 403
    
    monitor_service = get_monitor_service()
    if monitor_service:
        logs = monitor_service.get_logs(limit=100)
        error_logs = monitor_service.get_error_logs(limit=50)
        metrics = monitor_service.get_metrics()
    else:
        logs = []
        error_logs = []
        metrics = {}
    
    return render_template('admin_logs.html', logs=logs, error_logs=error_logs, metrics=metrics)

@bp.route('/analytics')
@login_required
def analytics():
    """数据分析页面"""
    if current_user.role != 'admin':
        return "权限不足", 403
    
    # 获取系统概览
    overview = AnalyticsService.get_system_overview()
    
    # 获取科室统计
    department_stats = AnalyticsService.get_department_statistics()
    
    # 获取常见症状
    common_symptoms = AnalyticsService.get_common_symptoms(days=30)
    
    # 获取风险分布
    risk_distribution = AnalyticsService.get_risk_distribution(days=30)
    
    return render_template(
        'admin_analytics.html',
        overview=overview,
        department_stats=department_stats,
        common_symptoms=common_symptoms,
        risk_distribution=risk_distribution
    )