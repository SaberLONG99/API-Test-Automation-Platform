from flask import Blueprint

from app.schemas.project_schema import CreateProjectRequest, GetProjectRequest
from app.services.project_service import create_project, list_project
from app.utils.auth import auth_required
from app.utils.response import fail, success
from app.utils.response_code import ResponseCode
from app.utils.validator import validate_body

project_bp = Blueprint("project", __name__)


@project_bp.route("/create-project", methods=["POST"])
@auth_required
@validate_body(CreateProjectRequest)
def create_project_api(current_user, body):
    """
    创建项目

    :param current_user: 当前用户
    :param body: 创建项目信息
    :return:
    """
    result, error = create_project(body, current_user)

    if error:
        return fail(code=ResponseCode.ERROR, message=error)

    return success(result)


@project_bp.route("/get-projects", methods=["POST"])
@auth_required
@validate_body(GetProjectRequest)
def get_project_api(current_user, body):
    """
    获取项目列表

    :param body: 查询条件
    :param current_user: 当前用户
    :return:
    """
    return success(list_project(body))
