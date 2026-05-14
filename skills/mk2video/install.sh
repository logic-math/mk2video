#!/usr/bin/env bash
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="mk2video"

has_claude=false
has_codex=false

if which claude 2>/dev/null >/dev/null || [ -d "$HOME/.claude" ]; then
  has_claude=true
fi

if which codex 2>/dev/null >/dev/null || [ -d "$HOME/.codex" ]; then
  has_codex=true
fi

install_symlink() {
  local target_dir="$1"
  local link="$target_dir/skills/$SKILL_NAME"

  mkdir -p "$target_dir/skills"

  if [ -L "$link" ] && [ "$(readlink "$link")" = "$SKILL_DIR" ]; then
    echo "✓ $link 已安装，跳过"
    return 0
  fi

  [ -L "$link" ] && rm "$link"
  ln -s "$SKILL_DIR" "$link"
  echo "✓ 已创建 symlink: $link -> $SKILL_DIR"
}

if ! $has_claude && ! $has_codex; then
  echo "✗ 未检测到 Claude Code 或 Codex CLI，请先安装其中之一"
  exit 1
fi

if $has_claude; then
  install_symlink "$HOME/.claude"
else
  echo "  Claude Code 未检测到，跳过"
fi

if $has_codex; then
  install_symlink "$HOME/.codex"
else
  echo "  Codex CLI 未检测到，跳过"
fi
