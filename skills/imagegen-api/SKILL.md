---
name: imagegen-api
description: Use only when the user explicitly invokes $imagegen-api in Codex or /imagegen-api in Claude Code, or explicitly requests image generation or reference-image editing through a selected OpenAI-compatible relay. Do not use for ordinary requests handled by the built-in imagegen skill.
---

# Image API via requests or curl

Generate raster images or edit an existing reference through the selected relay. This skill uses a direct JSON `/images/generations` request only. Python `requests` is the default HTTP implementation; `--transport curl` uses curl for both the API request and result download. Both share the same Python credential/base-URL resolver and request preparation. The curl path needs Python and system curl, but not requests or the OpenAI SDK.

## Provider and model

- Preserve the exact model ID, including a provider prefix. Do not silently change model/provider or remove a prefix. Default is `gpt-image-2`; the current CPA was verified with explicit `god-default/gpt-image-2`.
- `image-model-catalog.json` is a seed list, not proof that every model supports this protocol. `--list-models` reads it locally; do not query `/models` automatically.
- With no `--image`: text-to-image JSON. With `--image`: relay-specific JSON **`image: [URL/dataURI, ...]` on the same generations endpoint**. This is not standard multipart `/images/edits`, not JSON `images` objects, and not universal OpenAI compatibility. For a different provider, establish support first.
- Current CPA reference edits succeeded with requests and curl. Actual upstream selection still needs CPA logs; a client model prefix is not server-side routing proof. See [CPA verification](references/cpa-verification.md) for evidence and limitations.

## Credentials (unchanged and shared)

Never print a key, paste it into a command, put it in process arguments, or persist it in repository/skill files. Read existing configuration without changing it.

API key precedence:
1. Explicit `--api-key-env`; if absent/empty, fail rather than trying another key.
2. `OPENAI_API_KEY`, then `OPENAI_IMAGE_API_KEY`.
3. `auth.json` fields `OPENAI_API_KEY`, then `OPENAI_IMAGE_API_KEY`: explicit `--auth-file` / `OPENAI_AUTH_FILE`, resolved Codex home, then `~/.codex/auth.json`. Both top-level and nested `auth` fields are supported.
4. Active provider `env_key` environment variable, then that field in auth.json.

Base URL precedence: `--base-url` → `--base-url-env` → `OPENAI_IMAGE_BASE_URL` → `OPENAI_BASE_URL` → active provider `base_url` in Codex config → `https://api.openai.com/v1`. For Claude Code the same Codex resolver applies; use `--codex-home`, `CODEX_HOME`, or `OPENAI_AUTH_FILE` if necessary. Curl receives authorization through config **stdin**, never its command arguments; result downloads do not receive the API bearer key.

## Run

Resolve this skill's installed directory, then run `scripts/image_api.py` from the user's project. If Conda is available, first inspect `conda env list` and the Python version, and prefer a suitable existing environment (e.g. `conda run -n py312 python ...`). Requests needs its package in that environment. An approved isolated alternative is `uv run --python 3.12 --with requests python ...`; no SDK is needed. Do not install dependencies implicitly.

PowerShell generation:

```powershell
$imageApi = "$HOME\.codex\skills\imagegen-api\scripts\image_api.py"
conda run -n py312 python $imageApi --transport requests `
  --model "god-default/gpt-image-2" `
  --prompt "Beijing travel editorial illustration of the Temple of Heaven, warm sunrise, no text or watermark." `
  --quality low --size 1024x1024 `
  --out "outputs/beijing.png"
```

Edit the previous result:

```powershell
conda run -n py312 python $imageApi --transport requests `
  --model "god-default/gpt-image-2" --image "outputs/beijing.png" `
  --prompt "Preserve the Temple of Heaven, stairs, railings and lantern layout. Change the sky to a starry night with a crescent moon." `
  --quality low --size 1024x1024 `
  --out "outputs/beijing-night.png"
```

Switch only `--transport requests` to `--transport curl` for the alternative HTTP implementation. For cross-platform curl examples, read [curl transport](references/curl.md).

## Options and boundaries

- `--image` is repeatable. Local PNG/JPEG/WebP bytes become data URIs; HTTP(S) URLs and valid image data URIs pass through. URL references are fetched by the provider, not this script. Never upload an image to an unrelated service just to obtain a URL. Multi-reference encoding is tested locally; current live verification used one local PNG.
- `--edit-mode generations-json` is optional for compatibility with previous successful commands; `--image` already selects that protocol.
- `--backend`, `--system-cli`, `--fallback-edit-mode`, multipart, `--image-field`, and `--mask` were removed. They fail before any request. This skill no longer wraps the system CLI or performs protocol/backend fallback.
- There are **no automatic retries**, including HTTP 429. `--max-retries 0` is a compatibility option; other values are rejected. Timeout/disconnect may happen after generation/billing; stop instead of resending. API POST redirects are not followed. Curl ignores user curlrc so it cannot enable hidden retries/redirects.
- `--dry-run` previews the endpoint/payload without credential access, image-byte reads, or network; reference data is summarized. Check the request shape before an unfamiliar configuration.
- `--out`, `--n`, format inference and output naming are retained. Do not overwrite an existing file without explicit user approval (`--force`). Preflight checks inputs/outputs before the API request.
- `--response-format url|b64_json` is optional; responses support either `data[].url` or `data[].b64_json`. Default PNG omits optional `output_format`. Size/quality and explicit format options are passed through, not guarantees; report actual output dimensions. Non-PNG formats and optional parameters are not all live-verified on the current CPA.
- HTTP 200 alone is not success: treat a top-level `error` as failure; require image entries, decoded/downloaded image bytes and image-container validation. Inspect the result before claiming it followed the reference. Edits may change non-target lighting/details; no mask or pixel-exact preservation guarantee.
- Do not modify system imagegen, CPA settings, persistent environment variables, or auth/config files to make a request work. This skill does not implement transparent-background output or the Responses API image tool.
