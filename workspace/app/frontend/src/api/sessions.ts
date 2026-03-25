import request from './index'
import type { Session, Message } from '@/types'

export function createSession(agentId: string, title: string): Promise<Session> {
  return request.post('/sessions', { agent_id: agentId, title })
}

export function getMessages(sessionId: string): Promise<Message[]> {
  return request.get(`/sessions/${sessionId}/messages`)
}

export function sendMessage(sessionId: string, content: string): Promise<Message> {
  return request.post(`/sessions/${sessionId}/messages`, { content })
}
