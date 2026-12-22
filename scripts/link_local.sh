#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "Linking sci-kit from: $REPO_ROOT"

# 1. Antigravity plugin mount
mkdir -p "$HOME/.gemini/config/plugins"
ln -sfn "$REPO_ROOT" "$HOME/.gemini/config/plugins/sci-kit"

# 2. Shared ~/.agents/skills symlinks (keeps Codex/Claude/Pi and existing script paths working)
mkdir -p "$HOME/.agents/skills"
for s in sci-kit physics-paper-craft paper-figure-style origin-ppt-ole research-talk-ppt; do
  ln -sfn "$REPO_ROOT/skills/$s" "$HOME/.agents/skills/$s"
done

# 3. Remove redundant ~/.gemini/config/skills entries now owned by plugins/sci-kit
for s in physics-paper-craft paper-figure-style origin-ppt-ole research-talk-ppt sci-kit; do
  if [[ -L "$HOME/.gemini/config/skills/$s" || -d "$HOME/.gemini/config/skills/$s" ]]; then
    rm -rf "$HOME/.gemini/config/skills/$s"
  fi
done

# 4. Local CLI symlinks
mkdir -p "$HOME/.local/bin"
chmod +x "$REPO_ROOT/bin/oa-prior-art" "$REPO_ROOT/bin/lint-manuscript"
ln -sfn "$REPO_ROOT/bin/oa-prior-art" "$HOME/.local/bin/oa-prior-art"
ln -sfn "$REPO_ROOT/bin/lint-manuscript" "$HOME/.local/bin/lint-manuscript"

# 5. Wire repo pre-commit hook (doctor --repo-only + unittest)
if [[ -d "$REPO_ROOT/.githooks" && -d "$REPO_ROOT/.git" ]]; then
  chmod +x "$REPO_ROOT/.githooks/pre-commit"
  git -C "$REPO_ROOT" config core.hooksPath .githooks
fi

echo "Done! Mounted plugin ~/.gemini/config/plugins/sci-kit, linked 5 skills + 2 CLIs, and enabled .githooks."
