<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from "vue-router";
import { getTestCaseListApi, createTestCaseApi } from '../api/testCase';
import { requestWrapper } from '../composables/useRequest'

const props = defineProps({
    projectId: {
        type: Number,
        required: true
    }
})

const testCaseList = ref([])
const errorMessage = ref('')

async function loadTestCaseList() {
    errorMessage.value = ''

    const { result, error } = await requestWrapper(() =>
        getTestCaseListApi({
            project_id: props.projectId,
            name: '',
            page_info: {
                page: 1,
                page_size: 10
            }
        })

    )

    if (error) {
        errorMessage.value = error.message
        return
    }

    testCaseList.value = result.data.list
}

loadTestCaseList()

const showCreateForm = ref(false)
const createLoading = ref(false)
const createForm = reactive({
    name: '',
    description: ''
})

function openCreateForm() {
    showCreateForm.value = true
}

function closeCreateForm() {
    showCreateForm.value = false
}

async function handleCreateTestCase() {
    errorMessage.value = ''

    if (!createForm.name) {
        errorMessage.value = '请输入测试用例名称'
        return
    }
    createLoading.value = true

    const { result, error } = await requestWrapper(() =>
        createTestCaseApi({
            project_id: props.projectId,
            name: createForm.name,
            description: createForm.description
        })
    )

    createLoading.value = false

    if (error) {
        errorMessage.value = error.message
        return
    }

    createForm.name = ''
    createForm.description = ''

    closeCreateForm()
    loadTestCaseList()
}

const router = useRouter()
function enterTestCase(item) {
    router.push({
        path: `/projects/${props.projectId}/test-cases/${item.id}/flow`,
        query: {
            caseName: item.name
        }
    })
}
</script>

<template>
    <div>
        <div class="content-header">
            <div>
                <h3>测试用例</h3>
            </div>

            <button class="primary-button" @click="openCreateForm">新增测试用例</button>
        </div>
    </div>

    <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>

    <div v-if="showCreateForm" class="create-panel">
        <h3>新增测试用例</h3>
        <div class="form-item">
            <label>用例名称</label>
            <input v-model="createForm.name" placeholder="请输入用例名称">
        </div>

        <div class="form-item">
            <label>描述</label>
            <input v-model="createForm.description">
        </div>

        <div class="form-action">
            <button class="secondary-button" @click="closeCreateForm">取消</button>
            <button class="primary-button" :disabled="createLoading" @click="handleCreateTestCase">
                {{ createLoading ? '保存中' : '保存' }}
            </button>
        </div>
    </div>

    <table v-else class="data-table">
        <thead>
            <tr>
                <th>用例名</th>
                <th>描述</th>
                <th>状态</th>
                <th>修改时间</th>
            </tr>
        </thead>

        <tbody>
            <tr v-for="item in testCaseList" :key="item.id">
                <td>
                    <button class="link-button" @click="enterTestCase(item)">
                        {{ item.name }}
                    </button>
                </td>
                <td>{{ item.description || '-' }}</td>
                <td>{{ item.is_active === 1 ? '启用' : '禁用' }}</td>
                <td>{{ item.modify_time }}</td>
            </tr>
        </tbody>
    </table>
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

.content-header h3 {
    margin: 0 0 8px;
    font-size: 18px;
    color: #111827;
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