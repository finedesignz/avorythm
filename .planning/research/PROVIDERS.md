# Provider sign-in, audio and voice (checked 2026-12-31)

| Provider | Subscription sign-in in our own app | Audio / voice |
|---|---|---|
| Claude | Not for third-party apps to offer or route for users [1]. Our standard: our own seats leased from the token rotator, text only through the CLI | None through that route |
| Codex (ChatGPT) | "Sign in with ChatGPT" covers open-source, locally hosted apps; paid or hosted apps apply to OpenAI [2] | Only the Responses API is named; audio not mentioned |
| Grok | OAuth used by some third-party tools; xAI decides eligibility [3] | [3] says the same login covers speech and transcription. Custom voices: Bearer API key, API creation is Enterprise only, US only except Illinois [4] |
| Gemini | Third-party use of Gemini CLI OAuth violates its terms [5] | Gemini 4 Live Translate is offered through the Gemini Live API and reports the highest speaker similarity [6] |

## What this means (inference, not stated by any provider)
- Translation text can technically run on the Claude rotator. Anthropic's terms [1] do not permit serving other users this way, invitees included.
- Speech output in a matched voice needs a separate engine: (a) Gemini Live Translate with an API key, an exception to rule 22c; (b) a non-LLM voice-cloning service or self-hosted model; (c) preset voices chosen to sound close.
- Speech-to-text also needs an engine; the current code uses Groq Whisper with an API key.
- Not verified: the Grok login against xAI's own terms, and audio support behind the Codex login.

## Chrome Web Store
Since August 1, 2026 the Malicious and Prohibited Products policy bans extensions built to get around AI services' guardrails, usage limits or other protections [7]. Inference, not confirmed: subscription sign-in used outside a provider's terms could be read that way.

## Sources
1. https://code.claude.com/docs/en/legal-and-compliance
2. https://developers.openai.com/siwc/token-sharing-open-source and https://xenospectrum.com/en/chatgpt-sign-in-subscription-apps/
3. https://docs.openclaw.ai/providers/xai
4. https://docs.grok.com/developers/model-capabilities/audio/custom-voices
5. https://geminicli.com/docs/resources/faq/
6. https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/
7. https://developer.chrome.com/blog/cws-policy-updates-2026
