from datetime import datetime

from app.extensions import db
from ..utils.tools import format_time


class User(db.Model):
    """
    用户表模型

    db.Model 表示这是一个数据库表模型。
    SQLAlchemy 会根据这个类生成 users 表。
    """
    # 指定数据库表名
    __tablename__ = "users"

    # 表注释
    __table_args__ = {
        "comment": "用户表"
    }

    # 表字段
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment="用户ID")
    username = db.Column(db.String(50), unique=True, nullable=False, comment="用户名")
    password_hash = db.Column(db.String(255), nullable=False, comment="用户密码（加密）")
    nickname = db.Column(db.String(50), comment="昵称")
    is_admin = db.Column(db.Integer, default=0, comment="是否是管理员")
    is_active = db.Column(db.Integer, default=1, comment="是否激活")
    created_at = db.Column(db.DateTime, default=datetime.now)
    modify_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        data = self.__dict__.copy()
        data.pop("_sa_instance_state", None)
        data.pop("password_hash", None)
        data["created_at"] = format_time(data["created_at"])
        data["modify_time"] = format_time(data["modify_time"])
        return data
