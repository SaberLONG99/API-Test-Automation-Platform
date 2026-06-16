<script setup>
import { ref, reactive } from 'vue'
import { getInterfaceListApi, createInterfaceApi } from "../api/interface";
import { requestWrapper } from "../composables/useRequest"

const props = defineProps({
    projectId: {
        type: Number,
        required: true
    }
})

const interfaceList = ref([])
const interfaceLoading = ref(false)
const errorMessage = ref('')

async function loadInterfaceList() {
    interfaceLoading.value = true
    const { result, error } = await requestWrapper(() =>
        getInterfaceListApi({
            project_id: props.projectId,
            page_info: {
                page: 1,
                page_size: 10
            }
        })
    )
    interfaceLoading.value = false
    if (result) {
        interfaceList.value = result.data.list
    } else {
        errorMessage.value = error.message
    }
}

loadInterfaceList()

const showCreateForm = ref(false)
const createLoading = ref(false)
const createForm = reactive({
    name: '',
    method: 'POST',
    path: '',
    description: ''
})

function openCreateForm() {
    showCreateForm.value = true
}

function closeCreateForm() {
    showCreateForm.value = false
}

async function handleCreateInterface() {
    errorMessage.value = ''

    if (!createForm.name) {
        errorMessage.value = '请输入接口名称'
        return
    }

    if (!createForm.method) {
        errorMessage.value = '请选择请求方式'
        return
    }

    if (!createForm.path) {
        errorMessage.value = '请输入接口路径'
        return
    }

    createLoading.value = true

    const { result, error } = await requestWrapper(() =>
        createInterfaceApi({
            project_id: props.projectId,
            name: createForm.name,
            method: createForm.method,
            path: createForm.path,
            description: createForm.description
        })
    )

    createLoading.value = false

    createForm.name = ''
    createForm.method = 'POST'
    createForm.path = ''
    createForm.description = ''

    if (error) {
        errorMessage.value = error.message
        return
    }
    closeCreateForm()
    loadInterfaceList()
}

</script>

<template>
    <div>
        <div class="content-header">
            <div>
                <h3>接口管理</h3>
            </div>

            <button class="primary-button" @click="openCreateForm">新增接口</button>
        </div>

        <div v-if="showCreateForm" class="create-panel">
            <h3>新增接口</h3>
            <div class="form-item">
                <label>接口名称</label>
                <input v-model="createForm.name" placeholder="请输入接口名称">
            </div>

            <div class="form-item">
                <label>请求方式</label>
                <select v-model="createForm.method">
                    <option value="GET">GET</option>
                    <option value="POST">POST</option>
                    <option value="PUT">PUT</option>
                    <option value="DELETE">DELETE</option>
                </select>
            </div>

            <div class="form-item">
                <label>接口路径</label>
                <input v-model="createForm.path" placeholder="例如：/api/auth/login" />
            </div>

            <div class="form-item">
                <label>描述</label>
                <input v-model="createForm.description" placeholder="请输入接口描述" />
            </div>

            <div class="form-actions">
                <button class="secondary-button" @click="closeCreateForm">取消</button>
                <button class="primary-button" :disabled="createLoading" @click="handleCreateInterface">
                    {{ createLoading ? '保存中' : '保存' }}
                </button>
            </div>
        </div>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
        <p v-if="interfaceLoading">接口加载中...</p>

        <table v-else class="data-table">
            <thead>
                <tr>
                    <th>接口名称</th>
                    <th>请求方式</th>
                    <th>接口路径</th>
                    <th>描述</th>
                    <th>状态</th>
                </tr>
            </thead>

            <tbody>
                <tr v-for="item in interfaceList" :key="item.id">
                    <td>{{ item.name }}</td>
                    <td>{{ item.method }}</td>
                    <td>{{ item.path }}</td>
                    <td>{{ item.description || '-' }}</td>
                    <td>{{ item.is_active === 1 ? '启用' : '禁用' }}</td>
                </tr>
            </tbody>
        </table>
    </div>
</template>

<style scoped>
.create-panel {
    margin-bottom: 20px;
    padding: 20px;
    background: #ffffff;
    border: 1px solid #e5e7eb;
}

.create-panel h3 {
    margin: 0 0 16px;
    font-size: 18px;
    color: #111827;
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

.form-item input,
.form-item select {
    width: 100%;
    box-sizing: border-box;
    height: 40px;
    padding: 0 12px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    font-size: 14px;
    background: #ffffff;
}

.form-actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
}

.secondary-button {
    width: auto;
    height: 40px;
    padding: 0 16px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    background: #ffffff;
    color: #374151;
    cursor: pointer;
}

.primary-button:disabled {
    background: #93c5fd;
    cursor: not-allowed;
}

.content-header {
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.content-header h3 {
    margin: 0 0 8px;
    font-size: 18px;
    color: #111827;
}

.content-header p {
    margin: 0;
    color: #6b7280;
}

.primary-button {
    width: auto;
    height: 40px;
    padding: 0 16px;
    border: none;
    border-radius: 6px;
    background: #2563eb;
    color: #ffffff;
    cursor: pointer;
}

.error-message {
    margin: 0 0 16px;
    color: #dc2626;
    font-size: 14px;
}

.data-table {
    width: 100%;
    border-collapse: collapse;
    background: #ffffff;
    border: 1px solid #e5e7eb;
}

.data-table th,
.data-table td {
    padding: 12px 16px;
    border-bottom: 1px solid #e5e7eb;
    text-align: left;
    font-size: 14px;
}

.data-table th {
    background: #f9fafb;
    color: #374151;
    font-weight: 600;
}

.data-table td {
    color: #4b5563;
}

.data-table tr:last-child td {
    border-bottom: none;
}
</style>