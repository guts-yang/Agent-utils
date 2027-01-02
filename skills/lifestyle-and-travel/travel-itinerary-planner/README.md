# 旅行攻略规划师（Travel Itinerary Planner）快速上手

从零制定完整可执行的旅行攻略，拒绝“网红滤镜 + 堆砌景点名”。围绕四条核心方法论推进：**先定体验再选目的地**、**交通算门到门总耗时而非票价**、**地理聚类排每日动线**、**反向验证找酒店与美食**，最终输出结构化攻略文档（支持单文件交互/可打印 HTML）与分类行李清单。

## 前置条件

- **联网检索能力**：用于核实景点开放时间、预约规则、票价、天气与近期评价（所有时效信息均标注查询日期）。
- **本地运行环境**（可选）：`python3`（配套脚本 `scripts/door_to_door.py` 零第三方依赖，用于快速生成门到门交通对比表）。

## 安装与加载

- **直接在本仓库使用**：把 `skills/lifestyle-and-travel/travel-itinerary-planner/` 交给支持 `SKILL.md` 的 Agent 加载。
- **安装到个人 Cursor 技能目录**：
  - **macOS / Linux**：
    ```bash
    cp -r skills/lifestyle-and-travel/travel-itinerary-planner ~/.cursor/skills/travel-itinerary-planner
    ```
  - **Windows (PowerShell)**：
    ```powershell
    Copy-Item -Recurse -Force "skills\lifestyle-and-travel\travel-itinerary-planner" "$HOME\.cursor\skills\travel-itinerary-planner"
    ```

## 快速上手

加载技能后，直接用 `/travel-itinerary-planner` 或自然语言发起规划，例如：

> 用 `/travel-itinerary-planner` 帮我规划一次 4 天 3 晚的自由行：深圳出发，想看海放松、吃本地小吃，预算人均 3500，不赶特种兵行程。

> 我计划五一去泉州玩 3 天，帮我做一份按片区聚类的每日动线、住宿选址建议和避雷美食清单，并附带可打印的 HTML 攻略。

> 帮我复核并优化这份现有的 5 天云南行程，看看有没有跨城折返和闭馆踩坑。

### 独立运行门到门交通对比脚本

```bash
python3 skills/lifestyle-and-travel/travel-itinerary-planner/scripts/door_to_door.py options.json
# 或输出结构化 JSON
python3 skills/lifestyle-and-travel/travel-itinerary-planner/scripts/door_to_door.py options.json --json
```

## 5 阶段工作流概览

1. **确定方向**：先明确核心体验（看海/古城/美食/户外/放松等）与约束（出发地、天数、人数、预算、节奏、住宿偏好），再选目的地；给出天气底线与门到门交通方案对比。
2. **规划行程路线**：按片区梳理景点分布，同片区聚类放同一天，给出含时间段、接驳方式与缓冲时间的每日时间线，并现查开放时间与预约要求。
3. **住宿推荐**：按「景点步行圈 > 地铁/公交枢纽 500m > 打车友好」选址，结合连锁品牌密度与近 3 个月差评（卫生、隔音、位置、交通）筛选候选。
4. **美食推荐**：下沉到片区/街道级检索，过滤探店软文与营销号，优先真实用户与本地信号，按片区输出清单。
5. **临行准备**：整合为六大板块结构化攻略（或单文件 HTML），附五类场景化行李清单与出行前截图清单。

## 目录结构

- `SKILL.md`：技能主入口、五阶段门控与硬性约束
- `references/intake-questions.md`：需求补全清单与追问模板
- `references/transport-door-to-door.md`：门到门交通耗时计算模型与对比表规范
- `references/route-clustering.md`：地理聚类与每日动线设计规则
- `references/hotel-selection.md`：住宿选址逻辑与差评四维审查
- `references/food-hunting.md`：街道级美食检索与软文识别信号
- `references/packing-checklist.md`：五类场景化行李清单模板
- `references/output-template.md`：结构化攻略输出模板
- `scripts/door_to_door.py`：门到门交通方案对比表生成脚本（零依赖）
- `assets/itinerary-template.html`：可交互/可打印单文件 HTML 攻略模板
