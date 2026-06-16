<script setup>
import { ref, reactive, onMounted, onUnmounted } from "vue";

import { requestWrapper } from '../composables/useRequest';
import { getRunListApi, getRunDetailApi } from "../api/run";

const errorMessage = ref('')
const runList = ref([])

const filterInfo = reactive({
    projectId: null,
    name: null,
    status: null,
    pageInfo: {
        page: 1,
        pageSize: 10
    }
})

async function loadRunList() {
    errorMessage.value = ''

    const { result, error } = await requestWrapper(() =>
        getRunListApi({
            project_id: filterInfo.projectId,
            name: filterInfo.name,
            status: filterInfo.status,
            page_info: {
                page: filterInfo.pageInfo.page,
                page_size: filterInfo.pageInfo.page_size
            }
        })
    )

    if (error) {
        errorMessage.value = error.message
        return
    }

    runList.value = result.data.list

    const hasRunning = runList.value.some((item) => item.status === 'running')
    if (hasRunning) {
        startAutoRefresh()
    } else {
        stopAutoRefresh()
    }
}

let refreshTimer = null
function startAutoRefresh() {
    stopAutoRefresh()

    refreshTimer = setInterval(() => {
        const hasRunning = runList.value.some((item) => item.status === 'running')

        if (hasRunning) {
            loadRunList()
        } else {
            stopAutoRefresh()
        }

    }, 3000);
}

function stopAutoRefresh() {
    if (refreshTimer) {
        clearInterval(refreshTimer)
        refreshTimer = null
    }
}

const runDetail = ref(null)
const showRunDetailDrawer = ref(false)
const loadingRunDetail = ref(false)
async function getRunDetail(runId) {
    errorMessage.value = ''
    loadingRunDetail.value = true
    showRunDetailDrawer.value = true
    runDetail.value = null

    const { result, error } = await requestWrapper(() =>
        getRunDetailApi({
            id: Number(runId)
        })
    )

    loadingRunDetail.value = false

    if (error) {
        errorMessage.value = error.message
        return
    }

    runDetail.value = result.data
}

function closeRunDetailDrawer() {
    showRunDetailDrawer.value = false
    runDetail.value = null
}

function getReportUrl(reportUrl) {
    if (!reportUrl) {
        return ''
    }

    if (reportUrl.startsWith('http')) {
        return reportUrl
    }

    return `http://127.0.0.1:5000${reportUrl}`
}

onMounted(() => {
    loadRunList()
})

onUnmounted(() => {
    stopAutoRefresh()
})

</script>

<template>
    <div>
        <div class="content-header">
            <div>
                <h2>执行记录</h2>
                <p>查看用例执行记录</p>
            </div>

            <button class="primary-button" @click="loadRunList">
                刷新
            </button>
        </div>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>

        <table v-if="runList" class="data-table">
            <thead>
                <tr>
                    <th>项目名称</th>
                    <th>用例名称</th>
                    <th>用例状态</th>
                    <th>用例修改时间</th>
                </tr>
            </thead>

            <tbody>
                <tr v-for="run in runList" :key="run.id">
                    <td>
                        {{ run.project_name }}
                    </td>
                    <td>
                        <button class="link-button" @click="getRunDetail(run.id)">
                            {{ run.case_name }}
                        </button>
                    </td>
                    <td>{{ run.status }}</td>
                    <td>{{ run.modify_time }}</td>
                </tr>
            </tbody>
        </table>

        <div v-if="showRunDetailDrawer" class="drawer-mask" @click="closeRunDetailDrawer"></div>

        <aside v-if="showRunDetailDrawer" class="run-detail-drawer">
            <div class="drawer-header">
                <h3>执行详情</h3>
                <button class="secondary-button" @click="closeRunDetailDrawer">关闭</button>
            </div>

            <p v-if="loadingRunDetail">详情加载中...</p>

            <div v-else-if="runDetail" class="detail-content">
                <div class="detail-item">
                    <label>执行ID</label>
                    <p>{{ runDetail.id }}</p>
                </div>

                <div class="detail-item">
                    <label>状态</label>
                    <p>{{ runDetail.status }}</p>
                </div>

                <div class="detail-item">
                    <label>耗时</label>
                    <p>{{ runDetail.duration_ms || '-' }} ms</p>
                </div>

                <div class="detail-item">
                    <label>创建时间</label>
                    <p>{{ runDetail.created_at }}</p>
                </div>

                <div class="detail-item">
                    <label>修改时间</label>
                    <p>{{ runDetail.modify_time }}</p>
                </div>

                <div class="detail-item">
                    <label>pytest stdout</label>
                    <pre>{{ runDetail.pytest_stdout || '-' }}</pre>
                </div>

                <div class="detail-item">
                    <label>pytest stderr</label>
                    <pre>{{ runDetail.pytest_stderr || '-' }}</pre>
                </div>

                <a v-if="runDetail.report_url" class="report-link" :href="getReportUrl(runDetail.report_url)"
                    target="_blank">
                    打开 Allure 报告
                </a>
            </div>
        </aside>
    </div>
</template>

<style>
.drawer-mask {
    position: fixed;
    inset: 0;
    background: rgba(15, 23, 42, 0.35);
    z-index: 20;
}

.run-detail-drawer {
    position: fixed;
    top: 0;
    right: 0;
    width: 480px;
    height: 100vh;
    padding: 24px;
    background: #ffffff;
    box-shadow: -12px 0 30px rgba(15, 23, 42, 0.18);
    z-index: 21;
    overflow-y: auto;
}

.drawer-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
}

.drawer-header h3 {
    margin: 0;
    color: #111827;
    font-size: 20px;
}

.detail-item {
    margin-bottom: 16px;
}

.detail-item label {
    display: block;
    margin-bottom: 6px;
    color: #6b7280;
    font-size: 13px;
}

.detail-item p {
    margin: 0;
    color: #111827;
    font-size: 14px;
}

.detail-item pre {
    max-height: 220px;
    padding: 12px;
    overflow: auto;
    background: #0f172a;
    color: #e5e7eb;
    border-radius: 8px;
    font-size: 12px;
    white-space: pre-wrap;
}

.report-link {
    display: inline-flex;
    padding: 10px 14px;
    border-radius: 6px;
    background: #2563eb;
    color: #ffffff;
    text-decoration: none;
}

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

.data-table {
    width: 100%;
    border-collapse: collapse;
    background: #ffffff;
    border: 1px solid #e5e7eb;
}

.error-message {
    margin: 0 0 16px;
    color: #dc2626;
    font-size: 14px;
}

.content-header {
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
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