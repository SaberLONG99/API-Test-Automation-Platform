from flask import jsonify

from app.utils.response_code import get_message, ResponseCode


def success(data=None, message=None):
    """
    响应成功

    :param data: 返回值
    :param message: 描述
    :return: jsonify
    """
    return jsonify({
        "code": 0,
        "message": message or get_message(ResponseCode.SUCCESS),
        "data": data
    })


def fail(code=1, data=None, message=None):
    """
    失败响应
    :param code:
    :param data:
    :param message:
    :return:
    """
    return jsonify({
        "code": code,
        "message": message or get_message(code),
        "data": data
    })
