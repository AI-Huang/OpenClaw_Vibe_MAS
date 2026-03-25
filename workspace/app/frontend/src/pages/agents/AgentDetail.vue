<template>
  <div class="agent-detail-page" v-loading="agentStore.loading">
    <div class="page-header">
      <el-button @click="router.back()" text>
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <h2>{{ isNew ? '新建 Agent' : '编辑 Agent' }}</h2>
    </div>

    <el-card class="form-card">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px" label-position="left">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="Agent 名称" />
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="Agent 描述（可选）" />
        </el-form-item>

        <el-form-item label="系统提示词" prop="system_prompt">
          <el-input
            v-model="form.system_prompt"
            type="textarea"
            :rows="6"
            placeholder="系统提示词（System Prompt）"
          />
        </el-form-item>

        <el-form-item label="工作目录" prop="workspace">
          <el-input v-model="form.workspace" placeholder="/path/to/workspace" />
        </el-form-item>

        <el-form-item label="模型" prop="model">
          <el-select v-model="form.model" placeholder="选择模型">
            <el-option label="gpt-4o" value="gpt-4o" />
            <el-option label="gpt-4o-mini" value="gpt-4o-mini" />
            <el-option label="claude-3-5-sonnet" value="claude-3-5-sonnet" />
            <el-option label="claude-3-5-haiku" value="claude-3-5-haiku" />
            <el-option label="deepseek-chat" value="deepseek-chat" />
          </el-select>
        </el-form-item>

        <el-divider content-position="left">API 配置</el-divider>

        <el-form-item label="API Base URL" prop="api_base_url">
          <el-input
            v-model="form.api_base_url"
            placeholder="https://api.openai.com/v1（留空使用默认）"
          />
        </el-form-item>

        <el-form-item label="API Key" prop="api_key">
          <el-input
            v-model="form.api_key"
            type="password"
            show-password
            placeholder="sk-..."
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSave">保存</el-button>
          <el-button v-if="!isNew" type="danger" @click="handleDelete">删除</el-button>
          <el-button @click="router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 历史会话列表 -->
    <el-card v-if="!isNew" class="sessions-card" style="margin-top: 20px">
      <template #header>
        <div class="sessions-header">
          <span>历史会话</span>
          <el-button type="primary" size="small" @click="handleNewSession">新建会话</el-button>
        </div>
      </template>

      <el-empty v-if="sessions.length === 0" description="暂无会话" />

      <el-table v-else :data="sessions" style="width: 100%">
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '活跃' : '已归档' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button text size="small" @click="openSession(row.id)">打开</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAgentStore } from '@/stores/agent'
import { useChatStore } from '@/stores/chat'
import { getAgentSessions } from '@/api/agents'
import type { Session } from '@/types'
import { ElMessageBox } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'

const route = useRoute()
const router = useRouter()
const agentStore = useAgentStore()
const chatStore = useChatStore()

const agentId = computed(() => route.params.id as string)
const isNew = computed(() => route.path === '/agents/new')

const formRef = ref<FormInstance>()
const sessions = ref<Session[]>([])

const form = ref({
  name: '',
  description: '',
  system_prompt: '',
  workspace: '',
  model: 'gpt-4o',
  api_base_url: '',
  api_key: ''
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入 Agent 名称', trigger: 'blur' }],
  model: [{ required: true, message: '请选择模型', trigger: 'change' }]
}

onMounted(async () => {
  if (!isNew.value && agentId.value) {
    await agentStore.fetchAgent(agentId.value)
    if (agentStore.currentAgent) {
      const agent = agentStore.currentAgent
      form.value = {
        name: agent.name,
        description: agent.description,
        system_prompt: agent.system_prompt,
        workspace: agent.workspace,
        model: agent.model,
        api_base_url: agent.api_base_url || '',
        api_key: agent.api_key || ''
      }
    }
    // 加载会话列表
    try {
      sessions.value = await getAgentSessions(agentId.value)
    } catch (e) {
      // ignore
    }
  }
})

async function handleSave() {
  await formRef.value?.validate()
  if (isNew.value) {
    const agent = await agentStore.createAgent(form.value)
    router.replace(`/agents/${agent.id}`)
  } else {
    await agentStore.updateAgent(agentId.value, form.value)
  }
}

async function handleDelete() {
  await ElMessageBox.confirm('确定要删除该 Agent 吗？', '确认删除', {
    type: 'warning'
  })
  await agentStore.deleteAgent(agentId.value)
  router.push('/agents')
}

async function handleNewSession() {
  const session = await chatStore.startSession(agentId.value, `会话 ${new Date().toLocaleString()}`)
  router.push(`/chat/${agentId.value}?session=${session.id}`)
}

function openSession(sessionId: string) {
  router.push(`/chat/${agentId.value}?session=${sessionId}`)
}
</script>

<style scoped>
.agent-detail-page {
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

.form-card {
  background-color: #313244;
  border: 1px solid #45475a;
}

.sessions-card {
  background-color: #313244;
  border: 1px solid #45475a;
}

.sessions-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>
