# 依赖关系
task1

# 任务名称
编写双平台兼容的 SKILL.md 主索引

# 任务目标
将 `.rick/skills/mk2video_workflow.md` 的内容升格为 `skills/mk2video/SKILL.md`，使其同时满足 Claude Code（`name/version/description/allowed-tools` frontmatter）和 Codex CLI（`name/description` frontmatter）的格式要求。SKILL.md 作为 skill 的主入口，引用 `references/` 下的详细文档。

Codex SKILL.md 格式（来自 openai/codex 官方示例）：
```yaml
---
name: <skill-name>
description: <trigger description for AI>
---
```

Claude Code SKILL.md 格式：
```yaml
---
name: <skill-name>
version: "1.0.0"
description: <trigger description>
allowed-tools: Bash, Read, Write, Edit, Glob, Grep
---
```

兼容策略：使用 Claude Code 完整 frontmatter（超集），Codex 读取时只取 name/description，忽略未知字段。

# 关键结果
1. `skills/mk2video/SKILL.md` 包含完整 YAML frontmatter：name=mk2video, version, description（中文触发描述）, allowed-tools
2. SKILL.md 正文包含完整的首次生成流程（5 步）和局部修改流程（4 步），内容从 `mk2video_workflow.md` 升格整合
3. SKILL.md 在适当位置用相对路径 `references/pipeline.md`、`references/chinese_tts.md`、`references/hyperframes_cli.md` 引用详细文档
4. SKILL.md 在工具依赖表格中引用 `scripts/duration_check.py`（相对路径）
5. 原 `.rick/skills/mk2video_workflow.md` 文件内容替换为一行指向新位置的重定向说明（不删除）

# 测试方法
1. 运行 `head -10 skills/mk2video/SKILL.md` 确认 YAML frontmatter 存在且包含 name/version/description/allowed-tools
2. 运行 `grep -c "references/" skills/mk2video/SKILL.md` 确认至少有 3 处对 references 的引用
3. 运行 `grep "scripts/duration_check.py" skills/mk2video/SKILL.md` 确认工具引用存在
4. 运行 `grep -c "##" skills/mk2video/SKILL.md` 确认至少有 4 个二级标题（首次生成/局部修改/工具依赖/关键约束）
5. 运行 `cat .rick/skills/mk2video_workflow.md` 确认文件仍存在且包含重定向说明
