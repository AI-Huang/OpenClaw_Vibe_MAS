import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { AgentStatus } from '@/types'

export const useMonitorStore = defineStore('monitor', () => {
  const agentStatusMap = ref<Map<string, AgentStatus>>(new Map())
  const wsMap = ref<Map<string, WebSocket>>(new Map())

  function updateAgentStatus(agentId: string, status: AgentStatus) {
    agentStatusMap.value.set(agentId, status)
  }

  function connectAgentWS(agentId: string) {
    if (wsMap.value.has(agentId)) {
      wsMap.value.get(agentId)?.close()
    }

    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
    const connect = () => {
      const socket = new WebSocket(`${protocol}//${location.host}/ws/agents/${agentId}`)

      socket.onopen = () => {
        wsMap.value.set(agentId, socket)
      }

      socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          if (data.status) {
            updateAgentStatus(agentId, data.status)
          }
        } catch (e) {
          console.error('Monitor WS parse error', e)
        }
      }

      socket.onclose = () => {
        // 自动重连，3s 后重试
        setTimeout(() => {
          connect()
        }, 3000)
      }

      socket.onerror = (e) => {
        console.error(`Agent ${agentId} WS error`, e)
      }

      wsMap.value.set(agentId, socket)
    }

    connect()
  }

  function connectAllWS(agentIds: string[]) {
    agentIds.forEach((id) => connectAgentWS(id))
  }

  function disconnectAll() {
    wsMap.value.forEach((socket) => socket.close())
    wsMap.value.clear()
  }

  return {
    agentStatusMap,
    updateAgentStatus,
    connectAllWS,
    connectAgentWS,
    disconnectAll
  }
})
