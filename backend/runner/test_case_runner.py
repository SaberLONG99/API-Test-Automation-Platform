import os
import sys

import allure

# 让 pytest 能找到 app 包
sys.path.insert(0, os.getcwd())

from app import create_app, db
from app.models.test_cases import TestCase
from app.services.run_service import run_case_by_id


def test_run_case():
    """
    pytest测试用例执行
    :return:
    """
    case_id = os.getenv("CASE_ID")
    assert case_id, "CASE_ID环境变量未设置"
    app = create_app()
    with app.app_context():
        test_case = db.session.get(TestCase, int(case_id))

        if test_case:
            allure.dynamic.title(test_case.name)
            allure.dynamic.description(test_case.description or "")

        result = run_case_by_id(int(case_id))
    assert result["success"] is True
