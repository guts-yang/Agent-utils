# MCP Servers（可选评审与执行后端）

本目录包含 12 个可选的 MCP 后端服务，供 ARIS 科研流水线与外部模型调用。后端**不会自动生效**，未在运行时 MCP 配置中注册即不加载；密钥均通过环境变量注入，不写入仓库。

## 常用后端（本项目推荐）

| 目录 | 说明 |
|---|---|
| `llm-chat/` | 通用 OpenAI 兼容评审/对话后端（支持 `LLM_MODEL=hy4`、`LLM_REVIEW_FALLBACK_ENABLED=true`、自定义 token 预算与扩展字段） |
| `manual-review/` | 人工评审桥接后端 |

## 其余可选后端

| 目录 | 说明 |
|---|---|
| `claude-review/` | Claude 评审后端 |
| `gemini-review/` | Gemini 评审后端 |
| `codex-exec/` | Codex 执行后端 |
| `codex-image2/` | Codex 图像生成后端 |
| `cursor-exec/` | Cursor 执行后端 |
| `grok-exec/` | Grok 执行后端 |
| `antigravity-exec/` | Antigravity 执行后端 |
| `minimax-chat/` | MiniMax 对话后端 |
| `model-worker/` | 通用模型工作节点后端 |
| `feishu-bridge/` | 飞书消息通知桥接后端 |
