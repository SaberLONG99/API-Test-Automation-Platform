from dataclasses import fields, is_dataclass
from functools import wraps
from typing import Union, get_args, get_origin

from flask import request

from app.utils.response import fail
from app.utils.response_code import ResponseCode


def is_optional_type(field_type):
    """
    判断字段类型是不是optional
    :param field_type: 字段类型
    :return:
    """
    return get_origin(field_type) is Union and type(None) in get_args(field_type)


def get_real_type(field_type):
    """
    获取真实数据类型
    :param field_type: 数据类型
    :return:
    """
    if is_optional_type(field_type):
        return [item for item in get_args(field_type) if item is not type(None)][0]
    return field_type


def build_schema(schema_class, data):
    """
    根据 dataclass 入参类构造对象，并做基础校验。

    :param schema_class: 构造对象
    :param data: 对象信息
    :return:
    """
    if not isinstance(data, dict):
        return fail(code=ResponseCode.PARAM_NOT_JSON)

    clean_data = {}

    for item in fields(schema_class):
        field_name = item.name
        field_type = item.type
        required = item.metadata.get("required", False)
        label = item.metadata.get("label", field_name)

        value = data.get(field_name)

        if required and (value is None or value == ""):
            return None, f"{label}不能为空", ResponseCode.PARAM_REQUIRED

        if value is None:
            clean_data[field_name] = None
            continue

        real_type = get_real_type(field_type)

        if is_dataclass(real_type):
            child_body, error, code = build_schema(real_type, value)
            if error:
                return None, error, code
            clean_data[field_name] = child_body
            continue

        if not isinstance(value, real_type):
            return None, f"{label}类型错误， 应为{real_type.__name__}", ResponseCode.PARAM_TYPE_ERROR

        clean_data[field_name] = value

    body = schema_class(**clean_data)

    if hasattr(body, "check") and callable(body.check):
        body.check()
    return body, None, None


def validate_body(schema_class, arg_name="body"):
    """
    校验入参的装饰器
    :param arg_name: 传给接口函数的参数名
    :param schema_class: 输入类
    :return:
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            data = request.get_json(silent=True) or {}

            body, error, code = build_schema(schema_class, data)
            if error:
                return fail(code, message=error)

            kwargs[arg_name] = body

            return func(*args, **kwargs)

        return wrapper

    return decorator
