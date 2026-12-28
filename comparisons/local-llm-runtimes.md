# Local LLM runtimes compared

**Question:** Which local LLM runtime should I use to run models on my own machine?

Ollama is the easiest way to pull and serve a model; llama.cpp is the underlying engine with the most control over quantisation; LM Studio is a desktop app for people who prefer a GUI; Jan and GPT4All bundle a chat interface with local model management; LocalAI exposes an OpenAI-compatible API for several modalities. All of them keep inference on your hardware.

**How these were chosen:** Tools listed under Artificial Intelligence → Local AI that run language models. Ordered from simplest to most manual.

| Tool | Licence | Pricing | Self-hosted | No signup | Offline | API | CLI | Last checked |
|---|---|---|---|---|---|---|---|---|
| [GPT4All](https://nomic.ai/gpt4all) | MIT | open\_source | unknown | yes | yes | unknown | yes | 2026-12-28 |
| [Jan](https://jan.ai) | — | open\_source | unknown | yes | yes | unknown | unknown | 2026-12-28 |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | MIT | open\_source | yes | yes | yes | yes | yes | 2026-12-28 |
| [LM Studio](https://lmstudio.ai) | — | free | unknown | yes | yes | unknown | unknown | 2026-12-28 |
| [LocalAI](https://localai.io) | MIT | open\_source | yes | unknown | unknown | yes | unknown | 2026-12-28 |
| [Ollama](https://ollama.com) | MIT | open\_source | yes | unknown | yes | yes | yes | 2026-12-28 |

**Limitations we know about each option:**

- **GPT4All** — No limitation documented in our sources.
- **Jan** — No limitation documented in our sources.
- **llama.cpp** — No limitation documented in our sources.
- **LM Studio** — The application is proprietary; the licence prohibits commercial use on company networks without permission.
- **LocalAI** — No limitation documented in our sources.
- **Ollama** — No limitation documented in our sources.

> Attributes come from the structured listing for each tool. `unknown` means we have not verified it, not that the answer is no. Each row links to a page with the sources for that listing.
