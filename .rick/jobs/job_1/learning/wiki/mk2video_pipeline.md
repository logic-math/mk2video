# mk2video 完整流水线运行原理

## 概述

mk2video 是一条将 Markdown 讲稿自动转换为音画同步 MP4 视频的流水线。整个流程由 Claude Code 驱动，
分为五个串行步骤：解析 → TTS → HTML 创作 → 同步验证 → 渲染。局部修改场景下可跳过 TTS 只重跑后三步。

## 工作原理

```mermaid
graph TD
    A[Markdown 讲稿] --> B[Step 1: 解析段落列表]
    B --> C["segments[]: id, narration, animationHint, durationSeconds=null"]
    C --> D[Step 2: TTS 生成音频]
    D --> E["audio/s1.wav, s2.wav, ... + durationSeconds 填入"]
    E --> F[Step 3: 生成 HyperFrames HTML + GSAP]
    F --> G["video/index.html + composition.html"]
    G --> H[Step 4: duration-check 验证同步]
    H -->|exit 0| I[Step 5: hyperframes render]
    H -->|exit 1| F
    I --> J[output.mp4]

    K[用户指出某段动画有问题] --> L[局部修改: 只改该 section + GSAP]
    L --> H
```

### Step 1 — Markdown 解析规则

| 元素 | 含义 |
|---|---|
| `# H1` | 场景边界（context label，不产生 segment） |
| `## H2` | 段落边界，每个 H2 产生一个 segment |
| 正文 | narration（旁白文字） |
| `> blockquote` | animationHint（动画描述，可选） |

输出为 JSON 数组，id 从 `s1` 顺序递增。

### Step 2 — TTS 调用

```bash
npx hyperframes tts "<narration>" --voice zf_xiaobei --lang zh --output audio/sN.wav --json
```

`--json` 输出包含 `durationSeconds`，直接填入 segments 列表。lang zh 失败时依次尝试 `--lang cmn` 或省略。

### Step 3 — HTML 创作约束

- 每个 segment 对应一个 `<section data-segment-id="sN" data-start="..." data-duration="...">`
- `data-start` = 前序所有 segment `data-duration` 的累加值
- `data-duration` = 对应 TTS 的实际时长（来自 Step 2）
- GSAP timeline 必须 `paused: true`，同时注册 `window.__timelines["main"]` 和 `window.__hfGSAP`
- 维护两份文件：`video/index.html`（audio src 用 `../audio/`）和 `composition.html`（audio src 用 `audio/`）

### Step 4 — duration-check

```bash
python3 .rick/tools/duration_check.py --html composition.html --audio-dir audio/
```

- exit 0：全部 PASS（偏差 ≤ 200ms）→ 进入 Step 5
- exit 1：有 FAIL → 修正对应 `data-duration` 并重新计算后续段落的 `data-start`，再次运行

### Step 5 — 渲染

```bash
npx hyperframes render video/ --output output.mp4
```

传入的是**项目目录**（`video/`），而非单个 HTML 文件。

## 如何控制/使用

1. **触发首次生成**: 提供一个含 `##` 段落标题的 Markdown 文件，运行 mk2video skill 全流程
2. **控制动画质量**: 在 Markdown 中用 `>` blockquote 提供动画描述；或参考 `.rick/skills/mk2video/references/gsap-patterns.md` 选择模式
3. **控制局部修改**: 告诉 AI "第 N 段动画有问题"，AI 只修改该段 `<section>` 内容，保持 `data-duration` 不变
4. **验证同步**: 任何时候都可运行 `python3 .rick/tools/duration_check.py` 独立验证

## 示例

3 段落讲稿 → 生成 `audio/s1.wav` ~ `audio/s3.wav` → `video/index.html` 含 3 个 `<section>` →
duration-check PASS → `npx hyperframes render video/` → `output.mp4`。
