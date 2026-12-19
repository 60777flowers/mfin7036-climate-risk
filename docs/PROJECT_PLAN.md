# Group ClimateAlpha — MFIN7036 内部协作与交付计划

**最后更新**：2026-12-19  
**策略定调**：修正版「30% → 75% → 100%」两篇博客 + 英文终稿路线

## 1. 交付边界与视角分工（避免博客与最终报告撞车）

课程讲义明确要求：（1）博客按 **overall content** 评分，每篇至少 700 词（不含代码），须含图表与可复现代码片段；（2）博客必须以 **reflective journal** 视角撰写，且与 Final Report / Slides **significantly different**；（3）最终项目必须使用 **English-language text only**，中文试跑仅作为期中验证起点。

| 交付物 | 截止时间 | 覆盖进度 | 核心定位与内容 | 刻意留白（不提前剧透） |
|---|---|---|---|---|
| **Blog 01** (`blog/ClimateAlpha_01_...md`) | **2026-12-22 23:59** | ~30%（已完稿） | **中文 Pilot 的文本测量与面板清洗流水线**：问题动机、文献脉络、`jieba` 词典打分代码、Attention 工作簿重复列/文本格式清洗踩坑、样本漏斗（Fig 2）与分风险趋势（Fig 3） | 不放主回归表、不放聚类标准误、不放持仓权重诊断 |
| **Blog 02** (`blog/ClimateAlpha_02_...md`) | **2027-01-17 23:59** | ~75–80%（前半段已写好，1 月补后半段） | **计量推断陷阱 + 聚合权重验证 + 英文语料迁移反思**：<br>① *前半段（已完成）*：双向 FE 回归（Table 1 + `PanelOLS` 代码）、基金聚类标准误敏感性（Fig 1）、Top-10 等权 vs 市值加权重构偏差（Fig 2）<br>② *后半段（1 月补 450–550 词 + 1 图/小段英文代码）*：英文语料构建（Sautner et al. 2023 bigrams / 10-K 或电话会）、中英文 NLP 方法对比、防数据泄露/前视偏差（look-ahead bias）与 fallback 处理 | 不放最终英文项目的完整回归表、Brinson 归因和基金异质性检验 |
| **Final Project** (`group-name.zip`) | **2027-01-20 23:59** | 100% | **完整英文实证研究**：英文全样本主回归、稳健性检验（FF3 / 额外控制变量 / IV）、Brinson 业绩归因、结构化 vs 非结构化（或主动份额）异质性、Report PDF + Slides PDF + Who-did-what PDF + 完整可复现代码 | — |

## 2. 关键时间线与操作清单

### 阶段一：期中博客收尾（2026-12-19 ～ 2026-12-22）
- [x] 将原长稿拆分为 `ClimateAlpha_01`（定稿）与 `ClimateAlpha_02`（草稿，带 `Status: draft`）
- [x] 图片重命名与 `analysis/blog_analysis.py` 同步（`01` 留 3 张图，`02` 留 2 张图）
- [ ] 全组通读 `ClimateAlpha_01_mapping-climate-risk-from-annual-reports-to-fund-portfolios.md`，确认无表述/署名问题
- [ ] 本地 Pelican 预览最终确认（见第 4 节命令）
- [ ] **12/22 23:59 前**：把 `ClimateAlpha_01_...md` 和对应的 3 张 `ClimateAlpha_01_*.png` 发邮件给老师/TA 上传
- [ ] **发布后 3 天内**：在课程网页论坛公告 Blog 01（讲义硬性要求）

### 阶段二：英文语料与模型开发（2026-12-23 ～ 2027-01-10）
- [ ] **文本与词典（Workstream 1）**：确定英文语料来源（美股 10-K / Earnings Call 文本），基于 `draft/reference/sautner2023/` 的 bigram 词表或嵌入扩展构造 firm-year 气候风险暴露
- [ ] **基金面板与持仓权重（Workstream 2）**：同步保存原始持仓权重 $w_{i,j,t}$、股票-公司映射表、基金收益与美股 Carhart 因子，**严格对齐披露日期与收益窗口以防 look-ahead bias**
- [ ] **计量与稳健性（Workstream 3）**：沿用 Blog 02 确立的规范——默认报告基金层面聚类标准误（同时附默认 SE 对比），推进稳健性、Brinson 归因与异质性分析

### 阶段三：终稿博客与最终项目冲刺（2027-01-11 ～ 2027-01-20）
- [ ] **1/11 – 1/15**：补完 `ClimateAlpha_02` 的英文迁移后半段（450–550 词 + 1 张英文语料诊断图或可复现英文 NLP 代码片段）
- [ ] **1/16**：删除 `ClimateAlpha_02` 顶部 `Status: draft`，跑通 Pelican 预览
- [ ] **1/17 23:59 前**：提交 Blog 02（Markdown + `ClimateAlpha_02_*.png`），发布后 3 天内发论坛公告
- [ ] **1/20 23:59 前**：打包提交 `ClimateAlpha.zip`（Report PDF、Slides PDF、Who-did-what PDF、`.py` 代码、notebooks/data）

## 3. 组内分工对照

| 模块 | 核心任务 | 对应交付物 |
|---|---|---|
| **1. 英文文本与词典** | 英文年报/电话会抓取或清洗、Sautner/Li 词典与打分脚本、NLP 对比实验 | Blog 02 后半段、Final Code & Report |
| **2. 基金面板与权重** | 英文市场基金持仓权重、收益与 Carhart 因子对齐、防前视偏差检查 | Blog 02 后半段、Final Data & Report |
| **3. 计量与机制检验** | 英文主回归（聚类 SE）、稳健性检验、Brinson 归因、异质性分析 | Final Report & Slides |
| **4. 复现与可视化** | 维护 `analysis/` 端到端脚本、图表输出、Pelican 本地渲染检查 | Blog 01/02、Final Code |
| **5. 统筹与写作** | 进度把控、博客定稿与提交通知、Report/Slides/Who-did-what 整合 | 全流程里程碑 |

## 4. 仓库与提交规范速查

- **博客命名**：`ClimateAlpha_XX_title-slug.md`；图片命名：`ClimateAlpha_XX_description.png`，正文用 `{static}/images/...` 引用。
- **当前文件映射**：
  - `Blog 01` 图片：`ClimateAlpha_01_pipeline.png`、`ClimateAlpha_01_sample-funnel.png`、`ClimateAlpha_01_cce-trends.png`
  - `Blog 02` 图片：`ClimateAlpha_02_inference.png`、`ClimateAlpha_02_aggregation-check.png`（后续新增英文图命名为 `ClimateAlpha_02_english-*.png`）
- **本地 Pelican 预览**（在 `work/course-blog` 根目录执行）：
  ```powershell
  python -m pelican content -t themes/elegant-5.4.0 --autoreload --listen
  ```
- **合规提醒**：切勿将 HKU 课程讲义、大纲、考题等材料提交到 GitHub 仓库；博客中不要出现学号或任何账号密码。
