# mk2video

将 Markdown 讲稿转化为 MP4 视频的 AI skill。

## 依赖

- [hyperframes](https://github.com/hyperframeshq/hyperframes)（渲染引擎）
- edge-tts（中文 TTS）
- ffmpeg

## 安装

```bash
bash install.sh
```

将 mk2video skill 注册到 `~/.claude/skills/` 或 `~/.codex/skills/`。

## 使用

在 Claude Code 或 Codex CLI 中输入触发词：

> 把讲稿做成视频 / 生成视频 / mk2video

AI 会引导你完成：hyperframes 检查 → 确认工作目录 → TTS 生成 → 动画合成 → MP4 渲染。

## 结构

```
mk2video/
├── SKILL.md              # skill 主入口（SOP）
├── install.sh            # 注册 skill 到 AI 工具
├── scripts/
│   └── duration_check.py # 验证音画同步精度
└── references/
    ├── pipeline.md        # 流水线架构详情
    ├── chinese_tts.md     # 中文 TTS 指南
    └── hyperframes_cli.md # HyperFrames CLI 用法
```
