#!/usr/bin/env python3
import json
import sys
import os
import re
import subprocess
import tempfile
import shutil

PROJECT_ROOT = "/Users/sunquan/ai_coding/CREATION/mk2video"


def main():
    errors = []

    # Test 1: Check SKILL.md exists and frontmatter is valid
    skill_md = os.path.join(PROJECT_ROOT, ".rick/skills/mk2video/SKILL.md")
    if not os.path.exists(skill_md):
        errors.append(f"SKILL.md does not exist at {skill_md}")
    else:
        try:
            with open(skill_md, "r") as f:
                content = f.read()
            # Frontmatter must start with ---
            if not content.startswith("---"):
                errors.append("SKILL.md frontmatter must start with ---")
            else:
                # Extract frontmatter block
                end = content.find("---", 3)
                if end == -1:
                    errors.append("SKILL.md frontmatter missing closing ---")
                else:
                    frontmatter = content[3:end].strip()
                    if "name:" not in frontmatter:
                        errors.append("SKILL.md frontmatter missing 'name:' field")
                    if "description:" not in frontmatter:
                        errors.append("SKILL.md frontmatter missing 'description:' field")
        except Exception as e:
            errors.append(f"Failed to read SKILL.md: {str(e)}")

    # Test 2: Check gsap-patterns.md exists with 5+ patterns
    gsap_patterns = os.path.join(PROJECT_ROOT, ".rick/skills/mk2video/references/gsap-patterns.md")
    if not os.path.exists(gsap_patterns):
        errors.append(f"gsap-patterns.md does not exist at {gsap_patterns}")
    else:
        try:
            with open(gsap_patterns, "r") as f:
                patterns_content = f.read()
            # Count patterns — each should be a ## heading or a code block
            headings = re.findall(r"^#{1,3} .+", patterns_content, re.MULTILINE)
            code_blocks = re.findall(r"```", patterns_content)
            pattern_count = len(headings)
            if pattern_count < 5:
                errors.append(
                    f"gsap-patterns.md has only {pattern_count} headings/patterns, need 5+"
                )
            if len(code_blocks) < 2:
                errors.append("gsap-patterns.md missing code snippets (no ``` blocks found)")
        except Exception as e:
            errors.append(f"Failed to read gsap-patterns.md: {str(e)}")

    # Test 3: SKILL.md contains incremental update / partial modification workflow
    if os.path.exists(skill_md):
        try:
            with open(skill_md, "r") as f:
                skill_content = f.read()
            # Check for partial/incremental update section
            has_partial = any(
                kw in skill_content
                for kw in ["局部修改", "incremental", "Incremental", "partial", "Partial", "不重跑 TTS", "不重跑TTS"]
            )
            if not has_partial:
                errors.append(
                    "SKILL.md missing incremental/partial update workflow section"
                )
            # Check constraint: do not re-run TTS on partial update
            has_no_tts_constraint = any(
                kw in skill_content
                for kw in [
                    "不重跑 TTS",
                    "不重跑TTS",
                    "Do not re-run TTS",
                    "do not re-run TTS",
                    "do **not** re-run TTS",
                    "not re-run TTS",
                    "禁止重新运行 TTS",
                ]
            )
            if not has_no_tts_constraint:
                errors.append(
                    "SKILL.md missing explicit constraint: do not re-run TTS on partial update"
                )
        except Exception as e:
            errors.append(f"Failed to check SKILL.md workflow: {str(e)}")

    # Test 4: Simulate partial modification — modify GSAP content, keep data-duration, run duration-check
    composition_html = os.path.join(PROJECT_ROOT, "composition.html")
    audio_dir = os.path.join(PROJECT_ROOT, "audio")
    duration_check = os.path.join(PROJECT_ROOT, ".rick/tools/duration_check.py")

    if not os.path.exists(composition_html):
        errors.append(f"composition.html does not exist at {composition_html}")
    elif not os.path.exists(audio_dir):
        errors.append(f"audio/ directory does not exist at {audio_dir}")
    elif not os.path.exists(duration_check):
        errors.append(f"duration_check.py does not exist at {duration_check}")
    else:
        tmp_html = None
        try:
            with open(composition_html, "r") as f:
                original_html = f.read()

            # Create a temp copy with modified GSAP (add a comment) but same data-duration
            modified_html = original_html.replace(
                "window.__timelines",
                "// partial modification test\n      window.__timelines",
            )
            # Verify data-duration values are unchanged
            orig_durations = re.findall(r'data-duration="([^"]+)"', original_html)
            mod_durations = re.findall(r'data-duration="([^"]+)"', modified_html)
            if orig_durations != mod_durations:
                errors.append(
                    "Partial modification changed data-duration values unexpectedly"
                )
            else:
                # Write temp file and run duration-check
                with tempfile.NamedTemporaryFile(
                    mode="w", suffix=".html", delete=False, dir=PROJECT_ROOT
                ) as tmp:
                    tmp.write(modified_html)
                    tmp_html = tmp.name

                result = subprocess.run(
                    [sys.executable, duration_check, "--html", tmp_html, "--audio-dir", audio_dir],
                    capture_output=True,
                    text=True,
                )
                if result.returncode != 0:
                    errors.append(
                        f"duration-check FAILED after partial GSAP modification: {result.stdout.strip()} {result.stderr.strip()}"
                    )
        except Exception as e:
            errors.append(f"Partial modification simulation failed: {str(e)}")
        finally:
            if tmp_html and os.path.exists(tmp_html):
                os.unlink(tmp_html)

    # Test 5: Extract a GSAP pattern from gsap-patterns.md and validate HTML with npx hyperframes lint
    if os.path.exists(gsap_patterns):
        tmp_dir = None
        try:
            with open(gsap_patterns, "r") as f:
                patterns_content = f.read()

            # Extract first code block (js or html)
            code_match = re.search(r"```(?:js|javascript|html)?\n([\s\S]+?)```", patterns_content)
            if not code_match:
                print("No code block found in gsap-patterns.md, skipping lint test", file=sys.stderr)
            else:
                gsap_snippet = code_match.group(1).strip()

                # Build a minimal valid HyperFrames HTML with the pattern injected
                test_html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="2.0"
      data-width="1920"
      data-height="1080"
    >
      <section
        id="segment-s1"
        class="clip"
        data-segment-id="s1"
        data-start="0"
        data-duration="2.0"
        data-track-index="1"
        style="position: absolute; width: 1920px; height: 1080px;"
      >
        <p id="s1-title">Test Title</p>
      </section>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      // Injected pattern from gsap-patterns.md
      {gsap_snippet}
      window.__timelines["main"] = tl;
      window.__hfGSAP = tl;
    </script>
  </body>
</html>"""

                tmp_dir = tempfile.mkdtemp()
                test_html_path = os.path.join(tmp_dir, "index.html")
                with open(test_html_path, "w") as f:
                    f.write(test_html)

                # Run npx hyperframes lint on the directory
                result = subprocess.run(
                    ["npx", "hyperframes", "lint", tmp_dir],
                    capture_output=True,
                    text=True,
                    cwd=PROJECT_ROOT,
                    timeout=30,
                )
                if result.returncode != 0:
                    errors.append(
                        f"npx hyperframes lint failed with GSAP pattern from gsap-patterns.md: {result.stdout.strip()} {result.stderr.strip()}"
                    )
        except subprocess.TimeoutExpired:
            errors.append("npx hyperframes lint timed out")
        except FileNotFoundError:
            # npx not available — skip this test
            print("npx not found, skipping hyperframes lint test", file=sys.stderr)
        except Exception as e:
            errors.append(f"hyperframes lint test failed: {str(e)}")
        finally:
            if tmp_dir and os.path.exists(tmp_dir):
                shutil.rmtree(tmp_dir, ignore_errors=True)

    result = {
        "pass": len(errors) == 0,
        "errors": errors,
    }

    print(json.dumps(result))
    sys.exit(0 if result["pass"] else 1)


if __name__ == "__main__":
    main()
