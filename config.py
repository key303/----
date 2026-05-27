import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """应用配置"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'replace-with-your-own-secret')
    BASE_DIR = BASE_DIR
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'campus_medical.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # 阿里通义API配置
    ALIYUN_API_KEY = os.getenv('ALIYUN_API_KEY', '')
    ALIYUN_MODEL = os.getenv('ALIYUN_MODEL', 'deepseek-v4-flash')
