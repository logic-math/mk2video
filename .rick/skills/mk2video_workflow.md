# mk2video 工作流技能

## 适用场景

- 用户提供 Markdown 讲稿，要求生成 MP4 视频（首次生成）
- 用户指出某段视频动画有问题，要求修改后重新渲染（局部修改）

## 执行步骤

### 首次生成流程

1. **解析 Markdown**: 以 `##` 为段落边界，提取 `narration`（正文）和 `animationHint`（`>` blockquote），构建 segments 数组，id 从 `s1` 顺序递增
2. **生成 TTS 音频**:
   - **中文（推荐）**: 用 edge-tts，质量远优于 kokoro 中文 voice：
     ```bash
     python3 -m edge_tts --voice zh-CN-YunyangNeural --text "<narration>" --write-media audio/sN.mp3
     ffmpeg -y -i audio/sN.mp3 -ar 24000 -ac 1 audio/sN.wav
     python3 -c "import wave; f=wave.open('audio/sN.wav'); print(f.getnframes()/f.getframerate())"
     ```
   - **英文**: `npx hyperframes tts "<narration>" --voice af_heart --output audio/sN.wav --json`
   - **kokoro 中文（离线 fallback）**: 需先 patch `~/.cache/hyperframes/tts/synth-v2.py`（见 wiki/chinese_tts_guide.md），再用 `--voice zf_xiaobei`
   - 串行执行，记录每段实际时长
3. **创建 HyperFrames 项目**: 运行 `npx hyperframes init video --non-interactive --skip-skills`
4. **创作 HTML + GSAP**: 在 `video/index.html` 中为每段生成 `<section data-segment-id="sN" data-start="..." data-duration="...">`，`data-start` = 前序时长累加，`data-duration` = TTS 实际时长；GSAP timeline 注册 `window.__timelines["main"]` 和 `window.__hfGSAP`；同步生成根目录 `composition.html`（audio src 改为 `audio/sN.wav`）
5. **验证同步**: 调用 `tools/duration_check.py --html composition.html --audio-dir audio/`，exit 1 时修正对应 `data-duration` 并重新计算后续 `data-start`，循环直至 exit 0
6. **渲染**: `npx hyperframes render video/ --output output.mp4`

### 局部修改流程

1. **定位问题段落**: 将用户描述映射到 segment id（如"第 3 段" → `s3`），记录其当前 `data-duration`
2. **只修改该段内容**: 在 `video/index.html` 和 `composition.html` 中修改 `<section id="segment-sN">` 内部 HTML 和对应 GSAP tweens；**禁止修改 `data-duration` 和 `data-start`**，**禁止重新运行 TTS**
3. **验证同步**: 运行 `tools/duration_check.py`，确认 exit 0
4. **重新渲染**: `npx hyperframes render video/ --output output.mp4`

## 工具依赖

| 工具 | 用途 |
|------|------|
| `tools/duration_check.py` | 验证 HTML `data-duration` 与 WAV 文件实际时长偏差 ≤ 200ms |
| `npx hyperframes tts` | 生成 TTS 音频，`--json` 输出实际时长 |
| `npx hyperframes init` | 创建规范 HyperFrames 项目目录 |
| `npx hyperframes lint` | 静态检查 HTML 结构 |
| `npx hyperframes render` | 无头浏览器渲染 MP4 |

## 关键约束

- `lint` 和 `render` 传**目录**（`video/`），不传文件
- `--lang zh` 可能失败，优先省略 `--lang` 让 voice 前缀自动推断语言
- TTS 调用必须串行，不可并发
- 局部修改时 `data-duration` 和 `data-start` 永远不变

## 示例

```bash
# Step 2 — TTS（省略 lang，voice 前缀 zf_ 自动推断中文）
npx hyperframes tts "人工智能是让计算机模拟人类智能的技术。" \
  --voice zf_xiaobei --output audio/s1.wav --json

# Step 5 — 验证同步
python3 .rick/tools/duration_check.py --html composition.html --audio-dir audio/

# Step 6 — 渲染
npx hyperframes render video/ --output output.mp4
```
