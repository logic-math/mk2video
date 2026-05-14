---
name: mk2video
version: "1.0.0"
description: 将 Markdown 讲稿转化为 MP4 视频。触发词：把讲稿做成视频、生成视频、合成视频、视频制作流水线、mk2video。支持首次生成（5步流程）和局部修改（4步流程）。
allowed-tools: Bash, Read, Write, Edit, Glob, Grep
---

## 概述

mk2video 将 Markdown 讲稿转化为带同步音频的 MP4 视频，使用 HyperFrames + GSAP 动画 + TTS 合成。

详细参考文档：
- 流水线架构：[references/pipeline.md](references/pipeline.md)
- 中文 TTS 指南：[references/chinese_tts.md](references/chinese_tts.md)
- HyperFrames CLI 用法：[references/hyperframes_cli.md](references/hyperframes_cli.md)

## 首次生成流程

1. **检查核心依赖**: 运行 `which hyperframes`，若未安装则告知用户并执行 `npm install -g @hyperframes/cli`，完成后继续

2. **确认工作目录**: 向用户提议一个工作目录（默认为讲稿同级目录下的同名文件夹，如 `slides/my-talk/`），等待用户确认后再执行后续任何步骤

3. **解析 Markdown**: 以 `##` 为段落边界，提取 `narration`（正文）和 `animationHint`（`>` blockquote），构建 segments 数组，id 从 `s1` 顺序递增

3. **生成 TTS 音频**: 串行执行，记录每段实际时长。优先使用 edge-tts（中文质量最优）：
   ```bash
   python3 -m edge_tts --voice zh-CN-YunyangNeural --text "<narration>" --write-media audio/sN.mp3
   ffmpeg -y -i audio/sN.mp3 -ar 24000 -ac 1 audio/sN.wav
   python3 -c "import wave; f=wave.open('audio/sN.wav'); print(f.getnframes()/f.getframerate())"
   ```
   英文备选：`npx hyperframes tts "<narration>" --voice af_heart --output audio/sN.wav --json`
   中文离线 fallback（kokoro）：见 [references/chinese_tts.md](references/chinese_tts.md)

5. **创建 HyperFrames 项目**: `npx hyperframes init video --non-interactive --skip-skills`

6. **创作 HTML + GSAP**: 在 `video/index.html` 中为每段生成 `<section data-segment-id="sN" data-start="..." data-duration="...">`，`data-start` = 前序时长累加，`data-duration` = TTS 实际时长；GSAP timeline 注册 `window.__timelines["main"]` 和 `window.__hfGSAP`；同步生成根目录 `composition.html`（audio src 改为 `audio/sN.wav`）

7. **验证同步并渲染**:
   ```bash
   python3 scripts/duration_check.py --html composition.html --audio-dir audio/
   # exit 1 时修正对应 data-duration 并重新计算后续 data-start，循环直至 exit 0
   npx hyperframes render video/ --output output.mp4
   ```

## 局部修改流程

1. **定位问题段落**: 将用户描述映射到 segment id（如"第 3 段" → `s3`），记录其当前 `data-duration`

2. **只修改该段内容**: 在 `video/index.html` 和 `composition.html` 中修改 `<section id="segment-sN">` 内部 HTML 和对应 GSAP tweens；**禁止修改 `data-duration` 和 `data-start`**，**禁止重新运行 TTS**

3. **验证同步**: `python3 scripts/duration_check.py --html composition.html --audio-dir audio/`，确认 exit 0

4. **重新渲染**: `npx hyperframes render video/ --output output.mp4`

## 工具依赖

| 工具 | 用途 |
|------|------|
| `scripts/duration_check.py` | 验证 HTML `data-duration` 与 WAV 文件实际时长偏差 ≤ 200ms |
| `npx hyperframes tts` | 生成 TTS 音频，`--json` 输出实际时长 |
| `npx hyperframes init` | 创建规范 HyperFrames 项目目录 |
| `npx hyperframes lint` | 静态检查 HTML 结构 |
| `npx hyperframes render` | 无头浏览器渲染 MP4 |

## 关键约束

- `lint` 和 `render` 传**目录**（`video/`），不传文件
- `--lang zh` 可能失败，优先省略 `--lang` 让 voice 前缀自动推断语言
- TTS 调用必须串行，不可并发
- 局部修改时 `data-duration` 和 `data-start` 永远不变
- 中文 TTS 优先使用 edge-tts（质量远优于 kokoro），详见 [references/chinese_tts.md](references/chinese_tts.md)
