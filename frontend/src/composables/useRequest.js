import { ref } from 'vue'

export async function requestWrapper(requestFn) {
    try {
        const result = await requestFn()

        return {
            result,
            error: null
        }
    } catch (error) {
        console.error('请求失败：', error)

        return {
            result: null,
            error
        }
    }
}