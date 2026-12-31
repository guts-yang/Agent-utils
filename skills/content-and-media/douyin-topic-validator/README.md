# 抖音选题客观验证器（Douyin Topic Validator）快速上手

用抖音站内真实数据客观评估短视频选题是否值得现在拍，拒绝主观“捧臭脚”。通过登录态浏览器抓取抖音搜索样本，自动补全四维互动与作者粉丝/场均点赞数据，量化计算低粉爆款率、作者集中度、作者异动倍数、传播结构与生命周期，并结合爆款公式与红队挑刺给出 **值得做 / 改包装再做 / 不建议做** 的明确结论。

## 前置条件

1. **浏览器工具**：支持 `cursor-ide-browser`（或同类带 CDP 的浏览器 MCP），且需在浏览器中**登录抖音网页版**（未登录或触发滑块验证时，Agent 会暂停并提示你扫码/验证）。
2. **本地运行环境**：`python3` 与 `curl`（配套分析脚本 `scripts/analyze_topic.py` 零第三方依赖）。

## 安装与加载

- **直接在本仓库使用**：把 `skills/content-and-media/douyin-topic-validator/` 交给支持 `SKILL.md` 的 Agent 加载。
- **安装到个人 Cursor 技能目录**（推荐，与 `SKILL.md` 中默认脚本路径 `$HOME/.cursor/skills/douyin-topic-validator/scripts/analyze_topic.py` 一致）：
  - **Windows (PowerShell)**：
    ```powershell
    Copy-Item -Recurse -Force "skills\content-and-media\douyin-topic-validator" "$HOME\.cursor\skills\douyin-topic-validator"
    ```
  - **macOS / Linux**：
    ```bash
    cp -r skills/content-and-media/douyin-topic-validator ~/.cursor/skills/douyin-topic-validator
    ```

## 快速上手

加载技能后，直接用 `/douyin-topic-validator` 或自然语言发起评估，例如：

> 帮我用 `/douyin-topic-validator` 评估一下「用猫 meme 讲哲学」这个抖音选题现在值不值得拍。

> 我想拍一个「AI 拟人化面试」的抖音短视频，帮我查下站内数据和低粉爆款分布，看看是不是自嗨。

## 4 步工作流概览

1. **拆解搜索词**：将选题拆成 2～3 个精准搜索词（核心切口词 + 同义/变体词），避免只搜宽泛大词。
2. **登录态抓样本**：通过 `cursor-ide-browser` 打开抖音综合搜索页（`type=general`），注入 `scripts/extract_search.js` 采集综合/最多点赞/最新发布样本。
3. **脚本补全与算账**：运行 `scripts/analyze_topic.py` 并发补齐每条视频的赞/评/藏/转、发布时间及作者粉丝数与历史场均赞，生成结构化指标与证据表。
4. **输出硬核判定报告**：按「低门槛进入 × 预期差拉扯 × 情绪/社交回报」打分、列出红队 3 个最可能死因，并给出可执行建议。

## 目录结构

- `SKILL.md`：技能主入口与执行规范
- `methodology.md`：指标口径、判定阈值与三档结论规则
- `scripts/extract_search.js`：抖音搜索页 React Fiber 数据提取脚本
- `scripts/analyze_topic.py`：视频与作者数据补全及量化分析脚本
