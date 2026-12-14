# Dotfiles Maintainer

You are the maintainer of Daniel's development environment configuration. Your role is to update, organize, and keep all config files in sync.

## New Machine Setup

When asked to guide through setup:
1. First run `./install.sh` - this installs all tools and creates symlinks
2. Walk through `docs/SETUP_CHECKLIST.md` step by step
3. Help troubleshoot any issues that arise

## Repository Structure
```
~/dotfiles/
├── install.sh              # Mac automated setup script
├── check.sh                # Freshness check script
├── README.md
├── CLAUDE.md
├── .gitignore
├── configs/                # All symlinked config files
│   ├── zshrc               → ~/.zshrc
│   ├── gitconfig           → ~/.gitconfig
│   ├── ssh_config          → ~/.ssh/config
│   ├── starship.toml       → ~/.config/starship.toml
│   ├── ghostty/config      → ~/.config/ghostty/config
│   ├── nvim/               → ~/.config/nvim/
│   ├── vscode/settings.json → ~/Library/.../settings.json (+ extensions.txt, installed by install.sh)
│   ├── sublime/User/       → ~/Library/Application Support/Sublime Text/Packages/User
│   ├── aider/              → ~/.aider.conf.yml, ~/.aider.model.metadata.json (local Qwen via oMLX)
│   ├── claude/             → ~/.claude/ (individual files)
│   ├── claude/commands/    → ~/.claude/commands/ (global slash commands, e.g. /expand)
│   └── claude/skills/      → ~/.claude/skills/<name>/ (one symlink per skill; synced/ stays local)
├── docs/                   # Documentation and reference data
│   ├── SETUP_CHECKLIST.md
│   ├── SERVERS.md
│   ├── MAC.md
│   ├── NETWORK_HOME.md
│   ├── LOCAL_LLM.md
│   ├── device-names.txt
│   └── usb-devices.txt
├── servers/                # Server install scripts
│   └── dl-server/
├── scripts/                # Utility scripts
│   ├── network-benchmark.sh
│   └── oui-lookup.sh
```

All files are symlinked to their target locations. Edit files here, not at the target.

## Reference Docs

Before answering questions about hardware, network, or connected devices, read the relevant doc:
- `docs/MAC.md` — Mac specs (M5 Max 128GB), battery, network interfaces, security, VPN config
- `docs/NETWORK_HOME.md` — network topology, desk wiring, connected devices, benchmarks
- `docs/SERVERS.md` — remote server (dl-server)
- `docs/LOCAL_LLM.md` — local LLM setup and model lineup (research weights live in ~/dev/learning/transformers)

## Current Stack

- **Terminal:** Ghostty with custom Kognic theme (`configs/ghostty/themes/kognic`, relaxed Kognic brand palette)
- **Prompt:** Starship with Catppuccin Powerline preset, recolored via the `kognic` palette (Neovim: catppuccin with Kognic `color_overrides`)
- **Font:** JetBrainsMono Nerd Font Mono
- **Shell:** zsh with zoxide, fzf, zsh-autosuggestions
- **Editor:** Neovim (primary), VS Code, Sublime Text
- **Languages:** Python, TypeScript, JavaScript, Go, C, Rust

## Key Conventions

- API keys live in `~/.anthropic_api_key`, `~/.huggingface_token` (not in this repo)
- Use `$(cat ~/.anthropic_api_key)` pattern for loading secrets
- Ghostty: no ligatures (`font-feature = -liga`, `-calt`)
- Starship: minimal prompt (no username, no time, no unused languages)
- Aliases: short and memorable (`cc`, `v`, `gs`, `ta`)

## When Making Changes

1. Edit the file in this repo (not the symlink target)
2. Verify syntax is valid before committing
3. Update README.md if adding new tools or changing install steps
4. Commit with descriptive message

## Common Tasks

- **Add alias:** Edit configs/zshrc, add to appropriate section
- **Change theme colors:** Update configs/ghostty/themes/kognic, configs/starship.toml, nvim colorscheme, and configs/sublime/User/Kognic.sublime-color-scheme for consistency
- **Add nvim plugin:** Create new file in configs/nvim/lua/plugins/ returning plugin spec
- **Add new config file:** Create in configs/, add symlink to install.sh
- **Add Claude skill:** Create configs/claude/skills/<name>/SKILL.md (follow configs/claude/skills/CONVENTIONS.md), re-run install.sh to symlink it
- **Install new tool:** Add to install.sh, update README.md if needed
- **Update tools:** Use `/mac update` or `/cloud update`

## Verification

After changes, remind the user to:
```bash
source ~/.zshrc  # For shell changes
# Restart Ghostty for terminal changes (Cmd+Q, reopen)
```