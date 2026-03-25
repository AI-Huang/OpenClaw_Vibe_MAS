<template>
  <div class="chat-page">
    <!-- 左侧：会话列表 -->
    <aside class="session-list">
      <div class="session-list-header">
        <span>会话列表</span>
        <el-button size="small" type="primary" @click="handleNewSession">新建</el-button>
      </div>
      <div
        v-for="s in sessionList"
        :key="s.id"
        class="session-item"
        :class="{ active: s.id === currentSessionId }"
        @click="switchSession(s)"
      >
        <div class="session-title">{{ s.title }}</div>
        <el-tag :type="s.status === 'active' ? 'success' : 'info'" size="small">
          {{ s.status === 'active' ? '活跃' : '归档' }}
        </el-tag>
      </div>
    </aside>

    <!-- 右侧：消息区 -->
    <main class="chat-main">
      <div class="chat-header">
        <span>{{ agentName }}</span>
        <el-tag v-if="chatStore.wsConnected" type="success" size="small">WS 已连接</el-tag>
        <el-tag v-else type="danger" size="small">WS 未连接</el-tag>
      </div>

      <div class="messages-area" ref="messagesEl">
        <el-empty v-if="chatStore.messages.length === 0" description="发送消息开始对话" />
        <div
          v-for="msg in chatStore.messages"
          :key="msg.id"
          class="message-bubble"
          :class="msg.role"
        >
          <div class="bubble-content">
            <pre>{{ msg.content }}</pre>
          </div>
          <div class="bubble-meta">
            <el-tag size="small" :type="roleTagType(msg.role)">{{ roleLabel(msg.role) }}</el-tag>
            <span class="bubble-time">{{ formatTime(msg.created_at) }}</span>
          </div>
        </div>
      </div>

      <!-- 输入区 -->
      <div class="chat-input-area">
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="3"
          placeholder="输入消息，Ctrl+Enter 发送"
          @keydown.ctrl.enter="handleSend"
          resize="none"
        />
        <el-button type="primary" :loading="sending" @click="handleSend">发送</el-button>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useChatStore } from '@/stores/chat'
import { getAgentSessions } from '@/api/agents'
import { useAgentStore } from '@/stores/agent'
import type { Session, MessageRole } from '@/types'

const route = useRoute()
const chatStore = useChatStore()
const agentStore = useAgentStore()

const agentId = computed(() => route.params.agentId as string)
const sessionQuery = computed(() => route.query.session as string | undefined)

const sessionList = ref<Session[]>([])
const currentSessionId = ref<string>('')
const inputText = ref('')
const sending = ref(false)
const messagesEl = ref<HTMLElement>()

const agentName = computed(() => {
  const agent = agentStore.agents.find((a) => a.id === agentId.value)
  return agent?.name || agentId.value
})

onMounted(async () => {
  // 加载 agent 的会话列表
  try {
    sessionList.value = await getAgentSessions(agentId.value)
  } catch (e) {
    // ignore
  }

  // 如果 URL 中有 session 参数，激活该会话
  if (sessionQuery.value) {
    await activateSession(sessionQuery.value)
  } else if (sessionList.value.length > 0) {
    await activateSession(sessionList.value[0].id)
  }
})

onUnmounted(() => {
  chatStore.disconnectWS()
})

async function activateSession(sessionId: string) {
  currentSessionId.value = sessionId
  await chatStore.loadMessages(sessionId)
  chatStore.connectWS(sessionId)
  scrollToBottom()
}

async function switchSession(session: Session) {
  chatStore.disconnectWS()
  await activateSession(session.id)
}

async function handleNewSession() {
  const session = await chatStore.startSession(agentId.value, `会话 ${new Date().toLocaleString()}`)
  sessionList.value.unshift(session)
  currentSessionId.value = session.id
  chatStore.connectWS(session.id)
}

async function handleSend() {
  if (!inputText.value.trim() || !currentSessionId.value) return
  const content = inputText.value.trim()
  inputText.value = ''
  sending.value = true
  try {
    await chatStore.sendMessage(currentSessionId.value, content)
    scrollToBottom()
  } finally {
    sending.value = false
  }
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesEl.value) {
      messagesEl.value.scrollTop = messagesEl.value.scrollHeight
    }
  })
}

watch(
  () => chatStore.messages.length,
  () => scrollToBottom()
)

function roleTagType(role: MessageRole) {
  const map: Record<MessageRole, string> = {
    user: 'primary',
    assistant: 'success',
    system: 'warning',
    agent: 'info'
  }
  return map[role]
}

function roleLabel(role: MessageRole) {
  const map: Record<MessageRole, string> = {
    user: '用户',
    assistant: '助手',
    system: '系统',
    agent: 'Agent'
  }
  return map[role]
}

function formatTime(ts: string) {
  return new Date(ts).toLocaleTimeString()
}
</script>

<style scoped>
.chat-page {
  display: flex;
  height: calc(100vh - 40px);
  gap: 0;
}

.session-list {
  width: 220px;
  min-width: 180px;
  background-color: #313244;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  margin-right: 16px;
}

.session-list-header {
  padding: 12px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #45475a;
  color: #cdd6f4;
  font-weight: 600;
}

.session-item {
  padding: 12px 16px;
  cursor: pointer;
  border-bottom: 1px solid #45475a;
  transition: background 0.15s;
}

.session-item:hover {
  background-color: #45475a;
}

.session-item.active {
  background-color: #89b4fa22;
  border-left: 3px solid #89b4fa;
}

.session-title {
  color: #cdd6f4;
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  margin-bottom: 4px;
}

.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background-color: #313244;
  border-radius: 8px;
  overflow: hidden;
}

.chat-header {
  padding: 12px 20px;
  border-bottom: 1px solid #45475a;
  display: flex;
  align-items: center;
  gap: 12px;
  color: #cdd6f4;
  font-weight: 600;
  font-size: 15px;
}

.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.message-bubble {
  max-width: 70%;
}

.message-bubble.user {
  align-self: flex-end;
}

.message-bubble.assistant,
.message-bubble.agent,
.message-bubble.system {
  align-self: flex-start;
}

.bubble-content {
  background-color: #45475a;
  border-radius: 12px;
  padding: 10px 14px;
}

.message-bubble.user .bubble-content {
  background-color: #89b4fa33;
}

.bubble-content pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: inherit;
  font-size: 14px;
  color: #cdd6f4;
}

.bubble-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 4px;
  padding: 0 4px;
}

.bubble-time {
  font-size: 11px;
  color: #6c7086;
}

.chat-input-area {
  padding: 12px 16px;
  border-top: 1px solid #45475a;
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.chat-input-area .el-textarea {
  flex: 1;
}
</style>
