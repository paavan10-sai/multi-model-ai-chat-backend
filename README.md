# Week 02 – Multi-model AI Chat Backend

A Python command-line chat backend with explicit provider selection, normalized responses, isolated conversation histories, local credential validation, and asynchronous streaming tests.

## Requirements
- Python 3.10+
- `pip install -r requirements.txt`
- Optional: an OpenAI API key or Gemini API key for live provider calls.

## Run
```bash
python chat.py
```
Choose `mock`, `openai`, or `gemini`. In mock mode, enter a message and receive a deterministic response. Type `/exit` to quit.

For live calls, set `OPENAI_API_KEY` or `GEMINI_API_KEY` in your shell before running the chat. The application checks for credentials locally before attempting a provider request. Do not commit real keys or `.env` files.

## Tests
```bash
pytest -q
```
The automated suite uses mock data and does not require network access or paid API calls.

## Architecture and API-key boundary

```mermaid
flowchart LR
    U[CLI user] --> C[Client / chat.py]
    C --> S[Application server / provider adapter]
    S -->|Authenticated request| P[OpenAI or Gemini provider]
    K[(Server environment variable<br/>API key)] -. read by .-> S
    P --> S --> C --> U
```

**API key location:** the application/server environment (`OPENAI_API_KEY` or `GEMINI_API_KEY`). The CLI user interface does not contain or transmit a hard-coded key. In this local practical, `chat.py` and `provider.py` run in the same application process; the diagram separates their logical responsibilities.

## Normalized response
Providers return `NormalizedResult(text, provider, status)`, so the CLI does not need provider-specific response parsing.

## Test fixtures and expected UI behaviour
| Fixture / scenario | Expected UI response |
|---|---|
| Valid non-empty text | Display the normalized assistant text |
| Empty user input | `Please enter a non-empty message.` |
| Empty provider text | Display `(No text response)` |
| Missing API key | Display a clear local/API configuration error before network access |
| Provider exception | Display a readable local/API error; continue or exit safely |
| Unknown provider | Reject the name and list supported providers |
| `/exit` | Display `Goodbye!` and return normally |
| Three stream chunks | Combine chunks into one text result |
| Interrupted stream | Raise a clear `Stream interrupted` error for the caller to handle |

## Evaluation results
See `evaluation.csv`. Results are populated from the automated test execution in this project; re-run `pytest -q` after changes and update the file if behaviour changes.

## Key observations
1. API credentials should be validated before creating a network request; missing credentials are a local configuration failure, not a provider outage.
2. Explicit provider selection prevents typos from silently routing requests to an unintended model.
3. Each conversation owns its own message list, while streaming delivers partial chunks that may need to be handled if interrupted.

## Latest local test execution

```text
[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m                                                                [100%][0m
[32m[32m[1m9 passed[0m[32m in 0.11s[0m[0m
Spreadsheet runtime warmup failed during python startup
Traceback (most recent call last):
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/patches/warm_spreadsheet_runtime_on_startup.py", line 26, in warm_spreadsheet_runtime_on_startup
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 785, in warm_spreadsheet_runtime
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 718, in _warm_feature_flows
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 509, in _warm_drawing_and_image_flows
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/generated/interface/models.py", line 32861, in bring_to_front
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/rpc/remote.py", line 764, in __call__
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/rpc/client.py", line 175, in call
artifact_tool.rpc.client.RemoteError: Element ordering requires an owning element collection.
```
