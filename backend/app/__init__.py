from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.extensions import db, init_redis
from app.routes.api import api_bp
from app.routes.health import health_bp
from app.routes.auth import auth_bp
from app.routes.project import project_bp
from app.routes.report import report_bp
from app.routes.run import run_bp
from app.routes.test_case import test_case_bp


def create_app():
    """
    创建flask应用

    :return:
    """
    app = Flask(__name__)

    app.config.from_object(Config)

    CORS(app)

    # 初始化mysql
    db.init_app(app)

    # 初始化redis
    init_redis(app)

    # 接口注册
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(project_bp, url_prefix="/api/project")
    app.register_blueprint(api_bp, url_prefix="/api/interface")
    app.register_blueprint(test_case_bp, url_prefix="/api/test-case")
    app.register_blueprint(run_bp, url_prefix="/api/run")
    app.register_blueprint(report_bp, url_prefix="/report")

    # 自动创建数据库表
    with app.app_context():
        db.create_all()
    return app
