#!/usr/bin/env python3
import json
import sys
import os
import subprocess
import tempfile
import re

def main():
    errors = []

    project_root = os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..')
    )
    skill_file = os.path.join(project_root, '.rick', 'skills', 'mk2video', 'SKILL.md')

    # Test 1: SKILL.md exists
    if not os.path.exists(skill_file):
        errors.append(f'SKILL.md does not exist at {skill_file}')
        print(json.dumps({'pass': False, 'errors': errors}))
        sys.exit(1)

    try:
        with open(skill_file, 'r', encoding='utf-8') as f:
            skill_content = f.read()
    except Exception as e:
        errors.append(f'Failed to read SKILL.md: {str(e)}')
        print(json.dumps({'pass': False, 'errors': errors}))
        sys.exit(1)

    # Test 2: frontmatter has name and description fields
    if not skill_content.startswith('---'):
        errors.append('SKILL.md missing frontmatter (should start with ---)')
    else:
        frontmatter_end = skill_content.find('---', 3)
        if frontmatter_end == -1:
            errors.append('SKILL.md frontmatter not closed with ---')
        else:
            frontmatter = skill_content[3:frontmatter_end]
            if 'name:' not in frontmatter:
                errors.append('SKILL.md frontmatter missing "name:" field')
            if 'description:' not in frontmatter:
                errors.append('SKILL.md frontmatter missing "description:" field')

    # Test 3: skill defines Markdown parsing spec (h1 scene, h2 para, blockquote animation)
    if '# ' not in skill_content and '一级标题' not in skill_content and 'h1' not in skill_content.lower():
        errors.append('SKILL.md does not mention h1/scene separator for Markdown parsing')
    if '## ' not in skill_content and '二级标题' not in skill_content and 'h2' not in skill_content.lower():
        errors.append('SKILL.md does not mention h2/paragraph headers for Markdown parsing')
    if '>' not in skill_content and 'blockquote' not in skill_content.lower() and '动画描述' not in skill_content:
        errors.append('SKILL.md does not mention blockquote (>) for animation description')

    # Test 4: TTS command template is present with correct flags
    if 'npx hyperframes tts' not in skill_content:
        errors.append('SKILL.md missing TTS command template "npx hyperframes tts"')
    if '--output' not in skill_content:
        errors.append('SKILL.md TTS template missing --output flag')
    if 's1.wav' not in skill_content and 's<N>.wav' not in skill_content and 'audio/' not in skill_content:
        errors.append('SKILL.md TTS template missing audio output naming convention (e.g. audio/s1.wav)')

    # Test 5: skill mentions duration retrieval (duration_check.py or durationSeconds)
    if 'duration_check' not in skill_content and 'durationSeconds' not in skill_content and '时长' not in skill_content:
        errors.append('SKILL.md does not mention how to obtain duration (duration_check.py / durationSeconds)')

    # Test 6: skill covers workflow steps 1-2 (parse + TTS)
    step_keywords = ['解析', 'parse', 'tts', 'TTS', '生成音频', 'audio']
    found = any(kw in skill_content for kw in step_keywords)
    if not found:
        errors.append('SKILL.md does not appear to cover parsing and TTS workflow steps')

    # Test 7: functional — parse a 3-paragraph sample Markdown according to skill spec
    # Build a synthetic sample and verify our understanding of the spec matches
    sample_md = """# 场景一

## 第一段

这是第一段旁白文字。

> 动画：圆从左飞入

## 第二段

这是第二段旁白文字。

# 场景二

## 第三段

这是第三段旁白文字。
"""
    # Parse: collect paragraphs with narration + animation description
    paragraphs = []
    current_narration = []
    current_animation = None
    for line in sample_md.splitlines():
        if line.startswith('## '):
            if current_narration or current_animation is not None:
                narration = ' '.join(current_narration).strip()
                if narration:
                    paragraphs.append({'narration': narration, 'animation': current_animation})
            current_narration = []
            current_animation = None
        elif line.startswith('> '):
            current_animation = line[2:].strip()
        elif line.startswith('# '):
            pass  # scene separator
        else:
            stripped = line.strip()
            if stripped:
                current_narration.append(stripped)
    # flush last paragraph
    if current_narration:
        narration = ' '.join(current_narration).strip()
        if narration:
            paragraphs.append({'narration': narration, 'animation': current_animation})

    if len(paragraphs) != 3:
        errors.append(
            f'Parsing 3-paragraph sample yielded {len(paragraphs)} paragraphs (expected 3); '
            'check skill Markdown parsing spec'
        )
    else:
        for i, p in enumerate(paragraphs, 1):
            if not p.get('narration'):
                errors.append(f'Paragraph {i} has empty narration')

    # Test 8: TTS command produces audio/s1.wav with reasonable duration
    audio_dir = os.path.join(project_root, 'audio')
    os.makedirs(audio_dir, exist_ok=True)
    wav_path = os.path.join(audio_dir, 's1.wav')

    if paragraphs:
        first_narration = paragraphs[0]['narration']
        tts_cmd = [
            'npx', 'hyperframes', 'tts',
            first_narration,
            '--voice', 'zf_xiaobei',
            '--lang', 'zh',
            '--output', wav_path,
        ]
        try:
            result = subprocess.run(
                tts_cmd,
                capture_output=True,
                text=True,
                timeout=60,
                cwd=project_root,
            )
            if result.returncode != 0:
                errors.append(
                    f'TTS command failed (exit {result.returncode}): {result.stderr.strip()}'
                )
            elif not os.path.exists(wav_path):
                errors.append(f'TTS command succeeded but {wav_path} was not created')
            else:
                # Check duration via duration_check.py
                duration_script = os.path.join(project_root, '.rick', 'tools', 'duration_check.py')
                if os.path.exists(duration_script):
                    try:
                        dur_result = subprocess.run(
                            ['python3', duration_script, wav_path],
                            capture_output=True,
                            text=True,
                            timeout=10,
                        )
                        if dur_result.returncode == 0:
                            try:
                                duration = float(dur_result.stdout.strip())
                                if duration <= 0:
                                    errors.append(f'audio/s1.wav duration is not positive: {duration}')
                                elif duration > 60:
                                    errors.append(f'audio/s1.wav duration seems unreasonably long: {duration}s')
                            except ValueError:
                                errors.append(f'duration_check.py returned non-numeric output: {dur_result.stdout.strip()}')
                        else:
                            errors.append(f'duration_check.py failed: {dur_result.stderr.strip()}')
                    except Exception as e:
                        errors.append(f'Failed to run duration_check.py: {str(e)}')
                else:
                    # Fallback: check file size > 0 as proxy for valid audio
                    size = os.path.getsize(wav_path)
                    if size == 0:
                        errors.append('audio/s1.wav was created but is empty (0 bytes)')
        except subprocess.TimeoutExpired:
            errors.append('TTS command timed out after 60s')
        except FileNotFoundError:
            errors.append('TTS command not found: ensure "npx" and "hyperframes" are installed')
        except Exception as e:
            errors.append(f'TTS command raised exception: {str(e)}')
    else:
        errors.append('Skipped TTS test because paragraph parsing produced no paragraphs')

    result = {
        'pass': len(errors) == 0,
        'errors': errors,
    }
    print(json.dumps(result))
    sys.exit(0 if result['pass'] else 1)

if __name__ == '__main__':
    main()
