#!/usr/bin/env python3
import json
import sys
import os
import subprocess
import tempfile
import struct
import wave

PROJECT_ROOT = "/Users/sunquan/ai_coding/CREATION/mk2video"
TOOL_PATH = os.path.join(PROJECT_ROOT, ".rick/tools/duration_check.py")


def create_wav(path, duration_seconds):
    """Create a minimal WAV file with the given duration."""
    sample_rate = 16000
    num_samples = int(sample_rate * duration_seconds)
    with wave.open(path, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b'\x00\x00' * num_samples)


def main():
    errors = []

    # Test 0: Check tool file exists
    if not os.path.exists(TOOL_PATH):
        errors.append(f"Tool file not found: {TOOL_PATH}")
        print(json.dumps({"pass": False, "errors": errors}))
        sys.exit(1)

    with tempfile.TemporaryDirectory() as tmpdir:
        # Test 1: Basic two-segment HTML with matching audio durations
        html_content = """<!DOCTYPE html>
<html>
<body>
  <p data-segment-id="s1" data-duration="2.5">Segment one text</p>
  <p data-segment-id="s2" data-duration="3.0">Segment two text</p>
</body>
</html>"""
        html_path = os.path.join(tmpdir, "test.html")
        with open(html_path, "w") as f:
            f.write(html_content)

        audio_dir = os.path.join(tmpdir, "audio")
        os.makedirs(audio_dir)
        create_wav(os.path.join(audio_dir, "s1.wav"), 2.5)
        create_wav(os.path.join(audio_dir, "s2.wav"), 3.0)

        try:
            result = subprocess.run(
                ["python3", TOOL_PATH, "--html", html_path, "--audio-dir", audio_dir],
                capture_output=True, text=True
            )
            output = result.stdout + result.stderr
            if result.returncode != 0:
                errors.append(
                    f"Test1 (matching durations) failed with exit code {result.returncode}. "
                    f"Output: {output.strip()}"
                )
            else:
                # Verify output mentions PASS or OK for both segments
                if "FAIL" in output.upper() and ("s1" in output or "s2" in output):
                    errors.append(
                        f"Test1 (matching durations) incorrectly reported FAIL. Output: {output.strip()}"
                    )
        except Exception as e:
            errors.append(f"Test1 failed to run tool: {str(e)}")

        # Test 2: One segment with 300ms deviation → should FAIL with exit code 1
        html2_content = """<!DOCTYPE html>
<html>
<body>
  <p data-segment-id="s1" data-duration="2.5">Segment one text</p>
  <p data-segment-id="s2" data-duration="3.0">Segment two text</p>
</body>
</html>"""
        html2_path = os.path.join(tmpdir, "test2.html")
        with open(html2_path, "w") as f:
            f.write(html2_content)

        audio_dir2 = os.path.join(tmpdir, "audio2")
        os.makedirs(audio_dir2)
        create_wav(os.path.join(audio_dir2, "s1.wav"), 2.5)
        # s2 actual duration is 3.3s → deviation 300ms > 200ms threshold
        create_wav(os.path.join(audio_dir2, "s2.wav"), 3.3)

        try:
            result2 = subprocess.run(
                ["python3", TOOL_PATH, "--html", html2_path, "--audio-dir", audio_dir2],
                capture_output=True, text=True
            )
            output2 = result2.stdout + result2.stderr
            if result2.returncode != 1:
                errors.append(
                    f"Test2 (300ms deviation) expected exit code 1, got {result2.returncode}. "
                    f"Output: {output2.strip()}"
                )
            if "FAIL" not in output2.upper() and "s2" not in output2:
                errors.append(
                    f"Test2 (300ms deviation) output did not mention FAIL for s2. Output: {output2.strip()}"
                )
        except Exception as e:
            errors.append(f"Test2 failed to run tool: {str(e)}")

        # Test 3: --help output is non-empty and readable
        try:
            result3 = subprocess.run(
                ["python3", TOOL_PATH, "--help"],
                capture_output=True, text=True
            )
            help_output = result3.stdout + result3.stderr
            if len(help_output.strip()) < 20:
                errors.append(
                    f"Test3 (--help) output too short or empty: '{help_output.strip()}'"
                )
            # Check that key flags are mentioned
            for flag in ["--html", "--audio-dir"]:
                if flag not in help_output:
                    errors.append(f"Test3 (--help) missing expected flag '{flag}' in help output")
        except Exception as e:
            errors.append(f"Test3 failed to run --help: {str(e)}")

    result = {
        "pass": len(errors) == 0,
        "errors": errors
    }
    print(json.dumps(result))
    sys.exit(0 if result["pass"] else 1)


if __name__ == "__main__":
    main()
