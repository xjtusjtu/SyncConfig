# Curl transport

Use the same Python entrypoint with `--transport curl`. It resolves the same URL/key as requests, then curl independently performs the API POST and result GET. Python is required for shared config/JSON/image preparation, but requests and the OpenAI SDK are not required. There is no shell-specific credential parser.

## Windows / PowerShell

```powershell
$imageApi = "$HOME\.codex\skills\imagegen-api\scripts\image_api.py"
conda run -n py312 python $imageApi --transport curl `
  --model "god-default/gpt-image-2" `
  --prompt "A Beijing travel illustration of the Temple of Heaven; no text or watermark." `
  --quality low --size 1024x1024 --out "outputs/beijing.png"

conda run -n py312 python $imageApi --transport curl `
  --model "god-default/gpt-image-2" --image "outputs/beijing.png" `
  --prompt "Preserve the building and framing; change the sky to stars and a crescent moon." `
  --quality low --size 1024x1024 --out "outputs/beijing-night.png"
```

## macOS / Linux

Use a suitable existing Python environment. These examples assume Python 3 and curl are on PATH:

```bash
IMAGE_API="$HOME/.codex/skills/imagegen-api/scripts/image_api.py"
python3 "$IMAGE_API" --transport curl \
  --model 'god-default/gpt-image-2' \
  --prompt 'A Beijing travel illustration; no text or watermark.' \
  --quality low --size 1024x1024 --out outputs/beijing.png

python3 "$IMAGE_API" --transport curl \
  --model 'god-default/gpt-image-2' --image outputs/beijing.png \
  --prompt 'Keep the composition; change the sky to stars and a crescent moon.' \
  --quality low --size 1024x1024 --out outputs/beijing-night.png
```

These model IDs are examples for the current CPA; preserve whatever exact ID your selected provider uses. Supply `--base-url` / `--api-key-env` for a different provider without placing its key in the command. Never assume another provider supports the same reference-image extension.

## What curl sends

- Both generation and editing: JSON `POST <base-url>/images/generations`, `Content-Type: application/json`.
- Editing adds singular `image`, an array of URL/data-URI strings. A local image is converted to a data URI by Python. No multipart, `/images/edits`, masks or automatic protocol fallback.
- API key in curl config stdin (`--config -`), not process arguments or the temporary UTF-8 request-body file. The temporary file is removed after success or failure.
- Curl starts with `--disable`, ignores user curlrc, does not retry, does not follow API POST redirects, and clears its default User-Agent. Image URL downloads may follow HTTP(S) redirects, without the API bearer credential.
- The same HTTP/application error checks, byte validation, naming and overwrite protection apply to both transports.

Add `--dry-run` to either command to preview without sending a request. The 2026-10-12 current-CPA **curl reference edit** was live-tested on Windows; macOS/Linux examples and curl text generation are supported by local fixture tests, not separate live-provider tests on those platforms.
