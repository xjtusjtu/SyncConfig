# MinerU API 速查

官方文档：<https://mineru.net/apiManage/docs>　Token 申请：<https://mineru.net/apiManage/token>

本文只记本 skill 用到的部分。MinerU 提供两套解析 API：

| | 精准解析 API（标准） | Agent 轻量解析 API |
|---|---|---|
| Base URL | `https://mineru.net/api/v4` | `https://mineru.net/api/v1/agent` |
| 是否要 Token | **要**（`Authorization: Bearer <token>`） | 不要（按 IP 限频） |
| 模型 | `pipeline` / `vlm` / `MinerU-HTML` | 固定轻量模型 |
| 单文件大小 | ≤ 200 MB | ≤ 10 MB |
| 页数 | ≤ 200 页 | ≤ 20 页 |
| 批量 | 支持 | 不支持 |
| 产物 | zip（内含 Markdown、JSON，可另存 docx/html/latex） | 仅 Markdown（CDN 链接） |

`scripts/mineru_convert.py` 走**标准 API**（有 token 才能用，且质量更好）。

## 三个主机与可达性

| 环节 | 主机 | 说明 |
|---|---|---|
| 提交任务 / 轮询状态 | `mineru.net` | 直连一般可达 |
| 上传本地文件 | `mineru.oss-cn-shanghai.aliyuncs.com`（阿里云 OSS，签名 URL） | 直连一般可达 |
| 下载结果 zip | `cdn-mineru.openxlab.org.cn/pdf/<日期>/<uuid>.zip` | **部分网络下 TLS 握手被掐断，需要代理** |

> [!warning] 结果下载可能被网络掐断
> 症状：提交、上传、轮询都正常，`state: done` 之后下载报 TLS 错误。
> 诊断：`openssl s_client -connect cdn-mineru.openxlab.org.cn:443 -servername cdn-mineru.openxlab.org.cn`，若输出 “SSL handshake has read 0 bytes” 即为此问题。
> 解决：让代理软件对该域名走代理节点——由于 `openxlab.org.cn` 是国内域名，默认分流规则会判为 **DIRECT**，必须显式加规则（如 Clash：`DOMAIN-SUFFIX,openxlab.org.cn,PROXY`）；或设 `HTTPS_PROXY`；或把 zip 拿到别处下载后本地转换。

## 鉴权

所有请求带：

```
Authorization: Bearer <token>
```

Token 在 API 管理页申请。常见错误码：

| 错误码 | 含义 |
|---|---|
| `A0202` | token 无效 |
| `A0211` | token 过期 |
| `-30003` | 页数超过接口上限，需改用标准 API |

## 提交任务

### 本地文件（先取上传地址）

```http
POST /api/v4/file-urls/batch
```

```json
{
  "files": [{"name": "demo.pdf", "data_id": "abcd"}],
  "model_version": "vlm"
}
```

响应 `data` 含 `batch_id` 与 `file_urls[]`。随后把文件 **PUT** 到 `file_urls[0]`：

- **不要设置 `Content-Type` 请求头**；
- 上传地址有效期 24 小时；
- 上传完成后**无需再调用提交接口**，系统自动扫描并提交任务。

### 远程 URL

```http
POST /api/v4/extract/task
```

```json
{
  "url": "https://example.com/paper.pdf",
  "model_version": "vlm",
  "is_ocr": false,
  "enable_formula": true,
  "enable_table": true,
  "language": "ch",
  "page_ranges": "1-10,12",
  "data_id": "optional",
  "extra_formats": ["docx", "html", "latex"],
  "no_cache": false,
  "cache_tolerance": 900
}
```

响应 `data.task_id`。批量 URL 用 `POST /api/v4/extract/task/batch`，body 形如 `{"files": [{"url": "...", "data_id": "..."}], "model_version": "vlm"}`，响应 `data.batch_id`。

### 公共参数

| 字段 | 默认 | 说明 |
|---|---|---|
| `model_version` | `pipeline` | `pipeline` / `vlm`（推荐）/ `MinerU-HTML` |
| `language` | `ch` | 影响 OCR 识别，仅对 PDF 有效 |
| `is_ocr` | `false` | 扫描件必须开 |
| `enable_formula` | `true` | 公式识别 |
| `enable_table` | `true` | 表格识别 |
| `page_ranges` | — | 如 `2,4-6`（字段名在标准 API 为 `page_ranges`，轻量 API 为 `page_range`） |
| `extra_formats` | — | 额外导出 `docx` / `html` / `latex` |
| `callback` / `seed` | — | 回调通知与签名 |

## 查询结果

```http
GET /api/v4/extract/task/{task_id}
GET /api/v4/extract-results/batch/{batch_id}
```

统一响应结构：

```json
{
  "code": 0,
  "data": {
    "task_id": "…",
    "state": "done",
    "full_zip_url": "https://cdn-mineru.openxlab.org.cn/pdf/….zip",
    "err_msg": ""
  },
  "msg": "ok",
  "trace_id": "…"
}
```

批量结果在 `data.extract_result[]`，每项含 `file_name` / `state` / `err_msg` / `full_zip_url`。

### 状态机

| 状态 | 含义 |
|---|---|
| `waiting-file` | 等待文件上传 |
| `uploading` | 上传中 |
| `pending` | 排队中 |
| `running` | 解析中（可读 `extract_progress.extracted_pages / total_pages`） |
| `converting` | 结果转换中 |
| `done` | 完成，`full_zip_url` 可下载 |
| `failed` | 失败，读 `err_msg` / `err_code` |

## 结果 zip

解压后通常包含：

| 文件 | 内容 |
|---|---|
| `*.md`（一般是 `full.md`） | Markdown 正文，公式为 LaTeX、图片为相对路径引用 |
| `content_list.json` | 分块结构化结果，含 `page_idx`、`type`（text/table/image）、`text`、`table_body`、`img_path` |
| `*_content_list.json` / `*_middle.json` | 版面中间结果 |
| `layout.json` / `model.json` | 版面与模型输出 |
| `images/` | 抽取出的图片 |

需要页码溯源时，用 `content_list.json` 里的 `page_idx` 对齐 Markdown 段落——这是本 skill 采用 MinerU 时**不自带页码标记**时的补救办法。

## 用量与配额

- 单账号每日高优先级解析配额约 2000 页；
- 单文件 ≤ 200 MB、≤ 200 页（轻量接口 ≤ 20 页 / ≤ 10 MB）；
- 批量上传 ≤ 50 个文件/次，批量 URL ≤ 200 个。

超额时接口直接报错，不会静默截断——脚本会把 `err_msg` 原样抛出。
