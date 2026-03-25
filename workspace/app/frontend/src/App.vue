<template>
  <el-container class="app-layout">
    <!-- 侧边导航 -->
    <el-aside width="200px">
      <div class="sidebar-logo">
        <span>🤖 MAS 系统</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="sidebar-menu"
        router
        background-color="#1e1e2e"
        text-color="#cdd6f4"
        active-text-color="#89b4fa"
      >
        <el-menu-item index="/agents">
          <span>🤖 Agent 管理</span>
        </el-menu-item>
        <el-menu-item :index="chatRoute">
          <span>💬 对话</span>
        </el-menu-item>
        <el-menu-item index="/monitor">
          <span>📊 监控</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <!-- 主内容区 -->
    <el-main class="main-content">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAgentStore } from '@/stores/agent'

const route = useRoute()
const agentStore = useAgentStore()

const activeMenu = computed(() => {
  const path = route.path
  if (path.startsWith('/agents')) return '/agents'
  if (path.startsWith('/chat')) return '/chat'
  if (path.startsWith('/monitor')) return '/monitor'
  return path
})

// 跳转最近的 agent 会话
const chatRoute = computed(() => {
  const firstAgent = agentStore.agents[0]
  return firstAgent ? `/chat/${firstAgent.id}` : '/chat'
})
</script>

<style scoped>
.app-layout {
  height: 100vh;
}

.el-aside {
  background-color: #1e1e2e;
  display: flex;
  flex-direction: column;
}

.sidebar-logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: bold;
  color: #cdd6f4;
  border-bottom: 1px solid #313244;
}

.sidebar-menu {
  border-right: none;
  flex: 1;
}

.main-content {
  background-color: #1e1e2e;
  overflow: auto;
  padding: 20px;
}
</style>
