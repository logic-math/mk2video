#!/usr/bin/env python3
# Description: Validate HyperFrames HTML data-duration attributes against actual TTS audio file lengths.

import argparse
import sys
import os
from html.parser import HTMLParser


TOLERANCE_MS = 200


class DurationParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.segments = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        seg_id = attrs_dict.get("data-segment-id")
        duration = attrs_dict.get("data-duration")
        if seg_id and duration:
            try:
                self.segments.append((seg_id, float(duration)))
            except ValueError:
                pass


def get_audio_duration(filepath):
    try:
        import soundfile as sf
        info = sf.info(filepath)
        return info.duration
    except ImportError:
        pass

    import wave
    with wave.open(filepath, "r") as wf:
        return wf.getnframes() / float(wf.getframerate())


def find_audio_file(audio_dir, segment_id):
    for ext in (".wav", ".mp3", ".ogg", ".flac", ".aac", ".m4a"):
        candidate = os.path.join(audio_dir, segment_id + ext)
        if os.path.isfile(candidate):
            return candidate
    return None


def run_check(html_path, audio_dir):
    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    dp = DurationParser()
    dp.feed(html_content)
    segments = dp.segments

    if not segments:
        return True, []

    all_pass = True
    results = []

    for seg_id, expected in segments:
        audio_file = find_audio_file(audio_dir, seg_id)
        if audio_file is None:
            results.append((seg_id, "MISSING", expected, None, None))
            all_pass = False
            continue
        try:
            actual = get_audio_duration(audio_file)
        except Exception as e:
            results.append((seg_id, "ERROR", expected, None, str(e)))
            all_pass = False
            continue
        deviation_ms = abs(actual - expected) * 1000
        status = "PASS" if deviation_ms <= TOLERANCE_MS else "FAIL"
        if status == "FAIL":
            all_pass = False
        results.append((seg_id, status, expected, actual, deviation_ms))

    return all_pass, results


def print_report(results):
    print(f"{'Segment':<20} {'Status':<8} {'Expected(s)':<14} {'Actual(s)':<12} {'Deviation(ms)'}")
    print("-" * 70)
    for row in results:
        seg_id, status, expected, actual, deviation = row
        if status == "MISSING":
            print(f"{seg_id:<20} {'MISSING':<8} {expected:<14.3f} {'N/A':<12} N/A")
        elif status == "ERROR":
            print(f"{seg_id:<20} {'ERROR':<8} {expected:<14.3f} {'N/A':<12} {deviation}")
        else:
            print(f"{seg_id:<20} {status:<8} {expected:<14.3f} {actual:<12.3f} {deviation:.1f}")


def run_builtin_tests():
    import tempfile
    import wave
    import struct

    def make_wav(path, duration_s, sample_rate=44100):
        n_frames = int(duration_s * sample_rate)
        with wave.open(path, "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(struct.pack(f"<{n_frames}h", *([0] * n_frames)))

    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = os.path.join(tmpdir, "test.html")
        audio_dir = tmpdir

        make_wav(os.path.join(tmpdir, "s1.wav"), 2.5)
        make_wav(os.path.join(tmpdir, "s2.wav"), 3.0)
        make_wav(os.path.join(tmpdir, "s3.wav"), 2.35)

        with open(html_path, "w") as f:
            f.write("""<html><body>
<section data-segment-id="s1" data-duration="2.5"></section>
<section data-segment-id="s2" data-duration="3.0"></section>
<section data-segment-id="s3" data-duration="2.0"></section>
</body></html>""")

        all_pass, results = run_check(html_path, audio_dir)
        statuses = {r[0]: r[1] for r in results}
        assert statuses["s1"] == "PASS", "s1 should PASS"
        assert statuses["s2"] == "PASS", "s2 should PASS"
        assert statuses["s3"] == "FAIL", "s3 should FAIL (350ms deviation)"
        assert not all_pass, "overall should FAIL"

        print('{"pass": true, "errors": []}')


def main():
    parser = argparse.ArgumentParser(
        description="Check HyperFrames HTML data-duration values against actual TTS audio lengths."
    )
    parser.add_argument("--html", help="Path to the HyperFrames index.html file")
    parser.add_argument("--audio-dir", help="Directory containing TTS audio files")
    parser.add_argument("--test", action="store_true", help="Run built-in tests")
    args = parser.parse_args()

    if args.test:
        run_builtin_tests()
        return

    if not args.html or not args.audio_dir:
        parser.error("--html and --audio-dir are required")

    if not os.path.isfile(args.html):
        print(f"ERROR: HTML file not found: {args.html}", file=sys.stderr)
        sys.exit(2)
    if not os.path.isdir(args.audio_dir):
        print(f"ERROR: Audio directory not found: {args.audio_dir}", file=sys.stderr)
        sys.exit(2)

    all_pass, results = run_check(args.html, args.audio_dir)

    if not results:
        print("WARNING: No segments with data-segment-id + data-duration found in HTML.")
        sys.exit(0)

    print_report(results)
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
