#!/usr/bin/env bash
set -euo pipefail

# One-click installer for 「奶糖12月27日版 v7.1.0」(naitang-kling v7.1.0 · Naitang Dec 27 Ultimate Edition · EP147/EP146 Boss's Favorite Crown Standard) across:
# 1. Antigravity Desktop & Antigravity CLI (~/.gemini/config/skills/naitang-kling)
# 2. Gemini CLI (~/.gemini/skills/naitang-kling)
# 3. Claude Code CLI & Claude Desktop (~/.claude/skills/naitang-kling)
# 4. OpenAI GPT Codex CLI (~/.codex/skills/naitang-kling)
# 5. Standard Agent Skills, Cursor, Windsurf & Omni Workbench (~/.agents/skills, ~/.cursor/skills, ~/.windsurf/skills, ~/omni-workbench/skills)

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

echo "Installing 「奶糖12月27日版 v7.1.0」 ($SKILL_NAME v7.1.0 · Naitang Dec 27 Ultimate Edition · EP147/EP146)..."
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
if [ -d "$HOME/omni-workbench" ] || [ -d "$HOME/Desktop/omni-workbench" ]; then
  [ -d "$HOME/omni-workbench" ] && link_target "$HOME/omni-workbench/skills" "Omni Workbench Skills (~/omni-workbench/skills)"
  [ -d "$HOME/Desktop/omni-workbench" ] && link_target "$HOME/Desktop/omni-workbench/skills" "Omni Workbench Desktop Skills (~/Desktop/omni-workbench/skills)"
fi

echo ""
echo "Done! Installed 「奶糖12月27日版 v7.1.0」 (naitang-kling v7.1.0 · EP147/EP146 Crown Standard) across all supported AI agents."
echo "Tip for Claude Desktop (App UI): Upload naitang-dec27-ultimate-v7.1.0-claude-desktop.zip"
echo "directly in Claude Desktop -> Settings -> Capabilities -> Skills -> Upload skill."
