---
name: mk2video
description: Convert a Markdown lecture script into a synchronized MP4 video, or iteratively refine an existing video by updating only the changed segment's animation without re-running TTS. Use when asked to turn a Markdown file into a video (first-generation pipeline: parse → TTS → HTML+GSAP → render), or when a user reports that a specific segment's animation is wrong and needs partial modification (incremental update: edit only that segment's <section> + GSAP tweens, keep data-duration unchanged, revalidate sync, re-render).
---

# mk2video

Transform a Markdown lecture script into a professional MP4 course video in five steps:
1. Parse Markdown into a paragraph list (narration + animation description per segment)
2. Generate TTS audio for every segment, record actual durations
3. Author HyperFrames HTML with GSAP animations, using `data-duration` from step 2
4. Render to MP4 with `npx hyperframes render`
5. (Incremental) Re-generate only changed segments without re-running TTS

This skill covers the **full first-generation pipeline (Steps 1–5)**.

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
| 3 | Author HyperFrames HTML with GSAP | `video/index.html` + `composition.html` with `data-duration` matching TTS durations |
| 4 | Validate audio/video sync | `python3 .rick/tools/duration_check.py` exits 0 |
| 5 | Render to MP4 | `npx hyperframes render video/ --output output.mp4` |

---

## Step 3 — Author HyperFrames HTML with GSAP

### Project structure

Scaffold the video composition project once:

```bash
npx hyperframes init video --non-interactive --skip-skills
```

This creates `video/` with `index.html`, `hyperframes.json`, and `package.json`.

Also create `composition.html` at the project root (a copy of `video/index.html` with the audio
`src` path adjusted to `audio/sN.wav` instead of `../audio/sN.wav`). This file is used by
`duration_check.py` and the test harness.

### HTML template structure

Each Markdown segment becomes one `<section>` element. The root `<div>` wraps all segments and
sets the total composition duration equal to the **sum of all segment durations**.

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      /* ... design styles ... */
    </style>
  </head>
  <body>
    <!-- Root composition clip — data-duration = sum of all segments -->
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="TOTAL_DURATION"
      data-width="1920"
      data-height="1080"
    >
      <!-- Segment sN -->
      <section
        id="segment-sN"
        class="clip"
        data-segment-id="sN"
        data-start="CUMULATIVE_START"
        data-duration="SEGMENT_DURATION"
        data-track-index="1"
        style="position: absolute; width: 1920px; height: 1080px;"
      >
        <audio
          id="audio-sN"
          class="clip"
          src="../audio/sN.wav"
          data-start="CUMULATIVE_START"
          data-track-index="2"
        ></audio>
        <!-- Segment content -->
      </section>
    </div>

    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      /* Per-segment GSAP entrances — see GSAP constraints below */
      window.__timelines["main"] = tl;
      window.__hfGSAP = tl;
    </script>
  </body>
</html>
```

### `data-start` calculation

`data-start` for each segment is the **cumulative sum of all preceding segment durations**:

| Segment | `data-duration` | `data-start` |
|---|---|---|
| s1 | d1 | 0 |
| s2 | d2 | d1 |
| s3 | d3 | d1 + d2 |
| sN | dN | d1 + d2 + … + d(N-1) |

Total composition duration = d1 + d2 + … + dN.

All duration values must match the actual TTS audio lengths (filled in from Step 2
`durationSeconds`). Truncate to 3 decimal places.

### GSAP animation constraints

- Register the timeline as **paused**: `gsap.timeline({ paused: true })`
- Register on both `window.__timelines["main"]` and `window.__hfGSAP`
- Total GSAP tween time within a segment **must not exceed** that segment's `data-duration`
- Use `gsap.from()` for entrances and `gsap.to()` for exits
- Tween positions use the segment's `data-start` as the timeline offset:

```js
const tl = gsap.timeline({ paused: true });
// s1 starts at 0s
tl.from("#s1-title",     { opacity: 0, y: 40, duration: 0.4, ease: "power3.out" }, 0);
tl.from("#s1-narration", { opacity: 0, y: 20, duration: 0.4, ease: "power3.out" }, 0.15);
// s2 starts at d1 (e.g. 1.941s)
tl.from("#s2-title",     { opacity: 0, y: 40, duration: 0.4, ease: "power3.out" }, 1.941);
// ...
window.__timelines["main"] = tl;
window.__hfGSAP = tl;
```

---

## Step 4 — Validate Audio/Video Sync with `duration-check`

After authoring the HTML, verify that every `data-duration` matches its actual `.wav` file:

```bash
python3 .rick/tools/duration_check.py --html composition.html --audio-dir audio/
```

- Exit code **0**: all segments PASS (deviation ≤ 200 ms) — proceed to Step 5.
- Exit code **1**: one or more FAIL — correct the segment's `data-duration` in both
  `video/index.html` and `composition.html`, then re-run until exit code is 0.

The tool reports a table:

```
Segment  Status  Expected(s)  Actual(s)  Deviation(ms)
------------------------------------------------------
s1       PASS    1.941        1.941      0.3
s2       FAIL    3.000        3.184      184.0
```

For a FAIL, update `data-duration` for that segment to the `Actual(s)` value shown, and
recalculate `data-start` for all subsequent segments.

---

## Step 5 — Render to MP4

Once `duration_check.py` exits 0, render the final video:

```bash
npx hyperframes render video/ --output output.mp4
```

The MP4 is written to `output.mp4` in the project root.

Optional flags:
- `--fps 30` (default) — frame rate
- `--quality standard` (default) — `draft` for fast previews, `high` for final export
- `--quiet` — suppress verbose output

### Incremental re-render (single segment update)

When only one segment's animation needs changing:

1. Edit the segment's `<section>` and GSAP tweens in `video/index.html` and `composition.html`
2. Re-run `duration_check.py` — if you changed `data-duration`, re-verify sync
3. Re-run `npx hyperframes render video/ --output output.mp4`

Do **not** re-run TTS unless the narration text changed.

---

---

## Incremental Update — Partial Modification Workflow

Use this workflow when the user identifies a problem with a **specific segment's animation** after
the first-generation pipeline has already run (audio files exist, `data-duration` values are fixed).

### Golden rule

> **Do not re-run TTS** during a partial modification. The `data-duration` for every segment is
> determined by the actual audio length, which was set in Step 2 and must not change.
> Changing `data-duration` would break audio/video sync for all downstream segments.

### When to use this workflow

- User says "the animation for segment 3 is too busy / too slow / wrong"
- User says "the text entrance in sN looks bad, redo it"
- Any request to change visual content for one or a few segments while keeping the narration unchanged

### Step-by-step

1. **Identify the problem segment**
   - Map the user's description to the segment ID (e.g., "the third slide" → `s3`, `id="segment-s3"`)
   - Confirm `data-duration` for that segment — record it before making any changes

2. **Edit only that segment's `<section>` content and GSAP tweens**
   - In `video/index.html`: modify the HTML content inside `<section id="segment-sN">` and update
     the GSAP tweens for that segment's ID
   - In `composition.html`: apply the same changes (keep `data-duration` and `data-start` values
     **identical** to `video/index.html`)
   - **Hard constraint: do not re-run TTS, do not change `data-duration` for any segment**

3. **Run `duration-check` to verify sync is still intact**
   ```bash
   python3 .rick/tools/duration_check.py --html composition.html --audio-dir audio/
   ```
   - Exit code 0 → sync is intact, proceed to step 4
   - Exit code 1 → you accidentally changed a `data-duration` value; revert and fix

4. **Re-render the video**
   ```bash
   npx hyperframes render video/ --output output.mp4
   ```

### What must NOT change during partial modification

| Attribute | Must stay unchanged | Why |
|---|---|---|
| `data-duration` on any `<section>` | ✅ must not change | Set by TTS in Step 2; changing breaks sync |
| `data-start` on any `<section>` | ✅ must not change | Derived from preceding durations |
| `data-duration` on root `<div>` | ✅ must not change | Sum of all segment durations |
| Audio `.wav` files | ✅ do not re-run TTS | Already recorded; re-running wastes time and may change duration |

### What CAN change during partial modification

- HTML content inside `<section>` tags (text, images, SVG, DOM structure)
- GSAP tweens targeting elements inside the modified segment
- CSS styles for elements inside the modified segment

### Example: replacing a fade-in with a slide-in for s2

```js
// Before (in the timeline script block):
tl.from("#s2-title", { opacity: 0, duration: 0.4 }, 1.941);

// After — slide in from left, same timeline offset, same segment boundary:
tl.from("#s2-title", { opacity: 0, x: -60, duration: 0.5, ease: "power2.out" }, 1.941);
// Note: tween duration (0.5s) must still fit within s2's data-duration
```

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

After Step 3:
- [ ] `video/index.html` has one `<section data-segment-id="sN">` per segment
- [ ] Every segment's `data-start` equals the sum of all preceding `data-duration` values
- [ ] Root `data-duration` equals the sum of all segment durations
- [ ] GSAP timeline registered on `window.__timelines["main"]` and `window.__hfGSAP`
- [ ] `composition.html` at project root is a copy with audio paths adjusted to `audio/sN.wav`

After Step 4 (`duration_check.py`):
- [ ] Exit code 0 — all segments PASS (deviation ≤ 200 ms)

After Step 5 (`render`):
- [ ] `npx hyperframes lint video/` reports 0 errors
- [ ] `npx hyperframes render video/ --output output.mp4` exits 0
- [ ] `output.mp4` exists at project root
