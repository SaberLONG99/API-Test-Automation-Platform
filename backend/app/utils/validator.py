from dataclasses import fields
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


def validate_body(schema_class):
    """
    校验入参的装饰器
    :param schema_class:
    :return:
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            data = request.get_json(silent=True) or {}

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
                    return fail(code=ResponseCode.PARAM_REQUIRED, message=f"{label}不能为空")

                if value is None:
                    clean_data[field_name] = None
                    continue

                real_type = get_real_type(field_type)

                if not isinstance(value, real_type):
                    return fail(code=ResponseCode.PARAM_TYPE_ERROR, message=f"{label}类型错误， 应为{real_type.__name__}")

                clean_data[field_name] = value

            body = schema_class(**clean_data)

            return func(body, *args, **kwargs)

        return wrapper

    return decorator
