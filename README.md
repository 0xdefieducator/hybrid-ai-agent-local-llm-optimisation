# Hybrid AI Agent & Local LLM Optimisation

Hybrid AI agent with a locally hosted open-source model and [OpenRouter](https://openrouter.ai/), persistent memory, sandboxed tools and Telegram access.

I built a [Hermes-based](https://hermesagent.com/) agent stack with scripted switching between OpenRouter and locally hosted **Ornith-9B**, [GBrain](https://github.com/garrytan/gbrain) retrieval from an automatically synced [Obsidian](https://obsidian.md/) vault, Docker-isolated tool execution and Telegram access. On a **24 GB M4 Pro**, I tuned Ornith-9B inference with **llama.cpp and Metal**. Eight-bit key/value (KV) caching halved cache memory per token relative to 16-bit caching and supported a **128K-token default**, twice Hermes' 64K-token minimum.

![Illustrative animation of a Telegram conversation routed through Hermes as its model changes from local Ornith-9B to OpenRouter](assets/hybrid-agent-demo.gif)
*Example shows endresult with script based switching between local model and openrouter cloud models and remote phone access via telegram.*

## **💻 Tech Stack**

- **Hermes Agent** for the agent and tool workflow.
- **llama.cpp, Apple Metal and Ornith-9B GGUF** for local inference, with **OpenRouter** for cloud inference.
- **GBrain, MCP, PostgreSQL 16, pgvector and Obsidian** for searchable, persistent memory.
- **Docker and OrbStack** for isolated tool execution.
- **Telegram** for phone access to the agent.
- **Bash and macOS launchd** for model switching and scheduled memory imports.



## What I built

| Component | What it does |
| --- | --- |
| [Local model launcher](scripts/serve-local.sh) | Serves the GGUF model through llama.cpp on the Mac's Metal GPU. |
| [Local](scripts/use-local.sh) and [cloud](scripts/use-cloud.sh) switches | Point the same Hermes agent at either the local server or OpenRouter. |
| [Memory sync](scripts/gbrain-sync.sh) | Imports vault notes into GBrain on a launchd schedule. |
| [Database example](examples/compose.yaml) | Runs PostgreSQL 16 with pgvector for GBrain memory. |

```mermaid
flowchart LR
    U[Terminal or Telegram] --> H[Hermes agent]
    H --> M{Model selection}
    M --> L["Local open-source model"]
    L --> O[Ornith-9B]
    L -.-> LO[Other compatible GGUF models]
    M --> C["Cloud models<br/>OpenRouter"]
    C -.-> F[Claude Fable 5.2]
    C -.-> A[GPT-6.3 Astra]
    C -.-> DS[DeepSeek V4.1 Flash 1214]
    H --> G[GBrain via MCP]
    V[Obsidian vault] --> S[Scheduled import]
    S --> P[PostgreSQL + pgvector]
    P --> G
    H --> D[Docker tool sandbox]
    D --> W[Mounted workspace]
```

Ornith-9B is the local model used in this build. The other boxes show selectable options, including [Claude Fable 5.2](https://openrouter.ai/anthropic/claude-fable-5.2), [GPT-6.3 Astra](https://openrouter.ai/openai/gpt-6.3-astra) and [DeepSeek V4.1 Flash 1214](https://openrouter.ai/deepseek/deepseek-v4.1-flash-1214) or any of the other 800+ models available on OpenRouter. The cloud switch accepts a model slug, while local model choices depend on available hardware.

Hermes supplies the agent and tool loop. My work was integrating its model, memory, sandbox and messaging layers, then tuning and troubleshooting the deployment. Model calls and the MCP connection run on the host. Hermes runs shell and file tools in a Docker container with explicitly mounted directories.

## Step-by-step Setup

This walkthrough describes the arrangement I built on an Apple Silicon Mac. Install [Hermes](https://hermesagent.com/), [GBrain](https://github.com/garrytan/gbrain), [Obsidian](https://obsidian.md/), a Docker runtime such as [OrbStack](https://orbstack.dev/) and the build tools for [llama.cpp](https://github.com/ggml-org/llama.cpp) first. Keep API keys, the Telegram bot token and the vault outside this repository.

**1. Choose a model that fits your computer.** Browse [Hugging Face models](https://huggingface.co/models) and check the model's memory requirements, license, context length and GGUF availability against your hardware. I used [Ornith-9B Q6_K](https://huggingface.co/ornith-ai/Ornith-1.0-9B-GGUF) on a 24 GB M4 Pro. Other machines may need a smaller model or a different quantization. Build llama.cpp with Metal and download your chosen GGUF to a local `models/` directory. Point the example launcher at that file with `HERMES_MODEL_PATH`.

**2. Create the tool workspace and memory store.** Create a directory for files the agent may edit and a separate Obsidian vault for its notes. Start the database with a password stored in your local environment. The Compose example only publishes PostgreSQL on your own computer.

```bash
mkdir -p "$HOME/hermes/workspace" "$HOME/hermes/ai-vault"
read -rs GBRAIN_POSTGRES_PASSWORD
export GBRAIN_POSTGRES_PASSWORD
docker compose -f examples/compose.yaml up -d
```

Initialize GBrain against PostgreSQL, then import the vault. Use [GBrain's database setup guidance](https://github.com/garrytan/gbrain/blob/master/docs/ENGINES.md) if your installed version uses different flags. The connection string contains the password, so keep it out of shell history and Git. Add GBrain to Hermes as an MCP server using its installed executable path.

```bash
gbrain init --non-interactive --url "postgresql://gbrain:${GBRAIN_POSTGRES_PASSWORD}@127.0.0.1:5432/gbrain"
gbrain import "$HOME/hermes/ai-vault" --no-embed
hermes mcp add gbrain --command "$(command -v gbrain)" --args serve
```

**3. Limit the agent's file access.** Configure Hermes' Docker tool backend with an explicit workspace mount. Check the resulting configuration before using the agent. The model server and MCP connection run on the host, while shell and file tools run in the container.

```bash
hermes config set terminal.backend docker
hermes config set terminal.cwd /workspace
hermes config set terminal.docker_volumes "[\"$HOME/hermes/workspace:/workspace\"]"
hermes config show
```

**4. Start the local model.** Build llama.cpp from source and set `LLAMA_SERVER_BIN` to its `llama-server` executable. Set `HERMES_MODEL_PATH` to the GGUF you downloaded. In one terminal start the model. In another, select it for Hermes.

```bash
export LLAMA_SERVER_BIN="$HOME/hermes/llama.cpp/build/bin/llama-server"
export HERMES_MODEL_PATH="$HOME/hermes/models/ornith-1.0-9b-Q6_K.gguf"
./scripts/serve-local.sh
```

```bash
./scripts/use-local.sh
curl http://127.0.0.1:8080/health
```

**5. Switch to OpenRouter when needed.** Put your OpenRouter key in Hermes' local credential store. Choose an available OpenRouter model and set its slug before running the switch script. The same Hermes tools and memory remain configured.

```bash
export HERMES_CLOUD_MODEL="your-provider/your-model"
./scripts/use-cloud.sh
```

**6. Keep memory current and connect Telegram.** Copy [the launchd example](examples/gbrain-sync.plist.example) to `~/Library/LaunchAgents/com.example.gbrain-sync.plist`. Replace `/ABSOLUTE/PATH/TO` with this repository's absolute path, then load the job. The sync script uses `~/hermes/ai-vault` by default.

```bash
launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/com.example.gbrain-sync.plist"
hermes gateway setup
hermes gateway install
hermes gateway start
```

During `hermes gateway setup`, provide your Telegram bot token and allowlist only the accounts you want to use. Send a test message from an allowed account, switch models and send another. The Mac must remain awake for the gateway to respond.

The repository contains integration scripts and examples. The upstream Hermes, llama.cpp and GBrain source trees, model weights, credentials and private notes are external. This portfolio copy has been checked against my local setup, but has not been run on a fresh installation.

## What I learned from this project

### Local inference trade-offs

I built llama.cpp from source and served a Q6 GGUF of Ornith-9B on Metal. The launcher uses flash attention, GPU offload, one parallel slot and `q8_0` for both key and value caches. In my tests, 16-bit caching used about **128 KB per token** and 8-bit caching about **64 KB per token**. With the Mac's default GPU memory limit, the 8-bit configuration supported a 128K-token server context without an operating-system change.

| KV cache | Prompt processing at 16K context | Cache per token | Outcome |
| --- | ---: | ---: | --- |
| 16-bit keys / 16-bit values | 257.8 tokens/s | 128 KB | Less context available in memory |
| 8-bit keys / 8-bit values | 241.7 tokens/s | 64 KB | Selected for the 128K default |
| 8-bit keys / 4-bit values | 37.5 tokens/s | About 50 KB | Rejected after a large speed regression |

These figures come from the local development benchmarks on this M4 Pro. A separate baseline `llama-bench` run measured approximately 316 prompt tokens/s and 27 generated tokens/s with the Q6 model. The 128K setting was also verified through a Hermes request to the local server. Results will vary with model, runtime, context depth and hardware.

### Keeping memory available with Telegram

I connected GBrain to a separate Obsidian vault through the Model Context Protocol (MCP). A launchd job imports vault changes every five minutes. Adding a long-running Telegram gateway exposed a concurrency problem. The gateway kept a GBrain connection open, which blocked updates to the original single-writer PGLite index. I moved the index to local PostgreSQL with pgvector and verified that imports worked while the gateway remained connected.

Telegram lets me reach the agent from my phone while the Mac is awake. The tool sandbox limits the directories made available to the agent. Credentials, model files, private notes and Telegram identifiers are excluded from this repository.
