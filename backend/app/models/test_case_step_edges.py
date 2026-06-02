from datetime import datetime

from app import db
from app.utils.tools import format_class_to_dict


class TestCaseStepEdge(db.Model):
    """
    测试用例步骤边表模型
    """
    __test__ = False
    __tablename__ = "test_case_step_edges"

    __table_args__ = {
        "comment": "测试用例步骤边表"
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment="记录ID")
    case_id = db.Column(db.Integer, nullable=False, comment="测试用例ID")
    source_step_id = db.Column(db.Integer, nullable=False, comment="来源步骤ID")
    target_step_id = db.Column(db.Integer, nullable=False, comment="目标步骤ID")
    condition = db.Column(db.JSON, nullable=True, comment="条件")
    is_active = db.Column(db.Integer, default=1, comment="是否启用")
    created_at = db.Column(db.DateTime, default=datetime.now, comment="创建时间")
    modify_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")

    def to_dict(self):
        return format_class_to_dict(self)

