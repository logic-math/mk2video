#!/usr/bin/env python3
"""
duration-check: Validate HTML data-duration attributes against actual TTS audio file lengths.
Exits 0 if all segments pass (deviation <=200ms), exits 1 if any segment fails.
"""
import argparse
import sys
import os
from html.parser import HTMLParser


TOLERANCE_MS = 200


class DurationParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.segments = []  # list of (segment_id, duration_seconds)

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
    # Try soundfile first, fall back to wave
    try:
        import soundfile as sf
        info = sf.info(filepath)
        return info.duration
    except ImportError:
        pass

    import wave
    with wave.open(filepath, "r") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        return frames / float(rate)


def find_audio_file(audio_dir, segment_id):
    for ext in (".wav", ".mp3", ".ogg", ".flac", ".aac", ".m4a"):
        candidate = os.path.join(audio_dir, segment_id + ext)
        if os.path.isfile(candidate):
            return candidate
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Check HyperFrames HTML data-duration values against actual TTS audio lengths."
    )
    parser.add_argument("--html", required=True, help="Path to the HyperFrames index.html file")
    parser.add_argument("--audio-dir", required=True, help="Directory containing TTS audio files")
    args = parser.parse_args()

    if not os.path.isfile(args.html):
        print(f"ERROR: HTML file not found: {args.html}", file=sys.stderr)
        sys.exit(2)
    if not os.path.isdir(args.audio_dir):
        print(f"ERROR: Audio directory not found: {args.audio_dir}", file=sys.stderr)
        sys.exit(2)

    with open(args.html, "r", encoding="utf-8") as f:
        html_content = f.read()

    duration_parser = DurationParser()
    duration_parser.feed(html_content)
    segments = duration_parser.segments

    if not segments:
        print("WARNING: No segments with data-segment-id + data-duration found in HTML.")
        sys.exit(0)

    all_pass = True
    results = []

    for seg_id, expected_duration in segments:
        audio_file = find_audio_file(args.audio_dir, seg_id)
        if audio_file is None:
            results.append((seg_id, "MISSING", expected_duration, None, None))
            all_pass = False
            continue

        try:
            actual_duration = get_audio_duration(audio_file)
        except Exception as e:
            results.append((seg_id, "ERROR", expected_duration, None, str(e)))
            all_pass = False
            continue

        deviation_ms = abs(actual_duration - expected_duration) * 1000
        status = "PASS" if deviation_ms <= TOLERANCE_MS else "FAIL"
        if status == "FAIL":
            all_pass = False
        results.append((seg_id, status, expected_duration, actual_duration, deviation_ms))

    # Print report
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

    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
