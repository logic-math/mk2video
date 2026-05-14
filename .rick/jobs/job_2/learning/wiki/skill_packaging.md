# Claude/Codex 双平台 Skill 包结构规范

## 概述

将 AI 工作流封装为可安装的 skill 包，使其能被 Claude Code 和 OpenAI Codex CLI 两套 AI 工具直接调用，无需手动引导。一次打包，两套工具均可识别。

## 工作原理

```mermaid
graph TD
    A[skills/my-skill/] --> B[SKILL.md - 主入口]
    A --> C[scripts/ - 工具脚本]
    A --> D[references/ - 参考文档]
    A --> E[install.sh - 安装脚本]

    E --> F{检测平台}
    F -->|claude 存在| G[symlink ~/.claude/skills/my-skill]
    F -->|codex 存在| H[symlink ~/.codex/skills/my-skill]
    F -->|均不存在| I[exit 1 提示安装]

    G --> J[Claude Code 可用 /my-skill]
    H --> K[Codex CLI 可用 /my-skill]
```

### SKILL.md frontmatter 兼容策略

Claude Code 格式（超集）：
```yaml
---
name: my-skill
version: "1.0.0"
description: <触发描述，面向 AI>
allowed-tools: Bash, Read, Write, Edit, Glob, Grep
---
```

Codex CLI 只读取 `name` 和 `description`，忽略未知字段（version/allowed-tools）。因此使用 Claude Code 完整 frontmatter 即可兼容两个平台，无需维护两份文件。

### 注册机制

- **Claude Code**: symlink `~/.claude/skills/<name>` → `<skill_dir>`
- **Codex CLI**: symlink `~/.codex/skills/<name>` → `<skill_dir>`
- symlink 而非 copy：源码单一，skill 目录内容变更无需重新安装

## 如何控制/使用

### 1. 创建 skill 包目录结构

```
skills/<name>/
├── SKILL.md              # 主入口，双平台兼容 frontmatter
├── install.sh            # 安装脚本（可执行权限）
├── scripts/              # Python 工具脚本
│   └── *.py
└── references/           # 参考文档
    └── *.md
```

### 2. 编写 SKILL.md

使用 Claude Code 完整 frontmatter（超集策略）：

```markdown
---
name: <name>
version: "1.0.0"
description: <中文触发描述，包含触发词>
allowed-tools: Bash, Read, Write, Edit, Glob, Grep
---

## 适用场景
...

## 执行步骤
1. 步骤一
2. 步骤二
```

### 3. 编写 install.sh

```bash
#!/usr/bin/env bash
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="<name>"

has_claude=false
if which claude 2>/dev/null >/dev/null || [ -d "$HOME/.claude" ]; then
  has_claude=true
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

if $has_claude; then
  install_symlink "$HOME/.claude"
fi
```

### 4. 安装

```bash
chmod +x skills/<name>/install.sh
bash skills/<name>/install.sh
```

## 示例

mk2video skill 包完整结构：

```
skills/mk2video/
├── SKILL.md              # 触发词：把讲稿做成视频、mk2video 等
├── install.sh            # 检测 claude/codex，创建 symlink
├── scripts/
│   └── duration_check.py # 验证音画同步精度
└── references/
    ├── pipeline.md        # 流水线架构详情
    ├── chinese_tts.md     # 中文 TTS 指南
    └── hyperframes_cli.md # HyperFrames CLI 用法
```

安装后，在 Claude Code 中直接输入"把讲稿做成视频"即可触发该 skill。
