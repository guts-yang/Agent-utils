# Skills 目录导航与功能简介

本目录存放所有独立技能包（每个技能以 `SKILL.md` 为入口）。按用途分为 **分类技能（39）**、**Auto-Research-In-Sleep（87）** 与 **Supervisor-Skills 上游副本（13）**。

---

## 1. 通用与专题分类

### `agent-meta/`（Agent 元能力）
- `self-improvement`：记录执行中的错误、纠正与经验教训，用于 Agent 持续自我改进。

### `ai-information/`（AI 资讯）
- `aihot`：查询 AI HOT 中文 AI 资讯、精选热点、大模型/产品发布动态与 AI 日报。

### `career-and-jobs/`（求职与职业发展）
- `job-search-accelerator`：制定求职计划、将 JD 拆解为面试准备清单与针对性行动方案。

### `content-and-media/`（内容与自媒体）
- `douyin-topic-validator`：基于抖音站内登录态真实搜索数据，量化评估短视频选题的低粉爆款率、作者集中度与传播结构，结合红队挑刺给出「值得做 / 改包装再做 / 不建议做」结论。

### `developer-tools/`（开发与仓库工具）
- `github-python-repo`：面向 GitHub Python 仓库的开发、规范化与维护辅助技能。
- `supervisor-skills-repo-port`：将全局技能目录中的技能迁移并适配到 `Supervisor-Skills` 仓库。

### `documents-and-conversion/`（文档与格式转换）
- `markdown-to-pdf-offline`：离线将 Markdown 或 CSV 转换为排版良好的中文 PDF（适用于无 pandoc / wkhtmltopdf / headless Chrome 环境）。

### `lifestyle-and-travel/`（生活与旅行）
- `travel-itinerary-planner`：从零制定完整可执行的旅行攻略，按体验选目的地、按门到门总耗时选交通、地理聚类排每日动线、反向验证找酒店与美食，输出结构化文档/HTML 与行李清单。

### `visualization/`（科研绘图与可视化）
- `drawio-reconstruction`：将参考图高保真重构为可编辑的 Draw.io 图表并生成预览。
- `figure-designer`：设计科研论文架构图、示例图与实验结果可视化图表。

---

## 2. `research/`（科研全流程分类技能）

### `research/literature-and-mapping/`（文献检索与知识地图）
- `deep-research`：深度专题调研与多源证据综合分析。
- `mu-paper-reading`：面向机器遗忘（Machine Unlearning）论文的六阶段结构化精读与笔记生成。
- `paper-quick-reader`：快速提炼单篇论文的核心问题、方法、实验与局限。
- `research-knowledge-map`：将文献语料整理为研究领域分类体系、知识地图或综述大纲。
- `research-literature-scout`：领域文献摸底、论文清单扩展与代表性文献筛选。
- `research-paper-reading`：精读、讲解、对比单篇或多篇科研论文并做笔记。
- `verified-research-report`：产出带证据核验与出处追踪的研究报告。

### `research/ideas-and-methods/`（选题构思与方法验证）
- `idea-evaluator`：从新颖性、可行性与影响力等维度评估研究 idea。
- `research-challenge-definition`：将宽泛研究方向收敛为具体、有证据支撑且可证伪的研究挑战。
- `research-innovation-validation`：在对齐基线之上提出或验证创新方法并设计消融/对比实验。

### `research/benchmarks-and-reproduction/`（基准评测与实验复现）
- `benchmark-baseline-table`：构建与维护基准测试基线对比表。
- `benchmark-paper-inventory`：按指定 benchmark（如 TOFU/MUSE/WMDP）五路检索相关论文并按 CCF 分级整理清单。
- `research-baseline-comparison`：选择研究基线、搭建 SOTA 对比表并检查口径一致性。
- `research-baseline-reproduction`：复现选定研究基线并定位与原论文结果的差距。
- `sota-table-caliber-migration`：将 SOTA 对比表迁移或接入新的评测口径/基准框架。

### `research/writing-and-publication/`（论文写作与投稿）
- `benchmark-paper-template`：按五支柱框架组织 Benchmark / Evaluation 类论文结构。
- `de-ai-flavor`：通过「人写骨架 + 同领域语料锚点 + 忠实转换」降低英文论文与技术文本的 AI 味。
- `intro-drafter`：起草与打磨论文 Introduction 章节。
- `paper-math-note`：从学术 PDF 中提取精准公式并整理数学推导笔记。
- `paper-polish`：学术论文语言润色与表达优化。
- `paper-venue-ccf-verify`：核验论文真实发表出处、区分正式发表与 arXiv 预印本并按 CCF-A/B/C 分级打标。
- `paper-writer`：按章节撰写学术论文正文内容。
- `pre-submission-reviewer`：投稿前模拟审稿人检查论文逻辑、实验与表述漏洞。
- `tech-paper-template`：技术类论文通用结构模板与写作规范。

### `research/workflows/`（科研流程编排与审计）
- `anti-autoresearch`：只读取证工作流（内含 `bundle/` 取证子技能），对 `results.tsv` / `run.log` 建立证据账本并做确定性裁决。
- `research-seven-round-orchestrator`：七轮端到端科研编排器，串联阅读、文献、知识地图、挑战定义、基线、复现与创新验证。
- `research-weekly-review`：周度或里程碑科研进度复盘与导师汇报整理。
- `unlearning-reproduction`：机器遗忘复现编排技能，按阶段 gate 串联初始化、idea discovery、实验桥接与审计。
- `vibe-research-workflow`：轻量级探索式科研工作流。

---

## 3. `Auto-Research-In-Sleep/`（87 个 ARIS 科研技能）

平铺存放来自 `Auto-claude-code-research-in-sleep` 的 87 个科研流水线技能及同级 `shared-references/` 共享规范，覆盖 9 大用途：

- **文献检索与知识管理（14）**：arXiv、AlphaXiv、OpenAlex、Semantic Scholar、DeepXiv 等检索与研究知识库维护。
- **研究构思与流程编排（11）**：idea 发现与查新（`idea-discovery`、`novelty-check`）、方法细化、端到端研究流水线与技能优化。
- **实验管理与算力调度（15）**：实验设计、队列运行、监控、消融分析，以及启智 / vast.ai / Modal 算力调度。
- **论文写作与投稿（17）**：大纲规划、LaTeX 撰写与编译、海报、幻灯片、讲稿、rebuttal 与重投。
- **评审与研究诚信审计（8）**：多轮自动评审（`auto-review-loop`）、引用核验、结果-声明一致审计（`result-to-claim`）与投稿前取证。
- **数学推导与形式化证明（5）**：公式推导、Lean 形式化与证明撰写/核验。
- **专利挖掘与撰写（10）**：现有技术检索、权利要求、说明书、实施例与辖区格式。
- **图表与可视化（6）**：SVG、Mermaid、论文插图与像素图生成。
- **实用工具（1）**：飞书通知。

详细逐项调用说明见 [`../prompts/aris-reference/AUTO_RESEARCH_IN_SLEEP_USAGE.md`](../prompts/aris-reference/AUTO_RESEARCH_IN_SLEEP_USAGE.md)。

---

## 4. `Supervisor-Skills/`（13 个上游 Vendored 副本）

从 `guts-yang/Supervisor-Skills` vendored 的上游只读副本，保留上游原始技能名（如 `deep-research`、`idea-evaluator`、`drawio-reconstruction`、`paper-polish`、`pre-submission-reviewer`、`rebuttal-guidance`、`vibe-research-workflow` 等），供对照与同步参考，不重复计入顶层技能总数。
