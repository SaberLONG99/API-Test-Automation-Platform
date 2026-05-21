import redis
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

redis_client = None


def init_redis(app):
    """
    初始化客户端端

    1. 从 app.config 读取 Redis 配置
    2. 创建 Redis 连接对象
    3. 后面登录 token 会保存到 Redis
    :param app:
    :return:
    """

    global redis_client

    redis_client = redis.Redis(
        host=app.config["REDIS_HOST"],
        port=app.config["REDIS_PORT"],
        db=app.config["REDIS_DB"],
        decode_responses=True
    )
