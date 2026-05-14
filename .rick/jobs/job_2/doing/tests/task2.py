#!/usr/bin/env python3
import json
import sys
import os
import subprocess

def main():
    errors = []

    # tests/ -> doing/ -> job_2/ -> jobs/ -> .rick/ -> project_root (6 levels)
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))))

    skill_md = os.path.join(project_root, 'skills', 'mk2video', 'SKILL.md')
    old_skill = os.path.join(project_root, '.rick', 'skills', 'mk2video_workflow.md')

    # Test 1: Check YAML frontmatter contains name/version/description/allowed-tools
    if not os.path.exists(skill_md):
        errors.append(f'skills/mk2video/SKILL.md does not exist')
    else:
        try:
            result = subprocess.run(['head', '-10', skill_md], capture_output=True, text=True)
            header = result.stdout
            for field in ['name', 'version', 'description', 'allowed-tools']:
                if field not in header:
                    errors.append(f'SKILL.md frontmatter missing field: {field}')
        except Exception as e:
            errors.append(f'Failed to read SKILL.md header: {str(e)}')

    # Test 2: At least 3 references/ citations
    if os.path.exists(skill_md):
        try:
            result = subprocess.run(['grep', '-c', 'references/', skill_md], capture_output=True, text=True)
            count = int(result.stdout.strip()) if result.stdout.strip().isdigit() else 0
            if count < 3:
                errors.append(f'SKILL.md has only {count} references/ citations, need at least 3')
        except Exception as e:
            errors.append(f'Failed to count references/ in SKILL.md: {str(e)}')

    # Test 3: scripts/duration_check.py reference exists
    if os.path.exists(skill_md):
        try:
            result = subprocess.run(['grep', 'scripts/duration_check.py', skill_md], capture_output=True, text=True)
            if result.returncode != 0:
                errors.append('SKILL.md missing reference to scripts/duration_check.py')
        except Exception as e:
            errors.append(f'Failed to grep scripts/duration_check.py in SKILL.md: {str(e)}')

    # Test 4: At least 4 ## second-level headings
    if os.path.exists(skill_md):
        try:
            result = subprocess.run(['grep', '-c', '^##', skill_md], capture_output=True, text=True)
            count = int(result.stdout.strip()) if result.stdout.strip().isdigit() else 0
            if count < 4:
                errors.append(f'SKILL.md has only {count} ## headings, need at least 4')
        except Exception as e:
            errors.append(f'Failed to count ## headings in SKILL.md: {str(e)}')

    # Test 5: Old skill file still exists and contains redirect info
    if not os.path.exists(old_skill):
        errors.append(f'.rick/skills/mk2video_workflow.md does not exist')
    else:
        try:
            with open(old_skill, 'r') as f:
                content = f.read()
            # Check it contains some redirect/reference indication
            redirect_keywords = ['skills/mk2video', 'SKILL.md', '重定向', 'redirect', 'moved', '已迁移']
            if not any(kw in content for kw in redirect_keywords):
                errors.append('.rick/skills/mk2video_workflow.md exists but contains no redirect description')
        except Exception as e:
            errors.append(f'Failed to read .rick/skills/mk2video_workflow.md: {str(e)}')

    result = {
        'pass': len(errors) == 0,
        'errors': errors
    }

    print(json.dumps(result))
    sys.exit(0 if result['pass'] else 1)

if __name__ == '__main__':
    main()
