from datetime import datetime

from app import db
from app.utils.tools import format_class_to_dict


class TestCaseData(db.Model):
    """
    测试用例数据表模型
    """
    __test__ = False
    __tablename__ = "test_case_data"

    __table_args__ = {
        "comment": "测试用例数据表"
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment="数据ID")
    step_id = db.Column(db.Integer, nullable=False, comment="对应步骤ID")
    data_type = db.Column(db.String(100), nullable=False, comment="数据类型（headers / params / body）")
    content = db.Column(db.JSON, nullable=True, comment="数据内容")
    is_active = db.Column(db.Integer, default=1, comment="是否启用")
    created_at = db.Column(db.DateTime, default=datetime.now, comment="创建时间")
    modify_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")

    def to_dict(self):
        return format_class_to_dict(self)

