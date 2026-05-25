from functools import wraps

from flask import request

from app import extensions
from app.models.user import User
from app.utils.response import fail
from app.utils.response_code import ResponseCode


def get_token_from_header():
    """
    从请求头中获取token
    :return:
    """
    authorization = request.headers.get("Authorization", "")

    if not authorization:
        return None

    if not authorization.startswith("Bearer"):
        return None

    return authorization.replace("Bearer ", "", 1).strip()


def auth_required(func):
    """
    登录鉴权装饰器

    :param func:
    :return:
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        token = get_token_from_header()

        if not token:
            return fail(code=ResponseCode.TOKEN_MISSING)

        redis_key = f"token:{token}"
        user_id = extensions.redis_client.get(redis_key)

        if not user_id:
            return fail(code=ResponseCode.TOKEN_INVALID)

        user = User.query.get(int(user_id))

        if not user:
            return fail(code=ResponseCode.USER_NOT_FOUND)

        if not user.is_active:
            return fail(code=ResponseCode.USER_DISABLED)
        return func(*args, current_user=user, **kwargs)
    return wrapper
