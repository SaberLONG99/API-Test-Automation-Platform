from app import db
from app.models.project import Project
from app.models.user import User
from app.schemas.page import PageInfoResponse
from app.schemas.project_schema import CreateProjectRequest, GetProjectRequest, UpdateProjectRequest
from app.utils.tools import copy_to_class, copy_values


def get_project_detail(project_id: int):
    """
    获取项目详情

    :param project_id: 项目ID
    :return: 项目信息
    """
    project = Project.query.get(project_id)

    if not project:
        return None, "项目不存在"
    return project.to_dict(), None


def update_project(project_data: UpdateProjectRequest):
    """
    更新项目信息

    :param project_data: 项目信息
    :return:
    """
    project = Project.query.get(project_data.id)
    if not project:
        return None, "项目不存在"

    exists = Project.query.filter(Project.name == project_data.name, Project.id != project_data.id).first()
    if exists:
        return None, "项目名已存在"

    project = copy_values(project_data, project)
    db.session.commit()
    return project.to_dict(), None


def delete_project(project_id: int):
    """
    删除项目

    :param project_id: 项目id
    :return:
    """
    project = Project.query.get(project_id)
    if not project:
        return "项目不存在"

    db.session.delete(project)
    db.session.commit()
    return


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
