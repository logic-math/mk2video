#!/usr/bin/env python3
import json
import sys
import os
import subprocess

def main():
    errors = []

    # Project root: .rick/jobs/job_2/doing/tests/ -> 5 levels up
    project_root = os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..')
    )

    # Test 1: skills/mk2video/ directory exists
    mk2video_dir = os.path.join(project_root, 'skills', 'mk2video')
    if not os.path.isdir(mk2video_dir):
        errors.append(f'Directory does not exist: {mk2video_dir}')

    # Test 2: subdirectories exist
    scripts_dir = os.path.join(mk2video_dir, 'scripts')
    references_dir = os.path.join(mk2video_dir, 'references')
    if not os.path.isdir(scripts_dir):
        errors.append(f'Directory does not exist: {scripts_dir}')
    if not os.path.isdir(references_dir):
        errors.append(f'Directory does not exist: {references_dir}')

    # Test 3: duration_check.py content matches original
    src_duration = os.path.join(project_root, '.rick', 'tools', 'duration_check.py')
    dst_duration = os.path.join(scripts_dir, 'duration_check.py')
    if not os.path.exists(dst_duration):
        errors.append(f'File does not exist: {dst_duration}')
    elif os.path.exists(src_duration):
        try:
            result = subprocess.run(['diff', src_duration, dst_duration], capture_output=True)
            if result.returncode != 0:
                errors.append(f'duration_check.py content differs from .rick/tools/duration_check.py')
        except Exception as e:
            errors.append(f'Failed to diff duration_check.py: {str(e)}')

    # Test 4: pipeline.md content matches original
    src_pipeline = os.path.join(project_root, '.rick', 'wiki', 'mk2video_pipeline.md')
    dst_pipeline = os.path.join(references_dir, 'pipeline.md')
    if not os.path.exists(dst_pipeline):
        errors.append(f'File does not exist: {dst_pipeline}')
    elif os.path.exists(src_pipeline):
        try:
            result = subprocess.run(['diff', src_pipeline, dst_pipeline], capture_output=True)
            if result.returncode != 0:
                errors.append(f'pipeline.md content differs from .rick/wiki/mk2video_pipeline.md')
        except Exception as e:
            errors.append(f'Failed to diff pipeline.md: {str(e)}')

    # Test 5: original files still exist (not moved/deleted)
    originals = [
        os.path.join(project_root, '.rick', 'tools', 'duration_check.py'),
        os.path.join(project_root, '.rick', 'wiki', 'mk2video_pipeline.md'),
    ]
    for f in originals:
        if not os.path.exists(f):
            errors.append(f'Original file was deleted: {f}')

    result = {
        'pass': len(errors) == 0,
        'errors': errors
    }

    print(json.dumps(result))
    sys.exit(0 if result['pass'] else 1)

if __name__ == '__main__':
    main()
