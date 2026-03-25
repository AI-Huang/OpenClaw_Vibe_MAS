# 系统架构设计

## 项目：OpenClaw Gen MAS
**版本**：0.1.0 | **日期**：2026-03-25 | **作者**：mas_leader

---

## 1. 系统概述

OpenClaw Gen MAS 是一个多智能体协作平台，由三层构成：

```
┌─────────────────────────────────────────────┐
│              Web 控制台（Vue 3）              │
│  Agent管理 | 对话 | 实时监控 | 历史会话       │
└──────────────────┬──────────────────────────┘
                   │ HTTP REST + WebSocket
┌──────────────────▼──────────────────────────┐
│              后端服务（FastAPI）              │
│  Agent CRUD | 会话管理 | 协作调度 | WS推送   │
└──────────────────┬──────────────────────────┘
                   │ SQLAlchemy ORM
┌──────────────────▼──────────────────────────┐
│              数据层（SQLite/PostgreSQL）       │
│  agents | sessions | messages               │
└─────────────────────────────────────────────┘
```

---

## 2. 核心数据模型

### Agent
```
id          UUID  PK
name        str   Agent 名称
description str   描述
system_prompt text 系统提示词
workspace   str   工作区路径
model       str   使用的 LLM 模型
status      enum  idle / running / error
created_at  datetime
updated_at  datetime
```

### Session（会话）
```
id          UUID  PK
agent_id    FK → Agent
title       str
status      enum  active / archived
created_at  datetime
```

### Message（消息）
```
id          UUID  PK
session_id  FK → Session
role        enum  user / assistant / system / agent（来自其他Agent）
content     text
from_agent  UUID  协作消息时的来源 Agent
created_at  datetime
```

---

## 3. Agent 协作机制

- 每个 Agent 独立运行，有自己的 Session 空间
- `collab_service` 负责 Agent 间消息路由：
  - Agent A 可向 Agent B 发送任务消息
  - B 处理后将结果回传 A
  - 消息类型：`role=agent`，携带 `from_agent` 字段
- WebSocket `/ws/agents/{id}` 实时推送 Agent 状态变更

---

## 4. 前端页面路由

```
/                    → 重定向到 /agents
/agents              → Agent 列表
/agents/new          → 新建 Agent
/agents/:id          → Agent 详情/编辑
/chat/:agentId       → 与 Agent 对话
/monitor             → 全局实时监控
/history/:agentId    → Agent 历史会话
```

---

## 5. 非功能性约束

- WebSocket 断线自动重连（指数退避）
- API 统一错误格式：`{ code, message, detail }`
- 所有时间字段使用 UTC ISO 8601
- 分页：`?page=1&size=20`
