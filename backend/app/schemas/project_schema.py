from typing import Optional

from pydantic import Field, BaseModel, field_validator

from app.schemas.page import PageInfoRequest


class ProjectIdRequest(BaseModel):
    """
    项目ID入参
    """
    id: int = Field(..., ge=1, description="项目ID")


class UpdateProjectRequest(BaseModel):
    """
    编辑项目入参
    """
    id: int = Field(..., ge=1, description="项目id")
    name: str = Field(..., min_length=1, description="项目名")
    description: Optional[str] = Field(default=None, max_length=50, description="项目描述")
    is_active: int = Field(default=1, ge=0, le=1, description="是否启用")


class CreateProjectRequest(BaseModel):
    """
    创建项目入参
    """
    name: str = Field(..., description="项目名称")

    base_url: str = Field(..., description="基础地址")

    description: Optional[str] = Field(default=None, max_length=50, description="描述")


class GetProjectRequest(BaseModel):
    name: Optional[str] = Field(default=None, description="项目名称")
    page_info: PageInfoRequest = Field(..., description="分页信息")
