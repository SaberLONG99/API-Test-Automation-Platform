from datetime import datetime

from app import db
from app.utils.tools import format_class_to_dict


class Api(db.Model):
    """
    接口表模型
    """
    __tablename__ = "apis"

    __table_args__ = {
        "comment": "接口表"
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment="接口ID")
    project_id = db.Column(db.Integer, nullable=False, comment="所属项目ID")
    name = db.Column(db.String(100), nullable=False, comment="接口名称")
    method = db.Column(db.String(20), nullable=False, comment="请求方式")
    path = db.Column(db.String(225), nullable=False, comment="接口路径")
    description = db.Column(db.String(225), comment="接口描述")
    is_active = db.Column(db.Integer, default=1, comment="是否启用")
    created_at = db.Column(db.DateTime, default=datetime.now, comment="创建时间")
    modify_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")

    def to_dict(self):
        return format_class_to_dict(self)

