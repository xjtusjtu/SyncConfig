# Current CPA verification and unsupported paths

Checked on **2026-10-12**, using the locally resolved CPA base URL/key, never a key pasted into chat. Results are specific to this deployment and routing; they do not define every provider's capabilities.

## Live results

| Request | Result |
|---|---|
| requests text generation, `gpt-image-2`, JSON `/images/generations` | Saved and inspected 1254 × 1254 PNG. |
| System CLI generation, OpenAI SDK 3.29.0 | No usable `b64_json` for the system CLI; failed. The captured diagnostic does not prove it was specifically a URL-only response. |
| System CLI local-reference edit | Provider error `Unsupported content type: application/json`; upstream cause unconfirmed. |
| Direct `/images/edits`, JSON `images: [{image_url: dataURI}]` | HTTP 200 with the same error; no image. Official JSON schema was not independently confirmed because documentation access failed. |
| Direct `/images/edits`, standard multipart local PNG, `gpt-image-2` | HTTP 200 with the same error; confirmed multipart request header. |
| Direct `/images/edits`, standard multipart local PNG, `god-default/gpt-image-2` | HTTP 200 with the same error; confirmed multipart request header. |
| requests `/images/generations`, JSON `image: [dataURI]`, `god-default/gpt-image-2` | Returned `data[].url`; downloaded/verified/inspected 1254 × 1254 PNG (2,296,269 bytes). |
| curl `/images/generations`, JSON `image: [dataURI]`, `god-default/gpt-image-2` | Saved/verified/inspected 1254 × 1254 PNG. |

A requested `1024x1024` size did not determine the actual returned size. In both successful reference edits, Temple of Heaven framing, steps, railings and four lantern positions were visibly retained; the sky changed to stars/crescent, while non-target lighting also changed. This supports reference use but not pixel-exact preservation.

## Interpretation

- Standard multipart may be valid client-side and still fail in a relay/upstream conversion. An error mentioning JSON does not prove the client sent JSON: the multipart probes recorded the actual multipart header. Error origin is not yet located in CPA logs/source for this deployment.
- Supplying `god-default/gpt-image-2` does not independently prove actual upstream selection. No direct call with an upstream-specific credential was made.
- CPA maintainers describe `chat` as disabling tool injection on non-image endpoints while retaining both image endpoints. Changing it to `false` is not an established fix here; no false-versus-chat A/B test was performed.
- This reduced skill retains only direct JSON generation/reference editing and requests/curl. System CLI, auto/fallback, multipart and masks were removed at the user's request. It does not fix or alter CPA's `/images/edits` implementation.
- Each live protocol probe had retries disabled. The reduced client has no automatic retry, even for 429. HTTP 200 `error`, missing images, timeouts, connection loss and saving failure must stop.

## Evidence location

In the user's Shorts project, diagnostic artifacts are in `temp/` (not bundled into the skill):

- `imagegen-system-backend/live-system-results.json`
- `imagegen-official-format/edits-json-report.json`, `edits-multipart-report.json`
- `god-default-edit-probe/multipart-report.json`, `generations-json-report.json`
- `god-default-edit-probe/generations-json.png`, `curl-generations-json.png`

For the full configuration/error investigation and issue links, use the user's CPA + imagegen configuration note. Keep historical unsuccessful experiments there rather than exposing dead execution branches in this skill.
