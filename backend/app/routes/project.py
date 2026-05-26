from flask import Blueprint

from app.schemas.project_schema import CreateProjectRequest, GetProjectRequest, ProjectIdRequest, UpdateProjectRequest
from app.services.project_service import create_project, list_project, get_project_detail, update_project, \
    delete_project
from app.utils.auth import auth_required
from app.utils.response import fail, success
from app.utils.response_code import ResponseCode
from app.utils.validator import validate_body

project_bp = Blueprint("project", __name__)


@project_bp.route("/project-detail", methods=["POST"])
@auth_required
@validate_body(ProjectIdRequest)
def get_project_detail_api(current_user, body):
    result, error = get_project_detail(body.id)

    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@project_bp.route("/update-project", methods=["POST"])
@auth_required
@validate_body(UpdateProjectRequest)
def update_project_api(current_user, body):
    result, error = update_project(body)

    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@project_bp.route("/delete-project", methods=["POST"])
@auth_required
@validate_body(ProjectIdRequest)
def delete_project_api(current_user, body):
    error = delete_project(body.id)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success()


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
