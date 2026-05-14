# Description: 验证 skill install.sh 是否正确安装了 symlink 到指定平台目录

import argparse
import json
import os
import sys


def check_symlink(platform_dir, skill_name, skill_dir):
    link = os.path.join(platform_dir, "skills", skill_name)
    if not os.path.islink(link):
        return False, f"{link} 不是 symlink 或不存在"
    target = os.readlink(link)
    if target != skill_dir:
        return False, f"{link} 指向 {target}，期望 {skill_dir}"
    return True, f"{link} -> {skill_dir} ✓"


def main():
    parser = argparse.ArgumentParser(description="验证 skill install.sh 安装结果")
    parser.add_argument("--skill-dir", default="", help="skill 包绝对路径")
    parser.add_argument("--skill-name", default="", help="skill 名称")
    parser.add_argument("--platform-dir", default="", help="平台目录，如 ~/.claude 或 ~/.codex")
    parser.add_argument("--test", action="store_true", help="运行内置自测")
    args = parser.parse_args()

    if args.test:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = os.path.join(tmp, "my-skill")
            os.makedirs(skill_dir)
            platform_dir = os.path.join(tmp, ".claude")
            os.makedirs(os.path.join(platform_dir, "skills"))
            link = os.path.join(platform_dir, "skills", "my-skill")
            os.symlink(skill_dir, link)
            ok, msg = check_symlink(platform_dir, "my-skill", skill_dir)
            assert ok, f"自测失败: {msg}"
            # stale symlink
            os.remove(link)
            os.symlink("/wrong/path", link)
            ok, msg = check_symlink(platform_dir, "my-skill", skill_dir)
            assert not ok, "自测：stale symlink 应返回 False"
        result = {"pass": True, "result": "self-test passed", "errors": []}
        print(json.dumps(result))
        return

    platform_dir = os.path.expanduser(args.platform_dir)
    ok, msg = check_symlink(platform_dir, args.skill_name, args.skill_dir)
    result = {"pass": ok, "result": msg, "errors": [] if ok else [msg]}
    print(json.dumps(result))
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
