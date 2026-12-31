# Agent Utils

个人 Agent Skills、科研任务提示词与运行时工具仓库。每个技能以独立目录存放，入口为 `SKILL.md`。

## 一级目录布局

| 目录 / 文件 | 用途 | 详细说明 |
|---|---|---|
| `skills/` | 125 个顶层技能包（38 个分类技能 + 87 个 ARIS 科研技能）及 13 个 `Supervisor-Skills` 上游副本 | [`skills/README.md`](skills/README.md) |
| `prompts/` | 科研复现阶段提示词、ARIS 用法清单与系统提示词 | [`prompts/README.md`](prompts/README.md) |
| `tools/` | ARIS 规范 helper 层、门禁脚本、文献检索与安装/补丁脚本 | [`tools/README.md`](tools/README.md) |
| `templates/` | ARIS 科研与专利工作流引用的 Markdown 文档模板 | [`templates/README.md`](templates/README.md) |
| `mcp-servers/` | 12 个可选评审/执行 MCP 后端（未注册即不加载） | [`mcp-servers/README.md`](mcp-servers/README.md) |
| `clone/` | 本地离线语音克隆配置与参考素材 | [`clone/README.md`](clone/README.md) |
| `skills-manifest.json` | 机器可读的顶层技能目录清单 | — |

## 快速使用

- 将所需技能目录交给支持 `SKILL.md` 的 Agent 加载，显式调用使用 `/技能名`，或通过自然语言触发。
- `skills/Auto-Research-In-Sleep/` 流水线技能依赖 `tools/`、`templates/` 及可选的 `mcp-servers/`，完整初始化步骤见 [`prompts/research-reproduction/01-project-init.md`](prompts/research-reproduction/01-project-init.md)。
- 推送前请确认不包含密钥、`.env` 或个人敏感数据。
