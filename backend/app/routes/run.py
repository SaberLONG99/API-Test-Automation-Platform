from flask import Blueprint

from app.schemas.run_case_schema import GetRunCaseListRequest, RunCaseIdRequest
from app.schemas.test_case_schema import TestCaseIdRequest
from app.services.run_service import get_run_list, get_run_detail, start_run_test_case
from app.utils.auth import auth_required
from app.utils.response import success, fail
from app.utils.validator import validate_body


run_bp = Blueprint("run", __name__)


@run_bp.route("/run-test-case", methods=["POST"])
@auth_required
@validate_body(TestCaseIdRequest)
def run_test_case_api(current_user, body):
    """
    执行测试用例。
    """
    result = start_run_test_case(current_user, body.id)

    return success(result)


@run_bp.route("/run-list", methods=["POST"])
@auth_required
@validate_body(GetRunCaseListRequest)
def get_run_list_api(current_user, body):
    """
    获取测试执行记录列表。
    :param current_user:
    :param body:
    :return:
    """
    result = get_run_list(body)
    return success(result)


@run_bp.route("/run-detail", methods=["POST"])
@auth_required
@validate_body(RunCaseIdRequest)
def get_run_detail_api(current_user, body):
    """
    获取测试执行记录详情。
    :param current_user:
    :param body:
    :return:
    """
    result, error = get_run_detail(body.id)
    if error:
        return fail(message=error)
    return success(result)
