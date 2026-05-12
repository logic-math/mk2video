# 依赖关系
task2

# 任务名称
实现 `mk2video` skill 核心：HTML+GSAP 生成 + 音画同步验证 + 渲染

# 任务目标
扩展 `.rick/skills/mk2video/SKILL.md`，补充"首次生成"流水线的后三步：
3. 根据段落列表和 TTS 实际时长，生成 HyperFrames HTML（每段动画 `data-duration` = 对应 TTS 时长）
4. 调用 `duration-check` 验证音画同步
5. 调用 `npx hyperframes render` 产出 MP4

Claude Code 负责根据动画描述（或从旁白内容推断）生成 GSAP 动画代码，每段动画时长严格等于对应音频时长。

# 关键结果
1. skill 给出 HTML 模板结构：每段为一个 `<section data-segment-id="sN" data-start="..." data-duration="...">`，包含旁白音频 `<audio>` 元素和动画内容
2. skill 说明 `data-start` 的计算方式：前序所有段落 `data-duration` 的累加值
3. skill 包含 GSAP 动画约束：`gsap.timeline({paused:true})` 注册为 `window.__hfGSAP`，总时长不超过 `data-duration`
4. skill 说明 `duration-check` 的调用方式：`python .rick/tools/duration_check.py --html index.html --audio-dir audio/`，并规定 FAIL 时 Claude Code 需调整对应段落的 `data-duration` 后重新验证
5. skill 包含 render 命令和产出路径说明

# 测试方法
1. 用 task2 产出的段落列表和音频，按 skill 指导生成完整 HTML，验证 `data-start` 累加计算无误
2. 运行 `python .rick/tools/duration_check.py` 验证全部段落 PASS（退出码 0）
3. 运行 `npx hyperframes lint` 无 error 级别报错
4. 运行 `npx hyperframes render` 成功产出 MP4 文件
