# 范围、线路与字段

## 主题

`machine unlearning`。优先看三件事：遗忘是否成立、效用是否保住、评测是否对得上威胁模型。

## 线路

两条线路默认并行，不混用论文、基线、模型、数据、评测指标和研究脉络。只有用户明确要求时才做跨线路对照。

| track | 含义 | 入口 |
|---|---|---|
| `LLM` | LLM unlearning | https://github.com/guts-yang/awesome-llm-unlearning |
| `LRM` | LRM unlearning | https://github.com/guts-yang/awesome-lrm-unlearning |

`both` 表示两条线路各跑一遍短名单，输出仍按 `track` 分开。

## 会议池

`AAAI`、`ACL`、`CVPR`、`ICCV`、`ICML`、`IJCAI`、`NeurIPS`、`ACM MM`、`COLING`、`EMNLP`、`NAACL`、`COLT`、`ECCV`、`ICLR`。

会议名不是质量证明。筛选时看论文是否真的做 machine unlearning。不要把未核验的会自动标成某个 CCF 等级。

## 必留字段

每篇候选和笔记都保留：

- `track`：`LLM` 或 `LRM`
- `source_repo`：对应 awesome 仓库 URL
- `venue`：会议名与年份
- `award`：奖项名称；奖项页没有则写「未提及」，不因仓库收录而补奖
- `paper_version`：正式发表、arXiv 或用户提供的 PDF 版本
- `verification_status`：`已核对`、`待核` 或 `未回原文`

无法核实的奖项、引用数、作者和实验数字标「待核」。文中没有的开源、证明或实验写「未提及」。
