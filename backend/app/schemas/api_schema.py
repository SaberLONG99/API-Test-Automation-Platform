from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.page import PageInfoRequest


class ApiIdRequest(BaseModel):
    id: int = Field(..., ge=1, description="接口ID")


class CreateApiRequest(BaseModel):
    project_id: int = Field(..., ge=1, description="项目ID")
    name: str = Field(..., min_length=1, description="接口名")
    method: str = Field(..., min_length=1, description="接口请求方法")
    path: str = Field(..., min_length=1, description="接口地址")
    description: Optional[str] = Field(default=None, max_length=225, description="接口描述")


class UpdateApiRequest(BaseModel):
    id: int = Field(..., ge=1, description="接口ID")
    name: str = Field(..., min_length=1, description="接口名")
    method: str = Field(..., min_length=1, description="请求方法")
    path: str = Field(..., min_length=1, description="接口路径")
    description: Optional[str] = Field(default=None, max_length=225, description="接口描述")
    is_active: int = Field(default=1, ge=0, le=1, description="是否启用")


class GetApiRequest(BaseModel):
    project_id: int = Field(..., ge=1, description="项目ID")
    name: Optional[str] = Field(default=None, description="接口名称")
    method: Optional[str] = Field(default=None, description="请求方式")
    page_info: PageInfoRequest = Field(..., description="分页信息")

