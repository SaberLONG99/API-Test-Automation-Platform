from app import db
from app.models.api import Api
from app.models.project import Project
from app.schemas.api_schema import CreateApiRequest, UpdateApiRequest, GetApiRequest
from app.schemas.page import PageInfoResponse
from app.utils.tools import copy_to_class, copy_values, get_sql_page


def create_api(api_data: CreateApiRequest):
    """
    创建接口

    :param api_data: 接口信息
    :return:
    """
    project = Project.query.filter(Project.id == api_data.project_id, Project.is_active == 1).first()
    if not project:
        return None, "项目未启用或不存在"

    exists = Api.query.filter(Api.project_id == api_data.project_id, Api.method == api_data.method.upper(),
                              Api.path == api_data.path).first()
    if exists:
        return None, "接口已存在"

    api = copy_to_class(api_data, Api)
    api.method = api.method.upper()

    db.session.add(api)
    db.session.commit()

    return api.to_dict(), None


def update_api(api_data: UpdateApiRequest):
    """
    更新接口

    :param api_data: 接口信息
    :return:
    """
    api = Api.query.get(api_data.id)
    if not api:
        return None, "接口不存在"

    api_data.method = api_data.method.upper()

    exists = Api.query.filter(Api.project_id == api.project_id, Api.method == api_data.method,
                              Api.path == api_data.path, Api.id != api_data.id).first()
    if exists:
        return None, "接口已存在"

    api = copy_values(api_data, api)

    db.session.commit()
    return api.to_dict(), None


def delete_api(api_id: int):
    """
    删除接口

    :param api_id: 接口id
    :return:
    """
    api = Api.query.get(api_id)
    if not api:
        return "接口不存在"

    db.session.delete(api)
    db.session.commit()
    return None


def get_api_detail(api_id: int):
    """
    获取接口详情

    :param api_id: 接口id
    :return: 接口详情
    """
    api = Api.query.get(api_id)
    if not api:
        return None, "接口不存在"

    return api.to_dict(), None


def list_api(query_info: GetApiRequest):
    """
    获取api列表

    :param query_info: 查询条件
    :return:
    """
    query = Api.query.filter(Api.project_id == query_info.project_id)

    if query_info.name:
        query = query.filter(Api.name.like(f"%{query_info.name}%"))
    if query_info.method:
        query = query.filter(Api.method == query_info.method.upper())

    total = query.count()
    page_info = query_info.page_info

    apis = (
        query
            .order_by(Api.modify_time.desc())
            .offset(get_sql_page(page_info.page, page_info.page_size))
            .limit(page_info.page_size)
            .all()
    )

    page_info = copy_to_class(page_info, PageInfoResponse)
    page_info.total = total
    return {
        "list": [api.to_dict() for api in apis],
        "page_info": page_info.to_dict()
    }
