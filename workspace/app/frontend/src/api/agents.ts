import request from './index'
import type { Agent, Session, PageResult } from '@/types'

export function getAgents(page = 1, size = 20): Promise<PageResult<Agent>> {
  return request.get('/agents', { params: { page, size } })
}

export function getAgent(id: string): Promise<Agent> {
  return request.get(`/agents/${id}`)
}

export function createAgent(data: Partial<Agent>): Promise<Agent> {
  return request.post('/agents', data)
}

export function updateAgent(id: string, data: Partial<Agent>): Promise<Agent> {
  return request.put(`/agents/${id}`, data)
}

export function deleteAgent(id: string): Promise<void> {
  return request.delete(`/agents/${id}`)
}

export function getAgentSessions(agentId: string): Promise<Session[]> {
  return request.get(`/agents/${agentId}/sessions`)
}
