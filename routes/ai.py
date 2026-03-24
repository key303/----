from flask import Blueprint, request, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
import concurrent.futures
from models import db, AiDiagLog
from services import get_ai_service
from datetime import datetime

bp = Blueprint('ai', __name__, url_prefix='/ai')


def _get_user_health_profile():
    """获取用户健康档案"""
    if not current_user.health_profile:
        return None
    return {
        'blood_type': current_user.health_profile.blood_type,
        'allergies': current_user.health_profile.allergies,
        'medical_history': current_user.health_profile.medical_history,
        'medications': current_user.health_profile.medications
    }


def _check_ai_service():
    """检查AI服务可用性"""
    ai_service = get_ai_service()
    if not ai_service:
        flash('AI服务暂时不可用，请稍后再试')
    return ai_service


@bp.route('/diag', methods=['GET', 'POST'])
@login_required
def diag():
    """AI智能诊断页面"""
    if request.method == 'GET':
        return render_template('ai_diag.html')

    symptoms = request.form.get('symptoms', '').strip()
    if not symptoms:
        flash('请输入症状描述')
        return redirect(url_for('ai.diag'))

    ai_service = _check_ai_service()
    if not ai_service:
        return redirect(url_for('ai.diag'))

    try:
        user_profile = _get_user_health_profile()

        # 直接调用获取综合报告文本
        ai_report = ai_service.analyze_symptoms(symptoms, user_profile)

        # 记录诊断日志
        log = AiDiagLog(
            student_id=current_user.id,
            symptoms=symptoms,
            ai_analysis=ai_report,
            risk_level='详见报告',
            suggestions='详见报告',
            model_used='qwen',
            date=datetime.now()
        )
        db.session.add(log)
        db.session.commit()

        return render_template('ai_diag.html', 
                               ai_report=ai_report, 
                               symptoms=symptoms)
    except Exception as e:
        flash(f'AI诊断失败: {str(e)}')
        return redirect(url_for('ai.diag'))


@bp.route('/question', methods=['POST'])
@login_required
def ask_question():
    """AI健康问答接口"""
    question = request.form.get('question', '').strip()
    if not question:
        flash('请输入您的问题')
        return redirect(url_for('student.home'))

    ai_service = _check_ai_service()
    if not ai_service:
        return redirect(url_for('student.home'))

    try:
        answer = ai_service.answer_health_question(question)
        return render_template('student_home.html', answer=answer, question=question)
    except Exception as e:
        flash(f'获取答案失败: {str(e)}')
        return redirect(url_for('student.home'))


@bp.route('/medication', methods=['POST'])
@login_required
def medication_advice():
    """获取用药建议"""
    symptoms = request.form.get('symptoms', '').strip()
    if not symptoms:
        flash('请输入症状描述')
        return redirect(url_for('ai.diag'))

    ai_service = _check_ai_service()
    if not ai_service:
        return redirect(url_for('ai.diag'))

    current_medications = None
    if current_user.health_profile and current_user.health_profile.medications:
        current_medications = [med.strip() for med in current_user.health_profile.medications.split(',')]

    try:
        advice = ai_service.get_medication_advice(symptoms, current_medications)
        return render_template('ai_diag.html', medication_advice=advice, symptoms=symptoms)
    except Exception as e:
        flash(f'获取用药建议失败: {str(e)}')
        return redirect(url_for('ai.diag'))
