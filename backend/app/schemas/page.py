from pydantic import BaseModel, Field


class PageInfoRequest(BaseModel):
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=10, ge=1, le=100, description="每页数量")


class PageInfoResponse(BaseModel):
    """
    返回时分页信息
    """
    total: int = Field(default=0, ge=0, description="总数")
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=10, ge=1, le=100, description="每页数量")

    def to_dict(self):
        return {
            "total": self.total,
            "page": self.page,
            "page_size": self.page_size,
            "page_total": self.total // self.page_size + 1 if self.total % self.page_size
            else self.total // self.page_size
        }
