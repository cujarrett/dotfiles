# dotfiles

Personal shell/editor dotfiles for macOS.

## Files

- `.zshrc` - zsh config, oh-my-zsh plugins, prompt setup
- `.zprofile` - Homebrew shell environment init
- `.aliases` - shell aliases loaded by `.zshrc`
- `.vimrc` - Vim config
- `.gitconfig` - git config; `pull.rebase` + `rebase.autoStash` so a pull never stops on a dirty tree
- `.gitignore_global` - ignore rules applied to every repo, referenced by `.gitconfig`

## Dotfiles setup

Paste this into a terminal. Old files are kept as `.bak`.

```bash
git clone https://github.com/cujarrett/dotfiles.git ~/Developer/dotfiles
cd ~/Developer/dotfiles
for f in .zshrc .zprofile .aliases .vimrc .gitconfig .gitignore_global; do
  [ -f ~/$f ] && mv ~/$f ~/$f.bak
  cp $f ~/$f
done
```

## Terminal setup

Ghostty is the terminal app and Starship is the prompt. Their settings are in `terminal/`. Do the dotfiles setup first, because `.zshrc` starts the prompt.

1. Install [Homebrew](https://brew.sh).
2. Paste this into a terminal. An old Ghostty config is kept as `.bak`.

```bash
brew install starship
brew install --cask ghostty font-jetbrains-mono-nerd-font
mkdir -p ~/.config/ghostty
[ -f ~/.config/ghostty/config ] && mv ~/.config/ghostty/config ~/.config/ghostty/config.bak
echo "config-file = $HOME/Developer/dotfiles/terminal/ghostty.conf" > ~/.config/ghostty/config
```

3. Open Ghostty.

For VS Code in the same colors, install the [Between Stars](https://github.com/cujarrett/between-stars) theme.

## Cluster swap

[kubectx](https://github.com/ahmetb/kubectx) swaps clusters. `kubectx prod-a` points every open terminal at that cluster. `kubectx` alone lists them.

```bash
brew install kubectx
```

## VS Code setup

`vscode/` holds user keybindings and tasks. Cmd+H runs a task that hides VS Code. The Claude panel otherwise swallows Cmd+H. Old files are kept as `.bak`.

```bash
cd ~/Developer/dotfiles
D=~/Library/Application\ Support/Code/User
for f in keybindings.json tasks.json; do
  [ -f "$D/$f" ] && mv "$D/$f" "$D/$f.bak"
  cp vscode/$f "$D/$f"
done
```

The first Cmd+H asks to let VS Code control System Events. Allow it.

The prompt shows your git branch and kube cluster. This repo is public, so keep work cluster names out of `terminal/starship.toml`.

## Claude Code setup

`claude/` holds the global Claude Code instructions, settings and the token value script. The script adds `Token-Value`, `Model` and `Time-Spent` trailers to each commit, and [github-exporter](https://github.com/cujarrett/github-exporter#token-value) turns them into metrics. Token value is the tokens at API list prices, not what the subscription bills. Old files are kept as `.bak`.

```bash
cd ~/Developer/dotfiles
mkdir -p ~/.claude/scripts
for f in CLAUDE.md settings.json scripts/token-value.py; do
  [ -f ~/.claude/$f ] && mv ~/.claude/$f ~/.claude/$f.bak
  cp claude/$f ~/.claude/$f
done
```

`/go-check` lives in [homelab](https://github.com/cujarrett/homelab/blob/main/.claude/commands/go-check.md). This link makes it work in every repo.

```bash
mkdir -p ~/.claude/commands
ln -sf ~/Developer/homelab/.claude/commands/go-check.md ~/.claude/commands/go-check.md
```

## Updating dotfiles
Use the `justfile` to sync current machine versions:

```bash
# Update all dotfiles from home directory
just update-all

# Or update specific files
just update-aliases
just update-zshrc
just update-vimrc
just update-zprofile
just update-gitconfig
just update-vscode
just update-claude
```

These commands copy files locally but don't commit them - review the changes and commit manually when ready.

## Note

`.zshrc` sources `~/.secrets` if present. Keep secrets there and out of git.
