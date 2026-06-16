import request from '../utils/request'

export function runTestCaseApi(data) {
    return request.post('/api/run/run-test-case', data)
}

export function getRunListApi(data) {
    return request.post('/api/run/run-list', data)
}

export function getRunDetailApi(data) {
    return request.post('/api/run/run-detail', data)
}
