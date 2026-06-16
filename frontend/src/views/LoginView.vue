<script setup>
import { reactive, ref } from 'vue';
import { useRouter } from "vue-router";
import { loginApi } from '../api/auth'

const router = useRouter()

const loginForm = reactive({
    username: 'admin',
    password: 'admin'
})

const errorMessage = ref('')
const loading = ref(false)

async function handleLogin() {
    errorMessage.value = '';

    if (!loginForm.username) {
        errorMessage.value = '请输入用户名';
        return
    }

    if (!loginForm.password) {
        errorMessage.value = '请输入密码';
        return
    }

    loading.value = true;

    try {
        const result = await loginApi({
            username: loginForm.username,
            password: loginForm.password
        })
        console.log('登录请求响应：', result.data);

        localStorage.setItem('token', result.data.token)
        localStorage.setItem('user', JSON.stringify(result.data.user))

        router.push('/')
    } catch (error) {
        console.error('登录请求失败：', error);
        errorMessage.value = '服务器连接失败'
    } finally {
        loading.value = false;
    }
}
</script>

<template>
    <div class="page">
        <div class="login-box">
            <h1>自动化接口测试平台</h1>

            <div class="form-item">
                <label>用户名</label>
                <input v-model="loginForm.username" />
            </div>

            <div class="form-item">
                <label>密码</label>
                <input v-model="loginForm.password" type="password" />
            </div>

            <p v-if="errorMessage" class="error-message">
                {{ errorMessage }}
            </p>

            <button :disabled="loading" @click="handleLogin">
                {{ loading ? '登录中...' : '登录' }}
            </button>
        </div>
    </div>
</template>

<style scoped>
.error-message {
    margin: 0 0 16px;
    color: #dc2626;
    font-size: 14px;
}

.content {
    padding: 32px;
}

.content h2 {
    margin: 0 0 12px;
    font-size: 24px;
    color: #111827;
}

.content p {
    margin: 0;
    color: #6b7280;
}

.page {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #f5f7fb;
}

.login-box {
    width: 360px;
    padding: 32px;
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
}

.login-box h1 {
    margin: 0 0 24px;
    font-size: 24px;
    color: #1f2937;
}

.form-item {
    margin-bottom: 16px;
}

.form-item label {
    display: block;
    margin-bottom: 8px;
    font-size: 14px;
    color: #374151;
}

.form-item input {
    width: 100%;
    box-sizing: border-box;
    height: 40px;
    padding: 0 12px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    font-size: 14px;
}

button {
    width: 100%;
    height: 40px;
    border: none;
    border-radius: 6px;
    background: #2563eb;
    color: white;
    font-size: 15px;
    cursor: pointer;
}

button:disabled {
    background: #93c5fd;
    cursor: not-allowed;
}
</style>
