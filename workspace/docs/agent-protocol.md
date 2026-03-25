# Agent 间通信协议

## 版本：0.1.0 | 日期：2026-03-25

---

## 1. 消息结构

Agent 间通信消息统一使用 JSON，字段如下：

```json
{
  "msg_id": "<uuid>",
  "from_agent": "<agent_id>",
  "to_agent": "<agent_id>",
  "session_id": "<session_id>",
  "role": "agent",
  "type": "task | result | status | heartbeat",
  "content": "<消息内容>",
  "context": {},
  "timestamp": "<ISO 8601 UTC>"
}
```

## 2. 消息类型

| type | 说明 |
|---|---|
| task | 向目标 Agent 下达任务 |
| result | 任务执行结果回传 |
| status | Agent 状态变更通知 |
| heartbeat | 心跳保活 |

## 3. 状态流转

```
idle → running（接收 task）
running → idle（完成 result）
running → error（执行失败）
error → idle（人工或自动恢复）
```

## 4. 错误处理

- 超时（> 30s 无响应）：发送方标记任务为 `timeout`，上报 mas_leader
- 失败：接收方回传 `type=result`，携带 `error` 字段
