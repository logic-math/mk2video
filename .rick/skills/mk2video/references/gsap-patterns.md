# GSAP Animation Patterns for mk2video

Reference patterns for HyperFrames HTML composition. Each pattern is a self-contained code
snippet targeting elements inside a single `<section>` segment. All tweens assume:

- The GSAP timeline `tl` is already created: `const tl = gsap.timeline({ paused: true })`
- `OFFSET` is the segment's `data-start` value (cumulative seconds from the composition start)
- Tween durations must not exceed the segment's `data-duration`

---

## Pattern 1 — Text Fade-In (title + body stagger)

Fade in a title then a body paragraph with a slight delay. Classic slide entrance.

```js
// Elements: <h1 id="s1-title">, <p id="s1-body">
// Segment offset: OFFSET (replace with actual data-start value, e.g. 0)
tl.from("#s1-title", { opacity: 0, y: 30, duration: 0.5, ease: "power3.out" }, OFFSET);
tl.from("#s1-body",  { opacity: 0, y: 20, duration: 0.4, ease: "power2.out" }, OFFSET + 0.3);
```

**Use when**: Introducing a new concept or scene title where text readability is the priority.

---

## Pattern 2 — Chart / Diagram Reveal (scale-up from center)

A chart or diagram element scales up from invisible to full size, drawing attention.

```js
// Element: <div id="s2-chart"> (or <svg id="s2-chart">)
tl.from("#s2-chart", {
  opacity: 0,
  scale: 0.6,
  transformOrigin: "50% 50%",
  duration: 0.6,
  ease: "back.out(1.4)"
}, OFFSET);
// Optional: fade in a caption below after the chart appears
tl.from("#s2-caption", { opacity: 0, duration: 0.3, ease: "power1.out" }, OFFSET + 0.5);
```

**Use when**: Revealing a chart, diagram, or infographic element as the key visual.

---

## Pattern 3 — Code Block Highlight (line-by-line stagger)

Sequentially fade in lines of a code block to guide the viewer through each line.

```js
// Elements: multiple <span class="code-line"> inside <pre id="s3-code">
// Ensure each line is wrapped: <span class="code-line">line content</span>
tl.from("#s3-code .code-line", {
  opacity: 0,
  x: -20,
  duration: 0.25,
  ease: "power1.out",
  stagger: 0.12
}, OFFSET);
```

**Use when**: Walking through a code example line by line during a technical explanation.

---

## Pattern 4 — Image Zoom-In (Ken Burns effect)

An image starts slightly zoomed in and slowly zooms out (or vice versa) over the segment duration.

```js
// Element: <img id="s4-img" style="transform-origin: 50% 50%; width: 100%; height: 100%; object-fit: cover;">
tl.fromTo(
  "#s4-img",
  { scale: 1.15, opacity: 0 },
  { scale: 1.0, opacity: 1, duration: 1.2, ease: "power1.inOut" },
  OFFSET
);
```

**Use when**: Displaying a photo or illustration that should feel cinematic and dynamic.

---

## Pattern 5 — Bullet Points Stagger (one-by-one entrance)

A list of bullet points slides in one after another, keeping pace with the narration.

```js
// Elements: <li class="bullet"> inside <ul id="s5-list">
tl.from("#s5-list .bullet", {
  opacity: 0,
  x: 40,
  duration: 0.35,
  ease: "power2.out",
  stagger: 0.2
}, OFFSET);
```

**Use when**: Presenting a list of features, steps, or takeaways that should appear progressively.

---

## Pattern 6 — Slide-In from Side (two-column layout)

Left panel slides in from the left, right panel slides in from the right simultaneously.

```js
// Elements: <div id="s6-left">, <div id="s6-right">
tl.from("#s6-left",  { opacity: 0, x: -80, duration: 0.5, ease: "power3.out" }, OFFSET);
tl.from("#s6-right", { opacity: 0, x:  80, duration: 0.5, ease: "power3.out" }, OFFSET);
// Optional: add a divider line that draws in after panels appear
tl.from("#s6-divider", { scaleY: 0, duration: 0.3, ease: "power2.out" }, OFFSET + 0.4);
```

**Use when**: Comparing two concepts side by side (before/after, pros/cons, A vs B).

---

## Pattern 7 — Number Counter (animated count-up)

A numeric value counts up from 0 to a target number over the segment.

```js
// Element: <span id="s7-number">0</span>
// Target value embedded in the data attribute or hardcoded:
const target = 42; // replace with actual target number
tl.to({ val: 0 }, {
  val: target,
  duration: 1.0,
  ease: "power1.inOut",
  onUpdate: function() {
    document.getElementById("s7-number").textContent = Math.round(this.targets()[0].val);
  }
}, OFFSET);
tl.from("#s7-label", { opacity: 0, y: 10, duration: 0.3 }, OFFSET + 0.8);
```

**Use when**: Highlighting a key statistic or metric to make it impactful.

---

## Usage Notes

- Replace `OFFSET` with the actual `data-start` float value for the segment (e.g., `3.42`)
- Replace element IDs (`#s1-title`, etc.) with the actual IDs used in your `<section>`
- Verify total tween time fits within the segment's `data-duration` before committing
- Combine patterns freely — e.g., Pattern 1 (title fade) + Pattern 5 (bullets) in the same segment
- All patterns are compatible with HyperFrames GSAP constraints (paused timeline, `window.__timelines["main"]`)
