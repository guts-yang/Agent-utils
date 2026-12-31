# Prompts（任务提示词与参考指南）

本目录存放科研复现任务的起点提示词、分阶段兼容提示词以及 ARIS 系统提示词与用法清单。

## 子目录与文件

### `research-reproduction/`（科研复现阶段提示词）

按 ARIS 阶段拆分的复现提示词（新运行优先使用 [`unlearning-reproduction`](../skills/research/workflows/unlearning-reproduction/SKILL.md)，以下保留用于初始化、单阶段手动执行与迁移参考；换项目时需替换工作区路径、数据盘与分支占位）：

- [`00-bootstrap-unlearning-reproduction.md`](research-reproduction/00-bootstrap-unlearning-reproduction.md)：clone 仓库、安装编排与 ARIS 子技能、检查依赖并执行 dry-run。
- [`01-project-init.md`](research-reproduction/01-project-init.md)：环境、ARIS skills、仓库分支、数据盘、依赖与基线口径初始化，按线路输出 `INIT_REPORT.md`。
- [`02-idea-discovery.md`](research-reproduction/02-idea-discovery.md)：调用 `/idea-discovery` 选定 idea 并产出实验计划（跳过 GPU pilot）。
- [`03-experiment-bridge.md`](research-reproduction/03-experiment-bridge.md)：在锁定基线上实现并运行实验，输出实验结果与 tracker。
- [`04-review-and-claim.md`](research-reproduction/04-review-and-claim.md)：调用 `/auto-review-loop`、诚信核对与 `/result-to-claim`，claim 不成立时交回 03 阶段。

### `aris-reference/`（ARIS 用法与系统提示词）

- [`AUTO_RESEARCH_IN_SLEEP_USAGE.md`](aris-reference/AUTO_RESEARCH_IN_SLEEP_USAGE.md)：87 个 ARIS 科研技能的逐项调用说明。
- [`AGENT_SYSTEM_PROMPT.md`](aris-reference/AGENT_SYSTEM_PROMPT.md)：可直接贴入智能体的 ARIS 系统提示词。
