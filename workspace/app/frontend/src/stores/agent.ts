import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Agent } from '@/types'
import * as agentsApi from '@/api/agents'
import { ElMessage } from 'element-plus'

export const useAgentStore = defineStore('agent', () => {
  const agents = ref<Agent[]>([])
  const currentAgent = ref<Agent | null>(null)
  const loading = ref(false)
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(20)

  async function fetchAgents(p = 1, size = 20) {
    loading.value = true
    try {
      const result = await agentsApi.getAgents(p, size)
      agents.value = result.items
      total.value = result.total
      page.value = result.page
    } catch (e) {
      // error handled in interceptor
    } finally {
      loading.value = false
    }
  }

  async function fetchAgent(id: string) {
    loading.value = true
    try {
      currentAgent.value = await agentsApi.getAgent(id)
    } catch (e) {
      // error handled in interceptor
    } finally {
      loading.value = false
    }
  }

  async function createAgent(data: Partial<Agent>) {
    const agent = await agentsApi.createAgent(data)
    agents.value.unshift(agent)
    total.value++
    ElMessage.success('Agent 创建成功')
    return agent
  }

  async function updateAgent(id: string, data: Partial<Agent>) {
    const updated = await agentsApi.updateAgent(id, data)
    const idx = agents.value.findIndex((a) => a.id === id)
    if (idx !== -1) agents.value[idx] = updated
    if (currentAgent.value?.id === id) currentAgent.value = updated
    ElMessage.success('Agent 更新成功')
    return updated
  }

  async function deleteAgent(id: string) {
    await agentsApi.deleteAgent(id)
    agents.value = agents.value.filter((a) => a.id !== id)
    total.value--
    ElMessage.success('Agent 删除成功')
  }

  return {
    agents,
    currentAgent,
    loading,
    total,
    page,
    pageSize,
    fetchAgents,
    fetchAgent,
    createAgent,
    updateAgent,
    deleteAgent
  }
})
