# 来源、审读范围与设计取舍

审读日期：2026-10-09（第 1～5 节）、2026-11-08（第 6 节）。下列判断基于实际获取的仓库正文，不是星数、README 宣传或效果证明。分支会变化，复核请使用所列 commit。

本 skill 的中文规范、例子和检查器独立撰写，没有复制第三方脚本或大段正文。借鉴的是工作思路，并保留下列来源供核对；不将候选 skill 自报的语料规模或测试成绩当作已独立验证的效果。

## 1. 学科写作候选

### hanlulong/econ-writing-skill

- 版本：`f2bf7a22c5e3b37921a5e6c73bd1fb380a5e00e8`。
- 实读：[入口](https://github.com/hanlulong/econ-writing-skill/blob/f2bf7a22c5e3b37921a5e6c73bd1fb380a5e00e8/skills/econ-write/SKILL.md)、同目录 `review-checklist.md`；抽读 `examples/before-after.md` 开头的摘要、引言和文献改写示例。
- 可借鉴：按章节任务组织写作；尽早交代问题与回答；解释结果的实质意义。
- 不采用：摘要一律 150 词上限、文献综述一律不单列、讨论每一个表内数字、固定贡献数量，以及把写作评分映射为顶刊准备度。
- 示例风险：改写示例加入原段落没有提供的设计与数字。即便视为教学演示，也不能成为真实稿件“润色”的默认行为。
- 许可证文件：MIT，Copyright (c) 2026 Lu Han。

### Silas1929/econ-writing

- 版本：`ba636f282fc80b12dbed623752b76c1513cd73ea`。
- 实读：[入口](https://github.com/Silas1929/econ-writing/blob/ba636f282fc80b12dbed623752b76c1513cd73ea/SKILL.md)、`references/paragraph-composition.md`、`references/tone-register.md`。
- 可借鉴：区分创作、润色与只诊断；保留技术术语；重视引用归属、删装饰性冗余而不删信息。
- 需调整：它明确只管经济学行文，不负责研究内容或设计；段落长度与禁止路标的规则不应泛化。引用可以随受支持的论断一起合法重排，而非绝不能移动字符。
- 许可证文件：MIT，Copyright (c) 2026 Slias。

### linkingoscar/econ-management-paper-polish

- 版本：`da924b433eb7ebf7c57d014dcd476735dcb8e0a5`。
- 实读：[入口](https://github.com/linkingoscar/econ-management-paper-polish/blob/da924b433eb7ebf7c57d014dcd476735dcb8e0a5/SKILL.md)；`references/v3/02-writing-style.md`、`06-argument-structure.md`、`05-methods-identification.md`、`writing-examples.md`；中英文经济学／管理学四份 style 文件、`subfields-management.md`；`scripts/verify_bounded_patch.py`、`check_numeric_consistency.py`。
- 可借鉴：按研究范式选择规范；构念—机制—边界与问题—识别—量级两种路线；轻量修改不要求大型审计工作区；脚本明确自己的检查上限。
- 需调整：对当前四类任务只保留必要工作流，不引入其完整文献／语料／集成系统。脚本与全部依赖没有在本次完成端到端验证；阅读实现不等于实际验证整个框架。
- 许可证文件：MIT，Copyright (c) 2026 econ-management-paper-polish contributors。

## 2. 对照候选

### felixschrimpff/academic-writing-skill

- 版本：`86ea3ee3f8b936490c5edbbe4506117a508ca407`。
- 实读：[入口](https://github.com/felixschrimpff/academic-writing-skill/blob/86ea3ee3f8b936490c5edbbe4506117a508ca407/SKILL.md)、`references/revision-checklist.md`、`references/corpus-and-method.md`。
- 可借鉴：先修结构与论断强度，再修句子；主动检查删改过度。
- 不采用：语料六类领域不包含管理学／经济学，不能据此给经管论文设词频或语态配额；入口也明确破折号禁令是某用户偏好，不是语料结论。
- 没有独立复现其语料采集、标注和效果测试。
- 许可证文件：MIT，Copyright (c) 2026 Felix Schrimpff。

### Chen-ShiRui/claude-academic-skills

- 版本：`7ed6377f0efb6a38951b48ef03b19d996e454b1f`。
- 实读：[research-writing-skill 入口](https://github.com/Chen-ShiRui/claude-academic-skills/blob/7ed6377f0efb6a38951b48ef03b19d996e454b1f/research-writing-skill/SKILL.md) 及 `references/paper-writing/section_rhetorical_moves/introduction.md`。
- 可借鉴：区别原材料、作者确认内容、推断与建议；中国用户可用的输入与输出习惯。
- 不采用：配套引言规范偏系统／网络论文，其命名新抽象、加粗贡献清单和评估指标模板不适合直接覆盖经管稿件。
- 许可证文件：MIT，Copyright (c) 2026 [zLanqing]。

## 3. 官方材料核对

- [Management Science 投稿指南](https://pubsonline.informs.org/page/mnsc/submission-guidelines)：2026-10-09 页面所示摘要为至多 250 词，说明候选中的 150 词不能当通用期刊硬规则；该刊范围也包括规范性与描述性的决策研究。
- [AMJ 官方投稿说明](https://www.aom.org/publications/journals/publishing-with-aom/author-and-reviewer-resources/author-resources/submitting-to-journal/)：强调对既有管理与组织文献的理论增量，也承认多种贡献路径，不能只用一套计量模板判断。

以上是本次核对时的页面信息，不是永久不变的约束；实际期刊适配时需重新核对。只有此处列明的材料被审读，未阅读的配套文件和其引用来源不视为已验证。

## 4. 本地实现与验证边界

本 skill 将四个使用场景分开，并补充“扩写增加何类内容、需要什么依据”的决策规范。词面检查脚本只作为辅助；不以通过测试证明写作效果。

检查器与结构回归测试放在项目 `tmp/scripts/test_writing_skill.py`，测试输出放在 `tmp/output/writing_skill_audit/`。没有独立代理前向测试、盲评或真实论文效果评估，不声称优于候选或保证发表。

## 5. 写作约定文件与读者视角表达（2026-11-02 新增）

本次新增两份规范：[写作约定文件](Con_Manuscript_Conventions.md) 与 [读者视角表达](Craft_Reader_Facing_Expression.md)，并在 SKILL.md 及各章节、局部、全局、证据规范中接入。依据与取舍如下。

- **项目写作约定文件**：要求论文项目根部存在 `WRITING_CONVENTIONS.md`，集中存放确定性写法（术语、变量与测量、方法与步骤、样本口径、表图引用、符号）。论文遵循约定，不遵循代码工程实现；变量名、列名、函数名、模块名、脚本名不得进正文。约定文件缺失时只报告、不自动创建（用户确认，2026-11-02）；本 skill 仅提供空白模板 `templates/WRITING_CONVENTIONS.md`。
- **读者视角表达**：默认读者是不了解本研究技术背景的审稿人；步骤按「为什么做—给什么输入—怎样处理—得到什么输出」展开；新术语首次出现先以普通语言释义；不堆叠连续抽象名词；不以大量括号和防御性限定推进正文；专业术语保留但须说明其在本研究中的具体作用。
- **不采纳**：不新增固定句长、每段句数或「禁用括号」的机械配额；不要求每个句子都写成四段式（四段式仅针对方法／流程类步骤叙述）；不改变现有「局限集中放在最后部分」的规则（用户确认以现有规则为准，仅强化正文少用括号与防御性限定）。
- **命名不区分内部／外部名称**：统一裁决标准是读者能否快速理解其指代及在研究中承担的作用，而非名称来源。
- **验证边界**：两份新规范为写作判断，不由 `scripts/check_protected_fields.py` 验证；该脚本仍只做词面清单差异。

## 6. 学术志 skills 并入（2026-11-08 新增）

本次新增四份规范：[文献综述](Sec_Literature_Review.md)、[标题、摘要与关键词](Sec_Abstract_Title_Keywords.md)、[中文期刊规范](Jnl_Zh_Conventions.md)、[英文期刊规范](Jnl_En_Conventions.md)。来源与取舍如下。

### 来源与版本

- 仓库：`yipng05-max/-skills`（学术志公开 skills 仓库）。本地副本：`C:\Users\Xiaobu\Desktop\-skills-main`。
- 该副本**不是 git clone**（无 `.git`），无法给 commit。版本参照：文件时间 2026-04-15，`CHANGELOG.md` 最新条目 2026-04-09。
- 仓库共 37 个 skill 目录（含一个裸 `.skill` 文件与两个协调器），逐个读过 description，写作相关者细读正文。
- 许可：MIT License, Copyright (c) 2026 一平博士 / 学术志。

### 采用

- **`literature-review-writer`**：结构模式（漏斗型／理论驱动型／争论型）、综合式与串珠式的对比、四类综合技术、批判性评价三层面、研究空白识别方式、引文密度经验值、顶刊综述与博士论文综述的差异表。
- **`paper-title-abstract-keywords`**：标题四角度、摘要三结构、关键词两策略的多方案交付机制，以及 C刊／SSCI 在篇幅（字 vs 词）、结构偏好与关键词策略上的语言差异。

### 不采用

- **WebSearch 自动检索 + `literature-verifier` 强制核查流程**：本 skill 定位明写“不替代系统文献检索”（见 frontmatter description），且引用归属已有规则（[证据、引用与实质修改](Con_Evidence_Integrity.md) 第 3 节）。仅并入写作知识；文献检索与真实性核查仍由外部流程或作者负责。
- **`generate_docx.py` 与 Word 生成**：本 skill 不替代排版。排版规格仅以文字记在[英文期刊规范](Jnl_En_Conventions.md) 第 8 节，并显式注明不生成文件。
- **`ta-research-AFP` / `ta-research-AFP-auto` 12 检查点协调器**：它们是全流程编排器，会调用上述被剔除的检索与核查能力，且面向 TA 定性研究。
- **三步硬停止交互**：原 skill 要求标题→摘要→关键词逐轮强制确认；本 skill 改为默认一次交付多方案（与 SKILL.md “不要为了开始修改而逐项询问完整问卷”一致），仅用户明确要求时逐轮。

### 未收录的其余 32 个及理由

- **非写作阶段工具（按用户判定排除）**：`argument-auditor` 是成稿后的论证逻辑审查，`counterfactual-reasoning` 是分析阶段的结论压力测试，均不属写作环节。
- **定性社会学导向**：`introduction-writer`、`ta-framework-builder/-writer`、`ta-methods-writer`、`ta-findings-writer`、`ta-discussion-writer`、`thematic-analysis`、`grounded-coding`、`analytic-memo`、`memo-coach`、`negative-case-finder`、`design-coherence-check`、`concept-clarifier`、`theory-fit-assessment`、`problematization`、`conceptual-framework-builder` —— 均以社会学与质性方法为默认场景，与本 skill 的定量与识别导向框架不兼容。
- **排版与评阅**：`paper-formatter`（按范文排版）、`paper-reviewer`、`feishu-paper-reviewer`（依赖飞书）。
- **检索、数据与元工具**：`cnki-advanced-search`、`foreign-literature-search`、`cjournal-analyzer`、`pdf-bib-import`、`paper-analyzer`、`text-to-excel`、`skill-installer`、`top-journals-methods-scout`。`literature-verifier` 同属此类，但因另有「不采用」条目（见上）而不重复计入。
- **非学术场景**：`strategy-maker`（企业战略制定）。
- **学位论文专用**：`phd-literature-review`（约两万字、百科式覆盖，与期刊综述的选文策略相反）。

### 第 12 项补充（2026-11-20）

本轮另按用户逐条复核“理由要不要传达”，结论是**多数已满足，只补 4 处**：稳健性检验由“逐项说明验证什么”改为“整体说明结论在改变设定后依然成立，个别换了方法且有缘由的才说明缘由”（`Sec_Methods` §4、`Sec_Results` §4）；新增“解释的边界”一句，防止把“为什么用这个策略”读成所有设定都要解释（`Sec_Methods` §4）；新增模块安排的理由的落点（`Craft_Section_Paragraph` §1）；`SKILL.md` §5 相应加一条分层检查项。

未新增“哪些要讲理由”的独立章节：现有规范已覆盖，重复成文反而多一份要维护的清单。

### 验证边界

四份新规范均为写作判断，不由 `scripts/check_protected_fields.py` 验证。篇幅数字（摘要 250～350 字 / 150～200 words）标为经验值，两份语言规范均要求期刊适配时核对该刊最新投稿须知；未对 AMJ、ASQ、SMJ、MISQ、OS、JCR、JMR 逐一核对官方 author guidelines，不将本文件当作投稿要求。

## 7. K-Dense scientific-agent-skills 并入（2026-11-08 新增）

本次新增两份规范：[表格与图形](Con_Tables_Figures.md)、[期刊政策记录](Jnl_Policy_Record.md)，并在 [证据、引用与实质修改](Con_Evidence_Integrity.md)（新增第 6、7 节）、[全局修改](Prc_Global_Editing.md)（第 2 节新增跳节审计）、[标题、摘要与关键词](Sec_Abstract_Title_Keywords.md)（新增镜像与同一分析集规则）以及 SKILL.md 的 description、§2 与 §5 接入。

### 来源与版本

- 仓库：K-Dense `scientific-agent-skills`（arXiv:2609.00065）。本地副本：`C:\Users\Xiaobu\Desktop\scientific-agent-skills-main`。
- 该副本**不是 git clone**（无 `.git` 目录），无法给 commit。版本参照：`README.md` 标 Version 2.72.0，文件时间 2026-11-02。
- 仓库共 177 个 skill，按 README 的分类目录与 description 逐个筛选，仅细读与写作相关的 3 个（`scientific-writing`、`venue-templates`、`research-grants`）及 `peer-review` 的参考文件。
- 许可：MIT（`LICENSE.md`）。

### 采用

- **`scientific-writing/references/writing_principles.md`**：分析类型三分标注（确认性／探索性／描述性）、post hoc 不得改写为预设、数字与单位清单、零与缺失的五种含义不得混用，以及“不为流畅度改精度或加强论断”的否定规则。
- **`scientific-writing/references/imrad_structure.md`**：仅取其“跳节一致性审计”内核（目标↔结局↔结果↔结论；方法↔结果；摘要↔正文↔表图；注册↔稿件；引用↔参考文献表），**不引入 IMRaD 章节命名**——章节结构仍由 [论文结构](Str_Paper_Structure.md) 的六类范式与模块地图决定。
- **`scientific-writing/references/figures_tables.md`**：正文／表／图的形式选择、不得三处重复、表格与图形核查清单、题注自足要求、不得据截图重造数据。
- **`scientific-writing/references/journal_policies.md`**：带日期的政策快照清单、初投与生产阶段分开、不猜测缺失政策。
- **`venue-templates/references/venue_writing_styles.md`**：“不设句长／引文密度／近期文献占比／图表数量配额”的立场，以及“we observed”类证据语言的区别；后者已存在于本 skill 的 [局部修改](Prc_Local_Editing.md)，仅作交叉印证。

### 不采用

- **IMRaD 作为章节模板**：经管论文不用 IMRaD，与现有六类范式表冲突。
- **生物医学报告规范整套**（CONSORT 2025、PRISMA 2020、STROBE、STARD、TRIPOD+AI、CARE、ARRIVE 2.0、SQUIRE 2.0、ICMJE、CRediT）：不适用于经管；且[第 3 节](#3-官方材料核对)已确立“期刊规则须现查”的立场。
- **证据 ID 注册表与 claim marker 机制**（`[claim:C001] [evidence:E001]`、五份 JSON/CSV 模板）：粒度与本 skill 不符，且要求维护独立注册表，不适合以改稿为主的场景。
- **8 个 Python 审计脚本**（`audit_claims.py`、`check_consistency.py` 等）：沿用本 skill 不带脚本的定位；`check_protected_fields.py` 仍只做词面清单差异。
- **回应审稿意见与改投适配**：`venue-templates/references/reviewer_expectations.md` 的 rebuttal 契约与五段式应答、以及改投适配 6 步，本次按用户范围决定不纳入（回复信严格说不属 paper 写作）。
- **基金写作**：`research-grants/references/writing_principles.md` 的叙事与说服框架面向基金申请，非期刊论文体裁。

### 明确一项阴性结论：本仓库无社会学 skill

这是纯自然科学／生物医学库，“社会学的 skill 按内容判断是否纳入”在本仓库**无对象可判**。核查方式：全库搜 `sociolog`，唯一命中是 `paper-lookup/references/semantic-scholar.md` 中的学科枚举列表（`Sociology`、`Business`、`Economics` 与 `Art`、`History` 并列），不是 skill；`qualitative research` 仅作为 SRQR/COREQ 报告规范的条目名出现。此结论供日后复核，避免误判为漏检。

### 未收录的其余 skill 与理由

- **文献检索**：`literature-review`、`citation-management`、`paper-lookup`、`research-lookup`、`paperzilla`、`bgpt-paper-search`、`paperclip`、`open-notebook`、`pyzotero`——用户明确排除（与第 6 节立场一致）。
- **研究方法**：`statistical-analysis`、`statsmodels`、`statistical-power`、`experimental-design`、`scikit-learn`、`scikit-survival`、`shap`、`uncertainty-and-units`、`exploratory-data-analysis` 及全部科学计算包——用户明确排除。
- **出图与演示**：`scientific-visualization`、`scientific-schematics`、`infographics`、`generate-image`、`scientific-slides`、`latex-posters`、`pptx-posters`、`markdown-mermaid-writing`——呈现与出图，非写作。
- **审稿与评级**：`peer-review`、`scholar-evaluation`、`scientific-critical-thinking`——评审他人工作，非写作；仅 `peer-review` 的 `common_issues.md` 被参阅以校核主张—证据对齐的表述。
- **构思与分析**：`hypothesis-generation`、`scientific-brainstorming`、`what-if-oracle`、`consciousness-council`、`dhdna-profiler`、`hypogenic`、`arbor`——构思与决策，非写作。
- **非期刊论文体裁**：`research-grants`、`market-research-reports`、`clinical-reports`、`treatment-plans`、`clinical-decision-support`、`protocolsio-integration`。
- **文档处理与基础设施**：`liteparse`、`markitdown`、`datalad`、`modal`、`get-available-resources`、`autoskill`、`pi-agent` 等——工具链。
- **`venue-templates` 本体**：仅取两份 reference 的知识，不取 LaTeX 骨架与模板脚本。

### 验证边界

两份新规范为写作判断，不由 `scripts/check_protected_fields.py` 验证。源仓库的 U.S. ／生物医学期刊体例未逐一核对，不将 `journals_formatting.md` 的具体数字当经管期刊要求；`Jnl_Policy_Record.md` 本身即要求核对官方须知并记录访问日期，而非提供任何上限值。

## 8. 反模板化写作规范并入（2026-11-13 新增）

本次新增一份规范：[反模板化写作](Craft_Anti_AI_Style.md) 与一个只读扫描脚本 `scripts/check_ai_tells.py`，在 SKILL.md 的 description、§1、§2、§3、§5 接入。依据与取舍如下。

### 来源与版本

- 仓库：`brycewang-stanford/Auto-Empirical-Research-Skills`（公开 skills 集合）。实读与采用的具体条目：
  - `skills/33-Galaxy-Dawn-claude-scholar/skills/writing-anti-ai/`（SKILL.md、`references/patterns-chinese.md`、`patterns-english.md`、`phrases-to-cut.md`、中英文示例）；
  - `skills/35-bahayonghang-academic-writing-skills/skills/latex-thesis-zh/references/DEAI_GUIDE.md`、`FORBIDDEN_TERMS.md`；
  - `skills/47-conorbronsdon-avoid-ai-writing/SKILL.md`（P0/P1/P2 分级、上下文严格度矩阵、输出格式）；
  - `skills/49-voidborne-d-humanize-chinese/SKILL.md`（中文高/中/低危模式与学术专用检测维度）。
- 该仓库为 skill 集合再分发，各条目保留原作者与许可声明；本 skill 只取写作判断思路，**未复制其脚本、词库与长段正文**，模式清单为按经管论文场景重写的版本。
- 参考出处：`writing-anti-ai` 自述基于维基百科 “Signs of AI writing”；`avoid-ai-writing` 的分级与词表自述参考 `brandonwise/humanizer` 的词汇研究。这些是外部启发，不构成对成稿质量的独立验证。

### 采用

- **十类高风险写法**（空泛形容词、无证据绝对化、模糊量化、填充连接词、机械三段式、模板化段落、堆叠引用、元话语、空洞套话、格式噪声），每类给"为什么像模板 + 改法"。
- **起草前置**的工作顺序：先定可核查主张 → 再选句式 → 最后填连接词；骨架不清时逐句换词没有意义。
- **中英文替换参考表**，并明确"确有技术含义的术语不动""不得破坏术语一致性"。
- **分章节应用表**（摘要／引言／综述／理论／方法／结果／讨论／结论）。
- **P0/P1/P2 自检清单**：`scripts/check_ai_tells.py` 只报位置与类别，跳过代码块、公式、引用命令与参考文献表；输出 JSON，明确写出"不是质量分、不是作者身份判断、不是检测分数"。

### 不采用

- **"注入人味""注入灵魂"**（第一人称、情感、幽默、观点）：经管论文按目标期刊惯例写作，此处不采用。
- **口语化改写**与"降 AIGC 分数"的 best-of-N 流程：本 skill 不承诺任何检测分数，也不做面向检测器的优化。
- **词表硬配额**（如句长上限、每段句数、禁用词频率阈值、禁用括号）：与第 5 节"不新增固定句长、每段句数或机械配额"的既有立场冲突，只保留可核查的逐类判断。
- **段落首句必须中心句**的硬性要求：与"不强制所有段落都以结论开头"的现有规则冲突，以现有规则为准。
- **主动／被动语态配额与"保留作者声音"的强行改写**：不做语态比例控制。
- **`detect_cn.py` / `deai_check.py` 等检测脚本**：不引入第三方脚本与模型依赖；自写脚本只做词面扫描。
- **风险检查项"过度限定"**：与本 skill"正文少用防御性限定、局限集中"的既有规则相反，未纳入。

### 验证边界

- 新规范与新脚本均为写作判断与词面扫描，不由 `scripts/check_protected_fields.py` 验证，也没有独立代理前向测试、盲评或真实论文效果评估；不声称降低任何检测分数或优于候选 skill。
- 扫描器的命中率未经语料标注校准：同一措辞在作者笔下可能完全正当，逐条判断，不追求清零。

## 9. 反模板化写作规范扩充：humanizer 模式补充

本次在第 8 节基础上补入**结构层面的模板模式**与两道护栏。来源：`blader/humanizer`（MIT，69,325 stars，最近提交 2026-11-10，skill 版本 v4.0.0）。

### 来源与版本

- 仓库：`blader/humanizer`，MIT。skill 正文是单文件 `SKILL.md`（v4.0.0）：**26 条模式**分 A–F 六组——staging（铺垫而非陈述）、rhythm by rule（规则化节奏）、inflation（膨胀与借权威）、formatting by rule（格式装饰）、leftovers（对话与草稿残留）、wrong reader（写错了读者）；另有 `README.md`、`CHANGELOG.md`、`.claude-plugin/` 与 `.cursor-plugin/` 清单、`scripts/validate-package.py`，以及 `ISSUE_TEMPLATE/new-pattern.yml`（社区提交新模式的入口）。
- 该 skill 自述模式来源为**维基百科 "Signs of AI writing"**（WikiProject AI Cleanup 维护）。这与第 8 节引用的 `writing-anti-ai`、`brandonwise/humanizer` 同源——本 skill 的「去 AI 味」知识链在此收敛到同一个公共上游。
- 该仓库的词面研究型清单未逐条迁移：只取**模式维度与判断原则**，不取其词表配额与改写脚本。

### 采用

- **结构性模式 15 条**（[反模板化写作](Craft_Anti_AI_Style.md) §2.1 的 11–19、§2.2 的 20–25）：否定对比、单独成段收束、格言化表达、铺垫式开场、反驳无人异议、破折号当万能连接符、标题后重复首句、段落级三连、对话残留、赋予重大意义、含糊关联、浅层动名词短语、过度限定堆叠、回避简单动词、无主语句式。均按经管论文场景重写为中文识别信号与改法，未复制原文示例。
- **强／弱信号分级**（同文件 §2.3）：单条命中不作为证据；强信号出现一次即可动手，弱信号需同现（同一段落或小节内两个以上弱信号，或与任一强信号同现）。落到脚本的 `signal` 字段与 `manual_review_required` 首条。
- **何时不要动**（同文件 §6.1）：引文／书名／术语／专名内不动、2022-11-30 之前的文本不按 AI 痕迹处理、保留承载作者声音的细节、体裁的合法例外、作者样本与目标期刊风格优先。
- **事实保全核对**（同文件 §1 第 4 步）：改后逐项核对事实、名称、数字、日期、引文、排序与「两件事同时发生」类主张不得丢改——与既有 [证据与保护规则](Con_Evidence_Integrity.md) 同向，写成流程的一步而非新规则。
- **改写而非打补丁**：不逐词替换，句子仍别扭时重写它所在的段落，句长要有变化。
- **脚本新增检测**：`scripts/check_ai_tells.py` 的 P1 增加 8 类（否定对比、格言化表达、铺垫式开场、反驳无人异议、赋予重大意义、含糊关联、浅层动名词短语、回避简单动词），P2 增加 1 类（无主语句式）与 5 项结构检测（单独成段收束、限定词堆叠、装饰性标题、破折号作连接符、标题后重复首句）；原 P2「否定排比」升级为 P1「否定对比」并合并「不是 X 而是 Y／不仅仅是 X 更是 Y／跨句拆分」三种构式。

### 不采用

- **「注入人味／注入灵魂」**（第一人称情绪、幽默、观点）：沿用第 8 节结论，经管论文按目标期刊惯例写作。
- **口语化改写**与面向检测器的 best-of-N 降分流程：不承诺任何检测分数。
- **词表硬配额**（句长上限、每段句数、禁用词频率阈值、禁用括号）：与既有「不新增固定句长或机械配额」的立场冲突。
- **「最终稿不得出现破折号」的绝对禁令**：该规则面向英文排版与个人化写作，中文期刊排版惯例不同；改为「密度按目标期刊与作者样本判断」，并保留 §2.1 #16 的判据式用法。
- **英文排版专属项**（直引号／弯引号、Title Case 标题）：不迁移。
- **「写文档而非写对象」**（本节将介绍…／下表比较了…）：中文论文中「如表 3 所示」「本节将介绍」属期刊体裁要求，机器识别必然误报，故不作为模式收录，只保留在人工判断层面。
- **段落级三连的自动检测**：拟人化判断成分高，只进清单（§2.1 #18），不进脚本。

### 验证边界

- 模式清单为人工改写，**未做检出率／误报率评测**；脚本的每条命中都需人工判断，词面命中不等于问题（§2.3、§6.1）。
- 本次只扩充规范与扫描脚本，未改动 SKILL.md 的其他条款；§16 自检清单已同步新增类别。
- 上游仍在迭代（2026-11-10 仍有提交），本 skill 只固定引用 v4.0.0 的模式集。

## 10. references 分层重构（2026-11-20 新增）

本次把原 14 个平铺文件重排为 21 个**带层级前缀的扁平文件**，并把 SKILL.md 的加载机制从单一模式表改为**任务类型 × 目标层级**双轴。改动依据与取舍如下。

### 旧→新映射

| 旧文件 | 新文件 | 处理 |
|---|---|---|
| `discipline-and-sections.md` | `Str_Paper_Structure.md`（重写）＋ `Sec_Introduction.md` ＋ 各 `Sec_*.md` | 溶解：§1 范式与 §2 模块地图 → 结构层；§2.1 引言缺口、§3／§3.1 贡献表达 → 引言层；§2 表各节任务与偏差 → 各节文件；§4 语言与长度 → 语言与期刊层 |
| `title-abstract-keywords.md` | `Sec_Abstract_Title_Keywords.md` | 改名；补"张力型标题角度"与"关键词不写研究内部自造分类词"两条 |
| `literature-review.md` | `Sec_Literature_Review.md` | 改名；§7 增加"本节讲文献综述节的知识空白，引言的缺口见 `Sec_Introduction.md`"的范围限定 |
| `reader-facing-expression.md` | `Craft_Reader_Facing_Expression.md` | 改名；保留第 3 节「术语的使用规范」 |
| `anti-ai-style.md` | `Craft_Anti_AI_Style.md` | 改名；文件头补"本文件是表达层的下级话题" |
| `evidence-and-integrity.md` | `Con_Evidence_Integrity.md` | 改名，内容不变 |
| `manuscript-conventions.md` | `Con_Manuscript_Conventions.md` | 改名，内容不变 |
| `tables-and-figures.md` | `Con_Tables_Figures.md` | 改名，内容不变 |
| `global-editing.md` | `Prc_Global_Editing.md` | 改名，内容不变 |
| `local-editing.md` | `Prc_Local_Editing.md` | 改名，内容不变 |
| `en-journal-conventions.md` | `Jnl_En_Conventions.md` | 改名，内容不变 |
| `zh-journal-conventions.md` | `Jnl_Zh_Conventions.md` | 改名，内容不变 |
| `journal-policy-record.md` | `Jnl_Policy_Record.md` | 改名，内容不变 |
| `sources-and-decisions.md` | `Meta_Sources_Decisions.md` | 改名，补本节 |

新增：`Str_Paper_Structure.md`、`Sec_Introduction.md`、`Sec_Theory_Hypotheses.md`、`Sec_Methods.md`、`Sec_Results.md`、`Sec_Discussion.md`、`Sec_Conclusion.md`、`Craft_Section_Paragraph.md`。

### 结构层的外部来源（本次引入，逐条核验）

核验方式：Crossref API（`api.crossref.org/works/<DOI>`）逐条解析标题、作者、刊名、卷期页码与出版年；无法解析或查不到记录的一律不采用。

**采用**（6 条）：

| 来源 | 用途 |
|---|---|
| Colquitt, J. A., & George, G. (2011). Publishing in *AMJ*—Part 1: Topic Choice. *Academy of Management Journal*, 54(3), 432–435. doi:10.5465/amj.2011.61965960 | 选题是结构的第一道关 |
| Bono, J., & McNamara, G. (2011). Publishing in *AMJ*—Part 2: Research Design. *Academy of Management Journal*, 54(4), 657–660. doi:10.5465/amj.2011.64869103 | 研究设计与方法模块 |
| Grant, A., & Pollock, T. (2011). Publishing in *AMJ*—Part 3: Setting the Hook. *Academy of Management Journal*, 54(5), 873–879. doi:10.5465/amj.2011.4000 | 引言开头（节首功能） |
| Sparrowe, R., & Mayer, K. (2011). Publishing in *AMJ*—Part 4: Grounding Hypotheses. *Academy of Management Journal*, 54(6), 1098–1102. doi:10.5465/amj.2011.4001 | 理论模块 |
| Lange, D., & Pfarrer, M. (2017). Editors’ Comments: Sense and Structure—The Core Building Blocks of an *AMR* Article. *Academy of Management Review*, 42(3), 407–416. doi:10.5465/amr.2016.0225 | 文章的基本构件 |
| Booth, W. C., Colomb, G. G., Williams, J. M., & Bizup, J. (2016). *The Craft of Research* (4th ed.). University of Chicago Press. | 论证结构（主张—理由—证据—限定） |

**未采用**（核验不通过，按规则不写入 skill）：

- Gerhart, B. M., & Rynes, S. L. (1994). The Management Review Article: Its Structure and Its Function. — Crossref 检索不到该条记录，无法核验卷期页码，**不引用**。
- Podolny, J. M., & Baron, J. N. (2011). How to Write a Management Review. — 未检索到该条，**不引用**。
- Swales, J. M., & Feak, C. (2009). *English for Research Purposes: Analysis and Practice*. Cambridge University Press.（CARS 引言模型）— 拟用 DOI `10.1017/CBO9781139511628` 返回 404，无法核验，**不引用**；引言四步改由本 skill 自撰表述。

**验证边界**：以上来源只做了**出版信息级核验**（标题、作者、刊名、卷期页码、年份、DOI），未做全文精读；skill 只使用它们在"模块职责与检查点"层面的内容，引用深度以元数据与摘要为限。凡涉及具体措辞、篇幅或体例要求的，仍以期刊官方须知为准（见 `Jnl_Policy_Record.md`）。

### 未改动的既有立场

- **段落首句不强制中心句**：第 8 节"不采纳'段落首句必须中心句'的硬性要求"的结论继续有效。`Craft_Section_Paragraph.md` 改以"常见功能（主题句／动作句／过渡句）＋诊断问句"呈现，不设必检项；`Prc_Local_Editing.md` 的"不强制所有段落都以结论开头"保持原样。
- **不设句长、句数、字数与段数配额**的立场在重构后保持一致。
- **模板与范例是参考、不是填空题**的通则写入 SKILL.md §2.3。
- 两个检查脚本（`check_ai_tells.py`、`check_protected_fields.py`）的判定逻辑未动，只更新了其中引用的文件路径。

## 11. 规则去表面化修订（2026-11-20 新增）

本轮据一份审稿修订稿反查本 skill，暴露出新增内容里有一批**只描述操作形式、不构成真实约束**的条目（把某篇稿件的做法升格成了通用规范）。已按下表逐条处理。

| 条目 | 原写法 | 处理 |
|---|---|---|
| 引言缺口分类 | 缺口二分表（实证=实践／理论=理论） | 改为**通用要求 + 按类型定**：新增"缺口要显式命名成一句可判定的对照"；第三类（提出新测量时另有一条表征缺口）标为**条件项**，不是实证文章的通用必备 |
| 引言四步 | "四件事都要在" | 改为"多数情况下的骨架，不是必备清单"；第四步对理论稿改述 |
| our work | "分几步"无条件 | 加适用范围：仅多步骤实证研究需要 |
| 段首句 / 段末 | 三类功能 / 两类收法（分类枚举） | 删除枚举，改为目的式表述；保留诊断问句 |
| 节首 | "承担三种功能之一" | 改为目的式："这一节要让读者能判断什么" |
| 节首禁区 | "不该出现：节首讲历史" | 改为"通常不属于节首；本节正是引入该背景时另当别论" |
| 方法节 / 结果节节首 | 模板句（"本节利用 X 考察 Y"） | 降级为可选手法，前置目的（判断可信度／核对主张）；删模板句 |
| 方法节 | "细节一律往后放" | 改为"通常" |
| 方法节必备项 | 识别或估计策略列为必须有 | 条件化：识别稿 / 预测或测量导向稿分别对应 |
| 结构变体表 / 贡献类型表 | 写成通行分类法 | 标注为 skill 自撰的示例性说明与启发式参考 |
| 标题角度 | 新增"张力型"与来源给定的四种并列 | 标为可选角度并注明来自单篇改写、无通行依据 |
| 自造术语数量 | "自造一个是常态，再造两个三个记不住" | 去掉数字暗示，改为判断依据 |
| our work 篇幅 | "一般三句到一段" | 删除（无依据的经验值） |
| 原有表述 | "用读者能判断的说法替代只有实现者熟悉的说法"（读者视角表达 §1） | 经复核**保留原样**：属 skill 既有文本，不在本次修订范围 |

### 两条新写入的元规则

- **从审阅痕迹提取规则时，问"这次修改达成了什么论证目的"，不问"结构上发生了什么操作"**（写在 [Prc_Global_Editing.md](Prc_Global_Editing.md) 第 1 节「结构修改的尺度」处）。
- **规则要带条件**（写在 [Str_Paper_Structure.md](Str_Paper_Structure.md) 第 6 节）：本 skill 的规范分"与论文类型无关的硬要求"与"只适用于特定稿件"两类，套用前先判断本文属于哪一类。

### 边界

本轮修订未涉及其他 skill，也未建立任何跨 skill 引用；第 11 节所说的"审阅修订稿"仅作为本 skill 自身的校对输入。

### 验证边界

第 11 节涉及的是写作判断，不由 `scripts/check_protected_fields.py` 验证；这些条目也未经独立代理前向测试或真实论文效果评估。

## 12. cc-switch 写作 skills 的英文语言层与批注协议（2026-11-29 新增）

本 skill 此前只覆盖中文侧的抽象名词堆叠与表达判断，英文侧只有 [局部修改](Prc_Local_Editing.md) 第 1 节「双语表达」里「按表达功能选择主动／被动，按时间含义选择时态」一句，且未区分各节分布。本轮从本机另一套 skills 集合中补入英文语言层细则与两种内联写作标记的处理口径，落在 [英文期刊规范](Jnl_En_Conventions.md) 新增的 §7.1–§7.4 与 [局部修改](Prc_Local_Editing.md) 新增的第 3 节「内联批注与占位符」。

### 来源与版本

- 来源目录：`C:\Users\Xiaobu\.cc-switch\skills`（本机 skill 集市同步下来的副本，无 `.git`）。版本参照：文件 mtime 均为 2026-11-05 23:37，同步日期不明。
- 实读与采用的具体条目：
  - `scientific-writing/references/writing_principles.md`（824 行；文件头标 `skill-author: K-Dense Inc.`，MIT）——即#7 已审读的同一份 K-Dense 文本，当年只取了其中 5 处，**同一文件里另有一批节未被取**；
  - `academic-polish/SKILL.md`（167 行）与 `examples.md`（162 行）。
- **与第 7 节的关系**：第 7 节的确切来源固定在 K-Dense `scientific-writing`，依据是 `C:\Users\Xiaobu\Desktop\scientific-agent-skills-main` 本地副本；**该副本现已不在原位**。本轮改以 `.cc-switch` 同作者标（`skill-author: K-Dense Inc.`、MIT）的副本为源，但无 `.git`、无法给 commit，且与当年那份是否逐字相同未经比对。

### 采用

- **时态的处理口径**（`Jnl_En_Conventions.md` §7.1）：三时态分工与各节常见分布，明确标为**示例性参考、不是必检项**，并显式声明不推翻 [读者视角表达](Craft_Reader_Facing_Expression.md) 第 1 节「人称与时态跟随作者既有选择」。与第 8 节“不设句长配额”同类处理：取判断依据，不取强制性映射表。
- **英文冗余短语与名词化对照表**（§7.2）：`due to the fact that→because`、`give consideration to→consider` 等。所补的是词级冗余，现有规范只管句式与程度失真。
- **拟人化修正表**（§7.3）：`The study wanted to→We aimed to`、`Table 1 tells us→Table 1 shows`。此项在现有规范中完全空缺，且与反模板化清单不重叠。
- **英文易混词表**（§7.4）：含 `significant` 限统计义、`that/which` 限制性/非限制性、`parameter/variable`；另补 `continual/continuous`、`data 单复数` 两条。
- **内联批注 `(意见: ……)` 与占位符 `{{MASK}}` 的处理**（`Prc_Local_Editing.md`）：前者定为对**当前句**的指令、交付时删除、与证据冲突时不默默照办；后者补候选句并**要求标明各候选的主张差异**。

### 改写而非直录

- **占位符候选条数**：源文写「3–5 条，选 1 条写入」。此数与 SKILL.md §1 及第 8 节反复确立的「不设配额」冲突，**未沿用**；改为「按论证需要定，不设固定数字，只要给能实际选择的差异」。
- **时态表**：源文按 IMRaD 分节无条件给出，现以「同一类陈述跨节不一致时以哪边为准」为用途重写，避免与“跟随作者既有选择”“不强制统一化”的立场相左。
- **拟人化与易混词**：未整体改写为经管场景。§7.2 的冗余短语表中 `a total of 50 participants → a total of 50 participants` 一例换成 `a total of 50 firms → 50 firms`；§7.3 拟人化与 §7.4 易混词沿用源文的通用语言学例证（`The study wanted to`、`Table 1 tells us`、`affect/effect` 等），未做场景替换。
- **范畴限定**：四条细则均在 §7 抬头声明为「英文独有的语言层细则，中文稿不适用」且为**默认值**，目标刊须知优先。

### 不采用

- **数字与单位的书写形式**（源 `writing_principles.md` 的 Numbers and Units 节：≥10 用阿拉伯数字、千分位逗号、`5 mg` 间距、en dash 范围）：本轮用户只要 A 类，此项属需改造类（中刊与英刊体例不同、须先确认适用目标刊）而未写。
- **从零起草的节序与两阶段流程**（`scientific-writing/SKILL.md` 的 Stage 2：先表图→方法→结果→讨论→引言→摘要→标题；先 bullet 提纲再转散文）：本 skill 是改稿导向，四个任务类型全基于已有文本，未引入起草阶段规范。
- **纯语法纠错清单**（悬垂修饰语、主谓一致、代词一致、逗号误用）：属校对层，与 [证据、引用与实质修改](Con_Evidence_Integrity.md) 第 5 节「词面检查不做语义判断」的边界相冲，不引入。
- **可读性分数与语法检查工具推荐**（Flesch 60–70 等）：配额式，且其“工具不能当最终裁决”的告诫与本 skill 立场一致，无需成文。
- **其余同类 skills 的整体并入**：`paper-writing`、`latex-writing`、`citation-management`、`academic-deep-research`、`paper-analysis` 与 `economics/social-science-*` 均为起草、排版、检索或研究方法类，与本 skill「不替代数据分析、系统文献检索、原生排版、投稿操作」的定位不符。该目录下的 `econ-management-writing` 为旧版（5 个 reference），已被本 skill 当前版本逐份拆解吸收，无需回取。

### 与第 7 节的核对差异（未能复核的部分）

本副本与第 7 节所记的 Desktop 副本**不是同一快照**，下列两项在核对时未能对上，保留为待核事项，不修改第 7 节原文：

- 本副本 `scientific-writing/references/` 只有 6 个文件，**无**第 7 节引用过的 `journal_policies.md`；`venue-templates`、`research-grants` 在本目录下也不存在。第 7 节据这些文件提炼的「政策快照清单」「不设引文密度配额」内容无法在本副本上复核。
- 第 7 节将「分析类型三分（确认性／探索性／描述性）」「post hoc 不得改写为预设」「零与缺失的五种含义」归于 `writing_principles.md`；实际上在本副本该文件里检索 `confirmatory`、`exploratory`、`post hoc`、`limit of detection` 均为 **0 命中**（仅 `imrad_structure.md` 有一处 "By Analysis Type" 列举描述统计／单变量／多变量，与三分法不同）。这些规则已写入本 skill `Con_Evidence_Integrity.md` 第 6、7 节，但**在本副本中找不到原句**，可能来自当年另一版本或另一文件。本轮不据此改动既有条目，只记录缺口供日后复核。

### 验证边界

本轮新增均为写作判断，不由 `scripts/check_protected_fields.py` 验证；也未做代理前向测试或真实论文效果评估。源文件为生医／自然科学体例，经管场景的例证为本次改写，未经期刊编辑实践检验。


## 13. 检查脚本修正、配额口径清理与交叉引用校正（2026-11-29）

本节记录一次**自查修复**：核对本 skill 时发现脚本会给错结论、规范之间存在相反标准、若干记录与事实不符。修复不改变本 skill 的立场，只让既有立场在工具与文本上一致。

### 检查脚本（`scripts/`）

- **汉字粘连数字失明**：`NUMBER` 的左侧边界由 `(?<![\w])` 改为 `(?<![A-Za-z0-9_.])`。Python 3 的 `\w` 含 CJK，旧写法在中文稿最常见的写法（`提高10%`、`系数为0.05`、`样本量为1,234家`）上或漏检或截断（`0.05→05`、`1,234→234`），两个脚本的差异报告因此可能把数值已改写成"无变化"。旧版即如此，非本轮引入。
- **指数部分**：`check_ai_tells.py` 原为 `(?:[eE][-+]?)?`，与兄弟脚本不一致，把 `1e-5` 切成 `1e-` 与 `5`；改为 `(?:[eE][-+]?\d+)?`。
- **参考文献表作用域**：原实现遇到参考文献标题后永久停止扫描，附录及其后全部内容不再检查（实测正文加附录只报 `no_findings`）。改为按标题层级复位：同级或更高级标题即结束参考文献区。
- **跨行公式**：`MATH` 带 DOTALL 却只逐行调用，`$$ … $$` 跨行时从未被跳过，导致公式内的中文被当作正文。改为先对整个文档做一次屏蔽（保留换行，行号不变）再逐行扫描。
- **`--priority` 过滤**：过滤后 `counts` 未重算，出现 `counts: {"P1": 1}` 配 `findings: []` 的自相矛盾输出；现重算。
- **退出码**：原为任意 P0/P1 命中（含弱信号）即返回 1，与 2.3「单条弱信号不作为证据」冲突，接入 CI 会变成门禁。现改为强信号命中、或同一行出现两个及以上弱 P0/P1 信号时返回 1。
- **假阳性两处**：括号内多源引用（`（张三，2019；李四，2020；王五，2021）`）原按分号切成 3 处并判为"堆叠并列引用"；段落长度一致与同构句首原把标题、表格、列表一并算作段落，导致结构化文档被读成"每段等长"。两处均改为按语义单元与连续散文段统计。
- **覆盖范围**：脚本未实现 2 节清单中的 #6（模板化段落的固定开头与"未来可期"式收尾）与 #18（段落级三连）。已在脚本 docstring 与 `Craft_Anti_AI_Style.md` 第 6 节写明：报告干净只表示已实现的规则未命中，不表示没有模板痕迹。

### 配额口径（按用户决定统一）

- `SKILL.md` §5 第 7 条与 `Craft_Anti_AI_Style.md` 第 4 节的两处数字上限（"全文最多 2～3 处极短段落""否定排比全文最多一处"）改为**不推荐的做法**，不再给数字：判据回到"长度随论证需要变化"与"仅当否定纠正读者确实持有的误解、或两半都带信息时才保留"。
- `Sec_Literature_Review.md` 第 8 节的"每段通常 5～12 条引用"改为**推荐做法**：承担关键主张的段落推荐 3 条及以上来源支撑，条数按论证需要定，不设密度区间。
- 上述三处原本与 `SKILL.md` §1、`Str_Paper_Structure.md` 第 4 节及第 7 节所记的"不设配额／不设引文密度配额"立场相反；现只统一口径，未在任何位置新增数字。

### 交叉引用与结构

- `Sec_Results.md` 第 5 节把"五种零值"指向 `Con_Evidence_Integrity.md` 第 5 节，实际内容在该文件第 7 节「数字与单位清单」；已改。
- `Sec_Abstract_Title_Keywords.md` 的"张力型"补引第 11 节（来历记录），原只引第 6 节。
- `Prc_Global_Editing.md` / `Prc_Local_Editing.md` 改用 `## 1.`／`## 2.`（及新增 `## 3.`）编号，与其余 19 份 reference 一致；引用处改按节号指路，不再依赖散文式节名。
- "内联批注与占位符"原挂在 `## L1` 之下，实际适用于全部任务类型，已提为独立第 3 节。批注字形规则改为可执行表述：中文稿全角括号与冒号、英文稿半角，同一稿件内不混用（原文说"统一字形"却未指明统一成哪一种）。
- `SKILL.md` 关于"尖括号占位符（`<动宾>`、`<证据>`）"的说明在库内没有任何使用实例，改写为"本 skill 正文里以尖括号给出的提示语只是说明符"。
- `Jnl_En_Conventions.md` 第 7 节原本逐句重复 `Prc_Local_Editing.md` 第 1 节「双语表达」的英文规则，改为指向后只留英文特有两点；第 8 节删去写在本语境的"中文字体回退：正文宋体，标题黑体"。
- 关键词数量原在三个文件重复且写有"5～8 个"的区间；现统一为"数量由期刊须知或作者决定，不给推荐区间"，表述只在 `Sec_Abstract_Title_Keywords.md` 第 5 节保留一处，两份语言规范改为指向。

### 计数与记录更正

- 第 6 节标题"未收录的其余 35 个"与实际条目不符，实为 32 个目录（`ta-framework-builder/-writer` 记两处）；`literature-verifier` 同时在"不采用"与"未收录"出现，后者不再计入。
- 第 12 节"拟人化与易混词：例证换为经管场景（firms、firm-level 变量）"与实际不符：只有 §7.2 冗余短语表中的 `a total of 50 firms` 一处替换，§7.3／§7.4 仍是源文的通用例证；已按实际改写。
- 第 12 节"英文侧仅有……一句"改为实际存在的「双语表达」英文明句，并注明该句未区分各节分布。
- 行尾统一为 LF（与仓库其余 Markdown 一致）：修正前 11 份为 LF、15 份为 CRLF。

### 验证边界

脚本改动以构造用例回归：`提高10%`→`10%`、`系数为0.05`→`0.05`、`样本量为1,234家`→`1,234`、`提高5％`→`5％` 均正确抓取；`GDP2020`、`ACS_2020`、`x1` 不误抓；跨行 `$$` 与参考文献后的附录均在扫描范围内；`--priority P0` 的 `counts` 与 `findings` 一致；结构化文档不再触发段落等长。规范文本改动为写作判断，未经独立代理前向测试，也未与真实投稿流程对照。
