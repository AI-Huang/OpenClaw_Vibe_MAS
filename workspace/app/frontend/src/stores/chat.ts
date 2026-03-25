import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Session, Message } from '@/types'
import * as sessionsApi from '@/api/sessions'

export const useChatStore = defineStore('chat', () => {
  const currentSession = ref<Session | null>(null)
  const messages = ref<Message[]>([])
  const wsConnected = ref(false)
  let ws: WebSocket | null = null

  async function startSession(agentId: string, title: string) {
    currentSession.value = await sessionsApi.createSession(agentId, title)
    messages.value = []
    return currentSession.value
  }

  async function loadMessages(sessionId: string) {
    messages.value = await sessionsApi.getMessages(sessionId)
  }

  async function sendMessage(sessionId: string, content: string) {
    const msg = await sessionsApi.sendMessage(sessionId, content)
    messages.value.push(msg)
    return msg
  }

  function connectWS(sessionId: string) {
    if (ws) {
      ws.close()
    }
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
    ws = new WebSocket(`${protocol}//${location.host}/ws/sessions/${sessionId}`)

    ws.onopen = () => {
      wsConnected.value = true
    }

    ws.onmessage = (event) => {
      try {
        const msg: Message = JSON.parse(event.data)
        messages.value.push(msg)
      } catch (e) {
        console.error('WS message parse error', e)
      }
    }

    ws.onclose = () => {
      wsConnected.value = false
    }

    ws.onerror = (e) => {
      console.error('WS error', e)
      wsConnected.value = false
    }
  }

  function disconnectWS() {
    if (ws) {
      ws.close()
      ws = null
    }
    wsConnected.value = false
  }

  return {
    currentSession,
    messages,
    wsConnected,
    startSession,
    loadMessages,
    sendMessage,
    connectWS,
    disconnectWS
  }
})
