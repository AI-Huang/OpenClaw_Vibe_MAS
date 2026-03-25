<template>
  <div class="agent-list-page">
    <div class="page-header">
      <h2>🤖 Agent 管理</h2>
      <el-button type="primary" @click="router.push('/agents/new')">
        <el-icon><Plus /></el-icon>
        新建 Agent
      </el-button>
    </div>

    <div v-loading="agentStore.loading" class="agent-grid">
      <el-empty v-if="!agentStore.loading && agentStore.agents.length === 0" description="暂无 Agent，点击新建" />

      <el-card
        v-for="agent in agentStore.agents"
        :key="agent.id"
        class="agent-card"
        shadow="hover"
        @click="router.push(`/agents/${agent.id}`)"
      >
        <div class="agent-card-header">
          <span class="agent-name">{{ agent.name }}</span>
          <el-tag :type="statusTagType(agent.status)" size="small">
            {{ statusLabel(agent.status) }}
          </el-tag>
        </div>
        <p class="agent-desc">{{ agent.description || '暂无描述' }}</p>
        <div class="agent-meta">
          <el-tag type="info" size="small">{{ agent.model }}</el-tag>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAgentStore } from '@/stores/agent'
import type { AgentStatus } from '@/types'

const router = useRouter()
const agentStore = useAgentStore()

onMounted(() => {
  agentStore.fetchAgents()
})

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
</script>

<style scoped>
.agent-list-page {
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

.agent-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.agent-card {
  cursor: pointer;
  transition: transform 0.2s;
  background-color: #313244;
  border: 1px solid #45475a;
}

.agent-card:hover {
  transform: translateY(-2px);
}

.agent-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.agent-name {
  font-size: 16px;
  font-weight: 600;
  color: #cdd6f4;
}

.agent-desc {
  color: #a6adc8;
  font-size: 13px;
  margin: 8px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.agent-meta {
  margin-top: 12px;
}
</style>
