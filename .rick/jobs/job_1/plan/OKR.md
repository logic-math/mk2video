# Job OKR: 实现 Markdown → MP4 视频自动化流水线 skill

## 目标 (Objective)
开发一套 Claude Code skill，让用户只需提供 Markdown 讲稿，即可全自动生成音画同步的专业 MP4 视频课程，修改成本控制在 10 分钟以内。

## 关键结果 (Key Results)
- KR1: skill 能将 Markdown 解析为旁白段落列表，并调用 HyperFrames TTS（声音 `zf_xiaobei`）生成每段音频文件
- KR2: `duration-check` Python CLI 工具能验证每段 HTML `data-duration` 与实际 TTS 音频时长偏差 ≤200ms
- KR3: skill 能驱动 Claude Code 生成包含 GSAP 动画的 HyperFrames HTML，并通过 `npx hyperframes render` 产出 MP4
- KR4: 支持局部修改迭代：用户指定问题段落后，只重新生成该段 HTML+GSAP，不重跑 TTS
