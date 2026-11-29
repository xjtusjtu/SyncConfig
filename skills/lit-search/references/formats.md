# 导出格式（薄导出层）

实现：`scripts/formats.py`；CLI：`litsearch.py export --format ...`。

## 定位

本层只做「记录 → 字符串」的一次性导出，**不是一等公民**，刻意不包含：

- 正文引用编号、重编号、幽灵引用清理
- 引文校验（DOI 可解析性、字段完整性、条目去重）
- Word / LaTeX 排版、投稿格式转换

这些属于下游 agent、其它 skill 或脚本。

**唯一例外**：当用户明确要求导出 BibTeX 时，导出后对本文件生成的 `.bib` 做一次字段核验（见下文「BibTeX 核验」）；其余格式与场景一律不做核验。

## 支持格式

| `--format` | 说明 |
|---|---|
| `jsonl` | 原始统一记录（默认首选，下游可再加工） |
| `csv` | 表格化 |
| `md` | Markdown 表格 + 前 N 条详情 |
| `bib` | BibTeX |
| `ris` | RIS 交换格式 |
| `apa` | APA 单条字符串（每条一行） |
| `gbt` | GB/T 7714-2015 顺序编码制参考文献表 |

## BibTeX

优先级：

1. 记录里已有 `citationStyles.bibtex`（S2 批量接口提供）→ 直接用；
2. 没有 → 若有 S2 key，`export` 会先用 batch 补齐（可用 `DOI:` / `PMID:` / `ARXIV:` 前缀形式定位），再生成；
3. 仍没有 → **极简回退生成器**：类型由 `publicationTypes` / venue 推断，作者 `姓, 名`，key 为 `姓+年+标题首词`（重复自动加 a/b 后缀）。

```bash
python scripts/litsearch.py export --in out/papers.jsonl --format bib --out out/refs.bib --no-proxy
```

核验规则见下文「BibTeX 核验」。

## RIS

标准字段：`TY / AU / TI / JO(期刊) 或 T2 / PY / DA / VL / IS / SP / EP / DO / UR / AB / ER`。页码 `12-30` 会拆成 `SP 12` + `EP 30`。

## APA

形如：`Smith, J., & Doe, J. (2020). Title. Journal, 57(2), 12-30. https://doi.org/...`
（作者首字母带点、末位作者前用 `, & `；超过 20 位作者时截断并加 `...`）

## GB/T 7714-2015

形如：`1. SMITH J, DOE J. Title[J]. Journal, 2020, 57(2): 12-30. DOI: ...`

规则：

| 项 | 处理 |
|---|---|
| 作者 | 西文：姓大写 + 名首字母（`SMITH J`）；中文：原样保留 |
| 作者 >3 | 前 3 位 + `等`（中文文献）/ `et al`（英文文献） |
| 类型标记 | `[J]` 期刊、`[C]` 会议、`[M]` 专著、`[D]` 学位论文、`[R]` 报告、`[Z/OL]` 预印本、`[EB/OL]` 网络资源 |
| 期刊名 | 保留数据源返回的**原样**（不擅自缩写或展开） |
| 缺字段 | **只告警不编造**，stderr 列出条目编号与缺失项（如"缺少刊名""学位论文缺少授予单位"） |

各类型的骨架（`scripts/formats.py` 的 `to_gbt`）：

| 标记 | 输出形态 |
|---|---|
| `[J]` | `作者. 题名[J]. 刊名, 年, 卷(期): 页码. DOI: …` |
| `[C]` | `作者. 题名[C]//会议录名, 年: 页码. DOI: …` |
| `[M]` / `[R]` | `作者. 题名[M]. 出版地: 出版者, 年.` |
| `[D]` | `作者. 题名[D]. 所在地: 授予单位, 年.` |
| `[Z/OL]` | `作者. 题名[Z/OL]. 平台, 年. URL. DOI: …` |
| `[EB/OL]` | `作者. 题名[EB/OL]. (发布日期). URL.` |

出版地与所在地只取数据源给出的字段（Crossref 的 `publisher-location`、记录自带的 `city`／`institution`），缺失时输出省略该项并告警「缺少出版地」「学位论文缺少所在地」，**不猜地名**。

`[EB/OL]` 目前只作规范记录：`export --format gbt` 的类型推断尚未实现该标记，`webpage`／`web` 类型会落到 `[J]`；需要 `[EB/OL]` 时人工标注。

未实现：著者-出版年制、期刊缩写↔全称展开表、专著出版地。中文文献的全角标点与「等」已处理，但**刊名全称/全角标点的严格排版仍需人工核对**。

## 完整性规则

所有格式都遵守：**不编造 PMID、DOI、作者、刊名、卷期页**。数据源没给的字段就留空并告警。

## BibTeX 核验（仅用户明确要求 BibTeX 时）

本节只在用户明确要求导出 BibTeX 时执行；导出 `.bib` 后按以下清单逐项检查，只修格式与字段，不改作者、题名、年份等实质内容，也不从记忆里补数据源没有的字段。

| 项 | 检查口径 |
|---|---|
| citation key | 字母数字加 `-` `_` `.` `:`；无空格；不以数字开头；文件内唯一 |
| 作者名 | `Last, First Middle`；多作者用 ` and ` 分隔；10 位以上可用 `and others`；机构作者用双括号 `{{...}}` |
| 标题大写保护 | 缩写、专名、公式用 `{...}` 保护，如 `title = {{AlphaFold}: Protein Structure Prediction}` |
| 页码 | 双连字符 `123--145`；单页码直接写 `123`；文章号（如 `e0123456`）照录；不加 `pp.`、不用 Unicode en dash |
| DOI | 只写裸 DOI `10.xxxx/...`，不加 `doi:` 或 `https://doi.org/` 前缀，字段后不加句点 |
| URL | 仅在无 DOI 时写；不与 DOI 指向同一地址重复 |
| 特殊字符 | LaTeX 特殊字符转义（`&` `%` `$` `#` `_` `{` `}`）；重音用 LaTeX 命令 |
| 字段顺序 | `author → title → journal/booktitle/school → year → volume → number → pages → doi → url → note`，全文件一致 |

核验是文本层面的检查，**不联网验证 DOI 是否可解析**；需要解析验证时用 `crossref --doi <doi>` 逐条核对。核验发现的问题按「能确定则改、不能确定则告警」处理。

## 标题匹配与低置信度候选

`litsearch.py match --title "..."` 走 S2 `/paper/search/match`，返回按相关度排序的候选，脚本只列候选与条数。

- 用 `--limit` 控制候选数（默认 5）；第一条不一定是正确条目。
- 判断低置信度的实用信号：S2 未给明确匹配分数时，看候选之间是否难分（题名、年份、venue 相近）或首位候选与目标差异明显。
- 低置信度时不要直接取第一条：先看候选列表，必要时用 `crossref --title "..." --author "..."` 交叉核对 DOI，再把确定的 DOI 交给下游流程。
- 此处只做**标题→条目的定位**，不下载、不改写记录。
