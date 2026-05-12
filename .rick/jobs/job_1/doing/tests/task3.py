#!/usr/bin/env python3
import json
import sys
import os
import subprocess

def main():
    errors = []

    project_root = os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")
    )

    # Test 1: composition.html exists
    html_file = os.path.join(project_root, "composition.html")
    if not os.path.exists(html_file):
        errors.append(f"composition.html does not exist at {html_file}")
    else:
        # Test 2: validate data-start cumulative calculation
        try:
            from html.parser import HTMLParser

            class SegmentParser(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.segments = []

                def handle_starttag(self, tag, attrs):
                    d = dict(attrs)
                    seg_id = d.get("data-segment-id")
                    duration = d.get("data-duration")
                    start = d.get("data-start")
                    if seg_id and duration and start:
                        self.segments.append({
                            "id": seg_id,
                            "duration": float(duration),
                            "start": float(start),
                        })

            parser = SegmentParser()
            with open(html_file, "r", encoding="utf-8") as f:
                parser.feed(f.read())

            if not parser.segments:
                errors.append("composition.html has no segments with data-segment-id, data-duration, and data-start")
            else:
                # Verify data-start cumulative sum
                expected_start = 0.0
                for seg in parser.segments:
                    diff = abs(seg["start"] - expected_start)
                    if diff > 0.01:
                        errors.append(
                            f"Segment {seg['id']} data-start={seg['start']:.3f} expected {expected_start:.3f} (diff {diff:.3f}s)"
                        )
                    expected_start += seg["duration"]

        except Exception as e:
            errors.append(f"Failed to parse composition.html: {e}")

    # Test 3: run duration_check.py — all segments PASS (exit code 0)
    duration_check = os.path.join(project_root, ".rick", "tools", "duration_check.py")
    audio_dir = os.path.join(project_root, "audio")
    if not os.path.exists(duration_check):
        errors.append(f"duration_check.py not found at {duration_check}")
    elif not os.path.exists(html_file):
        errors.append("Skipping duration_check: composition.html missing")
    elif not os.path.isdir(audio_dir):
        errors.append(f"audio/ directory does not exist at {audio_dir}")
    else:
        try:
            result = subprocess.run(
                [sys.executable, duration_check, "--html", html_file, "--audio-dir", audio_dir],
                capture_output=True,
                text=True,
                cwd=project_root,
            )
            if result.returncode != 0:
                errors.append(
                    f"duration_check.py exited {result.returncode}: {result.stdout.strip()} {result.stderr.strip()}"
                )
        except Exception as e:
            errors.append(f"Failed to run duration_check.py: {e}")

    # Test 4: npx hyperframes lint — no error-level issues
    # hyperframes lint/render operate on a project directory, not a single HTML file.
    # The canonical project lives in video/ (scaffolded with hyperframes init).
    video_dir = os.path.join(project_root, "video")
    if not os.path.exists(html_file):
        errors.append("Skipping hyperframes lint: composition.html missing")
    elif not os.path.isdir(video_dir):
        errors.append(f"Skipping hyperframes lint: video/ project dir not found at {video_dir}")
    else:
        try:
            result = subprocess.run(
                ["npx", "hyperframes", "lint", video_dir],
                capture_output=True,
                text=True,
                cwd=project_root,
            )
            combined = (result.stdout + result.stderr).lower()
            # "0 errors" summary line is fine; only fail on non-zero exit or lines with N>0 errors
            import re as _re
            has_error_line = any(
                _re.search(r'\berror\b', line) and not _re.search(r'\b0 error', line)
                for line in combined.splitlines()
                if line.strip()
            )
            if result.returncode != 0 or has_error_line:
                errors.append(
                    f"hyperframes lint failed (exit {result.returncode}): {result.stdout.strip()} {result.stderr.strip()}"
                )
        except FileNotFoundError:
            errors.append("npx not found; cannot run hyperframes lint")
        except Exception as e:
            errors.append(f"Failed to run hyperframes lint: {e}")

    # Test 5: npx hyperframes render — MP4 output exists
    output_mp4 = os.path.join(project_root, "output.mp4")
    if not os.path.exists(html_file):
        errors.append("Skipping hyperframes render: composition.html missing")
    elif not os.path.isdir(video_dir):
        errors.append(f"Skipping hyperframes render: video/ project dir not found at {video_dir}")
    else:
        try:
            result = subprocess.run(
                ["npx", "hyperframes", "render", video_dir, "--output", output_mp4],
                capture_output=True,
                text=True,
                cwd=project_root,
            )
            if result.returncode != 0:
                errors.append(
                    f"hyperframes render failed (exit {result.returncode}): {result.stdout.strip()} {result.stderr.strip()}"
                )
            elif not os.path.exists(output_mp4):
                errors.append(f"hyperframes render succeeded but {output_mp4} was not created")
        except FileNotFoundError:
            errors.append("npx not found; cannot run hyperframes render")
        except Exception as e:
            errors.append(f"Failed to run hyperframes render: {e}")

    result = {
        "pass": len(errors) == 0,
        "errors": errors,
    }

    print(json.dumps(result))
    sys.exit(0 if result["pass"] else 1)


if __name__ == "__main__":
    main()
