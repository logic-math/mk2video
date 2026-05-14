#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$PROJECT_DIR/skills/mk2video"
SKILL_NAME="mk2video"

echo "=== mk2video 安装 ==="

# Step 1: 安装 hyperframes CLI
echo ""
echo "▶ Step 1: 安装 hyperframes CLI"
if which hyperframes 2>/dev/null >/dev/null; then
  echo "✓ hyperframes 已安装，跳过"
else
  echo "  正在构建 hyperframes..."
  cd "$PROJECT_DIR/hyperframes"
  npm install --silent
  npm run build --silent 2>/dev/null || true
  npm link --silent 2>/dev/null || sudo npm link --silent
  cd "$PROJECT_DIR"
  echo "✓ hyperframes 安装完成"
fi

# Step 2: 注册 mk2video skill
echo ""
echo "▶ Step 2: 注册 mk2video skill"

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

$has_claude && install_symlink "$HOME/.claude" || echo "  Claude Code 未检测到，跳过"
$has_codex  && install_symlink "$HOME/.codex"  || echo "  Codex CLI 未检测到，跳过"

echo ""
echo "=== 安装完成 ==="
