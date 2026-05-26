from functools import wraps

from flask import request
from pydantic import ValidationError

from app.utils.response import fail
from app.utils.response_code import ResponseCode


def validate_body(schema_class, arg_name="body"):
    """
    使用 Pydantic 校验请求体。
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            data = request.get_json(silent=True) or {}

            try:
                body = schema_class(**data)
            except ValidationError as e:
                error = e.errors()[0]
                return fail(
                    code=ResponseCode.PARAM_TYPE_ERROR,
                    message=error["msg"]
                )

            kwargs[arg_name] = body

            return func(*args, **kwargs)

        return wrapper

    return decorator
