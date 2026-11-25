---
name: mu-paper-reading
description: >
  陪读 Machine Unlearning 论文：从 AAAI、ACL、CVPR、ICCV、ICML、IJCAI、NeurIPS、ACM MM、COLING、EMNLP、NAACL、COLT、ECCV、ICLR 的奖项页筛 LLM unlearning 与 LRM unlearning 短名单，再按预读、三十分钟精读、实验核验和审稿质疑分步停住，最后只写一份嵌入 Figure 1 的 Markdown。用户提到机器遗忘、LLM/LRM unlearning、顶会 Best Paper、Honorable Mention、精读遗忘论文或抽出 Figure 1 时使用。不用于通用论文速读、领域综述或复现编排。
agent_created: true
---

# Machine Unlearning 论文精读

六步陪读。每步先读对应参考，答完即停。禁止把六步合成一篇总结。

## 何时使用

- 从上述顶会的 Best Paper、Best Student Paper、Honorable Mention、Outstanding Paper 里筛 machine unlearning 论文。
- 精读一篇 LLM unlearning 或 LRM unlearning 论文，并在最后抽出 Figure 1。

用户要的是通用速读卡时用 `paper-quick-reader`。要通用 R0 笔记时用 `research-paper-reading`。要按研究问题做领域覆盖时用 `research-literature-scout`。要核正式发表和官方链接时用 `paper-venue-ccf-verify`。本技能不调用这些技能。

## 输入

`track` 为 `LLM`、`LRM` 或 `both`。已有论文时给出 PDF、链接或正文。缺省年份窗口为近 5 年，每条线路短名单上限为 6。会议池、两条仓库和必留字段见 [references/scope.md](references/scope.md)。

## 从哪一步开始

- 没有短名单：从 01 开始。
- 已经指定一篇论文：从 02 开始。
- 用户明确说继续：只进入下一步。

| 步骤 | 参考 | 停在 |
|---|---|---|
| 01 奖项短名单 | [stage-01-shortlist.md](references/stage-01-shortlist.md) | 短名单，等用户指定一篇 |
| 02 四问预读 | [stage-02-preread.md](references/stage-02-preread.md) | 四问和领域位置，等用户通读 |
| 03 三十分钟精读 | [stage-03-close-read.md](references/stage-03-close-read.md) | 阅读路线、Figure 1 链路和核心公式 |
| 04 实验与消融 | [stage-04-probe.md](references/stage-04-probe.md) | 三组实验、消融和对照清单 |
| 05 审稿人质疑 | [stage-05-critique.md](references/stage-05-critique.md) | 五问、两类局限和 2 道无答案思考题 |
| 06 一份笔记 | [stage-06-note.md](references/stage-06-note.md) | 只在用户已回原文核对或明确跳过时落盘 |

## 硬规则

- 第 2–5 步不写笔记文件。
- 事实分成作者主张、原文位置、模型推断。没有出处的奖项、引用数和实验数字标「待核」。文中没写的开源、证明或实验写「未提及」。
- 极度精炼。不翻译大段原文，不铺背景，不列超参数和非核心基线。核心术语和贡献括注英文原文。公式用 LaTeX。类比之后必须指回章节、图、表或公式。
- 两条线路的论文、基线、数据和指标分开记。只有用户明确要求时才做跨线路对照。
- 领域不符时只输出下面这句，把 `{实际领域}` 换成概括，然后停止：

`⚠️ 领域不符提醒：经初步分析，您提供的论文主要涉及 {实际领域}，并未涉及机器遗忘学习的核心技术。已停止深度拆解。`

## 最终产物

默认路径 `notes/mu-reading/<track>/<短标题>.md`，图放在同目录 `figures/`。只写这一份 Markdown，嵌入从 PDF 抽出的 Figure 1。不生成思维导图，不自绘架构图。领域校验未通过的论文不写笔记。
