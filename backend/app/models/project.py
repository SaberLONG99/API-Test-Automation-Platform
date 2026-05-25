from datetime import datetime

from app import db
from app.utils.tools import format_time, format_class_to_dict


class Project(db.Model):
    """
    测试项目表模型
    """
    __tablename__ = "projects"

    __table_args__ = {
        "comment": "测试项目表"
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment="项目ID")
    name = db.Column(db.String(100), nullable=False, unique=True, comment="项目名称")
    description = db.Column(db.String(255), comment="项目描述")
    base_url = db.Column(db.String(255), nullable=False, comment="项目基础地址")
    created_by = db.Column(db.Integer, nullable=False, comment="创建人用户ID")
    is_active = db.Column(db.Integer, default=1, comment="是否启用")
    created_at = db.Column(db.DateTime, default=datetime.now, comment="创建时间")
    modify_time = db.Column(
        db.DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="修改时间"
    )

    def to_dict(self):
        return format_class_to_dict(self)
