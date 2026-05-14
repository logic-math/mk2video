#!/usr/bin/env python3
import json
import sys
import os
import subprocess
import stat

def main():
    errors = []

    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))))
    install_sh = os.path.join(project_root, 'skills', 'mk2video', 'install.sh')

    # Test 1: 文件存在且可执行
    if not os.path.exists(install_sh):
        errors.append(f'install.sh does not exist at {install_sh}')
    else:
        st = os.stat(install_sh)
        if not (st.st_mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)):
            errors.append('install.sh is not executable')

    # Test 2: bash 语法检查
    try:
        result = subprocess.run(['bash', '-n', install_sh], capture_output=True, text=True)
        if result.returncode != 0:
            errors.append(f'install.sh syntax error: {result.stderr.strip()}')
    except Exception as e:
        errors.append(f'Failed to run bash -n on install.sh: {str(e)}')

    # Test 3: 模拟 claude 存在时创建 symlink
    test_home = '/tmp/test_claude_install'
    symlink_path = os.path.join(test_home, '.claude', 'skills', 'mk2video')
    try:
        os.makedirs(os.path.join(test_home, '.claude'), exist_ok=True)
        # 清理旧 symlink 保证首次创建测试干净
        if os.path.lexists(symlink_path):
            os.remove(symlink_path)
        env = os.environ.copy()
        env['HOME'] = test_home
        result = subprocess.run(['bash', install_sh], capture_output=True, text=True, env=env)
        print(f'[run1 stdout]: {result.stdout.strip()}', file=sys.stderr)
        print(f'[run1 stderr]: {result.stderr.strip()}', file=sys.stderr)
        if not os.path.lexists(symlink_path):
            errors.append(f'symlink not created at {symlink_path} (exit={result.returncode})')
    except Exception as e:
        errors.append(f'Failed to run install.sh with simulated claude: {str(e)}')

    # Test 4: 幂等性 — 重复运行不报错
    try:
        env = os.environ.copy()
        env['HOME'] = test_home
        result = subprocess.run(['bash', install_sh], capture_output=True, text=True, env=env)
        print(f'[run2 stdout]: {result.stdout.strip()}', file=sys.stderr)
        if result.returncode != 0:
            errors.append(f'install.sh not idempotent, exit={result.returncode} on second run')
        if not os.path.lexists(symlink_path):
            errors.append(f'symlink missing after second run at {symlink_path}')
    except Exception as e:
        errors.append(f'Failed idempotency test: {str(e)}')

    # Test 5: 在实际环境中运行（当前机器有 claude）
    try:
        result = subprocess.run(['bash', install_sh], capture_output=True, text=True)
        print(f'[real run stdout]: {result.stdout.strip()}', file=sys.stderr)
        if result.returncode != 0:
            errors.append(f'install.sh failed in real environment, exit={result.returncode}')
        real_symlink = os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'mk2video')
        if not os.path.lexists(real_symlink):
            errors.append(f'real claude symlink not created at {real_symlink}')
    except Exception as e:
        errors.append(f'Failed to run install.sh in real environment: {str(e)}')

    result = {
        'pass': len(errors) == 0,
        'errors': errors
    }

    print(json.dumps(result))
    sys.exit(0 if result['pass'] else 1)

if __name__ == '__main__':
    main()
