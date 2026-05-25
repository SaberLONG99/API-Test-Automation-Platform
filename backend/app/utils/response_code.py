class ResponseCode:
    """
    统一响应码和响应信息。
    """

    SUCCESS = 0
    ERROR = 1

    PARAM_NOT_JSON = 40000
    PARAM_REQUIRED = 40001
    PARAM_TYPE_ERROR = 40002
    LOGIN_FAILED = 40003

    TOKEN_MISSING = 40101
    TOKEN_INVALID = 40102
    USER_NOT_FOUND = 40103
    USER_DISABLED = 40104


RESPONSE_MESSAGES = {
    ResponseCode.SUCCESS: "ok",
    ResponseCode.ERROR: "error",

    ResponseCode.PARAM_NOT_JSON: "请求参数必须是 JSON 对象",
    ResponseCode.PARAM_REQUIRED: "参数不能为空",
    ResponseCode.PARAM_TYPE_ERROR: "参数类型错误",
    ResponseCode.LOGIN_FAILED: "登录失败",

    ResponseCode.TOKEN_MISSING: "未登录或 token 缺失",
    ResponseCode.TOKEN_INVALID: "token 无效或已过期",
    ResponseCode.USER_NOT_FOUND: "用户不存在",
    ResponseCode.USER_DISABLED: "用户已禁用",
}


def get_message(code):
    """
    根据响应码获取默认响应信息。
    """
    return RESPONSE_MESSAGES.get(code, "未知错误")