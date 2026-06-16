<script setup>
import { computed, ref } from 'vue'
import { useRouter, useRoute } from "vue-router";
import ProjectListView from '../views/ProjectListView.vue'
import RunListView from "../views/RunListView.vue";

const router = useRouter()
const route = useRoute()

const savedUser = localStorage.getItem('user')
const currentUser = savedUser ? JSON.parse(savedUser) : null

const activeMenu = ref(route.query.menu === 'run' ? 'run' : 'project')
const pageTitle = computed(() => {
    if (route.path.startsWith('/projects/')) {
        return '项目详情'
    }

    const titleMap = {
        project: "项目管理",
        run: "执行记录"
    }
    return titleMap[activeMenu.value]
})

function runToProject() {
    activeMenu.value = 'project'
    router.push('/')
}

function runToRun() {
    activeMenu.value = 'run'
    router.push('/')
}

function handleLogout() {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    router.push('/login')
}
</script>

<template>
    <div class="admin-page">
        <aside class="sidebar">
            <div class="logo">接口测试平台</div>

            <nav class="menu">
                <button :class="{ active: activeMenu === 'project' || route.path.startsWith('/projects/') }"
                    @click="runToProject"> 项目管理</button>
                <button :class="{ active: activeMenu === 'run' }" @click="runToRun"> 执行记录</button>
            </nav>

        </aside>

        <section class="main-area">
            <header class="top-bar">
                <h1>{{ pageTitle }}</h1>

                <div class="user-info">
                    <span>{{ currentUser?.nickname || currentUser?.username }}</span>
                    <button class="logout-button" @click="handleLogout">退出</button>
                </div>
            </header>

            <main class="content">
                <router-view v-if="$route.path.startsWith('/projects/')"></router-view>

                <template v-else>
                    <ProjectListView v-if="activeMenu === 'project'"></ProjectListView>

                    <RunListView v-else-if="activeMenu === 'run'" />
                </template>
            </main>
        </section>
    </div>
</template>

<style scoped>
.admin-page {
    min-height: 100vh;
    display: flex;
    background: #f5f7fb;
}

.sidebar {
    width: 220px;
    background: #111827;
    color: #ffffff;
}

.logo {
    height: 64px;
    padding: 0 24px;
    display: flex;
    align-items: center;
    font-size: 18px;
    font-weight: 700;
    border-bottom: 1px solid #1f2937;
}

.menu {
    padding: 16px 12px;
}

.menu button {
    width: 100%;
    height: 42px;
    margin-bottom: 8px;
    padding: 0 16px;
    text-align: left;
    border: none;
    border-radius: 6px;
    background: transparent;
    color: #d1d5db;
    cursor: pointer;
}

.menu button:hover {
    background: #1f2937;
    color: #ffffff;
}

.menu button.active {
    background: #2563eb;
    color: #ffffff;
}

.main-area {
    flex: 1;
    min-width: 0;
}

.top-bar {
    height: 64px;
    padding: 0 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #ffffff;
    border-bottom: 1px solid #e5e7eb;
}

.top-bar h1 {
    margin: 0;
    font-size: 20px;
    color: #111827;
}

.user-info {
    display: flex;
    align-items: center;
    gap: 16px;
    color: #374151;
}

.logout-button {
    width: auto;
    padding: 0 16px;
    height: 40px;
    border: none;
    border-radius: 6px;
    background: #067ae0;
    color: #ffffff;
    cursor: pointer;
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
</style>