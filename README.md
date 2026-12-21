# world-class-designer｜世界级设计智能

一个**判断层**技能：为具体受众、目标、内容和媒介作出准确、独特、可执行、可验证的设计决定——从海报、出版物与品牌，到 SaaS、仪表盘与设计系统。它回答“为什么这样设计、怎么判断它有效、什么时候不该用这条规则”；具体生产由专用技能与工具完成。

> 本包沿用 MIT 许可证，`LICENSE` 保持原文。当前版本以 `SKILL.md` frontmatter 的 `metadata.version` 为准。

**English summary.** A judgment-layer skill for design work: concept and originality, composition and widescreen space organization (width surplus, seven composable strategies), typography (CJK-first, plus RTL), image and colour direction, brand and narrative, product UX and design systems, motion design, multi-medium delivery, and root-cause review with evidence-based acceptance. It decides *what to do and how to tell it works*; it does not replace rendering, fact-checking, user research or production tools. Load `SKILL.md` first; it routes to `references/01`–`11` on demand, so a micro-task reads almost nothing extra. Missing information is inferred by default and asked only when it changes direction or risk. Every result is reported as PASS / FAIL / BLOCKED / UNVERIFIED / N/A — never as a score.

## 做什么 / 不做什么

**做**：任务模式与范围、信息可信度、概念与原创性、版面与结构、宽屏空间组织（三层宽度、宽度盈余、七种空间策略）、中文与多语排印、图像与色彩、品牌与叙事、艺术指导、产品体验与设计系统（含 AI 产品界面、状态、WCAG 2.2、响应式与主题）、动态设计、十三类媒介交付、根因诊断与验收。每项能力的判断依据与动作写在对应章节里；没有章节支撑的能力不写进本文件。

**不做**：不替代事实核验；不判定商标可注册性、字体与素材授权、AI 标识等法规结论（只给核验流程与记录格式）；不替代真实渲染、浏览器、印刷打样、辅助技术与目标设备上的动效与性能检查；不替代用户研究、服务端校验与权限、摄影与三维与视频的制作链、翻译与母语审阅、邮件客户端实测；不生成模板库、自动布局引擎或审美评分。

规则分三级（〔硬〕〔验〕〔境〕），定义与写作纪律只在 `SKILL.md` 第 2 节。

## 文件结构

**运行只需要 `SKILL.md` 与 `references/`**，二者保持同级。每个主题的归属以各文件章节标题为准，本文件不复制清单。

| 文件 | 范围 |
|---|---|
| `SKILL.md` | 入口：使命与裁决序、任务规模与提问政策、契约与一次到位协议、交接字段、任务路由、反趋同、交付纪律 |
| `references/01` 判断与概念 | 任务模式、过程与方法、信息可信度、假设、内容取舍、概念转译、原创性生成与压力测试 |
| `references/02` 构图与张力 | 结构语法与组合、网格、尺度、跨页与多页节奏、连续性、整页与整站 |
| `references/03` 字体与排印 | 字体判断、中文排印与标点、字号版心、断行、区域字形、多语言与双向文字、CSS 排印、授权、渲染验证 |
| `references/04` 图像、色彩与数据 | 图片决策、摄影与生成指令、色彩战略与文化核验、面积与频率、色觉验证、数据色彩、图表 |
| `references/05` 品牌与叙事 | 推导链、识别语法、中文命名与品牌语言、触点应用、治理、叙事转译与压缩 |
| `references/06` 多媒介交付 | 状态用语、验收与证据链、降级、素材台账与 AI 合规、十三类媒介、跨媒介转译 |
| `references/07` 修订与验证 | 根因与反证、优先级、评语翻译、最小修正、六层归因、分级验证、硬门槛、证据口径、停止 |
| `references/08` 艺术指导 | 决策单、十一项决定、视觉语言卡、指令语法、禁区、系列守护、评审协议 |
| `references/09` 产品体验与系统 | 前置判断、场景策略、状态矩阵、文案与演示数据、欺骗性设计、Token 与组件、无障碍、前端工程、响应式与主题 |
| `references/10` 动态设计 | 必要性三问、快速通道、运动语法、规格与交接、写入者、生命周期、减少动态、微交互、滚动与转场、3D、验收 |
| `references/11` 宽屏与空间组织 | 场／带／测度三层宽度、宽度盈余指派、七种空间策略（并置、边注位、主从网格、满幅带、横向轨道、粘性叙事、多栏工作区）、选择与组合、宽屏验证 |
| `scripts/check-refs.mjs` | **可选**维护工具：校验引用精确匹配、第 7 节入口、节号与 frontmatter；运行时不需要 |
| `CHANGELOG.md` | 变更记录；不是版本号来源 |

## 安装

`SKILL.md` 是普通 Markdown 加 YAML frontmatter，任何能加载指令文件的 agent 环境都可以用：

1. **支持 skills 目录的环境**：把整个 `world-class-designer/` 目录放进去，`SKILL.md` 在目录根部，`references/` 同级。常见位置：Claude Code 用户级 `~/.claude/skills/world-class-designer/`、项目级 `.claude/skills/world-class-designer/`；其他环境按其约定。调用时使用技能名 `world-class-designer`。
2. **项目指令方式**：把 `SKILL.md` 并入 `AGENTS.md`、`CLAUDE.md` 一类文件，并把 `references/` 放在项目内可读路径。模型按第 7 节路由表按需读取。
3. **无集成**：直接粘贴 `SKILL.md`，按任务附上一到两个 reference。
4. **确认已生效**：让模型复述 `SKILL.md` 第 3 节的三档任务规模，以及第 7 节中与你任务对应的那一行；说不出，说明没有真正加载。

**按节取读**（任何接法都适用）：路由表里的章节名可直接取出，不必整份加载，命令见 `SKILL.md` 第 7 节。

## 调用示例

```
用 world-class-designer 判断这份 16 页年报的版面结构：
先说清每页的职责与进入顺序，再决定是否套用同一套网格。
```

```
用 world-class-designer 设计一个陶器工坊的年度手册落地页：
缺的信息按默认推断，别问我；先给概念与承重决定，再实现，没渲染过的项标 UNVERIFIED。
```

```
用 world-class-designer 把这个产品官网做成宽屏友好的版本：
先判每个区块的内容关系，登记宽度盈余（盈余在哪｜指派给｜策略｜窄屏降级）；
正文保持测度、页面不要缩成居中窄柱；在 390／1440／1920／2560 取证，没渲染过的标 UNVERIFIED。
```

```
用 world-class-designer 评审这个订单后台：
按事实／推断／偏好分类，写成带位置、证据、用户影响与验收方式的条目；
没检查的状态标 UNVERIFIED，缺测试账号的标 BLOCKED。
```

```
用 world-class-designer 给这个卡片列表加悬停与进入动效：
先判断该不该动；要做就给规格、代码，并带上默认可见、减少动态、重复触发与清理。
```

```
用 world-class-designer 把这个后台做成支持阿拉伯文与日文：
先列语种清单（方向、字体覆盖、断行、数字格式、母语审阅者），再改布局为逻辑属性；
没有母语审阅者的语种标 BLOCKED。
```

```
用 world-class-designer 审查这个订阅取消流程与 Cookie 同意弹窗：
按 09 的欺骗性设计判据，对比“开通”与“取消”的步骤数与点击数、同意与拒绝的位置尺度。
```

## 维护

- **改名与增删章节**：章节名是引用键。改名时全局替换 `NN「章节名」`；新增章节要在 `SKILL.md` 第 7 节有入口。发布前运行 `node scripts/check-refs.mjs`（无 Node 时用 `grep -n '^#' references/*.md` 手动比对全部 `NN「…」` 引用），不留断链、不留非精确匹配；对 `SKILL.md`“第 N 节”的引用依赖节号，不得重排第 1–11 节。
- **不写自称数字**：入口字数、读取成本、章节数、媒介数量这类需随篇幅同步的数字不写进任何文件，它们无从校验，只会漂移。
- **外部事实**：核验日超过半年的先复核；`grep -n '核验日\|待复核' references/*.md` 可列出全部记录。
- **新规则准入**：解决反复出现的真实故障，且能填满 `SKILL.md` 第 3 节的决策卡；新增案例优先替换失效案例。

## 版本与追溯

- **版本号唯一来源**：`SKILL.md` frontmatter 的 `metadata.version`；本文件与 `references/` 不写版本号；`CHANGELOG.md` 只记变更，不作为版本来源。
- **口径**：每次正式更新一个提交，信息写成 `vX.Y.Z｜变更对象｜依据（真实故障或能力缺口）`；有发布授权时再打标签。判断机制、路由或验证口径变化 → 次版本；措辞、引用、错字 → 修订号；技能边界或文件职责重划 → 主版本。

## 评估

版本对比、盲测与真实作品评估在独立开发工作区完成，不属于本包；协议见 `references/07`「复跑与独立评估」。没有实际结果时，只能声称“协议已具备”，不能声称“评估已通过”。
