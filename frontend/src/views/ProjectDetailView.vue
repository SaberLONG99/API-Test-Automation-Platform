<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { requestWrapper } from "../composables/useRequest";
import { getProjectDetailApi } from "../api/project"
import InterfaceListView from "./InterfaceListView.vue"
import TestCaseListView from "./TestCaseListView.vue";

const route = useRoute()
const router = useRouter()

const projectId = Number(route.params.id)
const project = ref(null)

function backToList() {
    router.push('/')
}

const detailLoading = ref(false)
const errorMessage = ref('')

async function loadProjectDetail() {
    // 获取项目详情
    const { result, error } = await requestWrapper(() =>
        getProjectDetailApi({
            id: projectId
        })
    )
    if (result) {
        project.value = result.data
    } else {
        errorMessage.value = error.message
    }
}

const activeMenu = ref('test-case')

loadProjectDetail()
</script>

<template>
    <div>
        <button class="secondary-button" @click="backToList">返回项目列表</button>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
        <p v-if="detailLoading">项目详情加载中...</p>

        <div v-else class="project-detail-header">
            <h2>项目详情</h2>
            <p>当前项目：{{ project?.name }}</p>
        </div>

        <div class="detail-tabs">
            <button :class="{ active: activeMenu === 'test-case' }" @click="activeMenu = 'test-case'">测试用例</button>
            <button :class="{ active: activeMenu === 'api' }" @click="activeMenu = 'api'">接口管理</button>
        </div>

        <div v-if="activeMenu === 'test-case'" class="detail-panel">
            <TestCaseListView :project-id="projectId"></TestCaseListView>
        </div>

        <div v-if="activeMenu === 'api'" class="detail-panel">
            <InterfaceListView :project-id="projectId"></InterfaceListView>
        </div>
    </div>
</template>

<style scoped>
.error-message {
    margin: 16px 0;
    color: #dc2626;
    font-size: 14px;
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
    margin: 0;
    color: #4b5563;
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
</style>