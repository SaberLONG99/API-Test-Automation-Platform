import request from '../utils/request'

export function getProjectListApi(data) {
    return request.post('/api/project/get-projects', data)
}

export function createProjectApi(data) {
    return request.post('/api/project/create-project', data)
}

export function getProjectDetailApi(data) {
    return request.post('/api/project/project-detail', data)
}