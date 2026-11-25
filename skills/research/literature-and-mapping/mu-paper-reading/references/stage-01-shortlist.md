# 01 奖项短名单

先读 [scope.md](scope.md)。这一步不下载后精读，不写摘要，不写笔记文件。

## 输入

- `track`：`LLM`、`LRM` 或 `both`。缺省时先问，不默认混线。
- 年份窗口：默认近 5 年。
- 会议列表：默认 scope 中的 14 个会议。
- 短名单上限：默认每条线路 6 篇。

## 做法

1. 读取该线路的 awesome 仓库，只提取与 machine unlearning 相关的术语、方法类别、基准和论文标题，作为相关性参照。
2. 只从会议官网的 awards 或 outstanding papers 页收集 Best Paper、Best Student Paper、Honorable Mention、Outstanding Paper，以及该会等价奖项。
3. 记录 `track`、`source_repo`、奖项页 URL、论文官方页 URL、标题、作者、会议、年份。仓库里有而奖项页没有的论文，不补奖项。
4. 用 Google Scholar 核对作者、正式发表信息和被引数，写明检索日期。
5. 用 Cited by 只留三条脉络，每条 2–4 篇：直接前作、同期竞争、后续延伸。引用关系与相似主题分开写。

官网或 Scholar 打不开时，该字段标「待核」，不凭记忆编造奖项、作者或引用数。

## 输出后停止

按线路给出短名单。每篇包含上面的字段、三条脉络，以及一句入选理由。然后请用户指定一篇进入预读。
