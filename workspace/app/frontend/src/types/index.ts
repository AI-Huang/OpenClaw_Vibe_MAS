export type AgentStatus = 'idle' | 'running' | 'error'
export type SessionStatus = 'active' | 'archived'
export type MessageRole = 'user' | 'assistant' | 'system' | 'agent'

export interface Agent {
  id: string
  name: string
  description: string
  system_prompt: string
  workspace: string
  model: string
  api_base_url: string | null
  api_key: string | null
  status: AgentStatus
  created_at: string
  updated_at: string
}

export interface Session {
  id: string
  agent_id: string
  title: string
  status: SessionStatus
  created_at: string
}

export interface Message {
  id: string
  session_id: string
  role: MessageRole
  content: string
  from_agent_id: string | null
  created_at: string
}

export interface PageResult<T> {
  items: T[]
  total: number
  page: number
  size: number
}
