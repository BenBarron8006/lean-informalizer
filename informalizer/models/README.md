# Model layer (spec)

Every model call in the project goes through this folder. No stage imports a vendor SDK directly.

## Interface

```python
from informalizer.models import complete_text

answer_text = complete_text(
    prompt_text="...",            # the full prompt, usually built from a file in prompts/
    model_name="claude-opus-5-5", # whatever the provider understands
    provider_name="anthropic",    # see providers below
    max_output_tokens=4000,
)
```

Provider and model can also come from environment variables (`INFORMALIZER_PROVIDER`, `INFORMALIZER_MODEL`)
or a config file, so the same pipeline runs on any model without code changes.

## Providers

- `anthropic`, `openai`, `gemini`: official HTTP APIs. API keys from environment variables only.
- `openai_compatible`: any server that speaks the OpenAI chat API (Ollama, vLLM, LM Studio, OpenRouter),
  with a base URL setting. This is how local models (for example on an 8 GB GPU) plug in.
- `manual`: writes the prompt to a file and waits for an answer file. This lets a person paste prompts into
  a chat app (Claude, ChatGPT) with no API key, which is how early prompt tuning is done.
- `fake`: returns a fixed answer. For tests.

## Requirements

- Every call is logged (provider, model, prompt file name, token counts if known, time) to a local log file
  that git ignores, so different models can be compared later.
- Retries with backoff on rate limits; clear error if an API key is missing.
- Vendor SDKs are optional dependencies; plain HTTP (standard library or `httpx`) is fine.
