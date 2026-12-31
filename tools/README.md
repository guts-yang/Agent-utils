# Tools（ARIS 运行时 Helper 与脚本层）

本目录是 `skills/Auto-Research-In-Sleep/` 流水线技能的运行时依赖层（**必需**，缺失会导致证据门、停止门与 claim 判定停在 `BLOCKED`）。

## 解析链

技能运行时按以下顺序查找 helper：

```text
<project>/.aris/tools/<helper>
<project>/tools/<helper>
$ARIS_REPO/tools/<helper>
$HOME/.aris/repo  ->  $ARIS_REPO/tools/<helper>
```

## 目录与文件分组

### 子目录
- `experiment_queue/`：实验队列管理与 manifest 构建（`queue_manager.py`、`build_manifest.py`、`README.md`）。
- `meta_opt/`：技能触发评测与日志工具（`trigger_eval.py`、`trigger_evals.sample.json`、`log_event.sh`、`check_ready.sh`）。

### 核心门禁与状态管理
- `run_state.py`、`idea_discovery_gate.py`、`review_gate.py`、`forensics_gate.py`：阶段状态与门禁检查。
- `evidence_check.py`、`copilot_native_evidence.py`、`provenance.py`、`reviewer_route.py`：证据核验、来源追踪与评审路由。
- `save_trace.sh`、`iteration_log.py`、`capture_filter.py`、`watchdog.py`：运行轨迹保存、迭代日志与进程监控。

### 文献检索与论文辅助
- `arxiv_fetch.py`、`deepxiv_fetch.py`、`openalex_fetch.py`、`semantic_scholar_fetch.py`：学术文献抓取。
- `exa_search.py`、`firecrawl_search.py`、`keenable_search.py`：网页与知识检索。
- `verify_papers.py`、`verify_paper_audits.sh`、`research_wiki.py`、`verify_wiki_coverage.sh`：论文核验与研究知识库维护。
- `extract_paper_style.py`、`figure_renderer.py`、`paper_illustration_image2.py`、`overleaf_setup.sh`、`overleaf_audit.sh`：论文风格提取、图表渲染与 Overleaf 同步审计。

### 安装、同步与本地补丁
- `install_aris.sh` / `install_aris.ps1` / `install_aris_codex.sh` / `install_aris_copilot.sh`：各平台 ARIS 安装脚本。
- `smart_update.sh` / `smart_update.ps1` / `smart_update_codex.sh` / `smart_update_copilot.sh`：上游同步更新脚本。
- `patch_hunyuan_family.py`：本地补丁脚本，补充 `hunyuan` / `hy4` 模型家族映射（支持 `--check` 校验）。
- `check_skills_inventory.py`、`skill_picker.py`、`skill-groups.tsv`、`lint_skills_helpers.sh`、`convert_skills_to_llm_chat.py`：技能清单检查、分组与格式转换。
- `audit_codex_invocation.py`、`probe_codex_invocation.py`、`generate_codex_claude_review_overrides.py`、`threat_scan.py`、`requirements-codex-policy-audit.txt`：调用审计、override 生成与安全扫描。
