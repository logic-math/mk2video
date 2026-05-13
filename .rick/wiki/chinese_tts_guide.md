# 中文 TTS 方案选型与 kokoro 修复

## 概述

在 mk2video 流水线中使用中文 TTS 时，`npx hyperframes tts --voice zf_xiaobei` 默认输出乱码。
本文说明根本原因、修复方法，以及本机可用方案的对比。

## 根本原因

```mermaid
graph LR
    A["hyperframes tts --lang zh"] --> B["synth-v2.py"]
    B --> C["kokoro-onnx"]
    C --> D["phonemizer backend"]
    D --> E["espeak-ng"]
    E --> F["❌ espeak 的普通话 g2p 质量极差\n输出几乎不可辨认"]
```

kokoro-onnx 的中文 voice（`zf_xiaobei`，前缀 `z`）在 phonemization 阶段使用 espeak-ng 做
汉字→音素转换。espeak 的普通话 g2p 模型质量极差，输出乱码。

正确的方案是用 **misaki**（kokoro 官方中文 phonemizer，基于 pypinyin + jieba）。

## 修复方法：patch synth-v2.py

`~/.cache/hyperframes/tts/synth-v2.py` 是 hyperframes 写到磁盘的 Python 脚本，每次调用
`npx hyperframes tts` 都走这个脚本。在 `lang` 读取后加入 misaki 分支：

```python
lang = sys.argv[7] if len(sys.argv) > 7 else ""

# 中文走 misaki g2p，不走 espeak
if lang == "zh":
    try:
        from misaki import zh as zh_g2p
        g2p = zh_g2p.ZHG2P()
        text = g2p(text)          # 汉字 → 音素串
        samples, sample_rate = model.create(text, voice=voice, speed=speed, is_phonemes=True)
        lang_applied = True
    except ImportError:
        # fallback: espeak cmn（质量差但不崩溃）
        kwargs = {"voice": voice, "speed": speed, "lang": "cmn"}
        samples, sample_rate = model.create(text, **kwargs)
        lang_applied = True
```

**前提**：`pip install "misaki[zh]"`（已在本机安装：pypinyin, jieba, cn2an）

**注意**：hyperframes 升级后 `synth-v2.py` 可能被覆盖，需要重新打 patch。

## 方案对比

| 方案 | 音质 | 成本 | 联网 | 推荐场景 |
|------|------|------|------|---------|
| **edge-tts YunyangNeural** | ⭐⭐⭐⭐ | 免费 | 需要 | **首选**，新闻播报风格，稳重专业 |
| edge-tts YunxiNeural | ⭐⭐⭐⭐ | 免费 | 需要 | 活泼风格，知识类视频 |
| edge-tts XiaoxiaoNeural | ⭐⭐⭐⭐ | 免费 | 需要 | 女声，温柔风格 |
| kokoro zf_xiaobei + misaki | ⭐⭐ | 免费离线 | 不需要 | 离线场景 fallback |
| fish-audio | ⭐⭐⭐⭐⭐ | API 付费 | 需要 | 音质最高，支持音色克隆 |

## edge-tts 调用方式

```bash
# 生成 mp3
python3 -m edge_tts \
  --voice zh-CN-YunyangNeural \
  --text "讲稿文字" \
  --write-media output.mp3

# 转成 WAV（duration_check.py 需要 .wav）
ffmpeg -y -i output.mp3 -ar 24000 -ac 1 output.wav

# 获取时长
python3 -c "import wave; f=wave.open('output.wav'); print(f.getnframes()/f.getframerate())"
```

## 常用中文语音列表

```
zh-CN-YunyangNeural     男声，新闻播报，专业稳重  ← mk2video 推荐
zh-CN-YunxiNeural       男声，活泼阳光
zh-CN-XiaoxiaoNeural    女声，温暖自然
zh-CN-XiaoyiNeural      女声，活泼生动
zh-CN-YunjianNeural     男声，激情澎湃
```
