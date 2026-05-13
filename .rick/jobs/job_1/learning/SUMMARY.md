APPROVED: true

# Job job_1 执行总结

## 执行概述

**项目目标**: 开发 mk2video skill，实现 Markdown → MP4 视频自动化流水线，修改成本控制在 10 分钟以内
**实际完成**: 4 个 task 全部 success，0 次重试，所有 KR 达成
**整体评价**: ⭐⭐⭐⭐⭐

## 关键成就

1. **duration-check CLI 工具**: 实现 `.rick/tools/duration_check.py`，支持 `.wav/.mp3/.ogg/.flac/.aac/.m4a`，偏差阈值 200ms，退出码语义明确，可被脚本集成
2. **完整 mk2video SKILL.md**: 涵盖 5 步首次生成流水线 + 局部修改工作流，TTS/HTML/GSAP/render 全链路有模板和约束说明
3. **GSAP 动画模式参考库**: 7 个常用模式（淡入/图表/代码/图片/列表/分栏/数字计数），带可直接复用的代码片段
4. **端到端验证通过**: duration-check PASS、hyperframes lint 0 errors、render 输出 output.mp4

## 问题与教训

### 问题1: `zf_xiaobei` 中文 TTS 输出乱码

**根本原因**: kokoro-onnx 的中文 voice (`zf_xiaobei`) 依赖 phonemizer → espeak 做 g2p，而 espeak 的普通话音素转换质量极差，输出几乎不可辨认
**解决方案（两层）**:
1. 修改 `~/.cache/hyperframes/tts/synth-v2.py`：检测 `lang=="zh"` 时改用 misaki (`pypinyin + jieba`) 做 g2p，将音素串以 `is_phonemes=True` 传入 kokoro，绕过 espeak
2. 最终改用 **edge-tts `zh-CN-YunyangNeural`**（微软神经网络 TTS）替代 kokoro 中文，质量远优于本地模型
**经验教训**: kokoro-onnx 中文 voice 必须搭配 misaki g2p 才可用；对音质要求高的中文场景，edge-tts 是无需 API key 的最优免费方案

### 问题2: `npx hyperframes lint/render` 接受目录而非文件

**根本原因**: HyperFrames CLI 以项目目录为单位操作，传入单个 HTML 文件路径会报 "Not a directory"
**解决方案**: 用 `npx hyperframes init video/` 创建规范项目目录；lint/render 统一传 `video/`；在项目根目录保留 `composition.html` 供 `duration_check.py` 使用
**经验教训**: 查阅 CLI --help 文档确认参数语义，避免假设文件/目录通用

### 问题3: lint 输出 "0 errors" 被误判为有错误

**根本原因**: 测试脚本用 `"error" in combined` 检测错误，而 lint 正常输出 `"◇  0 errors, 0 warnings"` 包含 "error" 子串
**解决方案**: 改用正则 `\berror\b` + 排除 `\b0 error` 匹配零错误正常输出行
**经验教训**: 日志关键词检测需使用词边界正则，不能用简单子串匹配

## 技术总结

### 关键技术决策

- **`soundfile` + `wave` 双层 fallback**: `get_audio_duration()` 优先用 `soundfile`（精度高），回退标准库 `wave`（零依赖），兼顾精度与可移植性
- **`composition.html` vs `video/index.html` 双文件**: 保持 `video/` 为 HyperFrames 规范项目目录（audio src 相对路径 `../audio/`），根目录 `composition.html` 供 `duration_check.py` 直接使用（audio src 为 `audio/`）
- **GSAP timeline paused 注册**: `gsap.timeline({paused:true})` 必须同时注册 `window.__timelines["main"]` 和 `window.__hfGSAP`，HyperFrames render 引擎依赖这两个 key

### 知识沉淀清单

- [x] wiki/mk2video_pipeline.md - mk2video 完整流水线运行原理
- [x] wiki/hyperframes_cli_usage.md - HyperFrames CLI 使用约束与常见陷阱
- [x] wiki/chinese_tts_guide.md - 中文 TTS 方案选型与 kokoro 修复方法（新增）
- [x] tools/duration_check.py - 已有（与 .rick/tools/ 同步）
- [x] skills/mk2video_workflow.md - mk2video 首次生成 + 局部修改 skill 摘要（已更新中文 TTS 方案）
