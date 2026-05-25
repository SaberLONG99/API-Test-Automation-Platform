from dataclasses import dataclass, field


@dataclass
class LoginRequest:
    """
    登录接口入参
    """
    username: str = field(metadata={
        "required": True,
        "label": "用户名"
    })

    password: str = field(metadata={
        "required": True,
        "label": "密码"
    })
