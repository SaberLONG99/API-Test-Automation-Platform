import json
import os
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

import allure
import requests
from jsonpath_ng import parse

from app import db
from app.models.api import Api
from app.models.project import Project
from app.models.test_case_assertions import TestCaseAssertion
from app.models.test_case_data import TestCaseData
from app.models.test_case_step_edges import TestCaseStepEdge
from app.models.test_case_steps import TestCaseStep
from app.models.test_cases import TestCase
from app.models.test_run import TestRun
from app.models.user import User
from app.schemas.page import PageInfoResponse
from app.schemas.run_case_schema import GetRunCaseListRequest
from app.utils.tools import get_sql_page, copy_to_class

executor = ThreadPoolExecutor(max_workers=2)


def get_step_data(step_id: int):
    """
    读取步骤请求数据
    :param step_id:
    :return:
    """
    data_rows = TestCaseData.query.filter_by(step_id=step_id, is_active=1).all()
    result = {
        "headers": {},
        "params": {},
        "body": None
    }
    for row in data_rows:
        result[row.data_type] = row.content
    return result


def render_variables(data, context):
    """
    替换数据中的变量

    例如：
    "Bearer ${token}" -> "Bearer abc123"
    :param data:
    :param context:
    :return:
    """
    if data is None:
        return None
    if isinstance(data, dict):
        return {k: render_variables(v, context) for k, v in data.items()}

    if isinstance(data, list):
        return [render_variables(item, context) for item in data]

    if isinstance(data, str):
        def replace(match):
            variable_name = match.group(1)
            return str(context.get(variable_name, ""))

        return re.sub(r"\$\{(\w+)\}", replace, data)
    return data


def assert_response(response: requests.Response, assertions):
    """
    执行断言
    :param response:
    :param assertions: 断言信息
    :return:
    """
    try:
        response_json = response.json()
    except ValueError:
        response_json = None

    for item in assertions:
        step_name = f"断言: {item.assert_type} {item.operator} {item.expected}"

        with allure.step(step_name):
            actual = None

            if item.assert_type == "status_code":
                actual = response.status_code
            elif item.assert_type == "json_path":
                if response_json is None:
                    raise AssertionError(f"断言失败：响应不是有效的 JSON，无法使用 json_path 断言")
                matches = parse(item.expression).find(response_json)
                actual = matches[0].value if matches else None
            elif item.assert_type == "text":
                actual = response.text
            else:
                raise AssertionError(f"未知的断言类型：{item.assert_type}")

            if item.operator == "equals":
                assert str(actual) == str(item.expected), f"断言失败：期望 {item.expected}，实际 {actual}"

            elif item.operator == "contains":
                assert str(item.expected) in str(actual), f"断言失败：期望包含 {item.expected}，实际 {actual}"
            elif item.operator == "exists":
                assert actual is not None, f"断言失败：期望存在值，但实际为 None"
            else:
                raise AssertionError(f"未知的断言比较方式：{item.operator}")


def extract_variables(response_json, extract_rules):
    """
    从响应中提取变量

    :param response_json:
    :param extract_rules:
    :return:
    """
    result = {}

    if not extract_rules:
        return result

    for name, expression in extract_rules.items():
        matches = parse(expression).find(response_json)
        if matches:
            result[name] = matches[0].value if matches else None
    return result


def run_step(project: Project, step: TestCaseStep, context):
    """
    执行当个步骤

    :param project: 项目信息
    :param step: 步骤信息
    :param context: 公共信息
    :return:
    """
    with allure.step(f"执行步骤: {step.name}"):
        api = Api.query.filter_by(id=step.api_id, is_active=1).first()
        if not api:
            raise AssertionError(f"步骤 {step.name} 对应接口不存在或未启用")

        step_data = get_step_data(step.id)

        # 数据补充
        headers = render_variables(step_data["headers"], context)
        params = render_variables(step_data["params"], context)
        body = render_variables(step_data["body"], context)
        url = f"{project.base_url}{api.path}"
        request_info = {
            "method": api.method,
            "url": url,
            "headers": headers,
            "params": params,
            "body": body
        }
        attach_json("请求信息", request_info)

        response = requests.request(method=api.method, url=url, headers=headers, params=params, json=body, timeout=10)

        try:
            response_json = response.json()
        except ValueError:
            response_json = {}

        response_info = {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "body": response_json
        }
        attach_json("响应信息", response_info)

        assertions = TestCaseAssertion.query.filter_by(step_id=step.id, is_active=1).order_by(
            TestCaseAssertion.sort_order.asc()).all()
        assert_response(response, assertions)

        extracted = extract_variables(response_json, step.extract_rules)
        context.update(extracted)

        attach_json("提取变量", extracted)
        attach_json("当前上下文", context)
        return {
            "step_id": step.id,
            "step_name": step.name,
            "status_code": response.status_code,
            "response": response_json if response_json else response.text
        }


def get_start_steps(case_id: int):
    """
    获取测试用例的起始步骤
    :param case_id:
    :return:
    """
    target_ids = {
        edge.target_step_id
        for edge in TestCaseStepEdge.query.filter(
            TestCaseStepEdge.case_id == case_id,
            TestCaseStepEdge.is_active == 1
        ).all()
    }
    if not target_ids:
        return TestCaseStep.query.filter_by(case_id=case_id, is_active=1).all()
    else:
        start_steps = TestCaseStep.query.filter(
            TestCaseStep.case_id == case_id,
            TestCaseStep.is_active == 1,
            ~TestCaseStep.id.in_(target_ids)
        ).all()
    return start_steps


def get_next_steps(case_id: int, step_ids: list[int]):
    """
    获取当前步骤的后续步骤
    :param case_id:
    :param step_ids:
    :return:
    """
    next_edges = TestCaseStepEdge.query.filter(
        TestCaseStepEdge.case_id == case_id,
        TestCaseStepEdge.source_step_id.in_(step_ids),
        TestCaseStepEdge.is_active == 1
    ).all()
    next_step_ids = [next_edge.target_step_id for next_edge in next_edges]
    next_step_ids = list(set(next_step_ids))
    next_steps = TestCaseStep.query.filter(
        TestCaseStep.id.in_(next_step_ids),
        TestCaseStep.is_active == 1
    ).all()
    return next_steps


def attach_json(name, data):
    """
    把数据作为 JSON 附件写入 Allure 报告。
    :param name:
    :param data:
    :return:
    """
    allure.attach(json.dumps(data, ensure_ascii=False, indent=2), name=name,
                  attachment_type=allure.attachment_type.JSON)


def run_case_by_id(case_id: int):
    """
    根据测试用例ID执行测试用例
    :param case_id: 测试用例ID
    :return:
    """
    test_case = TestCase.query.filter_by(id=case_id, is_active=1).first()
    if not test_case:
        raise AssertionError("测试用例不存在或未启用")

    project = Project.query.filter(
        Project.id == test_case.project_id,
        Project.is_active == 1
    ).first()

    if not project:
        raise AssertionError("项目不存在或未启用")

    context = {}
    executed = set()
    results = []

    def walk(steps):
        while steps:
            for step in steps:
                if step.id in executed:
                    continue
                result = run_step(project, step, context)
                results.append(result)
                executed.add(step.id)
            step_ids = [step.id for step in steps]
            steps = get_next_steps(case_id, step_ids)

    start_steps = get_start_steps(case_id)
    if not start_steps:
        raise AssertionError("测试用例没有起始步骤，无法执行")
    walk(start_steps)
    return {
        "success": True,
        "case_id": case_id,
        "results": results,
        "context": context
    }


def run_test_case_by_pytest(run_id: int, case_id: int):
    """
    使用 pytest 执行测试用例
    :param run_id: 执行用户
    :param case_id: 用例ID
    :return:
    """
    from app import create_app
    app = create_app()
    with app.app_context():
        try:
            start_time = time.time()
            base_dir = os.getcwd()

            timestamp = int(time.time())
            result_dir = os.path.join(base_dir, "reports", "allure-results", f"case_{case_id}_{timestamp}")
            html_dir = os.path.join(base_dir, "reports", "allure-html", f"case_{case_id}_{timestamp}")

            os.makedirs(result_dir, exist_ok=True)
            os.makedirs(html_dir, exist_ok=True)

            env = os.environ.copy()
            env["CASE_ID"] = str(case_id)

            pytest_cmd = [
                "pytest",
                "-s",
                "runner/test_case_runner.py",
                f"--alluredir={result_dir}"
            ]

            pytest_result = subprocess.run(pytest_cmd, cwd=base_dir, env=env, capture_output=True, text=True)
            duration_ms = int((time.time() - start_time) * 1000)
            status = "passed" if pytest_result.returncode == 0 else "failed"

            allure_cmd = [
                "allure",
                "generate",
                result_dir,
                "-o",
                html_dir,
                "--clean"
            ]

            allure_result = subprocess.run(
                allure_cmd,
                cwd=base_dir,
                text=True,
                capture_output=True
            )

            test_run = TestRun.query.filter_by(id=run_id).first()
            if test_run:
                test_run.status = status
                test_run.duration_ms = duration_ms
                test_run.allure_result_dir = result_dir
                test_run.allure_html_dir = html_dir
                test_run.pytest_stdout = pytest_result.stdout
                test_run.pytest_stderr = pytest_result.stderr + "\n" + allure_result.stderr

                db.session.commit()
        except Exception as e:
            test_run = TestRun.query.filter_by(id=run_id).first()
            if test_run:
                test_run.status = "failed"
                test_run.pytest_stderr = str(e)
                db.session.commit()


def create_test_run(case_id: int, user: User):
    """
    创建执行记录， 初始状态 running

    :param case_id:
    :param user:
    :return:
    """
    test_case = TestCase.query.filter(TestCase.id == case_id, TestCase.is_active == 1).first()
    if not test_case:
        raise AssertionError("测试用例不存在或未启用")
    test_run = TestRun(
        case_id=case_id,
        project_id=test_case.project_id,
        status="running",
        create_by=user.id
    )
    db.session.add(test_run)
    db.session.commit()
    return test_run


def start_run_test_case(user: User, case_id: int):
    """
    异步启动测试用例执行。
    """
    test_run = create_test_run(case_id, user)

    executor.submit(run_test_case_by_pytest, test_run.id, case_id)

    return test_run.to_dict()


def get_run_list(query_info: GetRunCaseListRequest):
    """
    获取测试执行列表
    :param query_info: 查询信息
    :return:
    """
    query = (
        db.session.query(
            TestRun,
            Project.name.label("project_name"),
            TestCase.name.label("case_name")
        )
            .join(Project, TestRun.project_id == Project.id)
            .join(TestCase, TestRun.case_id == TestCase.id)
    )

    if query_info.project_id:
        query = query.filter(TestRun.project_id == query_info.project_id)

    if query_info.name:
        query = query.filter(TestCase.name.like(f"%{query_info.name}%"))

    if query_info.status:
        query = query.filter(TestRun.status == query_info.status)

    total = query.count()
    page_info = query_info.page_info

    rows = (
        query
            .order_by(TestRun.modify_time.desc())
            .offset(get_sql_page(page_info.page, page_info.page_size))
            .limit(page_info.page_size)
            .all()
    )

    run_list = []
    for run, project_name, case_name in rows:
        item = run.to_dict()
        item["project_name"] = project_name
        item["case_name"] = case_name
        run_list.append(item)

    page_info = copy_to_class(page_info, PageInfoResponse)
    page_info.total = total

    return {
        "list": run_list,
        "page_info": page_info.to_dict()
    }


def get_run_detail(run_id: int):
    """
    获取测试执行详情
    :param run_id: 执行ID
    :return:
    """
    test_run = TestRun.query.filter_by(id=run_id).first()
    if not test_run:
        return None, "测试执行记录不存在"
    result = test_run.to_dict()
    if test_run:
        report_name = os.path.basename(test_run.allure_html_dir)
        result["report_url"] = f"/report/get-report/allure-html/{report_name}/index.html"
    else:
        result["report_url"] = None
    result["allure_index"] = (
        os.path.join(test_run.allure_html_dir, "index.html")
        if test_run.allure_html_dir else None
    )
    return result, None
