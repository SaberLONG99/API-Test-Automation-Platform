import uuid

from werkzeug.security import check_password_hash, generate_password_hash

from app import extensions
from app.extensions import db
from app.models.user import User
from app.schemas.auth_schema import LoginRequest


def create_admin_user():
    """
    创建默认管理员账号
    :return:
    """
    user = User.query.filter_by(is_admin=1).first()
    if user:
        return user, False

    user = User(
        username="admin",
        password_hash=generate_password_hash("admin"),
        nickname="管理员",
        is_admin=1
    )
    db.session.add(user)
    db.session.commit()
    return user, True


def login(login_data: LoginRequest):
    """
    用户登录
    :param login_data: 登录信息
    :return:
    """
    username = login_data.username
    password = login_data.password
    user = User.query.filter_by(username=username).first()

    if not user:
        return None, "用户不存在"
    if not user.is_active:
        return None, "用户已禁用"
    if not check_password_hash(user.password_hash, password):
        return None, "密码错误"

    # 登录成功生成token
    token = str(uuid.uuid4())

    # 将token保存到redis
    redis_key = f"token:{token}"
    extensions.redis_client.set(redis_key, user.id, ex=60*60*2)
    return {
        "token": token,
        "user": user.to_dict()
    }, None
