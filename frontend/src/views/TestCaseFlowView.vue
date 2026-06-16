<script setup>
import { useRoute, useRouter } from "vue-router";
import { ref, reactive } from "vue";

import { requestWrapper } from '../composables/useRequest'
import { getInterfaceListApi } from "../api/interface";
import { getStepListApi, createStepApi, getStepDetailApi, updateStepApi, deleteStepApi, saveStepEdgesApi, getStepEdgeListApi } from "../api/testCase";
import { runTestCaseApi } from "../api/run";

const route = useRoute()
const router = useRouter()

const caseName = route.query.caseName
const projectId = Number(route.params.projectId)
const caseId = Number(route.params.caseId)

function backToProjectDetail() {
    router.push(`/projects/${projectId}`)
}

const stepNodes = ref([])
const errorMessage = ref('')
const stepLoading = ref(false)
const runLoading = ref(false)

async function loadStepList() {
    // 加载步骤
    stepLoading.value = true
    errorMessage.value = ''

    const { result, error } = await requestWrapper(() =>
        getStepListApi({
            id: caseId
        })
    )
    stepLoading.value = false

    if (error) {
        errorMessage.value = error.message
        return
    }

    stepNodes.value = result.data
}

// 选择节点
const selectedNode = ref(null)
async function selectNode(node) {
    selectedEdgeIndex.value = null
    errorMessage.value = ''

    const { result, error } = await requestWrapper(() =>
        getStepDetailApi({
            id: node.id
        })
    )
    if (error) {
        errorMessage.value = error.message
        return
    }
    selectedNode.value = result.data
    fillStepDataText(selectedNode.value)
    fillExtractRuleList(selectedNode.value)
    fillAssertionList(selectedNode.value)
}

const showCreateStepForm = ref(false)
const createStepLoading = ref(false)
const createStepForm = reactive({
    name: '',
    api_id: '',
    description: ''
})

const apiList = ref([])

// 打开创建步骤表单
function openCreateStepForm() {
    showCreateStepForm.value = true
    if (apiList.value.length === 0) {
        loadApiList()
    }
}

// 关闭创建步骤表单
function closeCreateStepForm() {
    showCreateStepForm.value = false
}

// 新建步骤
async function handleCreateStep() {
    // 添加接口
    errorMessage.value = ''

    if (!createStepForm.api_id) {
        errorMessage.value = '请添加接口'
        return
    }

    if (!createStepForm.name) {
        errorMessage.value = '请输入步骤名称'
        return
    }

    createStepLoading.value = true

    const offset = stepNodes.value.length * 40

    const { result, error } = await requestWrapper(() =>
        createStepApi({
            case_id: caseId,
            api_id: Number(createStepForm.api_id),
            name: createStepForm.name,
            description: createStepForm.description,
            position_x: 160 + offset,
            position_y: 160 + offset,
            extract_rules: {},
            data: [],
            assertions: []
        })
    )

    createStepLoading.value = false

    if (error) {
        errorMessage.value = error.message
        return
    }
    closeCreateStepForm()
    await loadStepList()
}

// 加载接口列表
async function loadApiList() {
    errorMessage.value = ''
    const { result, error } = await requestWrapper(() =>
        getInterfaceListApi({
            project_id: projectId,
            page_info: {
                page: 1,
                page_size: 100
            }
        })
    )

    if (error) {
        errorMessage.value = error.message
        return
    }

    apiList.value = result.data.list
}

// 步骤名自动填写
function handleApiChange() {
    const selectedApi = apiList.value.find(
        (api) => api.id === Number(createStepForm.api_id)
    )

    if (!selectedApi) {
        return
    }
    createStepForm.name = selectedApi.name
}

// 通过接口Id获取接口信息
function getApiById(apiId) {
    return apiList.value.find((api) => api.id === apiId)
}

const draggingNode = ref(null)
const dragStart = ref({
    mouseX: 0,
    mouseY: 0,
    nodeX: 0,
    nodeY: 0
})

function startDrag(event, node) {
    if (linkingLine.visible) {
        return
    }

    draggingNode.value = node

    dragStart.value = {
        mouseX: event.clientX,
        mouseY: event.clientY,
        nodeX: node.position_x,
        nodeY: node.position_y
    }

    window.addEventListener('mousemove', handleDragMove)
    window.addEventListener('mouseup', stopDrag)
}

function handleDragMove(event) {
    if (!draggingNode.value) {
        return
    }

    const deltaX = event.clientX - dragStart.value.mouseX
    const deltaY = event.clientY - dragStart.value.mouseY

    draggingNode.value.position_x = dragStart.value.nodeX + deltaX
    draggingNode.value.position_y = dragStart.value.nodeY + deltaY
}

async function saveStepPosition(node) {
    errorMessage.value = ''

    const { result, error } = await requestWrapper(() =>
        getStepDetailApi({
            id: node.id
        })
    )

    if (error) {
        errorMessage.value = error.message || '获取步骤详情失败'
        return
    }

    const detail = result.data

    const { error: updateError } = await requestWrapper(() =>
        updateStepApi({
            id: detail.id,
            api_id: detail.api_id,
            name: detail.name,
            position_x: node.position_x,
            position_y: node.position_y,
            description: detail.description || '',
            extract_rules: detail.extract_rules || {},
            data: detail.data || [],
            assertions: detail.assertions || [],
            is_active: detail.is_active ?? 1
        })
    )

    if (updateError) {
        errorMessage.value = updateError.message || '保存位置失败'
    }
}

function stopDrag() {
    const node = draggingNode.value
    draggingNode.value = null

    window.removeEventListener('mousemove', handleDragMove)
    window.removeEventListener('mouseup', stopDrag)

    if (node) {
        saveStepPosition(node)
    }
}

async function saveStep(node) {
    errorMessage.value = ''

    const { result, error } = await requestWrapper(() =>
        updateStepApi({
            id: node.id,
            api_id: node.api_id,
            name: node.name,
            position_x: node.position_x,
            position_y: node.position_y,
            description: node.description,
            extract_rules: node.extract_rules || null,
            data: node.data || [],
            assertions: node.assertions || [],
            is_active: node.is_active ?? 1
        })
    )

    if (error) {
        errorMessage.value = error.message
        return false
    }
    return true
}

async function saveSelectedNode() {
    if (!selectedNode.value) {
        return
    }

    const data = buildStepDataFromText()
    selectedNode.value.data = data

    const extractRule = buildExtractRulesFromTable()
    selectedNode.value.extract_rules = extractRule

    const assertions = buildAssertionsFromTable()
    selectedNode.value.assertions = assertions

    const success = await saveStep(selectedNode.value)

    if (!success) {
        return
    }

    const index = stepNodes.value.findIndex(
        (node) => node.id === selectedNode.value.id
    )

    if (index !== -1) {
        stepNodes.value[index] = {
            ...stepNodes.value[index],
            name: selectedNode.value.name,
            api_id: selectedNode.value.api_id,
            description: selectedNode.value.description
        }
    }
    alert('保存成功')
}

// 删除步骤
async function deleteSelectedNode() {
    if (!selectedNode.value) {
        return
    }

    const confirmed = window.confirm('确认删除这个步骤么？')

    if (!confirmed) {
        return
    }

    errorMessage.value = ''

    const { result, error } = await requestWrapper(() =>
        deleteStepApi({
            id: selectedNode.value.id
        })
    )

    if (error) {
        errorMessage.value = error.message
        return
    }

    stepNodes.value = stepNodes.value.filter(
        (node) => node.id !== selectedNode.value.id
    )

    selectedNode.value = null
    alert('删除成功')
}

// 设置步骤数据
const stepDataText = reactive({
    headers: '',
    params: '',
    body: ''
})

// 填充步骤数据缓存
function fillStepDataText(step) {
    stepDataText.headers = JSON.stringify(
        step.data?.find((item) => item.data_type === 'headers')?.content || {},
        null,
        2
    )

    stepDataText.params = JSON.stringify(
        step.data?.find((item) => item.data_type === 'params')?.content || {},
        null,
        2
    )

    stepDataText.body = JSON.stringify(
        step.data?.find((item) => item.data_type === 'body')?.content || {},
        null,
        2
    )
}

// 保存前进行参数校验
function buildStepDataFromText() {
    try {
        return [
            {
                data_type: 'headers',
                content: stepDataText.headers ? JSON.parse(stepDataText.headers) : {}
            },
            {
                data_type: 'params',
                content: stepDataText.params ? JSON.parse(stepDataText.params) : {}
            },
            {
                data_type: 'body',
                content: stepDataText.body ? JSON.parse(stepDataText.body) : {}
            }
        ]
    } catch (error) {
        errorMessage.value = '请求参数不是合法 JSON'
        return null
    }
}

// 编辑断言
const assertionList = ref([])

function fillAssertionList(step) {
    assertionList.value = (step.assertions || []).map((item, index) => ({
        assert_type: item.assert_type,
        expression: item.expression || '',
        operator: item.operator,
        expected: item.expected,
        sort_order: item.sort_order || index + 1
    }))
}

function addAssertion() {
    assertionList.value.push({
        assert_type: 'body',
        expression: '',
        operator: 'equals',
        expected: '',
        sort_order: assertionList.value.length + 1
    })
}

function removeAssertion(index) {
    assertionList.value.splice(index, 1)

    assertionList.value.forEach((item, itemIndex) => {
        item.sort_order = itemIndex + 1
    })
}

function buildAssertionsFromTable() {
    return assertionList.value.map((item, index) => ({
        assert_type: item.assert_type,
        expression: item.expression || null,
        operator: item.operator,
        expected: item.expected === '' ? null : item.expected,
        sort_order: index + 1
    }))
}

// 编辑公共参数
const extractRuleList = ref([])

function fillExtractRuleList(step) {
    const rules = step.extract_rules || {}

    extractRuleList.value = Object.entries(rules).map(([key, value]) => ({
        name: key,
        expression: value
    }))
}

function addExtractRule() {
    extractRuleList.value.push({
        name: '',
        expression: ''
    })
}

function removeExtractRule(index) {
    extractRuleList.value.splice(index, 1)
}

function buildExtractRulesFromTable() {
    const rules = {}
    for (const item of extractRuleList.value) {
        if (!item.name || !item.expression) {
            errorMessage.value = '公共参数的变量名和提取表达式都不能为空'
            return null
        }

        rules[item.name] = item.expression
    }
    return rules;
}

// 连线
const stepEdges = ref([])
const selectedEdgeIndex = ref(null)
const linkingSourceNode = ref(null)

async function loadStepEdges() {
    errorMessage.value = ''

    const { result, error } = await requestWrapper(() =>
        getStepEdgeListApi({
            id: caseId
        })
    )

    if (error) {
        errorMessage.value = error.message
        return
    }

    stepEdges.value = result.data || []
}

async function saveStepEdges() {
    errorMessage.value = ''

    const { result, error } = await requestWrapper(() =>
        saveStepEdgesApi({
            case_id: caseId,
            edges: stepEdges.value.map((edge) => ({
                source_step_id: edge.source_step_id,
                target_step_id: edge.target_step_id,
                condition: edge.condition || null,
                is_active: edge.is_active ?? 1
            }))
        })
    )

    if (error) {
        errorMessage.value = error.message
        return false
    }
    return true
}

function startLinkNode(node) {
    linkingSourceNode.value = node
}

async function finishLinkNode(targetNode) {
    if (!linkingSourceNode.value) {
        return
    }

    if (linkingSourceNode.value.id === targetNode.id) {
        errorMessage.value = '不能连接到自己'
        linkingSourceNode.value = null
        return
    }

    const exists = stepEdges.value.some((edge) =>
        edge.source_step_id === linkingSourceNode.value.id &&
        edge.target_step_id === targetNode.id
    )

    if (exists) {
        errorMessage.value = '这条连线已经存在'
        linkingSourceNode.value = null
        return
    }

    stepEdges.value.push({
        source_step_id: linkingSourceNode.value.id,
        target_step_id: targetNode.id,
        condition: null,
        is_active: 1
    })

    linkingSourceNode.value = null
}

async function handleSaveFlow() {
    const success = await saveStepEdges()

    if (success) {
        alert('流程保存成功')
    }
}

async function handleRunCase() {
    errorMessage.value = ''
    runLoading.value = true

    const { result, error } = await requestWrapper(() =>
        runTestCaseApi({
            id: caseId
        })
    )

    runLoading.value = false

    if (error) {
        errorMessage.value = error.message || '运行用例失败'
        return
    }

    alert(`用例已开始运行，执行记录ID：${result.data.id}`)
    router.push({
        path: '/',
        query: {
            menu: 'run'
        }
    })
}

const canvasInnerRef = ref(null)
const nodeSize = {
    width: 220,
    height: 86
}

const linkingLine = reactive({
    visible: false,
    sourceNode: null,
    mouseX: 0,
    mouseY: 0
})

function getNodeById(id) {
    return stepNodes.value.find((node) => node.id === id)
}

function getEdgePath(edge) {
    const sourceNode = getNodeById(edge.source_step_id)
    const targetNode = getNodeById(edge.target_step_id)

    if (!sourceNode || !targetNode) {
        return ''
    }

    const startX = sourceNode.position_x + nodeSize.width
    const startY = sourceNode.position_y + nodeSize.height / 2
    const endX = targetNode.position_x
    const endY = targetNode.position_y + nodeSize.height / 2

    return buildCurvePath(startX, startY, endX, endY)
}

function buildCurvePath(startX, startY, endX, endY) {
    const distance = Math.max(80, Math.abs(endX - startX) / 2)

    return `
        M ${startX} ${startY}
        C ${startX + distance} ${startY},
          ${endX - distance} ${endY},
          ${endX} ${endY}
        `
}

function startDrawLine(event, node) {
    event.stopPropagation()

    linkingLine.visible = true
    linkingLine.sourceNode = node

    const startX = node.position_x + nodeSize.width
    const startY = node.position_y + nodeSize.height / 2

    linkingLine.mouseX = startX
    linkingLine.mouseY = startY

    window.addEventListener('mousemove', handleDrawLineMove)
    window.addEventListener('mouseup', handleDrawLineEnd)
}

function handleDrawLineMove(event) {
    if (!linkingLine.visible || !canvasInnerRef.value) {
        return
    }

    const rect = canvasInnerRef.value.getBoundingClientRect()

    linkingLine.mouseX = event.clientX - rect.left
    linkingLine.mouseY = event.clientY - rect.top
}

function getTempLinePath() {
    if (!linkingLine.visible || !linkingLine.sourceNode) {
        return ''
    }

    const startX = linkingLine.sourceNode.position_x + nodeSize.width
    const startY = linkingLine.sourceNode.position_y + nodeSize.height / 2

    return buildCurvePath(startX, startY, linkingLine.mouseX, linkingLine.mouseY)
}

async function handleDrawLineEnd(event) {
    if (!linkingLine.visible || !linkingLine.sourceNode) {
        return
    }

    const targetElement = document.elementFromPoint(event.clientX, event.clientY)
    const anchorElement = targetElement?.closest('.anchor-left')

    if (!anchorElement) {
        resetDrawLine()
        return
    }

    const targetNodeId = Number(anchorElement.dataset.nodeId)
    const targetNode = getNodeById(targetNodeId)

    if (!targetNode) {
        resetDrawLine()
        return
    }

    await finishDrawLine(targetNode)
}

async function finishDrawLine(targetNode) {
    if (!linkingLine.visible || !linkingLine.sourceNode) {
        return
    }

    const sourceNode = linkingLine.sourceNode

    if (sourceNode.id === targetNode.id) {
        errorMessage.value = '不能连接到自己'
        resetDrawLine()
        return
    }

    const exists = stepEdges.value.some((edge) =>
        edge.source_step_id === sourceNode.id &&
        edge.target_step_id === targetNode.id
    )

    if (exists) {
        errorMessage.value = '这条连线已经存在'
        resetDrawLine()
        return
    }

    stepEdges.value.push({
        source_step_id: sourceNode.id,
        target_step_id: targetNode.id,
        condition: null,
        is_active: 1
    })

    resetDrawLine()
}

function cancelDrawLine() {
    resetDrawLine()
}

function resetDrawLine() {
    linkingLine.visible = false
    linkingLine.sourceNode = null

    window.removeEventListener('mousemove', handleDrawLineMove)
    window.removeEventListener('mouseup', handleDrawLineEnd)
}

function selectEdge(index) {
    selectedEdgeIndex.value = index
    selectedNode.value = null
}

function getEdgeName(edge) {
    const sourceNode = getNodeById(edge.source_step_id)
    const targetNode = getNodeById(edge.target_step_id)

    const sourceName = sourceNode?.name || `步骤 ${edge.source_step_id}`
    const targetName = targetNode?.name || `步骤 ${edge.target_step_id}`

    return `${sourceName} -> ${targetName}`
}

function deleteEdge(index) {
    const confirmed = window.confirm('确认删除这条连线么？')

    if (!confirmed) {
        return
    }

    stepEdges.value.splice(index, 1)

    if (selectedEdgeIndex.value === index) {
        selectedEdgeIndex.value = null
    }

    if (selectedEdgeIndex.value !== null && selectedEdgeIndex.value > index) {
        selectedEdgeIndex.value -= 1
    }
}

function deleteSelectedEdge() {
    if (selectedEdgeIndex.value === null) {
        return
    }

    deleteEdge(selectedEdgeIndex.value)
}


loadStepList()
loadApiList()
loadStepEdges()
</script>

<template>
    <div class="flow-page">
        <header class="flow-toolbar">
            <div class="toolbar-left">
                <button class="secondary-button" @click="backToProjectDetail">返回</button>
            </div>

            <div>
                <h3>当前用例：{{ caseName }}</h3>
            </div>

            <div class="toolbar-actions">
                <button class="secondary-button" @click="openCreateStepForm">创建步骤</button>
                <button class="primary-button" :disabled="runLoading" @click="handleRunCase">
                    {{ runLoading ? '运行中...' : '运行用例' }}
                </button>
                <button class="primary-button" @click="handleSaveFlow">保存流程</button>
            </div>
        </header>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>

        <div v-if="showCreateStepForm" class="create-step-panel">
            <div class="form-item">
                <label>步骤名称</label>
                <input v-model="createStepForm.name" placeholder="请输入步骤名称">
            </div>

            <div class="form-item">
                <label>接口</label>
                <select v-model="createStepForm.api_id" @change="handleApiChange">
                    <option value="">请选择接口</option>
                    <option v-for="api in apiList" :key="api.id" :value="api.id">
                        {{ api.name }}
                    </option>
                </select>
            </div>

            <div class="form-item">
                <label>描述</label>
                <input v-model="createStepForm.description">
            </div>

            <div class="form-action">
                <button class="secondary-button" @click="closeCreateStepForm">取消</button>
                <button class="primary-button" :disabled="createStepLoading" @click="handleCreateStep">
                    {{ createStepLoading ? '创建中' : '创建' }}
                </button>
            </div>
        </div>

        <main class="flow-workspace">
            <section class="flow-canvas">
                <div class="canvas-inner" ref="canvasInnerRef">
                    <svg class="edge-layer">
                        <defs>
                            <marker id="arrow" markerWidth="10" markerHeight="10" refX="10" refY="5" orient="auto">
                                <path d="M 0 0 L 10 5 L 0 10 z" fill="#2563eb" />
                            </marker>
                        </defs>

                        <path v-for="(edge, index) in stepEdges" :key="'visible-' + index" class="edge-path"
                            :class="{ selected: selectedEdgeIndex === index }" :d="getEdgePath(edge)"
                            marker-end="url(#arrow)" />

                        <path v-if="linkingLine.visible" class="edge-path temp" :d="getTempLinePath()"
                            marker-end="url(#arrow)" />
                    </svg>

                    <div class="node-layer">
                        <div v-for="node in stepNodes" :key="node.id" class="step-node"
                            :class="{ selected: selectedNode?.id === node.id }"
                            :style="{ left: node.position_x + 'px', top: node.position_y + 'px' }" @click="selectNode(node)"
                            @mousedown="startDrag($event, node)">

                            <span class="anchor-point anchor-left" :data-node-id="node.id" @mousedown.stop></span>
                            <span class="anchor-point anchor-right" @mousedown.stop="startDrawLine($event, node)"></span>

                            <div class="step-node-header">
                                <span>{{ getApiById(node.api_id)?.method || 'API' }}</span>
                                <strong>{{ node.name }}</strong>
                            </div>

                            <p>{{ getApiById(node.api_id)?.path || node.description || '-' }}</p>
                        </div>

                    </div>

                </div>
            </section>

            <aside class="property-panel">
                <div class="edge-list-panel">
                    <div class="property-section-title">
                        <h3>流程连线</h3>
                        <span>{{ stepEdges.length }} 条</span>
                    </div>

                    <p v-if="stepEdges.length === 0" class="empty-text">
                        暂无连线
                    </p>

                    <div v-for="(edge, index) in stepEdges" :key="'edge-item-' + index" class="edge-list-item"
                        :class="{ selected: selectedEdgeIndex === index }" @click="selectEdge(index)">
                        <span>{{ getEdgeName(edge) }}</span>
                        <button class="small-danger-button" @click.stop="deleteEdge(index)">
                            删除
                        </button>
                    </div>
                </div>

                <div v-if="selectedEdgeIndex !== null">
                    <h3>连线属性</h3>
                    <p>已选中一条流程连线</p>

                    <button class="danger-button" @click="deleteSelectedEdge">
                        删除连线
                    </button>
                </div>

                <div v-else-if="selectedNode">
                    <button class="primary-button" @click="saveSelectedNode">
                        保存步骤属性
                    </button>

                    <button class="danger-button" @click="deleteSelectedNode">
                        删除步骤
                    </button>

                    <div class="property-item">
                        <label>步骤名称</label>
                        <input v-model="selectedNode.name">
                    </div>

                    <div class="property-item">
                        <label>步骤描述</label>
                        <input v-model="selectedNode.description">
                    </div>

                    <div class="property-item">
                        <label>接口信息</label>
                        <p>
                            {{ getApiById(selectedNode.api_id)?.method || '-' }}
                            {{ getApiById(selectedNode.api_id)?.path || '' }}
                        </p>
                    </div>

                    <div class="property-item">
                        <label>
                            Headers JSON
                        </label>
                        <textarea v-model="stepDataText.headers"></textarea>
                    </div>

                    <div class="property-item">
                        <label>
                            Params JSON
                        </label>
                        <textarea v-model="stepDataText.params"></textarea>
                    </div>

                    <div class="property-item">
                        <label>
                            Body JSON
                        </label>
                        <textarea v-model="stepDataText.body"></textarea>
                    </div>

                    <div class="property-item">
                        <div class="property-section-title">
                            <label>公共参数</label>
                            <button class="small-button" @click="addExtractRule">新增参数</button>
                        </div>

                        <table class="assertion-table">
                            <thead>
                                <tr>
                                    <th>变量名</th>
                                    <th>提取表达式</th>
                                </tr>
                            </thead>

                            <tbody>
                                <tr v-for="(item, index) in extractRuleList" :key="index">
                                    <td>
                                        <input v-model="item.name" placeholder="例如 token">
                                    </td>

                                    <td>
                                        <input v-model="item.expression" placeholder="例如 $.data.token">
                                    </td>

                                    <td>
                                        <button class="small-danger-button" @click="removeExtractRule(index)">
                                            删除
                                        </button>
                                    </td>
                                </tr>
                            </tbody>
                        </table>

                    </div>

                    <div class="property-item">
                        <div class="property-section-title">
                            <label>断言</label>
                            <button class="small-button" @click="addAssertion">新增断言</button>
                        </div>

                        <table class="assertion-table">
                            <thead>
                                <tr>
                                    <th>类型</th>
                                    <th>表达式或字段名</th>
                                    <th>比较方式</th>
                                    <th>期望值</th>
                                </tr>
                            </thead>

                            <tbody>
                                <tr v-for="(item, index) in assertionList" :key="index">
                                    <td>
                                        <select v-model="item.assert_type">
                                            <option value="status_code">status_code</option>
                                            <option value="json_path">json_path</option>
                                            <option value="text">text</option>
                                        </select>
                                    </td>

                                    <td>
                                        <input v-model="item.expression">
                                    </td>

                                    <td>
                                        <select v-model="item.operator">
                                            <option value="equals">equals</option>
                                            <option value="contains">contains</option>
                                            <option value="exists">exists</option>
                                        </select>
                                    </td>

                                    <td>
                                        <input v-model="item.expected" placeholder="期望值" />
                                    </td>

                                    <td>
                                        <button class="small-danger-button" @click="removeAssertion(index)">
                                            删除
                                        </button>
                                    </td>
                                </tr>
                            </tbody>
                        </table>

                        <p v-if="assertionList.length === 0" class="empty-text">
                            暂无断言
                        </p>
                    </div>
                </div>

                <p v-else>选中某个步骤后，在这里编辑接口、请求参数和断言。</p>
            </aside>
        </main>
    </div>
</template>

<style scoped>
.edge-path {
    fill: none;
    stroke: #2563eb;
    stroke-width: 2;
    pointer-events: none;
}

.edge-path.selected {
    stroke: #dc2626;
    stroke-width: 3;
}

.edge-path.temp {
    stroke-dasharray: 6 6;
}

.edge-layer {
    position: absolute;
    inset: 0;
    width: 1800px;
    height: 1200px;
    z-index: 1;
    pointer-events: none;
}

.edge-path.temp {
    stroke-dasharray: 6 6;
}

.node-layer {
    position: absolute;
    inset: 0;
    z-index: 3;
    pointer-events: auto;
}

.edge-list-panel {
    padding-bottom: 16px;
    margin-bottom: 16px;
    border-bottom: 1px solid #e5e7eb;
}

.edge-list-panel h3 {
    margin: 0;
    font-size: 16px;
    color: #111827;
}

.edge-list-panel span {
    color: #6b7280;
    font-size: 12px;
}

.edge-list-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px;
    margin-top: 8px;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    cursor: pointer;
}

.edge-list-item.selected {
    border-color: #2563eb;
    background: #eff6ff;
}

.edge-list-item span {
    color: #374151;
    font-size: 13px;
}

.anchor-point {
    position: absolute;
    top: 50%;
    width: 12px;
    height: 12px;
    border: 2px solid #2563eb;
    border-radius: 50%;
    background: #ffffff;
    transform: translateY(-50%);
    cursor: crosshair;
}

.anchor-left {
    left: -7px;
}

.anchor-right {
    right: -7px;
}

.node-actions {
    display: flex;
    gap: 8px;
    margin-top: 12px;
}

.node-link-button {
    height: 26px;
    padding: 0 8px;
    border: none;
    border-radius: 999px;
    background: #dbeafe;
    color: #1d4ed8;
    font-size: 12px;
    cursor: pointer;
}

.property-section-title {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
}

.assertion-table {
    width: 100%;
    border-collapse: collapse;
    border: 1px solid #e5e7eb;
}

.assertion-table th,
.assertion-table td {
    padding: 8px;
    border-bottom: 1px solid #e5e7eb;
    font-size: 12px;
    text-align: left;
}

.assertion-table th {
    background: #f9fafb;
    color: #374151;
}

.assertion-table input,
.assertion-table select {
    width: 100%;
    height: 30px;
    padding: 0 6px;
    border: 1px solid #d1d5db;
    border-radius: 4px;
    font-size: 12px;
}

.small-button {
    height: 28px;
    padding: 0 10px;
    border: none;
    border-radius: 4px;
    background: #2563eb;
    color: #ffffff;
    cursor: pointer;
}

.small-danger-button {
    height: 28px;
    padding: 0 10px;
    border: none;
    border-radius: 4px;
    background: #dc2626;
    color: #ffffff;
    cursor: pointer;
}

.empty-text {
    margin: 8px 0 0;
    color: #6b7280;
    font-size: 12px;
}

.property-item textarea {
    width: 100%;
    min-height: 96px;
    padding: 10px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    font-size: 13px;
    font-family: monospace;
    resize: vertical;
}

.danger-button {
    width: 100%;
    height: 36px;
    margin-bottom: 20px;
    border: none;
    border-radius: 6px;
    background: #dc2626;
    color: #ffffff;
    cursor: pointer;
}

.property-panel .primary-button {
    width: 100%;
    margin-bottom: 12px;
}

.property-panel .primary-button {
    width: 100%;
    margin-bottom: 20px;
}

.form-item input,
.form-item select {
    width: 100%;
    height: 36px;
    padding: 0 10px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
}

.error-message {
    margin: 8px 24px;
    color: #dc2626;
    font-size: 14px;
}

.create-step-panel {
    padding: 16px 24px;
    display: grid;
    grid-template-columns: 160px 1fr 1fr auto;
    gap: 12px;
    align-items: end;
    background: #ffffff;
    border-bottom: 1px solid #dbe1ea;
}

.form-item label {
    display: block;
    margin-bottom: 6px;
    font-size: 13px;
    color: #6b7280;
}

.form-item input {
    width: 100%;
    height: 36px;
    padding: 0 10px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
}

.form-actions {
    display: flex;
    gap: 8px;
}

.canvas-loading {
    padding: 16px;
    color: #6b7280;
}

.property-item input {
    width: 100%;
    height: 36px;
    padding: 0 10px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    font-size: 14px;
}

.step-node.selected {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.18);
}

.property-item {
    margin-bottom: 16px;
}

.property-item label {
    display: block;
    margin-bottom: 6px;
    color: #6b7280;
    font-size: 13px;
}

.property-item p {
    margin: 0;
    color: #111827;
    font-size: 14px;
}

.step-node {
    position: absolute;
    width: 220px;
    padding: 14px;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
    cursor: pointer;
    user-select: none;
    z-index: 2;
}

.step-node-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
}

.step-node-header span {
    padding: 2px 8px;
    border-radius: 999px;
    background: #dbeafe;
    color: #1d4ed8;
    font-size: 12px;
    font-weight: 700;
}

.step-node-header strong {
    color: #111827;
    font-size: 15px;
}

.step-node p {
    margin: 0;
    color: #6b7280;
    font-size: 13px;
}

.flow-page {
    width: 100vw;
    height: 100vh;
    display: flex;
    flex-direction: column;
    background: #eef2f7;
}

.flow-toolbar {
    height: 72px;
    padding: 0 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #ffffff;
    border-bottom: 1px solid #dbe1ea;
}

.toolbar-left {
    display: flex;
    align-items: center;
    gap: 16px;
}

.toolbar-left h1 {
    margin: 0;
    font-size: 20px;
    color: #111827;
}

.toolbar-left p {
    margin: 4px 0 0;
    color: #6b7280;
    font-size: 13px;
}

.toolbar-actions {
    display: flex;
    gap: 12px;
}

.primary-button,
.secondary-button {
    width: auto;
    height: 30px;
    padding: 0 16px;
    border-radius: 6px;
    cursor: pointer;
}

.primary-button {
    border: none;
    background: #2563eb;
    color: #ffffff;
}

.secondary-button {
    border: 1px solid #d1d5db;
    background: #ffffff;
    color: #374151;
}

.flow-workspace {
    flex: 1;
    min-height: 0;
    display: grid;
    grid-template-columns: 1fr 320px;
    grid-template-columns: minmax(0, 1fr) 360px;
}

.canvas-inner {
    position: relative;
    width: 1800px;
    height: 1200px;
}

.flow-canvas {
    position: relative;
    width: 100%;
    height: 100%;
    overflow: auto;
    background:
        linear-gradient(#d9e1ec 1px, transparent 1px),
        linear-gradient(90deg, #d9e1ec 1px, transparent 1px);
    background-size: 24px 24px;
}

.canvas-empty {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    padding: 24px;
    text-align: center;
    background: #ffffff;
    border: 1px solid #dbe1ea;
}

.canvas-empty h2 {
    margin: 0 0 8px;
    color: #111827;
}

.canvas-empty p {
    margin: 0;
    color: #6b7280;
}

.property-panel {
    padding: 20px;
    background: #ffffff;
    border-left: 1px solid #dbe1ea;
}

.property-panel h2 {
    margin: 0 0 12px;
    font-size: 18px;
    color: #111827;
}

.property-panel p {
    margin: 0;
    color: #6b7280;
}
</style>
