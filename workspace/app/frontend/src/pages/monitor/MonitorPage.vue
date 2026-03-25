<template>
  <div class="monitor-page">
    <div class="page-header">
      <h2>📊 Agent 监控</h2>
      <el-button @click="refresh" :loading="loading">刷新</el-button>
    </div>

    <div v-loading="loading" class="monitor-grid">
      <el-empty v-if="!loading && agentStore.agents.length === 0" description="暂无 Agent" />

      <el-card
        v-for="agent in agentStore.agents"
        :key="agent.id"
        class="monitor-card"
        :class="getStatusClass(getLiveStatus(agent.id, agent.status))"
      >
        <div class="monitor-agent-name">{{ agent.name }}</div>
        <div class="monitor-status">
          <el-tag :type="statusTagType(getLiveStatus(agent.id, agent.status))" size="large">
            {{ statusLabel(getLiveStatus(agent.id, agent.status)) }}
          </el-tag>
        </div>
        <div class="monitor-model">{{ agent.model }}</div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useAgentStore } from '@/stores/agent'
import { useMonitorStore } from '@/stores/monitor'
import type { AgentStatus } from '@/types'

const agentStore = useAgentStore()
const monitorStore = useMonitorStore()
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  await agentStore.fetchAgents(1, 100)
  loading.value = false

  // 为每个 agent 建立 WS 连接
  const agentIds = agentStore.agents.map((a) => a.id)
  monitorStore.connectAllWS(agentIds)
})

onUnmounted(() => {
  monitorStore.disconnectAll()
})

async function refresh() {
  loading.value = true
  monitorStore.disconnectAll()
  await agentStore.fetchAgents(1, 100)
  loading.value = false
  const agentIds = agentStore.agents.map((a) => a.id)
  monitorStore.connectAllWS(agentIds)
}

function getLiveStatus(agentId: string, fallback: AgentStatus): AgentStatus {
  return monitorStore.agentStatusMap.get(agentId) ?? fallback
}

function statusTagType(status: AgentStatus) {
  const map: Record<AgentStatus, string> = {
    idle: 'info',
    running: 'success',
    error: 'danger'
  }
  return map[status]
}

function statusLabel(status: AgentStatus) {
  const map: Record<AgentStatus, string> = {
    idle: '空闲',
    running: '运行中',
    error: '错误'
  }
  return map[status]
}

function getStatusClass(status: AgentStatus) {
  return {
    'status-idle': status === 'idle',
    'status-running': status === 'running',
    'status-error': status === 'error'
  }
}
</script>

<style scoped>
.monitor-page {
  max-width: 1200px;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0;
  color: #cdd6f4;
  font-size: 22px;
}

.monitor-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
}

.monitor-card {
  text-align: center;
  background-color: #313244;
  border: 2px solid #45475a;
  transition: border-color 0.3s;
}

.monitor-card.status-idle {
  border-color: #6c7086;
}

.monitor-card.status-running {
  border-color: #a6e3a1;
}

.monitor-card.status-error {
  border-color: #f38ba8;
}

.monitor-agent-name {
  font-size: 16px;
  font-weight: 600;
  color: #cdd6f4;
  margin-bottom: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.monitor-status {
  margin-bottom: 8px;
}

.monitor-model {
  font-size: 12px;
  color: #6c7086;
}
</style>
