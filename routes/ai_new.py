from flask import Blueprint, request, render_template, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, AiDiagLog, HealthProfile
from services import get_ai_service
from datetime import datetime

bp = Blueprint('ai', __name__, url_prefix='/ai')

@bp.route('/diag', methods=['GET', 'POST'])
@login_required
def diag():
    """AI智能诊断页面"""
    if request.method == 'POST':
        symptoms = request.form.get('symptoms', '')
        action = request.form.get('action', 'analyze')

        if not symptoms:
            flash('请输入症状描述')
            return redirect(url_for('ai.diag'))

        # 获取AI服务
        ai_service = get_ai_service()

        if ai_service is None:
            flash('AI服务暂时不可用，请稍后再试')
            return redirect(url_for('ai.diag'))

        # 获取用户健康档案
        user_profile = None
        if current_user.health_profile:
            user_profile = {
                'blood_type': current_user.health_profile.blood_type,
                'allergies': current_user.health_profile.allergies,
                'medical_history': current_user.health_profile.medical_history,
                'medications': current_user.health_profile.medications
            }

        # 根据操作类型调用不同的AI服务
        try:
            if action == 'analyze':
                # 症状分析
                analysis = ai_service.analyze_symptoms(symptoms, user_profile)

                # 记录诊断日志
                log = AiDiagLog(
                    student_id=current_user.id,
                    symptoms=symptoms,
                    ai_analysis=str(analysis),
                    risk_level=analysis.get('risk_level', 'medium'),
                    suggestions=analysis.get('home_care', ''),
                    model_used='chatgpt',
                    date=datetime.now()
                )
                db.session.add(log)
                db.session.commit()

                return render_template('ai_diag.html', analysis=analysis, symptoms=symptoms)

            elif action == 'medication_advice':
                # 获取用药建议
                current_medications = None
                if current_user.health_profile and current_user.health_profile.medications:
                    current_medications = [med.strip() for med in current_user.health_profile.medications.split(',')]

                medication_advice = ai_service.get_medication_advice(symptoms, current_medications)
                return render_template('ai_diag.html', medication_advice=medication_advice, symptoms=symptoms)

            elif action == 'medical_advice':
                # 获取就医建议
                medical_advice = ai_service.get_medical_advice(symptoms)
                return render_template('ai_diag.html', medical_advice=medical_advice, symptoms=symptoms)
        except Exception as e:
            flash(f'AI服务调用失败: {str(e)}')
            return redirect(url_for('ai.diag'))

    return render_template('ai_diag.html')

@bp.route('/question', methods=['POST'])
@login_required
def ask_question():
    """AI健康问答接口"""
    question = request.form.get('question', '')

    if not question:
        flash('请输入您的问题')
        return redirect(url_for('student.home'))

    # 获取AI服务
    ai_service = get_ai_service()

    if ai_service is None:
        flash('AI服务暂时不可用，请稍后再试')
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
    symptoms = request.form.get('symptoms', '')

    if not symptoms:
        flash('请输入症状描述')
        return redirect(url_for('ai.diag'))

    # 获取AI服务
    ai_service = get_ai_service()

    if ai_service is None:
        flash('AI服务暂时不可用，请稍后再试')
        return redirect(url_for('ai.diag'))

    # 获取当前用药
    current_medications = None
    if current_user.health_profile and current_user.health_profile.medications:
        current_medications = [med.strip() for med in current_user.health_profile.medications.split(',')]

    try:
        advice = ai_service.get_medication_advice(symptoms, current_medications)
        return render_template('ai_diag.html', medication_advice=advice, symptoms=symptoms)
    except Exception as e:
        flash(f'获取用药建议失败: {str(e)}')
        return redirect(url_for('ai.diag'))
