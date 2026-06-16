from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.page import PageInfoRequest


class RunCaseIdRequest(BaseModel):
    id: int = Field(..., ge=1, description="执行记录ID")


class GetRunCaseListRequest(BaseModel):
    project_id: Optional[int] = Field(default=None, ge=1, description="项目ID")
    name: Optional[str] = Field(default=None, description="用例名称")
    status: Optional[str] = Field(default=None, description="执行状态")
    page_info: PageInfoRequest = Field(..., description="分页信息")
