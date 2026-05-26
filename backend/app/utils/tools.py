import dataclasses
from datetime import datetime


def copy_values(source, target):
    """
    类之间的复制

    :param source: 来源
    :param target: 目标
    :return:
    """
    for key, value in vars(source).items():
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


def format_class_to_dict(data: dataclasses):
    """
    格式化类转dict
    :param data: 类
    :return: dict
    """
    data_dict = data.__dict__.copy()
    data_dict.pop("_sa_instance_state", None)
    data_dict.pop("password_hash", None)
    if data_dict.get("created_at"):
        data_dict["created_at"] = format_time(data_dict["created_at"])
    if data_dict.get("modify_time"):
        data_dict["modify_time"] = format_time(data_dict["modify_time"])
    return data_dict


def format_time(time_data: datetime):
    if not time_data:
        return None
    return time_data.strftime("%Y-%m-%d %H:%M:%S")
