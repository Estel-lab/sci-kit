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

# 3b. Keep plugin-only /sci-kit:<cmd> subcommands unshadowed (never link into ~/.agents/skills or ~/.gemini/config/skills)
for cmd in paper figure ole talk doc prior-art lint rebuttal review doctor; do
  for base in "$HOME/.agents/skills" "$HOME/.gemini/config/skills"; do
    if [[ -L "$base/$cmd" || -d "$base/$cmd" ]]; then
      rm -rf "$base/$cmd"
    fi
  done
done

# 4. Local CLI symlinks
mkdir -p "$HOME/.local/bin"
for cli in oa-prior-art lint-manuscript lint-talk-typ sync-metrics rev-diff word2pdf audit-docx-omml pan-docx audit-submission; do
  chmod +x "$REPO_ROOT/bin/$cli"
  ln -sfn "$REPO_ROOT/bin/$cli" "$HOME/.local/bin/$cli"
done

# 5. Wire repo pre-commit hook (doctor --repo-only + unittest)
if [[ -d "$REPO_ROOT/.githooks" && -d "$REPO_ROOT/.git" ]]; then
  chmod +x "$REPO_ROOT/.githooks/pre-commit"
  git -C "$REPO_ROOT" config core.hooksPath .githooks
fi

echo "Done! Mounted plugin ~/.gemini/config/plugins/sci-kit (5 core skills + 10 /sci-kit:<cmd> subcommands), linked 5 shared skills + 9 CLIs, and enabled .githooks."
