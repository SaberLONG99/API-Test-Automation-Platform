from datetime import datetime

from app import db
from app.utils.tools import format_class_to_dict


class TestCaseStep(db.Model):
    """
    测试用例步骤表模型
    """
    __test__ = False
    __tablename__ = "test_case_steps"

    __table_args__ = {
        "comment": "测试用例步骤表"
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment="步骤ID")
    case_id = db.Column(db.Integer, nullable=False, comment="所属测试用例ID")
    api_id = db.Column(db.Integer, nullable=False, comment="对应接口ID")
    name = db.Column(db.String(100), nullable=False, comment="步骤名")
    extract_rules = db.Column(db.JSON, nullable=True, comment="提取变量规则")
    position_x = db.Column(db.Float, default=0, nullable=False, comment="x轴坐标")
    position_y = db.Column(db.Float, default=0, nullable=False, comment="y轴坐标")
    description = db.Column(db.String(225), comment="测试步骤描述")
    is_active = db.Column(db.Integer, default=1, comment="是否启用")
    created_at = db.Column(db.DateTime, default=datetime.now, comment="创建时间")
    modify_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")

    def to_dict(self):
        return format_class_to_dict(self)

