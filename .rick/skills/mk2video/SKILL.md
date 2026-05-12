---
name: mk2video
description: Convert a Markdown lecture script into a synchronized MP4 video. Use when asked to turn a Markdown file into a video, generate TTS audio from narration, create HyperFrames HTML with GSAP animations, or render a final MP4. Covers Markdown parsing, TTS generation, HTML composition authoring, and the full first-generation + incremental-update pipeline.
---

# mk2video

Transform a Markdown lecture script into a professional MP4 course video in five steps:
1. Parse Markdown into a paragraph list (narration + animation description per segment)
2. Generate TTS audio for every segment, record actual durations
3. Author HyperFrames HTML with GSAP animations, using `data-duration` from step 2
4. Render to MP4 with `npx hyperframes render`
5. (Incremental) Re-generate only changed segments without re-running TTS

This skill covers **Steps 1–2** (first-generation pipeline).

---

## Step 1 — Parse Markdown into Paragraph List

### Input format

The lecture script is a single `.md` file with the following structure:

```markdown
# Scene Title

## Paragraph Title

Narration text goes here. This is what will be spoken by TTS.

> Animation description: what should appear on screen. Optional — if absent, infer from narration context.

## Another Paragraph

More narration text.

# Another Scene

## Paragraph in Scene 2

Narration for this paragraph.
```

### Parsing rules

| Markdown element | Meaning |
|---|---|
| `# Heading 1` | Scene boundary — starts a new scene; use as context label only |
| `## Heading 2` | Paragraph boundary — each `##` becomes one segment |
| Body text (non-blockquote) | Narration text (`narration`) — concatenate consecutive lines |
| `> blockquote` | Animation description (`animationHint`) — optional |

- Every `##` heading produces one segment entry.
- If a segment has no `>` blockquote, set `animationHint` to `null` — you will infer visuals later in Step 3.
- Strip leading/trailing whitespace from both `narration` and `animationHint`.
- Preserve paragraph order as written.

### Output: paragraph list

Produce a JSON array (or in-memory list) in this shape:

```json
[
  {
    "id": "s1",
    "scene": "Scene Title",
    "title": "Paragraph Title",
    "narration": "Narration text goes here. This is what will be spoken by TTS.",
    "animationHint": "Animation description: what should appear on screen.",
    "durationSeconds": null
  },
  {
    "id": "s2",
    "scene": "Scene Title",
    "title": "Another Paragraph",
    "narration": "More narration text.",
    "animationHint": null,
    "durationSeconds": null
  }
]
```

- `id` is assigned sequentially: `s1`, `s2`, `s3`, … across the entire file (not per-scene).
- `durationSeconds` is `null` until Step 2 fills it in.

### Validation

After parsing, verify:
- At least one segment exists.
- Every segment has a non-empty `narration`.
- IDs are unique and sequential starting from `s1`.

---

## Step 2 — Generate TTS Audio and Record Durations

### Audio directory

All audio files live in `audio/` relative to the project root (create if absent):

```
audio/
  s1.wav
  s2.wav
  s3.wav
  ...
```

### TTS command template

For each segment, run:

```bash
npx hyperframes tts "<narration>" --voice zf_xiaobei --lang zh --output audio/s<N>.wav
```

Replace `<narration>` with the segment's `narration` text and `<N>` with the numeric part of the segment id (e.g., `1` for `s1`).

**Full example for `s1`:**

```bash
npx hyperframes tts "这里是旁白文字内容。" --voice zf_xiaobei --lang zh --output audio/s1.wav
```

> **Troubleshooting `lang zh` errors:** If you see `RuntimeError: language "zh" is not supported by the espeak backend`, your espeak-ng installation maps Mandarin Chinese as `cmn`, not `zh`. Try `--lang cmn` instead:
> ```bash
> npx hyperframes tts "这里是旁白文字内容。" --voice zf_xiaobei --lang cmn --output audio/s1.wav
> ```
> If neither works, omit `--lang` entirely so the voice prefix (`zf_`) auto-selects the language.

Run each command in sequence. Wait for each to complete before running the next — TTS is CPU-bound and parallel runs degrade quality.

### Getting actual duration

**Option A — `--json` flag (preferred):**

```bash
npx hyperframes tts "<narration>" --voice zf_xiaobei --lang zh --output audio/sN.wav --json
```

The command prints a JSON object to stdout. Extract `durationSeconds`:

```json
{ "output": "audio/s1.wav", "durationSeconds": 3.42, "voice": "zf_xiaobei" }
```

**Option B — `duration_check.py` (fallback / verification):**

If `--json` output is unavailable or you need to cross-check, use the tool at `.rick/tools/duration_check.py`:

```bash
python3 .rick/tools/duration_check.py --html <composition.html> --audio-dir audio/
```

This compares `data-duration` values in the HTML against actual WAV lengths and reports deviations. Use it in Step 3 after authoring HTML to verify sync accuracy (tolerance ≤ 200 ms).

To read the duration of a single WAV file without an HTML reference:

```python
import wave
with wave.open("audio/s1.wav") as f:
    duration = f.getnframes() / f.getframerate()
print(duration)  # seconds as float
```

### Update paragraph list

After each TTS call, update the segment's `durationSeconds` field with the actual value:

```json
{ "id": "s1", ..., "durationSeconds": 3.42 }
```

### Validation after Step 2

- Every segment must have a `.wav` file at `audio/sN.wav`.
- Every `durationSeconds` must be a positive float > 0.
- If any TTS call fails, re-run only the failed segment — do not regenerate all.

---

## Full First-Generation Pipeline (Steps 1–5 overview)

| Step | Action | Key output |
|---|---|---|
| 1 | Parse Markdown → paragraph list | `segments[]` with `narration`, `animationHint`, `durationSeconds: null` |
| 2 | Run TTS for every segment | `audio/sN.wav` files; `durationSeconds` filled in |
| 3 | Author HyperFrames HTML with GSAP | `composition.html` with `data-duration` matching TTS durations |
| 4 | Render to MP4 | `npx hyperframes render composition.html --output output.mp4` |
| 5 | Incremental update | Re-run Step 3 only for changed segments; re-render; skip TTS |

For Steps 3–5, see the `hyperframes` and `hyperframes-cli` skills installed via `npx skills add heygen-com/hyperframes`.

---

## Quick-Reference Checklist

Before starting, verify:
- [ ] `npx hyperframes tts --help` runs without error (CLI installed)
- [ ] `audio/` directory exists (or will be created)
- [ ] Markdown file has at least one `##` heading

After Step 1:
- [ ] Paragraph list has ≥ 1 segment
- [ ] All `narration` fields are non-empty
- [ ] IDs are sequential `s1`, `s2`, …

After Step 2:
- [ ] `audio/s1.wav` … `audio/sN.wav` all exist
- [ ] All `durationSeconds` are positive floats
- [ ] Re-run any failed TTS calls before proceeding
