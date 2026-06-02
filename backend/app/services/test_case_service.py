from typing import List

from app import db
from app.models.api import Api
from app.models.project import Project
from app.models.test_case_assertions import TestCaseAssertion
from app.models.test_case_data import TestCaseData
from app.models.test_case_step_edges import TestCaseStepEdge
from app.models.test_case_steps import TestCaseStep
from app.models.test_cases import TestCase
from app.schemas.page import PageInfoResponse
from app.schemas.test_case_schema import CreateTestCaseRequest, UpdateTestCaseRequest, GetTestCaseRequest, \
    CreateStepRequest, UpdateStepRequest, SaveStepEdgeRequest, StepDataRequest, StepAssertionRequest
from app.utils.tools import copy_to_class, copy_values, get_sql_page


def create_test_case(case_data: CreateTestCaseRequest):
    """
    创建测试用例

    :param case_data: 测试用例信息
    :return:
    """
    project = Project.query.filter(Project.id == case_data.project_id, Project.is_active == 1).first()
    if not project:
        return None, "项目未启用或不存在"

    # 判断用例是否已存在
    exists = TestCase.query.filter(TestCase.project_id == case_data.project_id, TestCase.name == case_data.name).first()
    if exists:
        return None, "用例已存在"

    test_case = copy_to_class(case_data, TestCase)
    db.session.add(test_case)
    db.session.commit()
    return test_case.to_dict(), None


def update_test_case(case_data: UpdateTestCaseRequest):
    """
    更新测试用例

    :param case_data: 测试用例信息
    :return:
    """
    test_case = TestCase.query.get(case_data.id)
    if not test_case:
        return None, "用例不存在"

    # 判断用例是否已存在
    exists = TestCase.query.filter(TestCase.project_id == test_case.project_id,
                                   TestCase.name == case_data.name, TestCase.id != case_data.id).first()
    if exists:
        return None, "用例已存在"

    copy_values(case_data, test_case, exclude={"id"})
    db.session.commit()
    return test_case.to_dict(), None


def delete_test_case(case_id: int):
    """
    删除测试用例

    :param case_id: 用例ID
    :return:
    """
    test_case = TestCase.query.get(case_id)
    if not test_case:
        return "用例不存在"
    test_case_steps = TestCaseStep.query.filter(TestCaseStep.case_id == case_id).all()
    step_ids = [step.id for step in test_case_steps]

    if step_ids:
        TestCaseAssertion.query.filter(TestCaseAssertion.step_id.in_(step_ids)).delete(synchronize_session=False)

        TestCaseData.query.filter(TestCaseData.step_id.in_(step_ids)).delete(synchronize_session=False)

        TestCaseStepEdge.query.filter(TestCaseStepEdge.case_id == case_id).delete(synchronize_session=False)

        TestCaseStep.query.filter(TestCaseStep.case_id == case_id).delete(synchronize_session=False)

    db.session.delete(test_case)
    db.session.commit()
    return None


def get_test_case_detail(case_id: int):
    """
    获取测试用例详情

    :param case_id: 用例ID
    :return:
    """
    test_case = TestCase.query.get(case_id)
    if not test_case:
        return None, "用例不存在"

    steps = TestCaseStep.query.filter(TestCaseStep.case_id == case_id).all()

    edges = TestCaseStepEdge.query.filter(TestCaseStepEdge.case_id == case_id).all()

    result = test_case.to_dict()
    result["steps"] = [step.to_dict() for step in steps]
    result["edges"] = [edge.to_dict() for edge in edges]
    return result, None


def test_case_list(query_info: GetTestCaseRequest):
    """
    获取测试用例列表

    :param query_info: 查询条件
    :return:
    """
    query = TestCase.query.filter(TestCase.project_id == query_info.project_id)
    if query_info.name:
        query = query.filter(TestCase.name.like(f"%{query_info.name}%"))

    total = query.count()
    page_info = query_info.page_info
    cases = (
        query
            .order_by(TestCase.modify_time.desc())
            .offset(get_sql_page(page_info.page, page_info.page_size))
            .limit(page_info.page_size)
            .all()
    )

    page_info = copy_to_class(query_info.page_info, PageInfoResponse)
    page_info.total = total
    return {
        "list": [case.to_dict() for case in cases],
        "page_info": page_info.to_dict()
    }


def save_step_data(step_id: int, data_items: List[StepDataRequest]):
    """
    保存步骤关联的数据项

    :param step_id: 步骤ID
    :param data_items: 数据信息
    :return:
    """
    TestCaseData.query.filter(TestCaseData.step_id == step_id).delete(synchronize_session=False)

    data_type_set = set()
    for item in data_items:
        if item.data_type in data_type_set:
            raise ValueError(f"数据类型 {item.data_type} 重复")
        data_type_set.add(item.data_type)
        data = copy_to_class(item, TestCaseData)
        data.step_id = step_id
        db.session.add(data)


def save_step_assertion(step_id: int, assertion_items: List[StepAssertionRequest]):
    """
    保存断言步骤。
    :param assertion_items: 断言信息列表
    :param step_id: 步骤ID
    :return:
    """
    TestCaseAssertion.query.filter(TestCaseAssertion.step_id == step_id).delete(synchronize_session=False)

    for item in assertion_items:
        assertion = copy_to_class(item, TestCaseAssertion)
        assertion.step_id = step_id
        db.session.add(assertion)


def create_step(step_data: CreateStepRequest):
    """
    创建步骤

    :param step_data: 步骤信息
    :return:
    """
    test_case = TestCase.query.filter(TestCase.id == step_data.case_id, TestCase.is_active == 1).first()
    if not test_case:
        return None, "用例不存在"

    api = Api.query.filter(Api.id == step_data.api_id, Api.is_active == 1).first()
    if not api:
        return None, "接口不存在"

    try:
        step = copy_to_class(step_data, TestCaseStep)
        db.session.add(step)
        db.session.flush()  # 获取步骤ID
        save_step_data(step.id, step_data.data)
        save_step_assertion(step.id, step_data.assertions)
        db.session.commit()
        return get_step_detail_with_config(step.id), None
    except Exception as e:
        db.session.rollback()
        return None, str(e)


def update_step(step_data: UpdateStepRequest):
    """
    更新步骤信息

    :param step_data: 步骤信息
    :return:
    """
    step = TestCaseStep.query.get(step_data.id)
    if not step:
        return None, "步骤不存在"

    api = Api.query.filter(Api.id == step_data.api_id, Api.is_active == 1).first()
    if not api:
        return None, "接口不存在或未启用"

    try:
        copy_values(step_data, step, exclude={"id"})
        save_step_data(step.id, step_data.data)
        save_step_assertion(step.id, step_data.assertions)
        db.session.commit()
        return get_step_detail_with_config(step.id), None
    except Exception as e:
        db.session.rollback()
        return None, str(e)


def delete_step(step_id: int):
    """
    删除步骤

    :param step_id: 步骤ID
    :return:
    """
    step = TestCaseStep.query.get(step_id)
    if not step:
        return "步骤不存在"

    TestCaseAssertion.query.filter(TestCaseAssertion.step_id == step_id).delete(synchronize_session=False)

    TestCaseData.query.filter(TestCaseData.step_id == step_id).delete(synchronize_session=False)

    TestCaseStepEdge.query.filter(
        (TestCaseStepEdge.source_step_id == step_id) | (TestCaseStepEdge.target_step_id == step_id)).delete(
        synchronize_session=False)

    db.session.delete(step)
    db.session.commit()
    return None


def get_step_detail_with_config(step_id: int):
    step = TestCaseStep.query.get(step_id)

    if not step:
        return None

    data_list = TestCaseData.query.filter(
        TestCaseData.step_id == step_id,
        TestCaseData.is_active == 1
    ).all()

    assertions = TestCaseAssertion.query.filter(
        TestCaseAssertion.step_id == step_id,
        TestCaseAssertion.is_active == 1
    ).order_by(TestCaseAssertion.sort_order.asc()).all()

    result = step.to_dict()
    result["data"] = [item.to_dict() for item in data_list]
    result["assertions"] = [item.to_dict() for item in assertions]

    return result


def get_step_detail(step_id: int):
    """
    获取步骤详情

    :param step_id: 步骤ID
    :return:
    """
    step = TestCaseStep.query.get(step_id)
    if not step:
        return None, "步骤不存在"
    return get_step_detail_with_config(step_id), None


def get_step_list(case_id: int):
    """
    获取步骤列表

    :param case_id: 用例ID
    :return:
    """
    case = TestCase.query.get(case_id)
    if not case:
        return None, "用例不存在"
    steps = TestCaseStep.query.filter(TestCaseStep.case_id == case_id).all()
    return [step.to_dict() for step in steps], None


def check_steps_in_same_case(case_id: int, step_ids: List[int]):
    """
    检查步骤是否属于同一用例

    :param case_id:
    :param step_ids:
    :return:
    """
    step_ids = set(step_ids)
    steps = TestCaseStep.query.filter(TestCaseStep.id.in_(step_ids)).all()
    if len(steps) != len(step_ids):
        return False, "部分步骤不存在"
    case_list = set(step.case_id for step in steps)
    if len(case_list) > 1 or (case_list and case_list.pop() != case_id):
        return False, "步骤不属于同一用例"
    return True, None


def save_step_edges(edge_data: SaveStepEdgeRequest):
    """
    保存步骤关系

    :param edge_data: 步骤关系数据
    :return:
    """
    test_case = TestCase.query.filter(TestCase.id == edge_data.case_id, TestCase.is_active == 1).first()
    if not test_case:
        return "用例不存在或未启用"

    try:
        # 检查步骤是否属于同一用例
        step_ids = [edge.source_step_id for edge in edge_data.edges] + [edge.target_step_id for edge in edge_data.edges]
        is_valid, error = check_steps_in_same_case(edge_data.case_id, step_ids)
        if not is_valid:
            return error

        # 删除原有关系
        TestCaseStepEdge.query.filter(TestCaseStepEdge.case_id == edge_data.case_id).delete(synchronize_session=False)

        # 保存新关系
        for edge in edge_data.edges:
            step_edge = copy_to_class(edge, TestCaseStepEdge)
            step_edge.case_id = edge_data.case_id
            db.session.add(step_edge)
        db.session.commit()
        return None
    except Exception as e:
        db.session.rollback()
        return f"保存步骤关系失败: {str(e)}"


def get_step_edge_list(case_id: int):
    """
    获取步骤关系列表

    :param case_id: 用例ID
    :return:
    """
    test_case = TestCase.query.filter(TestCase.id == case_id, TestCase.is_active == 1).first()
    if not test_case:
        return None, "用例不存在或未启用"

    edges = TestCaseStepEdge.query.filter(TestCaseStepEdge.case_id == case_id).all()
    return [edge.to_dict() for edge in edges], None
