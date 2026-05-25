from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PageInfoRequest:
    """
    查询时的分页信息
    """
    page: Optional[int] = field(default=1, metadata={
        "required": False,
        "label": "页码"
    })

    page_size: Optional[int] = field(default=10, metadata={
        "required": False,
        "label": "每页数量"
    })

    def check(self):
        if self.page < 1:
            self.page = 1

        if self.page_size < 1:
            self.page_size = 10

        if self.page_size > 100:
            self.page_size = 100


@dataclass
class PageInfoResponse:
    """
    返回时分页信息
    """
    page_total: int = field(default=0, metadata={
        "required": True,
        "label": "总页数"
    })

    page: Optional[int] = field(default=1, metadata={
        "required": False,
        "label": "页码"
    })

    page_size: Optional[int] = field(default=10, metadata={
        "required": False,
        "label": "每页数量"
    })

    def to_dict(self):
        return {
            "page_total": self.page_total,
            "page": self.page,
            "page_size": self.page_size
        }
