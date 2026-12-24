# world-class-designer｜世界级设计智能

一个**设计判断与创作**技能：为具体受众、目标、内容和媒介作出准确、独特、可执行、可验证的设计决定——从海报、出版物与品牌，到 SaaS、仪表盘与设计系统。它回答“真正的问题是什么、做什么方向、版面怎么构成、怎么判断它有效”；具体生产由专用技能与工具完成。

> 许可证为 MIT，`LICENSE` 保持原文。版本以 `SKILL.md` frontmatter 的 `metadata.version` 为准。

**English summary.** A design judgment and creation skill: concept and originality, composition and widescreen space organization (content band, margins, vertical rhythm, an occupancy audit), typography (CJK-first, plus RTL), image and colour direction with craft-quality signals, brand and narrative, product UX and design systems, motion design, multi-medium delivery, and root-cause review with evidence-based acceptance. It decides *what to do and how to tell it works*; it does not replace rendering, fact-checking, user research or production tools. Load `SKILL.md` first; it routes to `references/01`–`11` on demand, so a micro-task reads almost nothing extra. Missing information is inferred by default and asked only when it changes direction or risk. Results are reported as PASS / FAIL / BLOCKED / UNVERIFIED / N/A — never as a score.

## 做什么 / 不做什么

**做**：任务模式与范围、信息可信度、概念与原创性、版面与结构、宽屏空间组织（含版心、带宽、留白、垂直节奏与占用审计）、中文与多语排印、图像与色彩（含界面中的光、层与深度）、品牌与叙事、艺术指导（含品质判据）、产品体验与设计系统（含 AI 界面、状态、WCAG 2.2、响应式与主题）、动态设计、多媒介交付、根因诊断与验收。没有章节支撑的能力不写进本文件。

**不做**：不替代事实核验；不判定商标可注册性、字体与素材授权、AI 标识等法规结论（只给核验流程与记录格式）；不替代真实渲染、浏览器、印刷打样、辅助技术与目标设备上的动效与性能检查；不替代用户研究、服务端校验与权限、摄影与三维与视频的制作链、翻译与母语审阅、邮件客户端实测；不生成模板库、自动布局引擎或审美评分。

规则分三级（〔硬〕〔验〕〔境〕），定义与写作纪律只在 `SKILL.md` 第 2 节。

## 文件结构

**运行只需要 `SKILL.md` 与 `references/`**，二者保持同级。没有脚本，不需要执行环境。

```
world-class-designer/
├── SKILL.md        入口：决策链、读出真问题、开工方案与方向比较、宽度形态、构图对照与空间脚本、看图复盘、任务路由、反趋同与反平庸、交付纪律
├── README.md       安装与维护（不参与运行）
├── LICENSE
└── references/
    ├── 01 判断与概念        ├── 02 构图与张力        ├── 03 字体与排印
    ├── 04 图像、色彩与数据  ├── 05 品牌与叙事        ├── 06 多媒介交付
    ├── 07 修订与验证        ├── 08 艺术指导          ├── 09 产品体验与系统
    ├── 10 动态设计          └── 11 宽屏与空间组织
```

每个主题的归属以各文件的章节标题为准；`SKILL.md` 第 7 节的路由表是任务到章节的唯一索引。

## 安装

`SKILL.md` 是普通 Markdown 加 YAML frontmatter，任何能加载指令文件的 agent 环境都可以用：

1. **支持 skills 目录的环境**：把整个 `world-class-designer/` 目录放进去，`SKILL.md` 在目录根部，`references/` 同级。Claude Code 用户级为 `~/.claude/skills/world-class-designer/`，项目级为 `.claude/skills/world-class-designer/`；其他环境按其约定。调用时使用技能名 `world-class-designer`。
2. **项目指令方式**：把 `SKILL.md` 并入 `AGENTS.md`、`CLAUDE.md` 一类文件，并把 `references/` 放在项目内可读路径。
3. **无集成**：直接粘贴 `SKILL.md`，按任务附上一到两个 reference。
4. **确认已生效**：让模型复述 `SKILL.md` 第 3 节的三档任务规模，以及第 7 节中与你任务对应的那一行；说不出，说明没有真正加载。

路由表里的章节名可直接取出，不必整份加载，命令见 `SKILL.md` 第 7 节。

## 调用示例

```
用 world-class-designer 判断这份 16 页年报的版面结构：
先说清每页的职责与进入顺序，再决定是否套用同一套网格。
```

```
用 world-class-designer 设计一个陶器工坊的年度手册落地页：
缺的信息按默认推断，别问我；先给开工方案（问题、概念、宽窄两张空间草图、被否默认），
再实现，没渲染过的项标 UNVERIFIED。
```

```
用 world-class-designer 把这个产品官网做成宽屏友好的版本：
先判每个区块的内容关系，登记宽度盈余（盈余在哪｜指派给｜策略｜窄屏降级）；
正文保持测度、页面不要缩成居中窄柱；在 390／1440／1920／2560 取证并跑占用审计，没渲染过的标 UNVERIFIED。
```

```
用 world-class-designer 在交付前做品质扫描：
按 08 的品质判据逐项查值的一致、字体、色彩、图像、装饰、状态与文案，
只修执行层、不动承重决定；发现项写成“位置＋现象＋变量”。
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

引用靠章节名，没有脚本。发布前在技能根目录人工或由模型核对：

- **章节引用是键**：全部引用写作 `NN「章节名」`，必须与 `references/NN-*.md` 的真实标题（去掉“一、”类序号）精确匹配。改名时全局替换；新增章节要在 `SKILL.md` 第 7 节有入口。列标题：`grep -n '^#' references/*.md`；列引用：``grep -rhoE '`[0-9]{2}`「[^」]+」' SKILL.md references | sort -u``，逐条核对。
- **代码片段即产品**：`references/10`、`11` 的示例代码会被直接复制使用；改动后在真实浏览器里检查默认可见、首屏、减少动态、打印与横向溢出；揭示脚本另测超过视口数倍的长区块与只露出几十像素的区块。
- **节号稳定**：对 `SKILL.md`“第 N 节”的引用依赖节号，不得重排第 1–11 节。
- **占用审计脚本**：`references/11` 内嵌一段控制台脚本；改动后在真实浏览器复跑，至少覆盖 div 承载的长行（应报警）、宽容器内短句（不应报警）、窄柱区块、读屏专用文本、横向轨道（屏外项不计）、多栏正文（按单栏行长）。带宽、页边与垂直节奏的起点值是〔验〕级经验值，必须保留失效信号，不得升格为硬约束。
- **不写自称数字**：入口字数、读取成本、章节数、媒介数量这类需随篇幅同步的数字不写进任何文件，它们无从校验，只会漂移。
- **外部事实**：核验日超过半年的先复核；`grep -n '核验日\|待复核' references/*.md` 列出全部记录。
- **新规则准入**：解决反复出现的真实故障，且能填满 `SKILL.md` 第 3 节的决策卡；新增案例优先替换失效案例。
- **版本**：唯一来源是 `SKILL.md` frontmatter 的 `metadata.version`，本文件与 `references/` 不写版本号。判断机制、路由或验证口径变化 → 次版本；措辞、引用、错字 → 修订号；技能边界或文件职责重划 → 主版本。变更记录写在提交信息里：`vX.Y.Z｜变更对象｜依据（真实故障或能力缺口）`。

## 评估

版本对比、盲测与真实作品评估在独立开发工作区完成，不属于本包；协议见 `references/07`「复跑与独立评估」。没有实际结果时，只能声称“协议已具备”，不能声称“评估已通过”。
