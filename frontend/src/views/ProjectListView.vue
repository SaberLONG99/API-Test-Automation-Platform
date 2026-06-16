<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from "vue-router";
import { getProjectListApi, createProjectApi } from '../api/project'
import { requestWrapper } from "../composables/useRequest";

const projectList = ref([])
const projectLoading = ref(false)
const errorMessage = ref('')

async function loadProjectList() {
    // 加载项目列表
    const { result, error } = await requestWrapper(() =>
        getProjectListApi({
            name: '',
            page_info: {
                page: 1,
                page_size: 10
            }
        })
    )

    if (result) {
        projectList.value = result.data.list
    } else {
        errorMessage.value = error.message
    }
}

loadProjectList()

const showCreateForm = ref(false)
const createLoading = ref(false)

const createForm = reactive({
    name: '',
    base_url: '',
    description: ''
})

function openCreateForm() {
    showCreateForm.value = true
    createForm.name = ''
    createForm.base_url = ''
    createForm.description = ''
}

function closeCreateForm() {
    showCreateForm.value = false
}

async function handleCreateProject() {
    errorMessage.value = ''
    if (!createForm.name) {
        errorMessage.value = '请输入项目名称'
        return
    }

    if (!createForm.base_url) {
        errorMessage.value = '请输入基础地址'
        return
    }

    createLoading.value = true

    try {
        await createProjectApi({
            name: createForm.name,
            base_url: createForm.base_url,
            description: createForm.description
        })

        localStorage.removeItem('projectName')
        localStorage.removeItem('projectBaseUrl')
        localStorage.removeItem('projectDescription')

        closeCreateForm()
        loadProjectList()
    } catch (error) {
        console.error('新增项目失败：', error)
        errorMessage.value = error.message || '新增项目失败'
    } finally {
        createLoading.value = false
    }
}

const router = useRouter()

function enterProject(project) {
    router.push(`/projects/${project.id}`)
}
</script>

<template>
    <div>
        <div class="content-header">
            <div>
                <h2>项目管理</h2>
                <p>项目是接口和测试用例归属入口</p>
            </div>

            <button class="primary-button" @click="openCreateForm">新增项目</button>
        </div>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>

        <p v-if="projectLoading">项目加载中...</p>

        <div v-if="showCreateForm" class="create-panel">
            <h3>新增项目</h3>
            <div class="form-item">
                <label>项目名称</label>
                <input v-model="createForm.name" placeholder="请输入项目名称">
            </div>

            <div class="form-item">
                <label>基础地址</label>
                <input v-model="createForm.base_url" placeholder="请输入项目基础地址">
            </div>

            <div class="form-item">
                <label>项目描述</label>
                <input v-model="createForm.description" placeholder="请输入项目描述">
            </div>

            <div class="form-actions">
                <button class="secondary-button" @click="closeCreateForm">
                    取消
                </button>
                <button class="primary-button" :disabled="createLoading" @click="handleCreateProject">
                    {{ createLoading ? '保存中' : '保存' }}
                </button>
            </div>
        </div>

        <table v-else class="data-table">
            <thead>
                <tr>
                    <th>项目名称</th>
                    <th>描述</th>
                    <th>状态</th>
                    <th>创建时间</th>
                </tr>
            </thead>

            <tbody>
                <tr v-for="project in projectList" :key="project.id">
                    <td>
                        <button class="link-button" @click="enterProject(project)">
                            {{ project.name }}
                        </button>
                    </td>
                    <td>{{ project.description || '-' }}</td>
                    <td>{{ project.is_active === 1 ? '启用' : '禁用' }}</td>
                    <td>{{ project.created_at }}</td>
                </tr>
            </tbody>
        </table>
    </div>
</template>

<style scoped>
.link-button {
    width: auto;
    height: auto;
    padding: 0;
    border: none;
    background: transparent;
    color: #2563eb;
    cursor: pointer;
    font-size: 14px;
}

.link-button:hover {
    text-decoration: underline;
}

.project-detail-header {
    margin-top: 20px;
    margin-bottom: 20px;
    padding: 20px;
    background: #ffffff;
    border: 1px solid #e5e7eb;
}

.project-detail-header h2 {
    margin: 0 0 8px;
    font-size: 24px;
    color: #111827;
}

.project-detail-header p {
    margin: 0 0 8px;
    color: #4b5563;
}

.project-base-url {
    font-size: 14px;
}

.detail-tabs {
    display: flex;
    gap: 8px;
    margin-bottom: 16px;
}

.detail-tabs button {
    width: auto;
    height: 40px;
    padding: 0 16px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    background: #ffffff;
    color: #374151;
    cursor: pointer;
}

.detail-tabs button.active {
    background: #2563eb;
    border-color: #2563eb;
    color: #ffffff;
}

.detail-panel {
    padding: 20px;
    background: #ffffff;
    border: 1px solid #e5e7eb;
}

.detail-panel h3 {
    margin: 0 0 12px;
    font-size: 18px;
    color: #111827;
}

.detail-panel p {
    margin: 0;
    color: #6b7280;
}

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

.form-item input {
    width: 100%;
    box-sizing: border-box;
    height: 40px;
    padding: 0 12px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    font-size: 14px;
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