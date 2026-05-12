# 依赖关系
task1

# 任务名称
实现 `mk2video` skill 核心：Markdown 解析 + TTS 全量生成

# 任务目标
编写 `.rick/skills/mk2video/SKILL.md`，指导 Claude Code 完成"首次生成"流水线的前两步：
1. 将 Markdown 讲稿解析为段落列表（每段包含旁白文字 + 动画描述）
2. 为每段旁白调用 `npx hyperframes tts` 生成音频，获得实际时长

skill 遵循 HyperFrames skills 风格（SKILL.md frontmatter + 分节 Markdown）。

# 关键结果
1. 完成 `.rick/skills/mk2video/SKILL.md`，frontmatter 包含 `name`、`description` 字段
2. skill 定义 Markdown 解析规范：以一级标题为场景分隔，二级标题为段落标题，正文为旁白文字，`> ` blockquote 为动画描述（可选，无则由 Claude Code 自动推断）
3. skill 给出 TTS 调用模板：`npx hyperframes tts "<旁白文字>" --voice zf_xiaobei --lang zh --output audio/s<N>.wav`，每段一个文件，命名规则 `s1.wav`、`s2.wav` 等
4. skill 说明如何从 TTS 命令输出或用 `duration_check.py` 获取每段实际时长（durationSeconds）
5. skill 包含完整的"首次生成"工作流步骤说明（共 5 步，此 task 覆盖步骤 1-2）

# 测试方法
1. 用一份 3 段落的示例 Markdown 讲稿，按 skill 指导完成解析，验证输出的段落列表格式是否正确
2. 对第一段旁白运行 TTS 命令，验证生成 `audio/s1.wav` 且时长合理
3. 阅读 skill 文档，确认步骤说明无歧义、任何人按文档操作可复现
