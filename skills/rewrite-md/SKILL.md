---
name: rewrite-md
description: 整理 Markdown 笔记（Obsidian 库内或普通 MD）；三模式为 rewrite、按 source 重构框架（restructure-from-source）、仅并入新信息（merge-from-source）。用于 /rewrite-md、整理笔记、按 source 整合/并入、增强逻辑性。默认不改 YAML。
---

# rewrite-md

梳理 Markdown 笔记的工作流。本 skill 定义「如何整理」；格式依场景分流，**默认不处理 YAML**。

## 场景：库内 vs 库外

按 **target 所在路径**判定：从 target 向上查找是否处于 Obsidian 仓库（通常以根目录存在 `.obsidian` 为准）。

| 场景 | 判定 | 格式依据 |
|------|------|----------|
| **Obsidian 库内** | target 路径落在某个 Obsidian 仓库内 | 该库 `AGENTS.md` + 对应模板（仅约束**正文**）；Obsidian 语法与 `obsidian-markdown` 联用时以其为准，**无需主动加载** |
| **库外普通 MD** | target 不在任何 Obsidian 仓库内 | 通用 Markdown：清晰标题层级、逻辑分段、列表/代码块；保持原文风格；不套用 Obsidian 模板 / `AGENTS.md`，不主动引入 wikilink、callout、embed |

## YAML / frontmatter

**默认不改 YAML**：不补全、不重排、不按模板填写字段。改写正文时原样保留已有 frontmatter。仅当用户明确要求处理 frontmatter 时才改动。

## 何时使用

- `/rewrite-md`、整理/重写 MD、增强逻辑性
- 按 **source**（另一篇 MD、摘录、对话、在线链接等）重构框架或并入新信息
- 用户指定 **target**（待改写的笔记文件）

更多触发对照见 [examples.md](examples.md)。

## 何时不用

- 从零撰写全新笔记（无 target）
- 纯翻译、不改结构与排版
- 非 Markdown / 非笔记类文档
- 用户明确不要改动结构或格式

## 术语

| 术语 | 含义 |
|------|------|
| **target** | 待改写或更新的笔记 |
| **source** | 用户提供的参考输入 |
| **额外有价值内容** | source 中 target 未覆盖的事实、论点、数据、链接、定义；已等价表达的不重复写入 |

## 模式

未说明时：**无 source → rewrite**；**有 source 且未要求「按 source 框架/思路」→ merge-from-source**。有歧义时向用户确认。

| 模式 | 触发 | 对 source |
|------|------|-----------|
| **rewrite** | 无 source，或仅「重写/梳理」 | 不使用 |
| **restructure-from-source** | 「按 source 思路/框架」重写 | 采用框架；并入有价值内容 |
| **merge-from-source** | 「并入/补充新信息」；有 source 但未要求框架 | 提取有价值内容；以 target 为起点调框架 |

**rewrite**：按当前场景格式依据重写正文；可补充过渡/归纳/澄清，须与原文一致、不捏造。

**restructure-from-source**：从 source 提炼框架 → 重组 target 内容并并入有价值内容（有机融入，不堆砌）；保留 target 独有内容与链接。

**merge-from-source**：从 source 提取额外有价值内容并入 target；**以 target 框架为起点**，按融入需要调整结构（可小改亦可大改），不照搬 source 章节编排；冲突时以 target 为准或标注待核实。

## 内容与保留原则

- 除非纠错需要，**不删除** target 原有信息；可重写表述并调整位置
- 保留已有 Markdown 链接与图片链接；wikilink / embed / callout / 块引用 / footnotes 仅在原文已有，或库内且已联用 `obsidian-markdown` 时保留（新增须符合该技能）
- rewrite 模式可酌情补充过渡句，须必要、不捏造

## 工作流

1. **确认模式** — 见 [模式](#模式)；有 source 时区分 restructure 与 merge
2. **判定场景** — 库内 / 库外（见 [场景](#场景库内-vs-库外)）
3. **读 target** — 列信息点、链接、图片、参考链接；库内且已联用 obsidian-markdown 时一并列 embeds、callouts、块引用、footnotes；**不盘点 YAML 应如何填写**
4. **读 source（若有）** — 列要点并标额外有价值内容；含在线链接时先读取可访问内容，失败则说明并仅处理已给文本
5. **执行**
   - *rewrite*：按场景格式依据重写正文排版 → [检查清单](#检查清单)
   - *restructure*：归纳 source 框架 → 按框架重写 target 并融入有价值内容 → 检查清单
   - *merge*：以 target 框架为起点 → 提取额外有价值内容 → 按需调整结构并并入、润色衔接 → 检查清单
6. **输出** — 将结果写回 target 文件（用户要求仅预览或另存时从其指示）

## 检查清单

**共通**

- [ ] 模式正确（rewrite / restructure-from-source / merge-from-source）
- [ ] 场景正确；格式符合场景（库内 → AGENTS.md 正文规范；库外 → 通用 MD）
- [ ] YAML 未擅自改动（除非用户明确要求）
- [ ] target 信息未无故删除；已有链接已保留；Obsidian 元素已保留（若适用）

**rewrite**

- [ ] 补充内容有必要、不捏造

**restructure-from-source**

- [ ] 框架体现 source 思路，非堆砌原文；有价值内容已融入；target 独有内容未丢

**merge-from-source**

- [ ] 以 target 框架为起点完成并入（结构改动有融入依据）；额外有价值内容已并入；未照搬 source 编排；冲突已处理
