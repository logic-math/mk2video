# 依赖关系
task3

# 任务名称
实现 `mk2video` skill：局部修改迭代流程

# 任务目标
在 `.rick/skills/mk2video/SKILL.md` 中补充"局部修改"工作流：用户指出某段动画有问题后，Claude Code 只重新生成该段的 HTML+GSAP，不重跑 TTS，通过 `duration-check` 验证对齐后重新渲染。

同时补充 skill 的 `references/` 目录，提供 GSAP 动画常用模式参考（文字淡入、图表出现、代码高亮、图片缩放等），帮助 Claude Code 在首次生成和局部修改时产出更高质量的动画。

# 关键结果
1. skill 的"局部修改"章节清晰描述：识别问题段落 → 只修改对应 `<section>` 内容 → 不改 `data-duration`（已由 TTS 固定）→ 重新运行 `duration-check` → 重新 render
2. skill 明确约束：局部修改时禁止重新运行 TTS，`data-duration` 值保持不变
3. 完成 `.rick/skills/mk2video/references/gsap-patterns.md`，包含 5+ 个常用 GSAP 动画模式，每个附可直接复用的代码片段
4. skill 的 description frontmatter 准确描述触发场景（含首次生成和迭代修改两种）
5. `.rick/skills/mk2video/` 目录结构完整，可被 rick 框架识别和调用

# 测试方法
1. 模拟局部修改场景：修改 task3 产出 HTML 中某段的 GSAP 动画内容，保持 `data-duration` 不变，运行 `duration-check` 验证仍然 PASS
2. 阅读 `gsap-patterns.md`，抽取一个模式复制进测试 HTML，运行 `npx hyperframes lint` 验证无报错
3. 检查 `.rick/skills/mk2video/SKILL.md` frontmatter 格式与 HyperFrames 官方 skills 格式一致
