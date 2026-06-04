from datetime import datetime

from app import db
from app.utils.tools import format_class_to_dict


class TestRun(db.Model):
    """
    测试执行记录模型
    """
    __test__ = False  # 让 pytest 忽略这个模型

    __tablename__ = 'test_runs'

    __table_args__ = {
        "comment": "测试执行记录表"
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment="执行记录ID")
    project_id = db.Column(db.Integer, nullable=False, comment="项目ID")
    case_id = db.Column(db.Integer, nullable=False, comment="测试用例ID")
    status = db.Column(db.String(20), nullable=False, comment="执行状态：passed/failed")
    duration_ms = db.Column(db.Integer, default=None, comment="执行耗时毫秒")
    allure_result_dir = db.Column(db.String(500), comment="Allure结果目录")
    allure_html_dir = db.Column(db.String(500), comment="Allure HTML目录")
    pytest_stdout = db.Column(db.Text, comment="pytest标准输出")
    pytest_stderr = db.Column(db.Text, comment="pytest错误输出")
    create_by = db.Column(db.Integer, nullable=False, comment="创建人")
    created_at = db.Column(db.DateTime, default=datetime.now, comment="创建时间")
    modify_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")

    def to_dict(self):
        return format_class_to_dict(self)
