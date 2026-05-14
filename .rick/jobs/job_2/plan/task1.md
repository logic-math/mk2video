# 依赖关系


# 任务名称
搭建 skills/mk2video/ 目录骨架

# 任务目标
在项目根目录创建 `skills/mk2video/` 目录，建立符合 Codex CLI 和 Claude Code 双平台规范的文件骨架。这是后续所有内容迁移和工具脚本的基础结构。

目标结构：
```
skills/mk2video/
├── SKILL.md              # 主入口（双平台兼容 frontmatter）
├── scripts/
│   └── duration_check.py # 从 .rick/tools/ 迁移
└── references/
    ├── pipeline.md        # 从 .rick/wiki/mk2video_pipeline.md 迁移
    ├── hyperframes_cli.md # 从 .rick/wiki/hyperframes_cli_usage.md 迁移
    └── chinese_tts.md     # 从 .rick/wiki/chinese_tts_guide.md 迁移
```

# 关键结果
1. 完成 `skills/mk2video/` 目录及所有子目录创建
2. 将 `.rick/tools/duration_check.py` 内容复制到 `skills/mk2video/scripts/duration_check.py`，保持文件内容不变
3. 将三个 wiki 文件内容分别复制到 `references/` 对应文件中，保持内容不变
4. `skills/mk2video/SKILL.md` 创建占位文件（内容在 task2 中填写）
5. 原 `.rick/tools/duration_check.py` 和 `.rick/wiki/*.md` 文件保持不动（不删除，兼容现有引用）

# 测试方法
1. 运行 `ls -la skills/mk2video/` 确认目录存在
2. 运行 `ls -la skills/mk2video/scripts/ skills/mk2video/references/` 确认子目录存在
3. 运行 `diff .rick/tools/duration_check.py skills/mk2video/scripts/duration_check.py` 确认内容一致（exit 0）
4. 运行 `diff .rick/wiki/mk2video_pipeline.md skills/mk2video/references/pipeline.md` 确认内容一致（exit 0）
5. 运行 `ls .rick/tools/duration_check.py .rick/wiki/mk2video_pipeline.md` 确认原文件未被删除
