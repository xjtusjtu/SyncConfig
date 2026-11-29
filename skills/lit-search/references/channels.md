# 通道对比与选型细节

SKILL.md 只给"什么时候用哪条"；这里放具体的差别、实测数字与同类工具对照。

## 通道能力总表

| | S2 | Asta | Crossref | PubMed/PMC | OpenAlex | 预印本 | OA/全文 | NBER | SSRN | OpenCitations |
|---|---|---|---|---|---|---|---|---|---|---|
| 入口 | `litsearch.py search` | MCP / `asta_client.py` | `litsearch.py crossref` | `litsearch.py pubmed/pmc` | `litsearch.py openalex` | `litsearch.py arxiv/biorxiv` | `litsearch.py unpaywall/core` | `litsearch.py nber` | `litsearch.py ssrn` | `litsearch.py opencitations` |
| key | 可选 | 需要 | 不需要 | 可选 `NCBI_API_KEY` | 可选 `OPENALEX_API_KEY` | 不需要 | 邮箱 / CORE key | 不需要 | 不需要 | **不需要** |
| 匹配方式 | 关键词/布尔（标题+摘要） | 语义 | 模糊 bibliographic | MeSH + 字段标签 | 全文索引 + 过滤 | arXiv 语法 / 日期浏览 | 按 DOI | 关键词 + 项目过滤 | 索引检索（OpenAlex/Crossref） | 引用图谱（按 DOI） |
| 强项 | 大批量穷举、布尔精确 | 语义探索、片段证据 | DOI 题录、期刊全名 | 生物医学题录、MeSH、PMC 正文 | 跨学科覆盖、聚合统计、OA | 预印本 | PDF/全文获取 | 经济学工作论文主源 | 社科/经管工作论文 | **前向/后向引用、共被引相似** |
| 摘要覆盖 | 约 25%–30% | 同 S2 | 需 `has-abstract` 过滤 | 高（PubMed 多数有结构化摘要） | 约 20%–30% | 高 | 不提供 | 仅前约 300 字符 | OpenAlex 部分有 | 无（只有标识） |
| 引文网络 | 双向可翻页 | 仅前向，可按日期 | 仅参考文献列表 + 被引计数 | elink 相关/被引 | `cites:`/`cited_by:` 过滤 + `related_works` | 无 | 无 | 无 | 无 | **双向引用**（`similar` 未开放） |
| 网络 | 直连 + `--no-proxy` | 必须代理 + TUN | 直连 + `--no-proxy` | 直连可用 | 直连可用 | arXiv 常 429，需代理 | 直连；CORE 需 key | 直连可用 | 走索引，直连可用 | 直连可用 |

细节文件：`references/s2-rest.md`、`references/asta-mcp.md`、`references/crossref.md`、`references/pubmed-pmc.md`、`references/openalex.md`、`references/preprints.md`、`references/oa-fulltext.md`、`references/nber.md`、`references/econ-sources.md`、`references/journal-identifiers.md`、`references/opencitations.md`。

## 跨库标识符格式

| 标识符 | 格式 | 示例 | 用在 |
|---|---|---|---|
| DOI | `10.xxxx/xxxxx` | `10.1038/nature12373` | 所有通道；`crossref --doi`、`idconv` |
| PMID | 整数 | `34567890` | PubMed / PMC / S2（`PMID:` 前缀） |
| PMCID | `PMC` + 数字 | `PMC7029759` | PMC / Europe PMC |
| arXiv ID | `YYMM.NNNNN`（旧式 `class/YYMMNNN`） | `2103.15348` | arXiv / S2（`ARXIV:` 前缀） |
| OpenAlex ID | `W` + 数字 | `W2741809807` | OpenAlex |
| S2 paperId | 40 位十六进制 | `649def34...` | S2 API |
| ORCID | `0000-XXXX-XXXX-XXXX` | `0000-0001-6187-6610` | OpenAlex / Crossref 作者字段 |
| ISSN | `XXXX-XXXX` | `0028-0836` | Crossref 期刊检索 / `econ` ISSN 种子表 |

带前缀的 ID 可直接传给 S2：`DOI:...` / `PMID:...` / `ARXIV:...` / `CorpusId:...` / `URL:...`；OpenAlex 接受 `doi:` / `pmid:` 前缀。PMID ↔ PMCID ↔ DOI 用 `litsearch.py idconv` 互转。

## 按意图组合渠道

| 需求 | 组合 |
|---|---|
| 一篇论文的全部信息（题录+引文+OA） | `crossref --doi` → `opencitations --direction citations/references` → `unpaywall` |
| 全面文献检索 | S2 bulk（布尔穷举）→ OpenAlex 补覆盖 → Crossref 核对 DOI |
| 找到并阅读一篇论文 | 检索定位 → `unpaywall` 查 OA → `pmc --sections` / arXiv HTML 读正文；PDF 需批准下载 |
| 预印本与正式版对应 | `arxiv` / `biorxiv` → `crossref --doi` 查 `relation` 字段 |
| 作者概览与引用指标 | Asta 作者工具 或 S2 作者端点 → OpenAlex 补 |

跨库查询时各通道并行发起（遵守各自限速），结果统一落 JSONL 后走 `dedup`（DOI → paperId → 标题+年份）。

## 各 API 限速总表

| API | 限速 | 超限行为 |
|---|---|---|
| S2 | 个人 key 1 req/s；匿名共享池更不稳 | **429 即停**（默认不重试） |
| Asta | 有额度/速率限制，批量前先小样本试 | 见 `references/asta-mcp.md` |
| Crossref | 匿名约 5 req/s；带 `mailto` 进礼貌池约 10 req/s | 降速 |
| NCBI（PubMed/PMC） | 无 key 3 req/s；有 `NCBI_API_KEY` 10 req/s | **429 即停** |
| arXiv | 1 请求 / 3 秒 | 遇 429 立即停止；换代理出口或改走 OpenAlex |
| OpenAlex | 建议配 `OPENALEX_API_KEY`；匿名限速较紧 | **429 即停** |
| bioRxiv / medRxiv | 无公开严格限制 | 保守节流 |
| Unpaywall | 需真实邮箱 | 遇 429 立即停止 |
| CORE | 多 key 轮流分摊；401/403 换 key | **429 仍立即停止**，不靠换 key 绕过 |
| NBER | 官方未公布；脚本约 1 req/s 节流 | 降速重试 |
| OpenCitations | 免 key，无明确限速 | 保守节流 |

各渠道出现的 429 一律按 SKILL.md「五条硬性约束」第 1 条处理：默认立即停止，不以等待后重试作为常规策略。

## S2 与 Asta 的匹配机制差异（会影响召回）

- **S2 bulk = 关键词/布尔匹配**（标题 + 摘要）。检索式里的词必须字面出现，`+`/`-`/引号都生效。
- **Asta = 语义匹配**。不要求字面命中。

实测对照（2026-11-13）：同一检索式 `advertising delivery intensity sales`，Asta 返回的是"广告强度 + 销售增长"类的税务/管理论文（主题相近但研究问题不同），S2 bulk 返回的是标题摘要里真正出现这些词的论文。

结论：**语义匹配用来探索与补漏，关键词匹配用来穷举与核查**。综述式检索不能只靠 Asta，也不能用一边的结果去"验证"另一边的检索式。

## MCP 工具 vs `asta_client.py`

不是两套服务，是同一服务的两条传输路径，**额度消耗相同**（不更省）。详细对照见 `references/asta-mcp.md` 的"工具 vs 脚本侧通道"一节。

选择规则：agent 在会话里做事 → MCP 工具；要成批落盘、接入自动化，或 MCP 路由不通 → 脚本。

## 小批量/普通检索怎么走

| 场景 | 用法 | key |
|------|------|-----|
| 查 1–3 篇、看主题 | Asta 语义检索（limit 5–10） | 需要 Asta key |
| DOI → 完整题录/期刊/被引数/参考文献 | `crossref --doi ...` | **不需要** |
| 关键词小批量题录 | `crossref --query ... --rows 20` | **不需要** |
| S2 少量查询 | `--anonymous` 或带 key | 可选 |
| 生物医学主题检索 | `pubmed --query '... [MeSH Terms]'` | 可选 |
| 跨学科题录 + OA 状态 | `openalex --query ...` | 可选 |
| 谁引用了这篇 / 它引用了谁 | `opencitations --direction citations/references` | **不需要** |
| 主题相近但未必互相引用 | `openalex --related`；Asta 语义检索；S2 recommendations | **不需要** |
| 要读正文 | `pmc --sections`（免费）或 Unpaywall/CORE（需批准下载） | 视渠道 |

S2 **没有 key 也能用**（匿名共享池），只是限流概率高，适合冒烟测试与零星查询。

## 渠道组合的常见配方

| 目标 | 配方 |
|---|---|
| 综述式穷举 | S2 bulk（布尔）→ Crossref 核对 DOI → OpenAlex 补 OA/跨学科 |
| 证据核验（某句话） | Asta 片段检索 或 S2 snippets → PMC/全文核对原句 |
| 生物医学主题 | PubMed（MeSH）→ PMC 读正文 → OpenAlex 补被引 |
| 经济管理主题 | NBER API + Crossref(ISSN) + SSRN(OpenAlex/Crossref 索引)；**SSRN/IDEAS 站点直抓不可用** |
| 已知种子做扩展 | S2 citations/references → Crossref 补全元数据 → Unpaywall 取全文 |
| 引用关系与共同引用 | OpenCitations（双向引用）→ OpenAlex（`--citations/--references/--related`）→ Crossref 核对出版商申报口径 |

## 外部同类 skill 与工具（本机 / 其他机器常见）

本 skill 现已内置上述常用库，**常规文献检索不再需要看其它 skill**。下列工具仅在超出本 skill 范围（读全文、PRISMA 筛选、问答、写作）时才需要。

`citation-management` 的 BibTeX 条目规范已并入 `references/formats.md` 第「BibTeX 核验」节，但**只在用户明确要求 BibTeX 时执行**；其余功能（Google Scholar 抓取、引文校验）仍不纳入。`academic-literature-search` 的 GB/T `[EB/OL]` 类别已记入 `references/formats.md`（脚本类型推断未实现，需人工标注）；它的 PubMed MCP 路径与本 skill 的 E-utilities 重合。`paper-fetch` 的标题低置信度处理已并入 `references/workflows.md` 第 16 节；下载层（含机构订阅、第三方镜像）不纳入。

| 工具 / skill | 何时仍需要它 | 说明 |
|---|---|---|
| `citation-management` | Google Scholar 抓取、联网引文校验（本 skill 明确不做）；BibTeX 条目核验已并入 `formats.md`（仅用户要 bib 时） | GS 抓取 + 联网校验 |
| `academic-literature-search` | GB/T 严格排版校验（本 skill 只做薄导出）；`[EB/OL]` 已记入 `formats.md`，脚本未实现自动标注 | 中文引用格式 |
| `research-lookup` | 实时网页/学术检索（Parallel / Perplexity，非结构化索引） | 需各自 key |
| `paper-analysis` | 单篇论文的深度阅读与批判（非检索） | 不需要 |
| ASReview / prismAId | 数千条摘要的 PRISMA 主动学习筛选 | 筛选环节 |
| `pdf2md` skill / MinerU / docling / marker | PDF → Markdown（喂给 LLM 读全文） | 全文解析：轻量本地转换用独立 `pdf2md` skill；复杂版式用 `pdf2md` 的 MinerU 后端 / docling / marker；arXiv 论文先试 HTML 版并用 `litsearch.py html2md`（见 `references/preprints.md`） |
| PaperQA2 | 对一批 PDF 做带引证的问答 | 全文问答 |
| `paper-search-mcp` / `arxiv-mcp-server` | 想在 Claude/Cursor 里以 MCP 方式查文献 | MCP 接入 |
| `scholarly` / `pyalex` | 需要 Python 库直连 Google Scholar / OpenAlex | 本 skill 已内置 OpenAlex，GS 不建议 |

> 本 skill 定位是"大批量、可复现、带落盘与去重的多通道管线"；格式排版、引文校验、论文精读不在其范围内。

