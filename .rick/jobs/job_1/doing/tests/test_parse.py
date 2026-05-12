#!/usr/bin/env python3
"""Quick test: parse sample_script.md and print the paragraph list."""
import re, json, pathlib

def parse_script(md_text):
    segments = []
    current_scene = ""
    current_title = ""
    current_narration_lines = []
    current_hint = None
    seg_counter = 0

    def flush():
        nonlocal seg_counter
        narration = " ".join(current_narration_lines).strip()
        if current_title and narration:
            seg_counter += 1
            segments.append({
                "id": f"s{seg_counter}",
                "scene": current_scene,
                "title": current_title,
                "narration": narration,
                "animationHint": current_hint,
                "durationSeconds": None,
            })

    for line in md_text.splitlines():
        if line.startswith("# ") and not line.startswith("## "):
            flush()
            current_scene = line[2:].strip()
            current_title = ""
            current_narration_lines = []
            current_hint = None
        elif line.startswith("## "):
            flush()
            current_title = line[3:].strip()
            current_narration_lines = []
            current_hint = None
        elif line.startswith("> "):
            current_hint = line[2:].strip()
        elif line.strip():
            current_narration_lines.append(line.strip())
    flush()
    return segments

md = pathlib.Path(__file__).parent / "sample_script.md"
segments = parse_script(md.read_text())
print(json.dumps(segments, ensure_ascii=False, indent=2))
assert len(segments) == 3, f"Expected 3 segments, got {len(segments)}"
assert segments[0]["id"] == "s1"
assert segments[1]["id"] == "s2"
assert segments[2]["id"] == "s3"
assert segments[0]["animationHint"] is not None
assert segments[2]["animationHint"] is None
print("\n✅ Parse test passed: 3 segments, IDs correct, animationHint optional")
