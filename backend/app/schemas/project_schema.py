from dataclasses import dataclass, field
from typing import Optional

from app.schemas.page import PageInfoRequest


@dataclass
class CreateProjectRequest:
    """
    创建项目入参
    """

    name: str = field(metadata={
        "required": True,
        "label": "项目名"
    })

    base_url: str = field(metadata={
        "required": True,
        "label": "项目基础地址"
    })

    description: Optional[str] = field(default=None, metadata={
        "required": True,
        "label": "项目描述"
    })


@dataclass
class GetProjectRequest:
    """
    项目列表查询入参
    """
    page_info: PageInfoRequest = field(metadata={
        "required": True,
        "label": "分页信息"
    })

    name: Optional[str] = field(default=None, metadata={
        "required": False,
        "label": "项目名称"
    })
