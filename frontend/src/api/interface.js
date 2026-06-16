import request from '../utils/request'


export function getInterfaceListApi(data) {
    return request.post('/api/interface/get-api-list', data)
}

export function createInterfaceApi(data) {
    return request.post('/api/interface/create-api', data)
}