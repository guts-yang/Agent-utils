# Agent Utils

个人 agent skills 与科研任务提示词仓库。每个技能是一个独立目录，入口是 `SKILL.md`；脚本、参考资料、模板和元数据留在原包里，不合并成一个大文件。

仓库共 **125 个顶层技能包**。`skills/research/workflows/anti-autoresearch/bundle/` 里另有取证子技能，它们属于该包，不重复计入 125。

## 布局

```
skills/                          顶层技能包
  <category>/<name>/             38 个分类技能（个人技能、仓库原有技能、复现编排与 Anti-Autoresearch）
  Auto-Research-In-Sleep/<name>/ 87 个 ARIS 科研技能，平铺，没有二级分类目录
    shared-references/           32 份跨技能共享规范，与各 skill 目录同级
  Supervisor-Skills/<name>/      13 个上游 vendored 技能，保留上游原名，不重复计入 125
prompts/
  research-reproduction/         本机复现项目的起点 prompt 与四段兼容提示词
  aris-reference/                Auto-Research-In-Sleep 的用法清单与系统提示词
tools/                           ARIS 规范 helper 层，49 项（含 1 个本地补丁脚本），技能运行时按链查找
templates/                       技能引用的 Markdown 模板，19 项
mcp-servers/                     可选评审/执行后端，12 个，未注册即不加载
skills-manifest.json             机器可读目录
```

`skills-manifest.json` 的每条记录包含 `name`、`directory`、`source_directory`、`category`、`source`。来源目录名和技能 `name` 不一致时（例如 `self-improving-agent__skillhub` → `self-improvement`），两边都保留。

`skills/Supervisor-Skills/` 是从 `guts-yang/Supervisor-Skills` vendored 的上游副本，保留上游技能原名（如 `idea-evaluator`、`deep-research`）。由于这些名称与现有技能重叠，该目录不计入上面的 125 个顶层技能包，也不重复写入 manifest 的 `skills` 数组；来源与 commit 记录在 manifest 的 `vendored_repositories` 中。

## 怎么用

把需要的技能目录交给支持 `SKILL.md` 的 agent 加载。显式调用用 `/技能名`；自然语言命中技能 `description` 时，先读完该包的 `SKILL.md`，再按其中的 workflow 使用 `scripts/`、`references/` 等资源。

内置、marketplace、插件和 Connector 自带的技能不在这里重复存放，由各自上游维护。

## 分类技能（38）

| 分类 | 技能 |
|---|---|
| `agent-meta` | `self-improvement` |
| `ai-information` | `aihot` |
| `career-and-jobs` | `job-search-accelerator` |
| `content-and-media` | `douyin-topic-validator` |
| `developer-tools` | `github-python-repo`、`supervisor-skills-repo-port` |
| `documents-and-conversion` | `markdown-to-pdf-offline` |
| `visualization` | `drawio-reconstruction`、`figure-designer` |
| `research/literature-and-mapping` | `deep-research`、`mu-paper-reading`、`paper-quick-reader`、`research-knowledge-map`、`research-literature-scout`、`research-paper-reading`、`verified-research-report` |
| `research/ideas-and-methods` | `idea-evaluator`、`research-challenge-definition`、`research-innovation-validation` |
| `research/benchmarks-and-reproduction` | `benchmark-baseline-table`、`benchmark-paper-inventory`、`research-baseline-comparison`、`research-baseline-reproduction`、`sota-table-caliber-migration` |
| `research/writing-and-publication` | `benchmark-paper-template`、`de-ai-flavor`、`intro-drafter`、`paper-math-note`、`paper-polish`、`paper-venue-ccf-verify`、`paper-writer`、`pre-submission-reviewer`、`tech-paper-template` |
| `research/workflows` | `research-seven-round-orchestrator`、`research-weekly-review`、`vibe-research-workflow`、`unlearning-reproduction`、`anti-autoresearch` |

`research-seven-round-orchestrator` 按阶段串起阅读、文献、知识地图、挑战定义、基线比较、复现和创新验证，并在门未通过时回退。`deep-research`、`verified-research-report`、`idea-evaluator` 是对应阶段的加深工具，不替代阶段门。`research-weekly-review` 做周度或里程碑复盘。

`anti-autoresearch` 是只读取证：把 autoresearch 的 `results.tsv` / `run.log` 整理成可锚定目录，再做证据账本和确定性裁决。入口是 [`skills/research/workflows/anti-autoresearch/SKILL.md`](skills/research/workflows/anti-autoresearch/SKILL.md)。执行前要设置 `AAR_ROOT` 指向该包，避免 bundle 内脚本被外层 git 根目录带走。

`unlearning-reproduction` 是机器遗忘复现编排 skill：按线路隔离初始化、idea discovery、experiment bridge、review/audit/claim，并通过 `INIT_REPORT.md`、`HANDOFF.md` 和 `.aris/runs/` 支持阶段 gate 与恢复。入口是 [`skills/research/workflows/unlearning-reproduction/SKILL.md`](skills/research/workflows/unlearning-reproduction/SKILL.md)，默认调用 `/unlearning-reproduction`。它只编排 ARIS，不复制各阶段 skill 的研究逻辑。

`douyin-topic-validator` 是抖音短视频选题客观验证技能：通过登录态浏览器抓取抖音站内真实搜索样本并补全视频四维互动与作者粉丝/场均点赞，量化评估选题是否值得做并给出红队挑刺。入口是 [`skills/content-and-media/douyin-topic-validator/SKILL.md`](skills/content-and-media/douyin-topic-validator/SKILL.md)，快速上手见 [`skills/content-and-media/douyin-topic-validator/README.md`](skills/content-and-media/douyin-topic-validator/README.md)。

来源：32 个复制自 `~/.workbuddy/skills/`（截至 2026-10-29），`github-python-repo` 是本仓库原有技能，`unlearning-reproduction` 是本仓库维护的编排技能，`mu-paper-reading` 是本仓库维护的机器遗忘精读技能，`anti-autoresearch` 打包自 `guts-yang/Anti-Autoresearch`（截至 2026-11-23）。

## Auto-Research-In-Sleep（87）

来自 [`guts-yang/Auto-claude-code-research-in-sleep`](https://github.com/guts-yang/Auto-claude-code-research-in-sleep)（`main` @ `3c2cf02`，2026-11-30），全部位于 `skills/Auto-Research-In-Sleep/`。下面的分类是用途分组，不是子目录。

| 分组 | 数量 | 内容 |
|---|---:|---|
| 文献检索与知识管理 | 14 | arXiv、AlphaXiv、OpenAlex、Semantic Scholar、DeepXiv 等检索，以及研究知识库 |
| 研究构思与流程编排 | 11 | idea 生成与查新、方法细化、端到端流水线、技能语料优化 |
| 实验管理与算力调度 | 15 | 实验设计、分析、监控、消融、设计空间探索，以及启智 / vast.ai / Modal |
| 论文写作与投稿 | 17 | 大纲、LaTeX、海报、幻灯片、讲稿、rebuttal、重投 |
| 评审与研究诚信审计 | 8 | 多轮评审、引用核验、论文数字核对、投稿前取证 |
| 数学推导与形式化证明 | 5 | 公式推导、Lean、证明撰写与核验 |
| 专利挖掘与撰写 | 10 | 现有技术、权利要求、说明书、实施例、辖区格式 |
| 图表与可视化 | 6 | SVG、Mermaid、论文插图、像素图 |
| 实用工具 | 1 | 飞书通知 |

常见串联：

- 找方向：`/idea-discovery` → `/novelty-check` → `/research-refine`
- 做实验：`/experiment-plan` → `/run-experiment` 或 `/experiment-queue` → `/analyze-results`
- 写论文：`/paper-plan` → `/paper-write` → `/paper-compile` → `/paper-claim-audit`
- 投稿：`/auto-review-loop` → `/rebuttal` → `/paper-talk` 或 `/paper-poster-html`

逐项调用说明在 [`prompts/aris-reference/AUTO_RESEARCH_IN_SLEEP_USAGE.md`](prompts/aris-reference/AUTO_RESEARCH_IN_SLEEP_USAGE.md)。可直接贴进智能体的系统提示词在 [`prompts/aris-reference/AGENT_SYSTEM_PROMPT.md`](prompts/aris-reference/AGENT_SYSTEM_PROMPT.md)。

## ARIS 运行时依赖

`skills/Auto-Research-In-Sleep/` 的流水线技能不是自包含的：`SKILL.md` 用相对路径引用同级的 `shared-references/`，并通过解析链调用 `tools/` 里的 helper。把这些目录裁掉，`/idea-discovery` 的证据门、`/auto-review-loop` 的停止门、`/result-to-claim` 的 claim 判定都会停在 `BLOCKED`。

`shared-references/` 之所以放在 `skills/Auto-Research-In-Sleep/` 下面而不是仓库根目录，是因为 `SKILL.md` 里写的是 `../shared-references/<name>.md`，必须与各 skill 目录同级。

三个顶层目录的用途与必要性：

| 目录 | 是什么 | 是否必需 |
|---|---|---|
| `tools/` | ARIS 规范 helper：`run_state.py`、`idea_discovery_gate.py`、`review_gate.py`、`evidence_check.py`、`provenance.py`、`save_trace.sh`、`reviewer_route.py`，以及文献检索脚本 | **必需**，删除即回到全链路 `BLOCKED` |
| `templates/` | 技能引用的文档模板。`/idea-discovery` 用到 `RESEARCH_BRIEF_TEMPLATE.md` 与 `RESEARCH_CONTRACT_TEMPLATE.md` | 建议保留，纯文本、体积可忽略 |
| `mcp-servers/` | 12 个评审/执行后端 | 本项目只需 `llm-chat` 与 `manual-review`；其余 10 个不在调用路径上，留着也不会被加载 |

helper 的解析链（`tools/` 里每个脚本都按这个顺序找自己）：

```text
<project>/.aris/tools/<helper>
<project>/tools/<helper>
$ARIS_REPO/tools/<helper>
$HOME/.aris/repo  ->  $ARIS_REPO/tools/<helper>
```

本仓库既是 `$ARIS_REPO`，也在项目根以 `tools` 软链暴露，所以上面几层都能命中。把整套依赖装进工作区的完整步骤见 [`prompts/research-reproduction/01-project-init.md`](prompts/research-reproduction/01-project-init.md)。

### 同步与本地改造

上游重新同步会覆盖本仓库对该上游的三处本地改造，必须按顺序重放：

1. **剥离 `argument-hint`**：`SKILL.md` frontmatter 里的 `argument-hint` 会让部分运行时的技能注册失败，87 个 skill 全部去掉了这一行。
2. **注入 Hy4 reviewer override**：`idea-discovery`、`experiment-bridge`、`auto-review-loop`、`experiment-audit`、`result-to-claim` 五个评审类技能追加项目 override，指向 [`reviewer-override.md`](skills/research/workflows/unlearning-reproduction/references/reviewer-override.md)。
3. **补充 `hunyuan` 家族映射**：上游的家族分类器不认识 `hy4`，会以 `unknown family` fail-closed。重同步后执行：

```bash
python3 tools/patch_hunyuan_family.py          # 幂等，已含 hunyuan 的文件跳过
python3 tools/patch_hunyuan_family.py --check  # 只检查，有未打补丁的文件则退出码 1
```

第 3 步改的是 `tools/provenance.py`、`tools/review_gate.py`、`tools/copilot_native_evidence.py`、`mcp-servers/llm-chat/server.py`、`mcp-servers/manual-review/server.py` 五处，必须一起改：`run_state.py` 和 `idea_discovery_gate.py` 从 `provenance` 取家族，只改 MCP 后端会让门禁与后端给出互相矛盾的结论。

`mcp-servers/` 里的后端不会自动生效，需要在运行时的 MCP 配置里注册（`LLM_MODEL=hy4`、`LLM_API_KEY` 从环境变量读取、`LLM_REVIEW_FALLBACK_ENABLED=true`）。任何密钥值都不写进本仓库的文件。

## 任务提示词

[`prompts/research-reproduction/`](prompts/research-reproduction/) 现在包含一个起点 prompt 和四段兼容提示词，按 ARIS 阶段分开。新运行优先使用 [`unlearning-reproduction`](skills/research/workflows/unlearning-reproduction/SKILL.md)；这些 prompt 保留给初始化、单阶段手动执行和迁移参考。里面写了工作区路径、数据盘和仓库分支，换项目时要改这些占位内容。两条线路各自使用 `tracks/<track>/`，不混用基线、数据和指标口径。

0. [`00-bootstrap-unlearning-reproduction.md`](prompts/research-reproduction/00-bootstrap-unlearning-reproduction.md)：先 clone 远程 Agent-utils，安装编排 Skill 和 ARIS 子 Skill，检查依赖，执行 dry-run 后再开始正式流程。
1. [`01-project-init.md`](prompts/research-reproduction/01-project-init.md)：环境、ARIS skills、仓库分支、数据盘、依赖和基线口径。6 步做完即停，并按线路写 `INIT_REPORT.md`。
2. [`02-idea-discovery.md`](prompts/research-reproduction/02-idea-discovery.md)：只调用 `/idea-discovery`，选定一个 idea 并写出实验计划。跳过 GPU pilot。
3. [`03-experiment-bridge.md`](prompts/research-reproduction/03-experiment-bridge.md)：在锁定基线上实现并跑实验，停在结果和 tracker。
4. [`04-review-and-claim.md`](prompts/research-reproduction/04-review-and-claim.md)：实验结果出现后调用一次 `/auto-review-loop`，再做诚信核对与 `/result-to-claim`。claim 不成立时把下一个候选交回 03。

## 维护

1. 新的个人技能放到最匹配的分类目录下，整包复制，保留 `SKILL.md` 和附属资源。
2. 在 `skills-manifest.json` 补上 `name`、`directory`、`source_directory`、`category`、`source`，并核对 `personal_skill_count` 与 `repository_skill_count`。
3. 改了从 `~/.workbuddy/skills/` 复制来的包之后，同步回原目录，或明确把本仓库当作该技能的 source of truth。
4. 推送前确认没有密钥、`.env`、个人数据或不该公开的资料。
5. 从 `guts-yang/Auto-claude-code-research-in-sleep` 重新同步 `Auto-Research-In-Sleep/`、`tools/`、`templates/`、`mcp-servers/` 之后，按上一节的顺序重放三处本地改造，尤其不要漏掉 `tools/patch_hunyuan_family.py`。
