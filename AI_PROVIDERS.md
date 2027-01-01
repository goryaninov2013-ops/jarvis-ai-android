# Jarvis AI providers

Jarvis has a provider-neutral chat interface in `jarvis/ai_provider.py`.

## Providers
- **DeepSeek** (default): existing DeepSeek Chat API adapter.
- **OpenAI**: OpenAI Chat Completions API adapter; default model is `gpt-4.1-mini`.

The app sends prompts and recent conversation messages to the selected provider. A network connection is required. API access and billing are separate for each provider; a ChatGPT subscription does not include API credits.

## Credential handling
Keys are supplied at runtime and are not embedded in source code or APK build configuration. The current app stores settings in its private application data directory. This is app-private storage, not hardware-backed secret storage; protect the device and do not share backups containing app data. Do not commit keys, logs containing keys, or request headers.

## Tests
Run on a development machine with Python:
```sh
python -m unittest discover -s tests -v
```

The tests mock provider calls and do not require API keys or network access.
