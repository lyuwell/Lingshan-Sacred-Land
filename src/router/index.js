import { createRouter, createWebHistory } from 'vue-router'
import TouristView from '../views/TouristView.vue'
import AdminLayout from '../views/admin/AdminLayout.vue'
import DashboardView from '../views/admin/DashboardView.vue'
import DigitalHumanView from '../views/admin/DigitalHumanView.vue'
import ReportsView from '../views/admin/ReportsView.vue'
import SpotsView from '../views/admin/SpotsView.vue'
import KnowledgeView from '../views/admin/KnowledgeView.vue'
import BroadcastView from '../views/admin/BroadcastView.vue'
import SpotVisitorsView from '../views/admin/SpotVisitorsView.vue'
const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: TouristView },
    {
      path: '/admin',
      component: AdminLayout,
      children: [
        { path: '', redirect: '/admin/dashboard' },
        { path: 'dashboard', component: DashboardView, meta: { title: '数据大屏' } },
        { path: 'digital-human', component: DigitalHumanView, meta: { title: '数字人形象' } },
        { path: 'reports', component: ReportsView, meta: { title: '游客报告' } },
        { path: 'spots', component: SpotsView, meta: { title: '景点管理' } },
        { path: 'knowledge', component: KnowledgeView, meta: { title: '知识库' } },
        { path: 'broadcasts', component: BroadcastView, meta: { title: '景区广播' } },
        { path: 'spot-visitors', component: SpotVisitorsView, meta: { title: '景点实时人数' } },
      ],
    },
  ],
})

export default router
