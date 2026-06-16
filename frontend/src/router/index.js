import { createRouter, createWebHistory } from "vue-router";
import LoginView from "@/views/LoginView.vue";
import ProjectDetailView from '../views/ProjectDetailView.vue'
import AdminLayout from '../layouts/AdminLayout.vue'
import TestCaseFlowView from '../views/TestCaseFlowView.vue'
import RunListViewVue from "../views/RunListView.vue";

const routes = [
    {
        path: '/login',
        component: LoginView
    },
    {
        path: '/',
        component: AdminLayout,
        children: [
            {
                path: 'projects/:id',
                component:ProjectDetailView
            }
        ]
    },
    {
        path: '/projects/:projectId/test-cases/:caseId/flow',
        component: TestCaseFlowView
    },
    {
        path: '/run-list',
        component: RunListViewVue
    }
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

router.beforeEach((to) => {
    const token =  localStorage.getItem('token')

    if (to.path !== '/login' && !token) {
        return '/login'
    }

    if (to.path === '/login' && token) {
        return '/'
    }
})

export default router;
