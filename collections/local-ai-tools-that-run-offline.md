# Local AI tools that run without a cloud account

**Question:** What can I run locally for chat, speech and images without sending data to a provider?

A local runtime plus a model is enough for most tasks: Ollama or llama.cpp for text, whisper.cpp or faster-whisper for transcription, ComfyUI or InvokeAI for images. All of these run on your own hardware; speed depends on your GPU, and the licence of each model is separate from the tool's licence.

**Selection criteria:** Listed under Artificial Intelligence → Local AI. Each entry records whether it works offline and whether processing stays on the local machine.

**Checked:** 2026-12-28 · 12 tools · pricing and licences were read from the sources linked on each tool page.

| Tool | What it does | Pricing | Licence | Self-hosted | No signup | Verified |
|---|---|---|---|---|---|---|
| [ComfyUI](https://comfy.org) | Node-based interface for image diffusion workflows that run locally and can be scripted through an API. | open\_source | GPL-3.0 | unknown | yes | maintainer_submitted 2026-12-28 |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Reimplementation of Whisper on CTranslate2 that transcribes faster with lower memory use. | open\_source | MIT | unknown | yes | maintainer_submitted 2026-12-28 |
| [GPT4All](https://nomic.ai/gpt4all) | Desktop app and Python SDK for running quantised models locally, with a built-in local document chat. | open\_source | MIT | unknown | yes | maintainer_submitted 2026-12-28 |
| [InvokeAI](https://invoke.com) | Local image generation studio with a unified canvas, model management and a web interface. | open\_source | Apache-2.0 | yes | yes | maintainer_submitted 2026-12-28 |
| [Jan](https://jan.ai) | Desktop chat application that runs local models offline and can connect to OpenAI-compatible endpoints. | open\_source | — | unknown | yes | maintainer_submitted 2026-12-28 |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | C/C++ inference library for running quantised LLMs on CPUs, GPUs and Apple silicon, with a server mode and CLI. | open\_source | MIT | yes | yes | verified 2026-12-28 |
| [LM Studio](https://lmstudio.ai) | Desktop application for downloading and running local models with a local OpenAI-compatible server. | free | — | unknown | yes | maintainer_submitted 2026-12-28 |
| [LocalAI](https://localai.io) | Drop-in OpenAI-compatible API server for local models covering text, images, audio and embeddings. | open\_source | MIT | yes | yes | maintainer_submitted 2026-12-28 |
| [Ollama](https://ollama.com) | Runs open-weight language models locally with one command, a local API and a model library. | open\_source | MIT | yes | yes | maintainer_submitted 2026-12-28 |
| [Stable Diffusion web UI](https://github.com/AUTOMATIC1111/stable-diffusion-webui) | Feature-rich browser interface for running Stable Diffusion models locally with extensions and an API. | open\_source | AGPL-3.0 | unknown | yes | maintainer_submitted 2026-12-28 |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | C/C++ port of Whisper for CPU and Apple silicon inference with no Python dependency. | open\_source | MIT | unknown | yes | maintainer_submitted 2026-12-28 |
| [Whisper](https://github.com/openai/whisper) | Speech recognition model and Python package that transcribes and translates audio locally. | open\_source | MIT | unknown | yes | maintainer_submitted 2026-12-28 |

> Pricing and limits change. The `Verified` column is the date a maintainer last confirmed the row; check the vendor page before you rely on it.
