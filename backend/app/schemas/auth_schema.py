from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """
    登录接口入参
    """
    username: str = Field(..., min_length=1, description="用户名")
    password: str = Field(..., min_length=4, description="密码")
