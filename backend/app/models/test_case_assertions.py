from datetime import datetime

from app import db
from app.utils.tools import format_class_to_dict


class TestCaseAssertion(db.Model):
    __test__ = False  # 避免被 pytest 识别为测试类
    __tablename__ = "test_case_assertions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment="断言ID")
    step_id = db.Column(db.Integer, nullable=False, comment="对应步骤ID")
    assert_type = db.Column(db.String(100), nullable=False, comment="断言类型：status_code/json_path/headers/text")
    expression = db.Column(db.String(255), nullable=True, comment="取值表达式，例如 $.code 或 Content-Type")
    operator = db.Column(db.String(100), nullable=False, comment="比较方式：equals/contains/exists")
    expected = db.Column(db.JSON, nullable=True, comment="期望值")
    sort_order = db.Column(db.Integer, default=0, comment="排序")
    is_active = db.Column(db.Integer, default=1, comment="是否启用")
    created_at = db.Column(db.DateTime, default=datetime.now, comment="创建时间")
    modify_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")

    def to_dict(self):
        return format_class_to_dict(self)

