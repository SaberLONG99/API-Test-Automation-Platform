import request from '../utils/request'


export function getTestCaseListApi(data) {
    return request.post('/api/test-case/get-test-case-list', data)
}

export function createTestCaseApi(data) {
    return request.post('/api/test-case/create-test-case', data)
}

export function getStepListApi(data) {
    return request.post('/api/test-case/get-step-list', data)
}

export function createStepApi(data) {
    return request.post('/api/test-case/create-step', data)
}

export function getStepDetailApi(data) {
    return request.post('/api/test-case/get-step-detail', data)
}

export function updateStepApi(data) {
    return request.post('/api/test-case/update-step', data)
}

export function deleteStepApi(data) {
    return request.post('/api/test-case/delete-step', data)
}

export function getStepEdgeListApi(data) {
    return request.post('/api/test-case/get-step-edge-list', data)
}

export function saveStepEdgesApi(data) {
    return request.post('/api/test-case/save-step-edges', data)
}