import axios from 'axios'

const request = axios.create({
    baseURL: 'http://127.0.0.1:5000',
    timeout: 10000
});

request.interceptors.request.use((config) => {
    const token = localStorage.getItem('token')

    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }
    return config
})

request.interceptors.response.use(
    (response) =>{
        const result = response.data
        if (result.code != 0) {
            return Promise.reject(new Error(result.message || '请求失败'))
        }
        return result
    },
    (error) => {
        return Promise.reject(error)
    }
)

export default request