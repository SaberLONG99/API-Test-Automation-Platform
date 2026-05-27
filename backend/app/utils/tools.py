import dataclasses
from datetime import datetime

from pydantic import BaseModel


def get_sql_page(page: int, page_size: int):
    """
    sql分页查询参数
    :param page: 页码
    :param page_size: 分页大小
    :return: offset
    """
    return (page - 1) * page_size


def copy_values(source, target, exclude_none=False, exclude=None):
    """
    类之间的复制

    :param exclude: 不需要复制的字段集合，比如 {"id", "created_at"}
    :param exclude_none: 是否忽略 None 值
    :param source: 来源
    :param target: 目标
    :return:
    """
    exclude = exclude or set()

    if isinstance(source, BaseModel):
        data = source.model_dump()
    elif isinstance(source, dict):
        data = source
    else:
        data = vars(source)

    for key, value in data.items():
        if key in exclude:
            continue
        if exclude_none and value is None:
            continue
        if hasattr(target, key):
            setattr(target, key, value)
    return target


def copy_to_class(source, target_cls):
    """
    类之间的复制
    :param source: 来源类
    :param target_cls: 目标类
    :return: target
    """
    target = target_cls()
    for key, value in vars(source).items():
        if hasattr(target, key):
            setattr(target, key, value)
    return target


def format_class_to_dict(data):
    """
    格式化类转dict
    :param data: 类
    :return: dict
    """
    data_dict = {}

    for column in data.__table__.columns:
        key = column.name
        value = getattr(data, key)

        if key == "password_hash":
            continue

        if isinstance(value, datetime):
            value = format_time(value)

        data_dict[key] = value

    return data_dict


def format_time(time_data: datetime):
    if not time_data:
        return None
    return time_data.strftime("%Y-%m-%d %H:%M:%S")
