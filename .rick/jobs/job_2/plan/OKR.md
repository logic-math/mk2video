# Job OKR: 将 mk2video 重构为 Claude/Codex 双兼容 skill 包

## 目标 (Objective)
将现有散落在 `.rick/` 下的 mk2video 工作流文档重组为独立的、可安装的 skill 目录，使其能被 Claude Code 和 OpenAI Codex CLI 两套 AI 工具直接调用，无需手动引导。

## 关键结果 (Key Results)
- KR1: 存在 `skills/mk2video/` 目录，包含标准 `SKILL.md`（双平台兼容格式）、`scripts/`、`references/` 子目录，结构符合 Codex `.codex/skills/<name>/` 规范和 Claude Code `~/.claude/skills/<name>/` 规范
- KR2: `skills/mk2video/install.sh` 可自动检测 claude/codex 安装状态，分别将 skill 注册到对应系统（claude: symlink 到 `~/.claude/skills/mk2video`，codex: symlink 到 `~/.codex/skills/mk2video`）
- KR3: 现有 `.rick/skills/mk2video_workflow.md` 内容完整迁移并升格，新 SKILL.md 作为主索引，引用 `references/` 下的 wiki 和 `scripts/` 下的工具
