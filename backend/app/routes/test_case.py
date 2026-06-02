from flask import Blueprint

from app.schemas.test_case_schema import CreateTestCaseRequest, UpdateTestCaseRequest, TestCaseIdRequest, \
    GetTestCaseRequest, CreateStepRequest, UpdateStepRequest, StepIdRequest, SaveStepEdgeRequest
from app.services.run_service import run_test_case_by_pytest
from app.services.test_case_service import create_test_case, update_test_case, delete_test_case, get_test_case_detail, \
    test_case_list, create_step, update_step, get_step_detail, get_step_list, delete_step, save_step_edges, \
    get_step_edge_list
from app.utils.auth import auth_required
from app.utils.response import fail, success
from app.utils.response_code import ResponseCode
from app.utils.validator import validate_body

test_case_bp = Blueprint("test_case", __name__)


@test_case_bp.route("/create-test-case", methods=["POST"])
@auth_required
@validate_body(CreateTestCaseRequest)
def create_test_case_api(current_user, body):
    """
    创建测试用例

    :param current_user: 当前用户
    :param body: 测试用例信息
    :return:
    """
    result, error = create_test_case(body)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@test_case_bp.route("/update-test-case", methods=["POST"])
@auth_required
@validate_body(UpdateTestCaseRequest)
def update_test_case_api(current_user, body):
    """
    更新测试用例

    :param current_user: 当前用户
    :param body: 测试用例信息
    :return:
    """
    result, error = update_test_case(body)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@test_case_bp.route("/delete-test-case", methods=["POST"])
@auth_required
@validate_body(TestCaseIdRequest)
def delete_test_case_api(current_user, body):
    """
    删除测试用例

    :param current_user: 当前用户
    :param body: 删除用例ID
    :return:
    """
    error = delete_test_case(body.id)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success()


@test_case_bp.route("/get-test-case-detail", methods=["POST"])
@auth_required
@validate_body(TestCaseIdRequest)
def get_test_case_detail_api(current_user, body):
    """
    获取测试用例详情

    :param current_user: 当前用户
    :param body: 用例ID
    :return:
    """
    result, error = get_test_case_detail(body.id)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@test_case_bp.route("/get-test-case-list", methods=["POST"])
@auth_required
@validate_body(GetTestCaseRequest)
def get_test_case_list(current_user, body):
    result = test_case_list(body)
    return success(result)


@test_case_bp.route("/create-step", methods=["POST"])
@auth_required
@validate_body(CreateStepRequest)
def create_step_api(current_user, body):
    """
    创建测试步骤

    :param current_user:
    :param body:
    :return:
    """
    result, error = create_step(body)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@test_case_bp.route("/update-step", methods=["POST"])
@auth_required
@validate_body(UpdateStepRequest)
def update_step_api(current_user, body):
    """
    更新测试步骤

    :param current_user:
    :param body:
    :return:
    """
    result, error = update_step(body)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@test_case_bp.route("/get-step-detail", methods=["POST"])
@auth_required
@validate_body(StepIdRequest)
def get_step_detail_api(current_user, body):
    """"
    获取测试步骤详情
    """
    result, error = get_step_detail(body.id)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@test_case_bp.route("/delete-step", methods=["POST"])
@auth_required
@validate_body(StepIdRequest)
def delete_step_api(current_user, body):
    """
    删除测试步骤

    :param current_user:
    :param body:
    :return:
    """
    error = delete_step(body.id)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success()


@test_case_bp.route("/get-step-list", methods=["POST"])
@auth_required
@validate_body(TestCaseIdRequest)
def get_step_list_api(current_user, body):
    """
    获取测试步骤列表

    :param current_user:
    :param body:
    :return:
    """
    result, error = get_step_list(body.id)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@test_case_bp.route("/save-step-edges", methods=["POST"])
@auth_required
@validate_body(SaveStepEdgeRequest)
def save_step_edges_api(current_user, body):
    """
    保存步骤边关系

    :param current_user:
    :param body:
    :return:
    """
    error = save_step_edges(body)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success()


@test_case_bp.route("/get-step-edge-list", methods=["POST"])
@auth_required
@validate_body(TestCaseIdRequest)
def get_step_edge_list_api(current_user, body):
    """
    获取步骤边列表

    :param current_user:
    :param body: 实例ID
    :return:
    """
    result, error = get_step_edge_list(body.id)
    if error:
        return fail(code=ResponseCode.ERROR, message=error)
    return success(result)


@test_case_bp.route("/run-case", methods=["POST"])
@auth_required
@validate_body(TestCaseIdRequest)
def run_test_case_api(current_user, body):
    """
    执行测试用例
    :param current_user:
    :param body:
    :return:
    """
    result = run_test_case_by_pytest(body.id)

    return success(result)
