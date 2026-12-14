#!/usr/bin/env bash
set -euo pipefail

# One-click installer for 「奶糖可灵谷歌商业版 6.10.0」(naitang-kling v6.10.0) across:
# 1. Antigravity Desktop & Antigravity CLI (~/.gemini/config/skills/naitang-kling)
# 2. Gemini CLI (~/.gemini/skills/naitang-kling)
# 3. Claude Code CLI & Claude Desktop (~/.claude/skills/naitang-kling)
# 4. OpenAI GPT Codex CLI (~/.codex/skills/naitang-kling)
# 5. Standard Agent Skills, Cursor & Windsurf (~/.agents/skills, ~/.cursor/skills, ~/.windsurf/skills)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILL_NAME="naitang-kling"

if [ ! -f "$SKILL_SRC/SKILL.md" ]; then
  echo "Error: SKILL.md not found in $SKILL_SRC" >&2
  exit 1
fi

CANONICAL_DIR="$HOME/.gemini/config/skills/$SKILL_NAME"
mkdir -p "$HOME/.gemini/config/skills"

if [ "$SKILL_SRC" != "$CANONICAL_DIR" ]; then
  rm -rf "$CANONICAL_DIR"
  cp -R "$SKILL_SRC" "$CANONICAL_DIR"
  chmod +x "$CANONICAL_DIR/scripts/install.sh" 2>/dev/null || true
fi

link_target() {
  local parent_dir="$1"
  local label="$2"
  mkdir -p "$parent_dir"
  local dest="$parent_dir/$SKILL_NAME"
  rm -rf "$dest"
  ln -s "$CANONICAL_DIR" "$dest"
  echo "  [OK] $label -> $dest"
}

echo "Installing 「奶糖可灵谷歌商业版 6.10.0」 ($SKILL_NAME v6.10.0)..."
echo "  [OK] Antigravity Desktop & CLI -> $CANONICAL_DIR"
link_target "$HOME/.gemini/skills" "Gemini CLI (~/.gemini/skills)"
link_target "$HOME/.claude/skills" "Claude Code CLI & Claude Desktop (local)"
link_target "$HOME/.codex/skills" "OpenAI GPT Codex CLI (~/.codex/skills)"
link_target "$HOME/.agents/skills" "Standard Agent Skills (~/.agents/skills)"
if [ -d "$HOME/.cursor" ]; then
  link_target "$HOME/.cursor/skills" "Cursor Skills (~/.cursor/skills)"
fi
if [ -d "$HOME/.windsurf" ]; then
  link_target "$HOME/.windsurf/skills" "Windsurf Skills (~/.windsurf/skills)"
fi

echo ""
echo "Done! Installed naitang-kling v6.10.0 across all supported AI agents."
echo "Tip for Claude Desktop (App UI): Upload naitang-kling-commercial-v6.10.0-claude-desktop.zip"
echo "directly in Claude Desktop -> Settings -> Capabilities -> Skills -> Upload skill."
