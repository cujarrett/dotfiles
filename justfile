#!/usr/bin/env just --justfile

# Copy all dotfiles from home directory to this repo
update-all:
    @echo "Updating all dotfiles..."
    just update-aliases
    just update-vimrc
    just update-zprofile
    just update-zshrc
    just update-gitconfig
    just update-vscode
    just update-claude

# Copy .aliases
update-aliases:
    cp ~/.aliases .aliases
    @echo "✓ .aliases updated"

# Copy .vimrc
update-vimrc:
    cp ~/.vimrc .vimrc
    @echo "✓ .vimrc updated"

# Copy .zprofile
update-zprofile:
    cp ~/.zprofile .zprofile
    @echo "✓ .zprofile updated"

# Copy .zshrc
update-zshrc:
    cp ~/.zshrc .zshrc
    @echo "✓ .zshrc updated"

# Copy .gitconfig and the global ignore file it points at
update-gitconfig:
    sed 's|excludesfile = /Users/matt-jarrett/.gitignore_global|excludesfile = ~/.gitignore_global|' ~/.gitconfig > .gitconfig
    cp ~/.gitignore_global .gitignore_global
    @echo "✓ .gitconfig updated"

# Copy VS Code keybindings and the task that Cmd+H runs
update-vscode:
    cp ~/Library/Application\ Support/Code/User/keybindings.json ~/Library/Application\ Support/Code/User/tasks.json vscode/
    @echo "✓ vscode updated"

# Copy Claude Code settings, instructions and token value script
# Fails on a secret, or on a word from ~/.dotfiles-deny (work words kept outside this public repo)
update-claude:
    mkdir -p claude/scripts
    cp ~/.claude/CLAUDE.md ~/.claude/settings.json claude/
    cp ~/.claude/scripts/token-value.py claude/scripts/
    gitleaks dir claude/ --no-banner --redact
    @if [ -f ~/.dotfiles-deny ] && grep -rniFf ~/.dotfiles-deny claude/; then echo "✗ work words found, edit ~/.claude first"; exit 1; fi
    @echo "✓ claude updated"
