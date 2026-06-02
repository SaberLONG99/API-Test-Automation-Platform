from typing import Optional, Dict, Any, List

from pydantic import BaseModel, Field

from app.schemas.page import PageInfoRequest


class StepDataRequest(BaseModel):
    data_type: str = Field(..., description="数据类型：headers/params/body")
    content: Optional[Dict[str, Any]] = Field(default=None, description="数据内容")


class StepAssertionRequest(BaseModel):
    assert_type: str = Field(..., description="断言类型：header/param/body")
    expression: Optional[str] = Field(default=None, description="取值表达式")
    operator: str = Field(..., description="比较方式: equals/contains/exists")
    expected: Optional[Any] = Field(default=None, description="期望值")
    sort_order: int = Field(default=1, ge=1, description="断言排序")


class StepRequest(BaseModel):
    id: Optional[int] = Field(default=None, description="步骤ID")
    api_id: int = Field(..., ge=1, description="接口ID")
    name: str = Field(..., min_length=1, description="步骤名")
    extract_rules: Optional[Dict[str, Any]] = Field(default=None, description="提前变量规则")
    position_x: float = Field(default=0, description="x轴坐标")
    position_y: float = Field(default=0, description="y轴坐标")
    description: Optional[str] = Field(default=None, max_length=225, description="步骤描述")
    assertions: List[StepAssertionRequest] = Field(default_factory=list, description="步骤断言")
    data: List[StepDataRequest] = Field(default_factory=list, description="步骤数据")


class StepEdgeRequest(BaseModel):
    source_temp_id: str = Field(..., description="来源步骤临时ID")
    target_temp_id: str = Field(..., description="目标步骤临时ID")
    condition: Optional[Dict[str, Any]] = Field(default=None, description="边条件")


class CreateTestCaseRequest(BaseModel):
    project_id: int = Field(..., ge=1, description="项目ID")
    name: str = Field(..., min_length=1, description="用例名称")
    description: Optional[str] = Field(default=None, max_length=225, description="用例描述")


class UpdateTestCaseRequest(BaseModel):
    """
    编辑测试用例
    """
    id: int = Field(..., ge=1, description="用例ID")
    name: str = Field(..., min_length=1, description="用例名称")
    description: Optional[str] = Field(default=None, max_length=225, description="用例描述")
    is_active: int = Field(default=1, ge=0, le=1, description="是否启用")


class TestCaseIdRequest(BaseModel):
    id: int = Field(..., ge=1, description="用例ID")


class GetTestCaseRequest(BaseModel):
    project_id: int = Field(..., ge=1, description="项目ID")
    name: Optional[str] = Field(default=None, description="用例名称")
    page_info: PageInfoRequest = Field(..., description="分页信息")


class CreateStepRequest(StepRequest):
    case_id: int = Field(..., ge=1, description="测试用例ID")


class UpdateStepRequest(StepRequest):
    is_active: int = Field(default=1, ge=0, le=1, description="是否启用")


class StepIdRequest(BaseModel):
    id: int = Field(..., ge=1, description="步骤ID")


class GetStepListRequest(BaseModel):
    id: int = Field(..., ge=1, description="步骤ID")
    case_id: int = Field(..., ge=1, description="测试用例ID")


class StepEdgeItemRequest(BaseModel):
    source_step_id: int = Field(..., ge=1, description="来源步骤ID")
    target_step_id: int = Field(..., ge=1, description="目标步骤ID")
    condition: Optional[Dict[str, Any]] = Field(default=None, description="边条件")
    is_active: int = Field(default=1, ge=0, le=1, description="是否启用")


class SaveStepEdgeRequest(BaseModel):
    case_id: int = Field(..., ge=1, description="用例ID")
    edges: List[StepEdgeItemRequest] = Field(default_factory=list, description="步骤边列表")


class GetStepEdgeListRequest(BaseModel):
    case_id: int = Field(..., ge=1, description="测试用例ID")
