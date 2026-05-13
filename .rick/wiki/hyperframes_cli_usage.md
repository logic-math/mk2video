# HyperFrames CLI 使用约束与常见陷阱

## 概述

HyperFrames CLI（`npx hyperframes`）提供 `tts`、`init`、`lint`、`render` 等子命令，用于驱动
视频合成流水线。各子命令的参数语义与常见工具有若干差异，需要特别注意。

## 工作原理

```mermaid
graph LR
    A[npx hyperframes tts] -->|生成 .wav + --json 输出时长| B[audio/sN.wav]
    C[npx hyperframes init video/] -->|创建项目骨架| D["video/index.html, hyperframes.json, package.json"]
    E[npx hyperframes lint video/] -->|静态检查 HTML 结构| F[报告 errors/warnings]
    G[npx hyperframes render video/] -->|无头浏览器渲染| H[output.mp4]
```

### `npx hyperframes tts`

```bash
npx hyperframes tts "<text>" --voice <voice> [--lang <lang>] --output <path> [--json]
```

- `--json`：将结果以 JSON 输出到 stdout，包含 `durationSeconds`，是获取时长的推荐方式
- `--lang` 允许值：`en-us, en-gb, es, fr-fr, hi, it, pt-br, ja, zh`（不含 `cmn`）
- `--lang zh` 在 espeak-ng 无 `zh` mapping 时报 RuntimeError；改用省略 `--lang`（voice 前缀 `zf_` 自动推断语言）
- 调用必须串行，并发调用会降低质量

### `npx hyperframes init`

```bash
npx hyperframes init <dir> [--non-interactive] [--skip-skills]
```

- 创建规范项目目录（`<dir>/index.html`, `<dir>/hyperframes.json`, `<dir>/package.json`）
- `lint` 和 `render` 均以**目录**为单位操作，不接受单个 HTML 文件路径

### `npx hyperframes lint`

```bash
npx hyperframes lint <dir>
```

- 正常输出：`"◇  0 errors, 0 warnings"`（包含 "error" 子串但代表零错误）
- 脚本检测错误时需用词边界正则：`re.search(r'\berror\b', line) and not re.search(r'\b0 error', line)`

### `npx hyperframes render`

```bash
npx hyperframes render <dir> --output <path.mp4> [--fps 30] [--quality standard|draft|high]
```

- 传入目录而非文件；传文件会报 "Not a directory"
- `--quality draft` 加速预览，`--quality high` 用于最终导出

## 如何控制/使用

1. **获取 TTS 时长**: 始终加 `--json` 标志，解析 stdout 中的 `durationSeconds`
2. **lang 问题**: 首选省略 `--lang`，让 voice 前缀（`zf_` = 中文，`af_` = 英文）自动推断
3. **lint/render 传目录**: 用 `npx hyperframes init video/` 创建项目，始终对 `video/` 目录调用
4. **脚本解析 lint 输出**: 用正则排除 "0 error" 行，避免 false positive

## 示例

```bash
# TTS（推荐姿势，无 lang，获取时长）
npx hyperframes tts "这是旁白。" --voice zf_xiaobei --output audio/s1.wav --json

# 初始化项目
npx hyperframes init video --non-interactive --skip-skills

# lint 验证
npx hyperframes lint video/

# 渲染
npx hyperframes render video/ --output output.mp4
```
