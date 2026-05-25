from flask import Blueprint, request

from app.services.auth_service import create_admin_user, login
from app.utils.auth import auth_required
from app.utils.response import fail, success
from app.utils.validator import validate_body
from app.schemas.auth_schema import LoginRequest


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
@validate_body(LoginRequest)
def login_api(body):
    """
    登录接口
    :return:
    """
    result, error = login(body)
    if error:
        return fail(code=40003, message=error)
    return success(result)


@auth_bp.route("/init-admin", methods=["GET"])
def init_admin():
    """
    初始化管理员账号
    :return:
    """
    user, created = create_admin_user()
    return success({
        "user": user.to_dict(),
        "created": created
    })


@auth_bp.route("/me", methods=["GET"])
@auth_required
def me_api(current_user):
    """
    获取当前登录用户信息

    :param current_user: 当前用户
    :return:
    """
    return success(current_user.to_dict())
