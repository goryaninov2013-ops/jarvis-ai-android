# Jarvis AI: providers and free-tier policy

## Product rule: core integrations are free

The free version of Jarvis must include access to these core integrations:

- **GigaChat** — available in the free Jarvis tier. Authentication, eligibility, provider quotas, and any limits imposed by the GigaChat service still apply.
- **DeepSeek** — available in the free Jarvis tier. Users may need their own API key; provider-side quotas, credits, pricing, and terms still apply.
- **GitHub** — basic GitHub integration is available in the free Jarvis tier and is not gated by a Jarvis subscription. Available actions depend on the user's GitHub account, token scopes, repository permissions, and GitHub service limits.

A Jarvis subscription must not be required to use these three integrations. Paid Jarvis tiers may add optional providers, higher-capacity compute, advanced cloud workloads, or other expanded capabilities, but must not remove or paywall the free core integrations.

Do not describe third-party API usage as unlimited or guaranteed to be free. Clearly disclose provider-side costs, quotas, eligibility requirements, and credential requirements. Never silently route a request to a paid provider: paid-provider use must be explicitly enabled by the user, with costs made clear.

## Provider architecture

Jarvis uses a provider-neutral interface in `jarvis/ai_provider.py`.

Current implementation status on this branch:
- **DeepSeek**: adapter is present and is the current default provider.
- **OpenAI**: Chat Completions adapter is present; API usage is billed separately by OpenAI.
- **GigaChat**: required for the free tier; adapter and settings integration are pending.
- **GitHub**: required for the free tier as a separate integration, not an AI model provider; inspect and connect the repository integration independently of the AI provider selector.

The product requirement above is authoritative even where implementation is still pending. Do not mark an integration as implemented until its code, UI connection flow, and tests have been verified.

## Credentials and permissions

Credentials must be supplied at runtime and must never be embedded in source code, APKs, build configuration, tests, or logs. Prefer secure platform-backed storage where available. The current app stores settings in its private application data directory; this is app-private storage, not hardware-backed secret storage.

For GitHub, request only the minimum token permissions needed for the selected feature. Explain that GitHub actions are constrained by the user's own repository permissions. Consequential actions such as publishing releases, changing access, deleting resources, or merging into the protected main branch require explicit user approval.

## Free-tier behavior

- Keep basic local history, notes, file workflows, and core agent functionality available without a Jarvis subscription.
- Make provider connection state and provider-side quota or authentication errors clear to the user.
- Do not silently fall back from a free provider to a paid provider.
- If a free provider is unavailable or its quota is exhausted, explain the issue and let the user choose another available free provider or explicitly opt into a paid provider.

## Tests

Run on a development machine with Python:

```sh
python -m unittest discover -s tests -v
```

Provider tests should mock network calls and must not require real API keys. Add coverage for provider selection, missing credentials, provider quota/errors, and the rule that paid providers are never selected as a silent fallback.
