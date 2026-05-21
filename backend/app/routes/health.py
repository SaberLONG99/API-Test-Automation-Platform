from flask import Blueprint, jsonify, current_app

from app import extensions


health_bp = Blueprint("health", __name__)


@health_bp.route("/redis-test", methods=["GET"])
def redis_test():
    """
    redis连接测试
    :return:
    """
    redis_client = extensions.redis_client
    redis_client.set("platform:redis_test", "Success", ex=60)
    value = redis_client.get("platform:redis_test")

    return jsonify({
        "code": 0,
        "message": "ok",
        "data": {
            "redis_value": value
        }
    })


@health_bp.route("/health", methods=["GET"])
def health():
    """
    健康检查接口，判断系统是否已经正常启动
    :return: dict
    """
    return jsonify({
        "code": 0,
        "message": "ok",
        "data": {
            "mysql_host": current_app.config["MYSQL_HOST"],
            "mysql_database": current_app.config["MYSQL_DATABASE"],
            "redis_host": current_app.config["REDIS_HOST"],
            "redis_db": current_app.config["REDIS_DB"]
        }
    })
