
"""
健康数据分析服务模块
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy import func
from models import db, HealthRecord, Appointment, AiDiagLog, Consultation, User, HealthProfile

class AnalyticsService:
    """健康数据分析服务"""

    @staticmethod
    def get_student_health_summary(student_id: int) -> Dict:
        """
        获取学生健康摘要

        Args:
            student_id: 学生ID

        Returns:
            健康摘要数据
        """
        # 基本健康档案
        profile = HealthProfile.query.filter_by(user_id=student_id).first()

        # 健康记录统计
        total_records = HealthRecord.query.filter_by(student_id=student_id).count()

        # 最近30天的记录
        thirty_days_ago = datetime.now() - timedelta(days=30)
        recent_records = HealthRecord.query.filter(
            HealthRecord.student_id == student_id,
            HealthRecord.date >= thirty_days_ago
        ).count()

        # 预约统计
        total_appointments = Appointment.query.filter_by(student_id=student_id).count()
        completed_appointments = Appointment.query.filter_by(
            student_id=student_id,
            status='completed'
        ).count()

        # AI诊断统计
        total_ai_diags = AiDiagLog.query.filter_by(student_id=student_id).count()

        # 咨询统计
        total_consultations = Consultation.query.filter_by(student_id=student_id).count()
        answered_consultations = Consultation.query.filter_by(
            student_id=student_id,
            status='answered'
        ).count()

        return {
            "profile": {
                "blood_type": profile.blood_type if profile else None,
                "height": profile.height if profile else None,
                "weight": profile.weight if profile else None,
                "bmi": round(profile.weight / ((profile.height / 100) ** 2), 2) if profile and profile.height and profile.weight else None
            },
            "records": {
                "total": total_records,
                "recent_30_days": recent_records
            },
            "appointments": {
                "total": total_appointments,
                "completed": completed_appointments,
                "completion_rate": round(completed_appointments / total_appointments * 100, 2) if total_appointments > 0 else 0
            },
            "ai_diagnoses": {
                "total": total_ai_diags
            },
            "consultations": {
                "total": total_consultations,
                "answered": answered_consultations,
                "response_rate": round(answered_consultations / total_consultations * 100, 2) if total_consultations > 0 else 0
            }
        }

    @staticmethod
    def get_department_statistics() -> Dict:
        """
        获取科室统计信息

        Returns:
            科室统计数据
        """
        # 按科室统计预约数量
        department_stats = db.session.query(
            func.count(Appointment.id).label('count'),
            func.strftime('%Y-%m', Appointment.date).label('month')
        ).group_by(
            func.strftime('%Y-%m', Appointment.date)
        ).all()

        # 按状态统计预约
        status_stats = db.session.query(
            Appointment.status,
            func.count(Appointment.id).label('count')
        ).group_by(Appointment.status).all()

        return {
            "monthly_appointments": [
                {"month": stat.month, "count": stat.count}
                for stat in department_stats
            ],
            "appointment_status": [
                {"status": stat.status, "count": stat.count}
                for stat in status_stats
            ]
        }

    @staticmethod
    def get_common_symptoms(days: int = 30) -> List[Dict]:
        """
        获取常见症状统计

        Args:
            days: 统计天数

        Returns:
            常见症状列表
        """
        cutoff_date = datetime.now() - timedelta(days=days)

        # 从预约记录中提取症状
        appointments = Appointment.query.filter(
            Appointment.date >= cutoff_date
        ).all()

        # 从AI诊断记录中提取症状
        ai_diags = AiDiagLog.query.filter(
            AiDiagLog.date >= cutoff_date
        ).all()

        # 统计症状出现频率（简单实现，实际可以使用更复杂的NLP分析）
        symptom_counts = {}

        for appt in appointments:
            if appt.symptoms:
                # 简单的分词统计
                words = appt.symptoms.split()
                for word in words:
                    symptom_counts[word] = symptom_counts.get(word, 0) + 1

        for diag in ai_diags:
            if diag.symptoms:
                words = diag.symptoms.split()
                for word in words:
                    symptom_counts[word] = symptom_counts.get(word, 0) + 1

        # 按频率排序
        sorted_symptoms = sorted(
            symptom_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return [
            {"symptom": symptom, "count": count}
            for symptom, count in sorted_symptoms[:10]
        ]

    @staticmethod
    def get_health_trends(student_id: int, days: int = 90) -> Dict:
        """
        获取健康趋势

        Args:
            student_id: 学生ID
            days: 统计天数

        Returns:
            健康趋势数据
        """
        cutoff_date = datetime.now() - timedelta(days=days)

        # 获取健康记录
        records = HealthRecord.query.filter(
            HealthRecord.student_id == student_id,
            HealthRecord.date >= cutoff_date
        ).order_by(HealthRecord.date).all()

        # 获取AI诊断记录
        ai_diags = AiDiagLog.query.filter(
            AiDiagLog.student_id == student_id,
            AiDiagLog.date >= cutoff_date
        ).order_by(AiDiagLog.date).all()

        # 按月统计
        monthly_data = {}
        for i in range(days // 30 + 1):
            month = (datetime.now() - timedelta(days=i*30)).strftime('%Y-%m')
            monthly_data[month] = {
                "records": 0,
                "ai_diags": 0,
                "high_risk": 0,
                "medium_risk": 0,
                "low_risk": 0
            }

        for record in records:
            month = record.date.strftime('%Y-%m')
            if month in monthly_data:
                monthly_data[month]["records"] += 1

        for diag in ai_diags:
            month = diag.date.strftime('%Y-%m')
            if month in monthly_data:
                monthly_data[month]["ai_diags"] += 1
                if diag.risk_level == 'high':
                    monthly_data[month]["high_risk"] += 1
                elif diag.risk_level == 'medium':
                    monthly_data[month]["medium_risk"] += 1
                else:
                    monthly_data[month]["low_risk"] += 1

        return {
            "monthly_trends": [
                {
                    "month": month,
                    **data
                }
                for month, data in sorted(monthly_data.items())
            ]
        }

    @staticmethod
    def get_risk_distribution(days: int = 30) -> Dict:
        """
        获取风险等级分布

        Args:
            days: 统计天数

        Returns:
            风险等级分布数据
        """
        cutoff_date = datetime.now() - timedelta(days=days)

        # 统计各风险等级的数量
        risk_stats = db.session.query(
            AiDiagLog.risk_level,
            func.count(AiDiagLog.id).label('count')
        ).filter(
            AiDiagLog.date >= cutoff_date
        ).group_by(AiDiagLog.risk_level).all()

        total = sum(stat.count for stat in risk_stats)

        return {
            "distribution": [
                {
                    "level": stat.risk_level,
                    "count": stat.count,
                    "percentage": round(stat.count / total * 100, 2) if total > 0 else 0
                }
                for stat in risk_stats
            ],
            "total": total
        }

    @staticmethod
    def get_doctor_workload(doctor_id: int, days: int = 30) -> Dict:
        """
        获取医生工作负荷

        Args:
            doctor_id: 医生ID
            days: 统计天数

        Returns:
            工作负荷数据
        """
        cutoff_date = datetime.now() - timedelta(days=days)

        # 统计预约数量
        appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.date >= cutoff_date
        ).all()

        # 统计完成的预约
        completed = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.date >= cutoff_date,
            Appointment.status == 'completed'
        ).count()

        # 统计回复的咨询
        consultations = Consultation.query.filter(
            Consultation.doctor_id == doctor_id,
            Consultation.updated_at >= cutoff_date,
            Consultation.status == 'answered'
        ).count()

        return {
            "total_appointments": len(appointments),
            "completed_appointments": completed,
            "completion_rate": round(completed / len(appointments) * 100, 2) if appointments else 0,
            "answered_consultations": consultations
        }

    @staticmethod
    def get_system_overview() -> Dict:
        """
        获取系统概览数据

        Returns:
            系统概览数据
        """
        # 用户统计
        total_users = User.query.count()
        students = User.query.filter_by(role='student').count()
        doctors = User.query.filter_by(role='doctor').count()

        # 预约统计
        total_appointments = Appointment.query.count()
        pending_appointments = Appointment.query.filter_by(status='pending').count()

        # 咨询统计
        total_consultations = Consultation.query.count()
        pending_consultations = Consultation.query.filter_by(status='pending').count()

        # AI诊断统计
        total_ai_diags = AiDiagLog.query.count()

        return {
            "users": {
                "total": total_users,
                "students": students,
                "doctors": doctors
            },
            "appointments": {
                "total": total_appointments,
                "pending": pending_appointments
            },
            "consultations": {
                "total": total_consultations,
                "pending": pending_consultations
            },
            "ai_diagnoses": {
                "total": total_ai_diags
            }
        }
