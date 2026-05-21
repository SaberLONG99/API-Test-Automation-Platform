from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.extensions import db, init_redis
from app.routes.health import health_bp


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

    app.register_blueprint(health_bp, url_prefix="/api")

    return app
