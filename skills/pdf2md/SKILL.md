---
name: pdf2md
description: "Convert PDF documents into Markdown for LLM reading, citation preparation, and full-text analysis. Provides two backends: a local, dependency-light extractor with page markers and conservative heading detection, and MinerU cloud parsing (v4 API) for scanned/image-only PDFs, complex layouts, formulas and tables. Use when a PDF must be read as Markdown or its text layer needs to be inspected."
compatibility: "Python 3.8+; local backend requires PyMuPDF (pymupdf); MinerU backend needs only the standard library plus a valid MINERU_API_KEY."
---

# pdf2md：PDF → Markdown

把 PDF 转成可追溯的 Markdown。两条路径，按需要选：

| 后端 | 脚本 | 网络 | 适用 |
|---|---|---|---|
| 本地抽取 | `scripts/pdf2md.py` | 不联网 | 已有文本层的论文正文；要求页码溯源、离线可跑 |
| MinerU 云端 | `scripts/mineru_convert.py` | 调用 MinerU API | 扫描件 / 图片型 PDF、双栏、公式与表格密集、复杂版式 |

## 何时用

- 需要把 PDF 全文喂给模型读、做引文准备或全文检索；
- 需要判断某篇 PDF 到底有没有文本层（跑本地后端，看警告）；
- 版式复杂、本地抽不出可用结构时，升级到 MinerU。

**不适用**：`.docx`（用 `docx-review` skill）、HTML 版论文（先试 `litsearch.py html2md`）、需要可编辑公式的场景（应取 TeX/HTML 源）。

## 本地后端

```bash
# 基本用法（脚本路径相对仓库根）
python Extras/SyncConfig/skills/pdf2md/scripts/pdf2md.py input.pdf --out output.md

# 只转换指定页；页码从 1 开始
python Extras/SyncConfig/skills/pdf2md/scripts/pdf2md.py input.pdf --out output.md --pages "1-8,12"

# 不插入页码溯源标记
python Extras/SyncConfig/skills/pdf2md/scripts/pdf2md.py input.pdf --out output.md --no-page-markers

# 关闭标题推断，只保留正文段落
python Extras/SyncConfig/skills/pdf2md/scripts/pdf2md.py input.pdf --out output.md --heading-mode off
```

输出默认带 `<!-- page: N -->` 标记，便于把结论回查原 PDF。质量边界与人工复核清单见 `references/quality.md`。

## MinerU 后端

### 配置密钥

Token 在 <https://mineru.net/apiManage/token> 申请。脚本按 **显式参数 → 环境变量 → `.env`** 的顺序读取：

- 环境变量：`MINERU_API_KEY`（也接受 `MINERU_TOKEN`）；
- `.env`：脚本会从**当前工作目录向上**、再从**脚本所在目录向上**逐级查找 `.env`，键名大小写不敏感（`MINERU_API_KEY`、`MinerU_API_KEY` 均可）。

仓库根 `.env` 已配置 `MinerU_API_KEY`，因此在仓库内直接运行即可：

```dotenv
# <仓库根>/.env
MINERU_API_KEY=xxxxxxxx
```

> [!warning] 密钥不要入库
> `.env` 含明文密钥，必须保持在版本控制之外。仓库根 `.gitignore` 默认只跟踪 `*.md`，`.env` 已被忽略；**不要**把 token 写进 `SKILL.md`、`references/`、脚本源码或命令行历史。

### 用法

```bash
S="Extras/SyncConfig/skills/pdf2md/scripts/mineru_convert.py"

# 本地 PDF
python "$S" input.pdf --out output.md

# 扫描件需要开 OCR
python "$S" scan.pdf --out output.md --ocr

# 只解析部分页
python "$S" input.pdf --out output.md --pages "1-10,12"

# 远程 URL（MinerU 自己去下载）
python "$S" https://example.com/paper.pdf --out output.md

# 换模型 / 语言 / 关公式识别
python "$S" input.pdf --out output.md --model pipeline --language en --no-formula

# 同时保留原始结果包
python "$S" input.pdf --out output.md --keep-zip result.zip

# 不解图片（只要正文）
python "$S" input.pdf --out output.md --no-images

# 图片解到别的子目录
python "$S" input.pdf --out output.md --images-dir assets

# 网络不通时的离线兜底：先在浏览器/其它能访问的网络下把结果 zip 下来，再本地转
python "$S" result.zip --out output.md --from-zip
```

**产物布局**：

```
output.md          ← Markdown 正文（公式为 LaTeX，表格为 HTML）
images/            ← 从结果 zip 解出的图片，与 output.md 同级
```

MinerU 的 Markdown 用 `![](images/xxx.jpg)` 引用图片，脚本会自动把图片解到 `--out` 所在目录的 `images/` 子目录（可用 `--images-dir` 改名、`--no-images` 关闭），**否则图片链接全是断的**。

默认 `--model vlm`（官方推荐）、`--language ch`、公式与表格识别开启。可选：`pipeline`（经典流水线）、`MinerU-HTML`（HTML 源）。

> [!tip] `--from-zip` 是干什么的
> MinerU 的**提交与轮询**走 `mineru.net`（一般可达），但**结果下载**走另一个 CDN 主机（见「已知坑」）。当下载被网络掐断时，可以：用 `--keep-zip` 之外的方式拿到 zip 地址 → 在能访问该主机的环境（浏览器、另一台机器）下载 `full_zip_url` → 再用 `--from-zip` 完全离线转成 Markdown。

> [!tip]- 代理技巧：只有“下载结果”那一步可能需要代理
> MinerU 的三个主机分工不同，**只有结果下载的那个会被网络掐断**：
>
> | 环节 | 主机 | 实测可达性 |
> |---|---|---|
> | 提交任务 / 轮询 | `mineru.net` | 直连即可 |
> | 上传本地 PDF | `mineru.oss-cn-shanghai.aliyuncs.com`（阿里云 OSS，带签名） | 直连即可 |
> | **下载结果 zip** | `cdn-mineru.openxlab.org.cn` | **可能需要代理** |
>
> 症状：前两步都正常，轮询到 `state: done`，然后下载报 TLS 错误（`[Errno 0] Error`）。诊断：
> ```bash
> openssl s_client -connect cdn-mineru.openxlab.org.cn:443 -servername cdn-mineru.openxlab.org.cn
> # 出现 "SSL handshake has read 0 bytes" = 服务器收到 ClientHello 就断
> ```
> 解法（两条任选）：
> 1. **让代理软件对这个域名走代理节点**。关键在于分流规则——`openxlab.org.cn` 是国内域名，默认会被判为 **DIRECT**，所以“开着代理”没用，必须显式加规则，例如 Clash：
> ```yaml
> rules:
>   - DOMAIN-SUFFIX,openxlab.org.cn,PROXY
> ```
> （或临时切全局/TUN 模式）。加完后直连即可成功。
> 2. **走 HTTP 代理端口**：设 `HTTPS_PROXY=http://127.0.0.1:<端口>`（脚本用标准库 `urllib`，会自动读取该变量）。注意 CDN 根路径返回 `403 Forbidden` 属正常，实际要下载的是带签名的 zip 路径。
>
> 都不行时的**离线兜底**：在能访问该主机的环境（浏览器、另一台机器）下载 `full_zip_url`，再 `python mineru_convert.py result.zip --out out.md --from-zip` 本地转换（不联网、不需 token）。

### 调用流程与限制

脚本内部按官方 API 的异步流程走（详见 `references/mineru-api.md`）：

1. `POST /api/v4/file-urls/batch` 申请上传地址 → `PUT` 上传文件（**不设 Content-Type**），或 `POST /api/v4/extract/task` 直接提交 URL；
2. 轮询 `GET /api/v4/extract-results/batch/{batch_id}` 或 `GET /api/v4/extract/task/{task_id}`；
3. `state=done` 后下载 `full_zip_url`，从 zip 里取 Markdown。

硬限制（超出即失败，不要靠重试解决）：

| 项 | 限制 |
|---|---|
| 单文件大小 | ≤ 200 MB |
| 单文档页数 | ≤ 200 页（Agent 轻量接口 ≤ 20 页、≤ 10 MB） |
| 批量 | ≤ 50 个文件/次（上传方式）、≤ 200 个（URL 方式） |
| 上传地址有效期 | 24 小时 |
| 每日配额 | 按账号计，高优先级约 2000 页/天 |

失败时脚本会打印服务端的 `err_msg`（例如页数超限、token 无效 `A0202`、token 过期 `A0211`）；**不要编造解析结果**，失败就如实报告。

### 已知坑

- **`.env` 里的行尾注释**：写成 `MINERU_API_KEY=sk-71xxxx # @2026-01-01` 时，注释若被当成密钥的一部分，服务端会回 `A0211 user token expired`（文案是“过期”，实际是“认不出”）。脚本按 dotenv 惯例已自动剥离未加引号值的行尾注释；**排查时先确认实际送出的 token 长度**。
- **上传不能带 `Content-Type`**：OSS 签名 URL 的签名不包含它，多一个头就 403。脚本用 `http.client` 精确控制请求头，只发 `Content-Length`。
- **上传与下载走的是另外两个主机**：
  - 上传 → `mineru.oss-cn-shanghai.aliyuncs.com`（阿里云 OSS，带签名参数）；
  - 下载结果 → `cdn-mineru.openxlab.org.cn/pdf/<日期>/<uuid>.zip`。
  
  `mineru.net` 本身（提交、轮询）通常可达。
- **下载主机的 TLS 可能被掐断**：服务器接到 ClientHello 就断（带不带 SNI 都一样，`openssl s_client` 显示 “SSL handshake has read 0 bytes”）。因为 `openxlab.org.cn` 是国内域名，代理软件的分流规则默认会把它判为**直连**，所以“开着代理”不管用——必须显式加 `DOMAIN-SUFFIX,openxlab.org.cn,PROXY` 之类的规则，或用 `--from-zip` 离线转换。详见上方「代理技巧」。
- **配额**：每日高优先级约 2000 页；批量跑之前先估算页数。
- **页数超限是硬错**：> 200 页直接失败（`err_msg` 会提示改用标准 API），不要靠重试解决。

### 本地与 MinerU 怎么选

- 先跑本地后端：几秒出结果，能判断文本层质量；
- 出现大量「几乎没有可提取文本」警告、或表格/公式结构错乱 → 改用 MinerU；
- MinerU 结果同样需要抽查：专名、数字、公式、参考文献仍要回查原 PDF。

## 重要边界

- **扫描件 / 图片型 PDF**：本地后端几乎抽不到内容，必须开 `--ocr`（或用 MinerU）。
- **公式**：本地后端只做启发式识别，`$$...$$` 不代表公式已被正确重建；MinerU 的 LaTeX 结果仍需抽查。
- **表格与双栏**：本地后端无法可靠重建视觉结构。
- **页码**：MinerU 输出**不含** `<!-- page: N -->` 标记，需要页码溯源时优先用本地后端，或用 MinerU 结果里的 `content_list.json` 自行对齐。
- **不编造**：抽取为空时报告“无可提取文本”，不要依据标题或摘要补写正文。

## 相关文件

- `scripts/pdf2md.py`：本地抽取脚本（PyMuPDF，输出带页码标记）
- `scripts/mineru_convert.py`：MinerU 云端解析脚本（标准库实现，仅需 token；自动解出图片）
- `references/quality.md`：质量边界与人工复核清单
- `references/mineru-api.md`：MinerU API 速查（端点、参数、状态机、错误码）
- `tests/test_pdf2md.py`、`tests/test_mineru_convert.py`：离线回归测试
- `requirements.txt`：`pymupdf>=1.24`（仅本地后端需要）
