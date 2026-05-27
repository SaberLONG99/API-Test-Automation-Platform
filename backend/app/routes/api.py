from flask import Blueprint

from app.schemas.api_schema import CreateApiRequest, UpdateApiRequest, ApiIdRequest, GetApiRequest
from app.services.api_service import create_api, update_api, delete_api, get_api_detail, list_api
from app.utils.auth import auth_required
from app.utils.response import fail, success
from app.utils.response_code import ResponseCode
from app.utils.validator import validate_body

api_bp = Blueprint("api", __name__)


@api_bp.route("/create-api", methods=["POST"])
@auth_required
@validate_body(CreateApiRequest)
def create_api_api(current_user, body):
    result, error = create_api(body)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@api_bp.route("/update-api", methods=["POST"])
@auth_required
@validate_body(UpdateApiRequest)
def update_api_api(current_user, body):
    result, error = update_api(body)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@api_bp.route("/delete-api", methods=["POST"])
@auth_required
@validate_body(ApiIdRequest)
def delete_api_api(current_user, body):
    error = delete_api(body.id)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success()


@api_bp.route("/get-api-detail", methods=["POST"])
@auth_required
@validate_body(ApiIdRequest)
def get_api_detail_api(current_user, body):
    result, error = get_api_detail(body.id)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@api_bp.route("/get-api-list", methods=["POST"])
@auth_required
@validate_body(GetApiRequest)
def get_api_list_api(current_user, body):
    return success(list_api(body))
