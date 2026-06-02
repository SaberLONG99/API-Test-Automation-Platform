from datetime import datetime

from app import db
from app.utils.tools import format_class_to_dict


class TestCase(db.Model):
    """
    测试用例表模型
    """
    __test__ = False  # 避免被 pytest 识别为测试类
    __tablename__ = "test_cases"

    __table_args__ = {
        "comment": "测试用例表"
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment="测试用例ID")
    project_id = db.Column(db.Integer, nullable=False, comment="所属项目ID")
    name = db.Column(db.String(100), nullable=False, comment="测试用例名称")
    description = db.Column(db.String(225), comment="测试用例描述")
    is_active = db.Column(db.Integer, default=1, comment="是否启用")
    created_at = db.Column(db.DateTime, default=datetime.now, comment="创建时间")
    modify_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")

    def to_dict(self):
        return format_class_to_dict(self)

