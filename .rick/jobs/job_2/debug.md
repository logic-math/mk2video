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
