<template>
  <div class="history-page">
    <div class="page-header">
      <el-button @click="router.back()" text>
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <h2>📋 历史会话</h2>
    </div>

    <el-card class="history-card" v-loading="loading">
      <el-empty v-if="!loading && sessions.length === 0" description="暂无历史会话" />

      <el-table v-else :data="sessions" style="width: 100%">
        <el-table-column prop="title" label="会话标题" min-width="200">
          <template #default="{ row }">
            <el-link @click="openSession(row.id)">{{ row.title }}</el-link>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '活跃' : '已归档' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="200">
          <template #default="{ row }">
            {{ new Date(row.created_at).toLocaleString() }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="primary" size="small" text @click="openSession(row.id)">
              进入
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getAgentSessions } from '@/api/agents'
import type { Session } from '@/types'

const route = useRoute()
const router = useRouter()

const agentId = computed(() => route.params.agentId as string)
const sessions = ref<Session[]>([])
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    sessions.value = await getAgentSessions(agentId.value)
  } catch (e) {
    // ignore
  } finally {
    loading.value = false
  }
})

function openSession(sessionId: string) {
  router.push(`/chat/${agentId.value}?session=${sessionId}`)
}
</script>

<style scoped>
.history-page {
  max-width: 900px;
}

.page-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  color: #cdd6f4;
}

.history-card {
  background-color: #313244;
  border: 1px solid #45475a;
}
</style>
