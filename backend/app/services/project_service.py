from app import db
from app.models.project import Project
from app.models.user import User
from app.schemas.page import PageInfoResponse
from app.schemas.project_schema import CreateProjectRequest, GetProjectRequest
from app.utils.tools import copy_to_class


def create_project(project_data: CreateProjectRequest, current_user: User):
    """
    创建项目

    :param project_data: 项目信息
    :param current_user: 当前用户
    :return:
    """
    exists = Project.query.filter_by(name=project_data.name).first()

    if exists:
        return None, "项目已存在"

    project = copy_to_class(project_data, Project)
    project.created_by = current_user.id

    db.session.add(project)
    db.session.commit()
    return project.to_dict(), None


def list_project(query_info: GetProjectRequest):
    """
    获取项目列表

    :return:
    """
    query = Project.query
    if query_info.name:
        query = query.filter(Project.name.like(f"%{query_info.name}%"))
    total = query.count()

    page_info = query_info.page_info
    projects = (
        query
            .order_by(Project.modify_time.desc())
            .offset((page_info.page - 1) * page_info.page_size)
            .limit(page_info.page_size)
            .all()
    )
    page_info = copy_to_class(page_info, PageInfoResponse)
    page_info.total = total
    return {
        "list": [project.to_dict() for project in projects],
        "page_info": page_info.to_dict()
    }
