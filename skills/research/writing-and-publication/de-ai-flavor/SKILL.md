---
name: de-ai-flavor
description: 通过「人写骨架 + 同领域真实语料锚点 + AI 忠实转换」的分工流程，降低英文论文与技术文本中的 AI 味（机械感、模板化、空泛表达）。当用户要求去AI味、降AI率、让文字不像机器生成、把中文逻辑稿转成地道英文、借同行真实表达改写段落，或抱怨文字像公关稿/平均腔时使用。不用于从零代写、无语料的泛泛润色或纯语法校对。
agent_created: true
---

# De AI Flavor（去 AI 味改写）

## 定位

本技能不是润色器，而是**人机分工执行器**。核心判断来自被拆解的文章：AI 味不是语法问题，而是概率预测向语料"平均值"坍缩的结果；在 Prompt 里堵漏洞是"按葫芦起瓢"，因为骨架和思路是 AI 编的。因此执行以下三条分工：

1. **思考和叙事骨架归人**——用户用最顺手的母语写清楚逻辑、判断、因果、数据解读。
2. **地道表达向同领域真实文献借**——从用户准备引用的已发表论文中检索原句作为锚点。
3. **AI 退后一步**——只做两件事：精准检索参考原句、把用户思考忠实转换成目标语言。

思路出处与「原文 / 扩展」边界见 `references/source_notes.md`。

## 触发条件

- 显式请求：去AI味、降AI率、不像人写的、太模板、太空泛、机械感、写得像母语者、洗掉AI腔、公关腔。
- 上下文请求：用户提供草稿并强调"自然、有棱角、像人写"；或提供中文逻辑稿要求转英文且保留人味。
- 不触发：纯语法校对、格式转换、摘要压缩、从零代写。

## 输入要求

| 项 | 要求 |
|---|---|
| 必选 | **用户自写的骨架/初稿**（母语最佳，含逻辑与判断）+ 目标（期刊/受众/字数/语言） |
| 强烈建议 | **同领域真实语料**（≥3 篇 PDF 或文本），决定成败；无语料只能降级 |
| 可选 | 术语表（中英对照）、风格要求（美式拼写/期刊习惯）、标注"勿动"的精修段、查重阈值（默认 8 英词 / 16 汉字） |
| 降级 | 有骨架无语料 → 只清理模板句式与空泛词，交付物首行声明"未达去AI味条件"；无骨架 → 先请用户写骨架，不代写 |

## 核心工作流

按顺序执行 S0–S6；细则与判定口径见 `references/workflow.md`。

**S0 输入体检**：确认"人写骨架 + 真语料"是否齐备 → 决定完整流程 / 降级 / 退回。

**S1 建锚点库**：
```bash
python scripts/anchor_lib.py build --input <PDF或文本目录> --output anchors.json --lang auto
```
无 pypdf 时先把 PDF 转 `.txt`/`.md`。脚本按章节切片、分句、过滤短句。

**S2 骨架诊断（只诊断，不代写）**：在骨架上标出重锤句、留白句、逻辑断点；输出诊断清单，等用户确认。绝不替用户写正文。

**S3 锚定改写**：
```bash
python scripts/anchor_lib.py retrieve --anchors anchors.json --query "<当前段落或英文关键词>" --topk 5
```
阅读候选，借句式结构/措辞/论证节奏，按用户意思重写；找不到合适锚点时保留朴素原句，不自由扩写。

**S4 忠实转换**：先建术语表（复制 `assets/terms_template.json`），锁定一词一译与风格要求；翻译后核查漏译术语和丢失数字。关键句可选单模型 3 版或多模型并排。

**S5 增量改稿**：精修段标记"勿动"；骨架改动后只对改动部分重跑 S3–S4，不推倒重来。

**S6 质检**：
```bash
python scripts/qc.py all --draft draft.txt --skeleton skeleton.txt --anchors anchors.json --terms terms.json --out qc_report.json
```

## 改写策略

针对原文点名的三种坍缩，采取具体反制：

| 坍缩 | 反制 |
|---|---|
| 词汇（pivotal / tapestry / realm / multifaceted / delve 等） | 命中不直接替换；回锚点库找同行真实用词，找不到就留朴素说法。**禁止靠禁词表机械换词** |
| 句式（Not only...but also...、it is worth noting that、段首 Furthermore/Moreover/Additionally） | 按锚点句重组句架，去掉铺垫外套 |
| 逻辑（四平八稳、公关稿、信息密度低） | 由用户在 S2 标注重锤/留白；改写后核查是否被抹平，删掉不提供新信息的句子 |
| 抄形 | 连续 **8 个英文词 / 16 个汉字**与锚点一字不差 → 强制重写 |
| 术语 / 数字 | 术语表锁定，一词一译；骨架数字必须全部出现在译稿 |

三条硬约束：**不凭空扩写；借真实表达而非自造；意思完全以用户为准。**

## 输出格式

按 `assets/output_template.md` 输出六部分：降级说明（如适用）→ 主稿 → 锚点溯源表（改写句/借鉴来源/最长连续重合/判定）→ 术语一致性表 → 质量检查报告 → 变更 diff。

## 质量检查标准

硬性（一票否决）：连续 8 英词 / 16 汉字重合；术语前后不一致；数字丢失；AI 在 S2 代写骨架。

软性（逐条核实）：AI 味词命中数、模板句式命中数、信息密度、棱角度、锚点覆盖率。扫描命中只是提示，`qc.py` 不做自动改写。

## 应用示例

用户骨架（中文）："现有方法在长尾类别上表现差，我们改了损失函数，效果提升明显。"
锚点（用户库中同领域论文）：*"Prior work reports a consistent drop in accuracy as class frequency decreases."*

- 无锚点的 AI 自由扩写（反面）："In recent years, deep learning has achieved remarkable success... it is worth noting that existing methods often struggle with pivotal challenges... we propose a novel loss function that substantially improves performance..." → 空泛开头 + 油腻词 + 公关腔。
- 锚定改写（正面）：*"Prior work reports a consistent accuracy drop on the tail classes of [dataset]; our loss function narrows this gap by N points."* → 句式借自真实同行表达，判断和数字来自用户骨架，无连续抄形。

## 资源

- `scripts/anchor_lib.py`：锚点库构建与候选召回（纯标准库；PDF 需可选依赖）。
- `scripts/qc.py`：确定性质检——模式扫描、抄形检测、术语与数字一致性。
- `assets/flavor_patterns.json`：AI 味词/句式模式表（提示用，非禁词表）。
- `assets/terms_template.json`：术语表模板。
- `assets/output_template.md`：交付物模板。
- `references/workflow.md`：各步细则、降级策略、常见失败模式。
- `references/source_notes.md`：原文明确观点 vs 抽象扩展。
- `references/best-practices.md`：与 `paper-polish` 等技能的边界串联、语料准备与质检闭环最佳实践。
