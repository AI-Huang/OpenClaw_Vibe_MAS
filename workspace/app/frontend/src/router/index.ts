import { createRouter, createWebHistory } from 'vue-router'
import AgentList from '@/pages/agents/AgentList.vue'
import AgentDetail from '@/pages/agents/AgentDetail.vue'
import ChatPage from '@/pages/chat/ChatPage.vue'
import MonitorPage from '@/pages/monitor/MonitorPage.vue'
import HistoryPage from '@/pages/history/HistoryPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/agents'
    },
    {
      path: '/agents',
      name: 'AgentList',
      component: AgentList
    },
    {
      path: '/agents/new',
      name: 'AgentNew',
      component: AgentDetail
    },
    {
      path: '/agents/:id',
      name: 'AgentDetail',
      component: AgentDetail
    },
    {
      path: '/chat/:agentId',
      name: 'Chat',
      component: ChatPage
    },
    {
      path: '/monitor',
      name: 'Monitor',
      component: MonitorPage
    },
    {
      path: '/history/:agentId',
      name: 'History',
      component: HistoryPage
    }
  ]
})

export default router
