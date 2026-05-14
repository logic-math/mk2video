## task3: 编写 install.sh 安装脚本

**分析过程 (Analysis)**:
- 确认 `skills/mk2video/` 目录已存在（task1/task2 完成）
- 检测逻辑：`which claude 2>/dev/null` + `[ -d ~/.claude ]`，二者满足其一即视为已安装
- 幂等策略：检查 symlink 是否已存在且 `readlink` 值等于 SKILL_DIR，是则打印"已安装"跳过，否则先 `rm` 再 `ln -s`

**实现步骤 (Implementation)**:
1. 写入 `skills/mk2video/install.sh`（bash，set -euo pipefail）
2. 检测 Claude Code（`which claude` 或 `~/.claude` 目录存在）
3. 检测 Codex CLI（`which codex` 或 `~/.codex` 目录存在）
4. 两者均未检测到时打印 ✗ 并 exit 1
5. 对每个检测到的平台调用 `install_symlink`，幂等创建 `~/.claude/skills/mk2video` symlink
6. `chmod +x` 赋予可执行权限

**遇到的问题 (Issues)**:
- 无

**验证结果 (Verification)**:
- 测试命令：`ls -la skills/mk2video/install.sh && bash -n skills/mk2video/install.sh && HOME=/tmp/test_claude_install bash skills/mk2video/install.sh && ls -la /tmp/test_claude_install/.claude/skills/mk2video && HOME=/tmp/test_claude_install bash skills/mk2video/install.sh && bash skills/mk2video/install.sh`
- 测试输出：
  ```
  -rwxr-xr-x  install.sh  (含 x 权限)
  syntax OK
  ✓ 已创建 symlink: /tmp/test_claude_install/.claude/skills/mk2video -> .../skills/mk2video
  lrwxr-xr-x  /tmp/test_claude_install/.claude/skills/mk2video => .../skills/mk2video
  ✓ /tmp/test_claude_install/.claude/skills/mk2video 已安装，跳过  (幂等)
  ✓ 已创建 symlink: /Users/sunquan/.claude/skills/mk2video -> .../skills/mk2video  (真实环境)
  ```
- 结论：✅ 通过

## task2: 编写双平台兼容的 SKILL.md 主索引

**分析过程 (Analysis)**:
- 阅读了 `.rick/skills/mk2video_workflow.md` 的完整内容（首次生成5步、局部修改4步、工具依赖、关键约束）
- 确认 `skills/mk2video/SKILL.md` 为 task1 创建的占位文件，需要填充完整内容
- 兼容策略：使用 Claude Code 完整 frontmatter（name/version/description/allowed-tools），Codex 读取时只取 name/description，忽略未知字段

**实现步骤 (Implementation)**:
1. 写入 `skills/mk2video/SKILL.md`：完整 YAML frontmatter + 概述（含3处 references/ 引用）+ 首次生成流程（5步）+ 局部修改流程（4步）+ 工具依赖表格（含 scripts/duration_check.py）+ 关键约束
2. 将 `.rick/skills/mk2video_workflow.md` 内容替换为一行重定向说明

**遇到的问题 (Issues)**:
- 无

**验证结果 (Verification)**:
- 测试命令：`head -10 skills/mk2video/SKILL.md && grep -c "references/" skills/mk2video/SKILL.md && grep "scripts/duration_check.py" skills/mk2video/SKILL.md && grep -c "##" skills/mk2video/SKILL.md && cat .rick/skills/mk2video_workflow.md`
- 测试输出：
  ```
  frontmatter 完整（name/version/description/allowed-tools）
  references/ 引用次数：5（≥3）
  scripts/duration_check.py 出现3次
  ## 标题数：6（≥4）
  .rick/skills/mk2video_workflow.md 包含重定向说明
  ```
- 结论：✅ 通过

## task1: 搭建 skills/mk2video/ 目录骨架

**分析过程 (Analysis)**:
- 确认 `.rick/tools/duration_check.py` 和 `.rick/wiki/` 下三个 wiki 文件均存在
- 目标是创建 `skills/mk2video/` 目录骨架并复制文件，原文件保持不动
- 使用 `cp` 复制而非移动，满足兼容现有引用的约束

**实现步骤 (Implementation)**:
1. `mkdir -p skills/mk2video/scripts skills/mk2video/references` 创建目录结构
2. 复制 `.rick/tools/duration_check.py` → `skills/mk2video/scripts/duration_check.py`
3. 复制 `.rick/wiki/mk2video_pipeline.md` → `skills/mk2video/references/pipeline.md`
4. 复制 `.rick/wiki/hyperframes_cli_usage.md` → `skills/mk2video/references/hyperframes_cli.md`
5. 复制 `.rick/wiki/chinese_tts_guide.md` → `skills/mk2video/references/chinese_tts.md`
6. 创建 `skills/mk2video/SKILL.md` 占位文件

**遇到的问题 (Issues)**:
- 无

**验证结果 (Verification)**:
- 测试命令：`ls -la skills/mk2video/ && diff .rick/tools/duration_check.py skills/mk2video/scripts/duration_check.py && diff .rick/wiki/mk2video_pipeline.md skills/mk2video/references/pipeline.md && ls .rick/tools/duration_check.py .rick/wiki/mk2video_pipeline.md`
- 测试输出：
  ```
  drwxr-xr-x  SKILL.md, references/, scripts/
  diff exits 0 (files identical)
  .rick/tools/duration_check.py  .rick/wiki/mk2video_pipeline.md
  ```
- 结论：✅ 通过
