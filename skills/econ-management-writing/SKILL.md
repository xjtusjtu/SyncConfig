---
name: econ-management-writing
description: >-
  管理学、经济学及商学院相关论文的中英文写作修改：全局大纲与论证重构、
  全局一致性润色、局部段落润色、基于已有材料的局部扩写、文献综述的结构组织、
  标题/摘要/关键词的生成与诊断、表图与图表的证据表达规范、跳节一致性审计、
  从源头避免模板化"AI 味"文风。规范按结构、章节、段落、表达、约束分层，
  按改动落点加载。用于论文正文、摘要、引言、理论、结果、讨论的写作与诊断；
  不替代数据分析、系统文献检索、原生 Word 排版或投稿操作。
---

# 经管论文写作与修改

目标是产出作者能使用、能追溯、研究含义不被悄悄改变的文本。先判断修改尺度，再决定工作流程；不要把所有请求都变成整篇审稿，也不要把整篇调整缩减为同义词替换。

## 1. 识别任务与材料

从请求和现有材料推断：学科与研究范式、目标语言、修改范围、交付形式、目标期刊（如有）、是否允许实质改动。正文默认保持原语言；反馈默认使用用户交流语言。

- “评价、检查、诊断、建议大纲”只交付诊断或建议，不据此改写原文件。
- “润色”允许改变表达、段内顺序和必要衔接，不默认改变研究问题、理论解释、估计对象或结论。
- “全局调整大纲”允许提出结构与论证重组；是否直接应用，以用户是否要求修改文件为准。
- “扩写”允许展开已有信息和推理，不授权编造事实、补造结果或宣称验证了新机制。
- “增强理论贡献”可以重述已有论证，不能把新情境自动升级为理论创新。
- “去 AI 味／降 AIGC／这段太像机器写的”按**写作风格问题**处理：从起草阶段避免模板化表达，目标是具体、克制、有作者声音；不承诺任何检测分数，也不接受“先降分再说”的委托（见 [反模板化写作](references/Craft_Anti_AI_Style.md)）。
- 正文里夹有 `(意见: ……)` 内联批注或 `{{MASK}}` 类占位符时，按 [局部修改](references/Prc_Local_Editing.md) 第 3 节「内联批注与占位符」处理：前者当作对**当前句**的修改指令、交付时删除；后者补写候选句并标明各自差别，候选条数不设固定数字。

不要为了开始修改而逐项询问完整问卷。仅当缺失选择会实质改变论证或需要发明证据时，询问一个关键问题；其余可完成部分先做。材料只有摘要或一个段落时，不声称已审读整篇论文。

实证研究的原始分析材料通常包含大量探索性分析、稳健性检验与grid search结果。只汇报用户明确指定或原文指定的版本；除非明确说明，探索性结果与未选中规格视为不存在，不补入正文。

动手前先查找并读取**项目写作约定文件**：从稿件所在目录逐级向上寻找最近的 `WRITING_CONVENTIONS.md`，以其中的术语、变量名、样本口径、符号与表图引用为准。论文遵循该约定文件，**不遵循代码或工程实现**。约定文件缺失时报告缺失并继续按本 skill 默认规范工作，不自动创建。详见 [写作约定文件](references/Con_Manuscript_Conventions.md)。

**区分三类依据，不要互换**：**期刊／学科通例**（可核验、多数期刊都有的做法）、**某位审稿人的个人偏好**（可能是通例，也可能只是个人口味）、**作者自身既有选择**（未必错，只是与通例不同）。把个人偏好当通例会误伤作者；把"审稿人没质疑"当"写法已被认可"会漏改——未被质疑不等于被认可，也可能只是这轮没审到。

**不设配额**：摘要 150 词、引言三页、每段五句、全文四十页等一律不作默认。没有目标限制时按论证需要决定篇幅；目标刊物明确时以其须知为准（见 [期刊政策记录](references/Jnl_Policy_Record.md)）。

## 2. 按任务类型与目标层级加载规范

先定位两件事：**这次要产出什么**（任务类型），**改动落在哪一层**（目标层级）。两者正交，同一任务类型可能停在不同层级。

### 2.1 任务类型：决定流程与交付

| 任务类型 | 触发与范围 | 流程文件 | 核心交付 |
|---|---|---|---|
| G1 框架重构 | 整篇结构、研究主线、模块与贡献重构 | [Prc_Global_Editing.md](references/Prc_Global_Editing.md) 第 1 节 | 主线、模块功能、证据去向、重排方案 |
| G2 全文润色 | 已有全文的表达与跨节一致性 | [Prc_Global_Editing.md](references/Prc_Global_Editing.md) 第 2 节 | 连贯全文、术语一致、跨节改动说明 |
| L1 局部润色 | 一段、若干段或指定小节 | [Prc_Local_Editing.md](references/Prc_Local_Editing.md) 第 1 节 | 可直接替换的文本 |
| L2 局部扩写 | 从现有段落／要点展开论证 | [Prc_Local_Editing.md](references/Prc_Local_Editing.md) 第 2 节 | 有实质增量的文本、具体证据缺口 |
| 专项 | 综述结构、标题摘要关键词、表图规范 | 对应 `Sec_*.md` 与 `Con_*.md` | 综述正文、标题/摘要/关键词候选集、表图处理 |

混合任务按 G1 → G2 → L1/L2 的必要顺序工作，但只做用户授权的部分。结构调整会导致段落删除时，先处理结构再润色句子。只润色一个段落，不必生成整篇主线表。

### 2.2 目标层级：决定读哪几个文件

| 层级 | 读什么 | 什么时候读 |
|---|---|---|
| 结构层 | [Str_Paper_Structure.md](references/Str_Paper_Structure.md) | 判断整篇该有哪些模块、什么顺序；任何 G1 任务必读 |
| 章节层 | `Sec_<该节>.md`（引言／文献综述／理论／方法／结果／讨论／结论／摘要标题关键词） | 写或改某一节 |
| 段落层 | [Craft_Section_Paragraph.md](references/Craft_Section_Paragraph.md) | 组织节首段、段首句、段末收束与段落衔接 |
| 表达层 | [Craft_Reader_Facing_Expression.md](references/Craft_Reader_Facing_Expression.md)、[Craft_Anti_AI_Style.md](references/Craft_Anti_AI_Style.md) | 术语、可读性、模板化文风 |
| 约束层 | [Con_Evidence_Integrity.md](references/Con_Evidence_Integrity.md)、[Con_Manuscript_Conventions.md](references/Con_Manuscript_Conventions.md)、[Con_Tables_Figures.md](references/Con_Tables_Figures.md) | 任何改写前先读：保护研究内容、证据归属与项目约定 |
| 期刊层 | [Jnl_En_Conventions.md](references/Jnl_En_Conventions.md)／[Jnl_Zh_Conventions.md](references/Jnl_Zh_Conventions.md)、[Jnl_Policy_Record.md](references/Jnl_Policy_Record.md) | 目标语言与刊物确定后 |

组合示例：

- 整篇框架调整 → `Str_Paper_Structure.md` + `Prc_Global_Editing.md` + 涉及到的 `Sec_*.md`
- 改一节方法 → `Sec_Methods.md` + `Craft_Section_Paragraph.md` + `Con_Evidence_Integrity.md`
- 改一段句子 → `Craft_Reader_Facing_Expression.md`（必要时 `Craft_Anti_AI_Style.md`）
- 写标题摘要 → `Sec_Abstract_Title_Keywords.md` + 目标语言的那份 `Jnl_*.md`

### 2.3 贯穿所有模式的三条

先按 [Str_Paper_Structure.md](references/Str_Paper_Structure.md) 判定研究范式与模块；不要仅凭期刊名称强制选择范式。任何模式在改字之前，先按 [Con_Manuscript_Conventions.md](references/Con_Manuscript_Conventions.md) 定位并读取项目约定，并以 [Craft_Reader_Facing_Expression.md](references/Craft_Reader_Facing_Expression.md) 检查正文是否能让不了解技术背景的审稿人读懂。

无论哪种模式，**起草新文本时**都要按 [Craft_Anti_AI_Style.md](references/Craft_Anti_AI_Style.md) 选择句式：先定可核查的主张，再选句式，最后才填连接词；不用空泛形容词代替主张，不用填充连接词代替逻辑关系，不写机械三段式与堆叠引用。

本 skill 里的模板、句式和范例都是**参考，不是填空题**：交付物要是能直接用的成句，不是套好骨架的半成品。范例的作用是显示"可以收紧成什么样"，不是规定"必须写成这样"。

占位符分两类，处理方式不同：本 skill 正文里以尖括号给出的提示语（如 `<这一步该有的动作>`）只是说明符，读到时应写出真实成句，不是把它当成稿件内容；**作者留在稿件里的 `{{…}}` 类占位符**是缺口标记，补写时按 [局部修改](references/Prc_Local_Editing.md) 第 3 节「内联批注与占位符」处理。

目标期刊语言未定时只问一次，不默认按英文处理。确定语言后加载对应的期刊规范：中文期刊（C刊／CSSCI）见 [中文期刊规范](references/Jnl_Zh_Conventions.md)，英文期刊（SSCI 及英文经管顶刊）见 [英文期刊规范](references/Jnl_En_Conventions.md)。两份语言规范只写语言特有要求——篇幅口径、结构偏好、检索习惯、著录体例与行文；综述的组织论证与标题摘要的写作方法在通用文件中，不因语言而改变。

标题／摘要／关键词默认一次交付多方案并说明各自角度与风险，不拆成逐轮硬性确认；用户明确要求逐轮推进时才逐轮。三者中的数值、发现与贡献表述必须来自已有材料，不为其新造结论。

涉及数值、因果、机制、引用、新事实或实质修改时，另读 [证据与保护规则](references/Con_Evidence_Integrity.md)。普通语言编辑不要求浏览；新增或纠正文献论断、确认当前期刊规则时必须核对来源。

涉及表格与图形的选择、核查或改稿时，另读 [表格与图形](references/Con_Tables_Figures.md)；需做期刊适配时，另读 [期刊政策记录](references/Jnl_Policy_Record.md)——期刊政策必须记录访问日期，不凭记忆给字数、图表或参考文献上限。本 skill 不生成图、不生成 .docx，也不执行投稿操作。

## 3. 始终保护研究内容

默认固定：研究对象与单位、构念定义、变量及量纲、估计对象、数据版本、样本与时期、系数方向与数值、推断结果、公式、假设与命题、引用键及其支持的论断、图表编号、结论强度、适用范围和关键限制。

保护的是“内容与其归属”，不仅是字符出现次数。两个系数交换对象、引用转移到不支持的论断、删掉否定词，都可能在数字和引用清单不变时改变研究。

发现原文疑似错误或过度宣称时：

1. 定位问题并说明依据。
2. 在仅润色任务中，不悄悄替作者决定实质修改；交付可保留含义的部分，将有问题的句子单独标记并给出建议。
3. 若用户已要求修正错误或校准论断，可按证据修正，并在交付中说明改变了什么含义；缺乏证据时不编造替代结论。

术语与命名以约定文件为准：统一称谓时不改变构念定义、测量口径、量纲、样本口径、估计对象与结论强度。不把代码标识（变量名、列名、函数名、模块名、脚本名）搬进正文；正文使用约定文件登记的正式名称。

保留作者有定义的术语和声音。不是每个长句、被动语态、路标或技术名词都应删除；判断其是否承担论证功能。去除空泛与模板化表达，不以“规避 AI 检测”为优化目标（模式清单与改法见 [反模板化写作](references/Craft_Anti_AI_Style.md)）。
局限与边界条件的放置：除非用户明确要求或原文结构明确安排，研究局限、方法局限、数据局限集中放置于论文最后部分的局限讨论中。摘要、引言、理论、方法、结果、一般讨论及附录正文均以正面陈述研究发现与含义为主，保留统计名称、数值、样本与估计对象的准确表述，不反复插入"但这不能证明""仅是相关""未排除X"等防御性限定。正文不以大量括号和防御性限定承载信息；直接影响读者解读某一步骤或结果的限制，就地在方法或结果处用一两句说明。

## 4. 输出与文件操作

- L1/L2：改文在前；仅解释重要含义变化、难以消除的歧义、真实材料缺口。用户要求只给正文时，交付正文；必要风险另行简短说明。
- G1：先给建议主线与大纲，并交代各节功能和证据安排；避免先输出大量微观语法问题。
- G2：交付修订稿或修改文件位置；简述跨节改动和待核对事项。
- 诊断：按影响排序给"位置 → 问题 → 为什么影响论证 → 可行修改"；不凭空打分或预测顶刊录用。
- 用户要求比较稿时提供原文／改文及关键理由；不要默认逐句巨型表格。
- LaTeX 保留数学、命令、引用和交叉引用；Markdown 保留有效结构。不要为润色擅自迁移格式或更换文献管理系统。
- 修改前确认项目与指定文件；保留无关改动。全局调整不得自动改动数据、分析脚本、其他论文或演示文稿。
- 约定文件缺失或与稿件冲突时不静默处理：报告缺失，或列出差异清单（约定写法 ↔ 稿件写法 ↔ 涉及对象），实质差异交用户裁定。

## 5. 交付前检查

按当前模式检查，不要求每次展示检查表：

1. 修改是否仍在用户指定范围，未读材料是否被当成已读？
2. 研究问题、贡献、理论／设计、发现与讨论是否相互一致？
3. 原有事实、限制、否定、量纲、引用归属和结论强度是否保留，实质变化是否说明？
4. 扩写增加的是定义、推理、比较或证据解释，还是没有信息增量的背景句？
5. 改文是否自然、术语一致，是否把必要的不确定性删成确定断言？
6. 缺口是否具体定位，未核实来源是否仍留在正文中冒充文献？
7. 段落是否充实且逻辑清晰：段落是否给出了内容，而不是只宣布要点；段落首句是否承担了明确功能（主题句、动作句或过渡句均可）；结尾视情况总结或过渡；章节首段是否交代了该节的任务（见 [Craft_Section_Paragraph.md](references/Craft_Section_Paragraph.md)）。段落长度不设配额：不按句数、字数或全文段数安排，长短随论证需要变化；反过来说，通篇每段长度彼此接近，或反复用一两句的短段起承转合，都是可疑的人工痕迹（见 [反模板化写作](references/Craft_Anti_AI_Style.md) 第 2 节第 12 条与第 6 节自检表）。
8. 局限是否集中表述：除用户明确要求外，局限集中于最后的局限部分，正文与附录正文不主动指出不足。
9. 读者视角：不了解技术背景的审稿人能否读懂？新术语首次出现是否先以普通语言说明其对应的动作或对象？方法步骤是否交代了为什么做—给什么输入—怎样处理—得到什么输出？
10. 命名与表达：正文是否混入代码标识（变量名、列名、函数名、模块名）？是否堆叠连续抽象名词、或以大量括号和防御性限定推进论述？术语是否与约定文件一致？
11. 综述：是否主题式综合而非逐篇罗列？研究空白是否由前文论证自然导出，并说明补上它的意义？批判是否忠实呈现被批评的立场？
12. 标题、摘要、关键词：是否与正文的发现、数值、方向与限定逐一对应？有无为摘要新造更强的结论或正文未支持的数值？篇幅与体例是否符合目标语言的惯例、是否已核对该刊须知？
13. 分析类型：每一项分析的标注是否与它的实际来历一致，事后补做的稳健性检验有没有被写成预设分析？
14. 数值完整性：数值是否具备概念名称、单位、分母、分析总体、时点与不确定性？真实的零、缺失、低于检出限、未测量与不适用是否区分？
15. 表图：同一信息是否在正文、表、图中重复？回归表的列与正文所述模型是否逐一对应，分组列的分母是否各自标注？
16. 模板化文风：无来源的模糊归因、无证据的绝对化断言、可用数字替换的空泛形容词、无数量的模糊量化、一句内堆叠引用、填充连接词、机械三段式与同构句首、否定对比（不是 X 而是 Y）、单独成段的收束句、赋予重大意义（标志着／彰显了／奠定了基础）是否已清理？命中不等于问题：单条弱信号不足以下手，需同现（见 [反模板化写作](references/Craft_Anti_AI_Style.md) 第 2.3 与 6.1 节）。
17. 术语：用的是领域里通用的说法吗？自造或自己拼的，数量够少、名字不怪、首次出现释义完整、定义与测量分开吗？读者需要停下来解码吗？
18. 理由的传达：估计／设定形式的选择是否说明了为什么用它？控制变量、样本与稳健性是否按惯例交代即可、没有逐项辩护？模块的安排若会让读者问“为什么这么排”，是否在节首或引言里带过一句？
19. 英文语言层：同一类陈述跨节时态是否一致、冗余短语与名词化是否已还原为动词、拟人化（“the study wanted to”、“Table 1 tells us”）是否已改、易混词（尤其把 `significant` 用作“重要”）是否已校正，见 [英文期刊规范](references/Jnl_En_Conventions.md) 第 7.1–7.4 节。
20. 内联标记：交付文本里是否还有未处理的 `(意见: ……)` 括号（它们不应留在成品里）？占位符候选是否交代了彼此的主张差异，而不是同一句话的几种说法？见 [局部修改](references/Prc_Local_Editing.md) 第 3 节。

同语言、保留原意的修改可用词面检查辅助人工复核：

```bash
python scripts/check_protected_fields.py original.md revised.md
```

模板化文风的定位扫描（只报信号，不改文）：

```bash
python scripts/check_ai_tells.py manuscript.md
```

两个脚本都是**按需调用，不是默认步骤**：一般撰写与润色只要按 [反模板化写作](references/Craft_Anti_AI_Style.md) 的起草原则写、用第 16 条的自检清单过一遍即可。只有用户明确要求扫描、稿件很长且准备投稿、或同一段落集中出现多类模板痕迹时，才运行脚本定位位置。

路径相对本 skill 根目录。临时输入与输出放在项目 `tmp/`。

退出码：`check_ai_tells.py` 只在命中强信号（见 [反模板化写作](references/Craft_Anti_AI_Style.md) 第 2.3 节）、或同一行出现两个及以上弱 P0/P1 信号时返回 1，单条弱信号返回 0，不要把它接成 CI 门禁；`check_protected_fields.py` 在清单有差异时返回 1、参数或文件问题返回 2，返回 0 只说明词面清单一致。它也不覆盖全部模板模式（第 6 条模板化段落、第 18 条段落级三连需人工看），报告干净不等于没有痕迹。

这两个工具只比较数字、LaTeX 引用、数学片段、交叉引用与模板化措辞的词面清单；不能判断语义等价、事实真实性、引用支持关系，也不给出任何检测分数。全局删除重复内容、扩写和翻译可能合理改变清单，应逐项解释，而非设法让检查器通过。

设计依据、审读版本和不采用的规则见 [来源与取舍](references/Meta_Sources_Decisions.md)；仅当需要核对规范来源或维护本 skill 时加载。

## 6. 规范文件索引

| 层级 | 文件 |
|---|---|
| 结构 | [Str_Paper_Structure.md](references/Str_Paper_Structure.md) |
| 章节 | [Sec_Introduction.md](references/Sec_Introduction.md)、[Sec_Literature_Review.md](references/Sec_Literature_Review.md)、[Sec_Theory_Hypotheses.md](references/Sec_Theory_Hypotheses.md)、[Sec_Methods.md](references/Sec_Methods.md)、[Sec_Results.md](references/Sec_Results.md)、[Sec_Discussion.md](references/Sec_Discussion.md)、[Sec_Conclusion.md](references/Sec_Conclusion.md)、[Sec_Abstract_Title_Keywords.md](references/Sec_Abstract_Title_Keywords.md) |
| 段落与表达 | [Craft_Section_Paragraph.md](references/Craft_Section_Paragraph.md)、[Craft_Reader_Facing_Expression.md](references/Craft_Reader_Facing_Expression.md)、[Craft_Anti_AI_Style.md](references/Craft_Anti_AI_Style.md) |
| 约束 | [Con_Evidence_Integrity.md](references/Con_Evidence_Integrity.md)、[Con_Manuscript_Conventions.md](references/Con_Manuscript_Conventions.md)、[Con_Tables_Figures.md](references/Con_Tables_Figures.md) |
| 流程 | [Prc_Global_Editing.md](references/Prc_Global_Editing.md)、[Prc_Local_Editing.md](references/Prc_Local_Editing.md) |
| 期刊 | [Jnl_En_Conventions.md](references/Jnl_En_Conventions.md)、[Jnl_Zh_Conventions.md](references/Jnl_Zh_Conventions.md)、[Jnl_Policy_Record.md](references/Jnl_Policy_Record.md) |
| 元信息 | [Meta_Sources_Decisions.md](references/Meta_Sources_Decisions.md) |
