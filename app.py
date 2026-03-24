from flask import Flask, render_template
from flask_login import LoginManager
from models import db, User
from config import Config
from services import init_ai_service, init_monitor_service
from services.llm_service import init_llm

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'


def _init_services():
    """初始化应用服务"""
    # 初始化AI服务
    try:
        api_key = Config.ALIYUN_API_KEY
        model = Config.ALIYUN_MODEL
        if api_key:
            init_ai_service(api_key=api_key, model=model)
            print(f"✓ AI服务初始化成功 (模型: {model})")
        else:
            print("⚠ 警告: 未设置ALIYUN_API_KEY环境变量，AI服务将不可用")
    except Exception as e:
        print(f"✗ AI服务初始化失败: {str(e)}")

    # 初始化监控服务
    try:
        init_monitor_service()
        print("✓ 监控服务初始化成功")
    except Exception as e:
        print(f"✗ 监控服务初始化失败: {str(e)}")

    # 初始化阿里通义LLM服务
    try:
        init_llm()
        print("✓ LLM服务初始化成功")
    except Exception as e:
        print(f"✗ LLM服务初始化失败: {str(e)}")


_init_services()

# 注册路由蓝图
from routes import auth, student, doctor, admin, ai, llm
app.register_blueprint(auth.bp)
app.register_blueprint(student.bp)
app.register_blueprint(doctor.bp)
app.register_blueprint(admin.bp)
app.register_blueprint(ai.bp)
app.register_blueprint(llm.bp)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route("/")
def index():
    return render_template("login.html")


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
