# Local LLM Setup

MacBook Pro M5 Max, 128 GB unified memory, 614 GB/s. ~110 GB usable for weights plus KV cache.
`iogpu.wired_limit_mb` is at its default (≈96 GB GPU-wired); raise it with
`sudo sysctl iogpu.wired_limit_mb=115000` before loading anything over ~90 GB.

## Tools

| Tool | Role | Install |
|------|------|---------|
| LM Studio | Day-to-day inference UI + OpenAI-compatible server on :1234. MLX engine preferred (faster than GGUF on M5). | `/Applications`, CLI at `~/.lmstudio/bin/lms` |
| mlx-lm | Scripted inference and research on raw weights | pulled in per-script by `uv run` (inline deps) |
| **oMLX** | Default server since 2026-12-12. Menu-bar app, OpenAI-compatible on :8000, multi-token prediction. Serves `~/models`; per-model settings in `~/.omlx/model_settings.json` | `/Applications/oMLX.app` (official DMG: ships the Metal kernels precompiled; Homebrew needs full Xcode for them) |
| `hf` CLI | Download original checkpoints from Hugging Face | `uv tool install huggingface_hub` |
| MTPLX | Optional Apache-2.0 server that uses Qwen's multi-token-prediction head; 2–3× decode speed on dense Qwen 3.8 | https://github.com/youssofal/MTPLX |

Token for gated/rate-limited downloads: `~/.huggingface_token` (use `HF_TOKEN=$(cat ~/.huggingface_token)`).

## Models (lineup as of November 2026)

| Model | Where | Size | Role |
|-------|-------|------|------|
| **Qwen4-35B-A3B** oQ8e-mtp | oMLX (`~/models/Qwen4-35B-A3B-oQ8e-mtp`); LM Studio through a symlink (`qwen4-35b-a3b-oq8e-mtp`) | 62 GB | Daily driver from 2026-12-12. MoE, 3B active. About 49 tok/s with MTP (77% draft acceptance). Its tokenizer code needs `trust_remote_code`: checked identical to `Qwen/Qwen4-35B-A3B` on 2026-12-12. Not loadable in mlx-lm 0.32.2 (PR #2140) or llama.cpp yet |
| **Qwen3.8-27B** BF16 | `~/dev/learning/transformers/models/` | 55.6 GB | Research copy, unquantized. See "Research weights" below. |
| Qwen3.8-Flash-Next 125B-A6B | not installed | 112 GB MLX 4-bit / 102 GB GGUF IQ4_NL | Strongest open model that fits. LM Studio's llama.cpp runtime ≥2.31 loads the GGUF; its MLX engine cannot (Nov 2026). Fast path is MTPLX. License is Qwen Community 1.0: fine for local/internal use, commercial assistant products need a licence from Alibaba. |

Superseded, delete when convenient: gpt-oss-120b (Aug 2025, 63 GB), Qwen3-Coder-Next 80B-A3B (Feb 2026, 85 GB, no thinking mode, SWE-bench Pro 44.3), Qwen3.6-35B-A3B (Apr 2026, 38 GB). All three lose to Qwen3.8-27B on every coding and reasoning benchmark; their only edge was MoE decode speed inside LM Studio. The Qwen3.8-27B 8-bit MLX copy in LM Studio (`qwen3.8-27b-mlx`, 29.5 GB) was deleted on 2026-12-14; Qwen4 replaces it.

Why Qwen3.8-27B is tagged `qwen3_5` everywhere: Qwen 3.8 reuses the 3.5 hybrid architecture (3 Gated DeltaNet linear-attention layers then 1 full-attention layer, ×16; 64 layers, hidden 5120, 24 Q / 4 KV heads at dim 256, 248K vocab, 262K context). That is also why mlx-lm and LM Studio load it today while Flash-Next (new `qwen4_exp` arch) is not supported yet.

## Research weights: Qwen3.8-27B BF16

Lives in `~/dev/learning/transformers/` (own project, own CLAUDE.md), not here.
That CLAUDE.md is the guide: which repo to pull (`Qwen/Qwen3.8-27B`, the only unquantized copy),
the `hf download` command, `uv run scripts/verify_model.py` to check hashes against the Hub and run a
smoke inference, and how to load tensors with mlx-lm or safetensors. 55.6 GB BF16, ~54 GB resident.

## Memory budget

| Config | Resident | Headroom of ~110 GB |
|--------|----------|---------------------|
| Qwen4-35B-A3B oQ8e in oMLX or LM Studio | ~62 GB (weight size, not measured) | ~48 GB |
| Qwen3.8-27B BF16 in mlx-lm (research) | ~54 GB | ~56 GB |
| Both at once | ~116 GB | does not fit: unload one first. The same goes for loading Qwen4 in oMLX and LM Studio together |
| Flash-Next 4-bit MLX | ~50–65 GB resident (45 GB n-gram table is mmapped) | raise the wired limit first |

## Coding Agent: Aider

[Aider](https://aider.chat) — CLI coding assistant, best local-LLM support among offline agents.

- Diff edit format keeps the token burden low for a local model
- Auto git commits, auto lint/test, pure Python, Apache 2.0

```bash
uv tool install aider-install && aider-install

# Run against LM Studio (model must be loaded there)
export OPENAI_API_BASE=http://localhost:1234/v1
export OPENAI_API_KEY=dummy
aider --model openai/qwen4-35b-a3b-oq8e-mtp --edit-format diff
```

Shell alias (zshrc):
```bash
alias aid='OPENAI_API_BASE=http://localhost:1234/v1 OPENAI_API_KEY=dummy aider --model openai/qwen4-35b-a3b-oq8e-mtp --edit-format diff --no-show-model-warnings --map-tokens 2048'
```

Plain `aider` (oMLX on :8000, multi-token prediction on) is the faster path for the same model; see "Aider with Qwen4" below.

### Alternatives evaluated

| Tool | Verdict |
|------|---------|
| OpenCode (SST) | Polished Go TUI. Good runner-up; MTPLX publishes OpenCode benchmarks with Flash-Next. |
| Codex CLI (OpenAI) | Closest to Claude Code UX, but tuned for frontier models. |
| Trae Agent (ByteDance) | Strong SWE-bench, MIT. Worth revisiting. |
| Crush (Charm) | Beautiful TUI, newer. |
| Pi (badlogic) | Ultra-minimal. Good for scripting. |
| avante.nvim | Cursor-like sidebar in Neovim. Complement to Aider. |
| OpenHands, Goose | Poor with local models. |
| Amp (Sourcegraph) | Cloud-only. |

## LM Studio settings: Qwen4-35B-A3B oQ8e

LM Studio reads the oMLX copy through a symlink, so the weights are on disk once:

```bash
ln -s ~/models/Qwen4-35B-A3B-oQ8e-mtp ~/.lmstudio/models/mlx-community/Qwen4-35B-A3B-oQ8e-mtp
```

It lists in `lms ls` as `qwen4-35b-a3b-oq8e-mtp` (arch `qwen4_moe`). Loading it in LM Studio is untested as of 2026-12-14: the tokenizer needs `trust_remote_code`, and LM Studio may not use the multi-token-prediction head.

| Setting | Value |
|---------|-------|
| Context length | Native max 1048576; set what memory allows |
| GPU offload | Max |
| Sampling | temp 1.0, top-p 0.95, top-k 20 (shipped defaults in `generation_config.json`) |

## Evaluated November 2026

Previous evaluation April 2026 (Gemma 4 26B-A4B + Qwen 3.5 27B). Model landscape changes fast; re-evaluate quarterly.
Candidates not chosen this round: Ornith-1.5-122B (Qwen3.5-122B fine-tune, MIT, 70 GB MLX 4-bit, vendor-only
benchmarks that claim to beat Flash-Next — worth an A/B), Nemotron 3.5 Super-VL 120B-A12B (fits, scores below
the 27B), Muse-Glimmer-30B (dense Meta model, slightly below Qwen3.8-27B).

### Aider with Qwen4 (default since 2026-12-12)

`~/.aider.conf.yml` and `~/.aider.model.metadata.json` are symlinked from `configs/aider/`. With oMLX running, plain `aider` uses Qwen4 on :8000. To use LM Studio instead, pass `--model openai/qwen4-35b-a3b-oq8e-mtp --openai-api-base http://localhost:1234/v1`.
