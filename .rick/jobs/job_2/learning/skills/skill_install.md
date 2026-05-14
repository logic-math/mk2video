# Skill 包安装脚本编写技能

## 适用场景

当需要为一个新的 skill 包编写 `install.sh`，使其能自动注册到 Claude Code 和/或 Codex CLI 时使用。

## 执行步骤

1. **确定 skill 目录位置**: 读取 `skills/<name>/` 目录结构，确认 `SKILL.md` 存在

2. **编写 install.sh 核心逻辑**:
   - 用 `BASH_SOURCE[0]` + `cd "$(dirname ...)" && pwd` 获取脚本所在绝对路径作为 `SKILL_DIR`（这样 symlink 目标始终指向真实路径）
   - 检测 Claude Code：`which claude 2>/dev/null` 或 `[ -d "$HOME/.claude" ]`，二者满足其一即可
   - 检测 Codex CLI：`which codex 2>/dev/null` 或 `[ -d "$HOME/.codex" ]`
   - 两者均未检测到时 exit 1

3. **实现幂等 install_symlink 函数**:
   ```bash
   install_symlink() {
     local link="$1/skills/$SKILL_NAME"
     mkdir -p "$1/skills"
     # 已正确安装则跳过
     if [ -L "$link" ] && [ "$(readlink "$link")" = "$SKILL_DIR" ]; then
       echo "✓ $link 已安装，跳过"; return 0
     fi
     # stale symlink 或其他文件则先删除
     [ -L "$link" ] && rm "$link"
     ln -s "$SKILL_DIR" "$link"
     echo "✓ 已创建 symlink: $link -> $SKILL_DIR"
   }
   ```

4. **赋予可执行权限并验证**:
   ```bash
   chmod +x skills/<name>/install.sh
   bash -n skills/<name>/install.sh   # 语法检查
   bash skills/<name>/install.sh       # 实际运行
   ```

5. **验证 symlink 正确创建**:
   ```bash
   ls -la ~/.claude/skills/<name>   # 确认是 symlink 且指向正确
   ```

## 工具依赖

| 工具 | 用途 |
|------|------|
| `bash -n <script>` | 脚本语法检查，exit 0 表示无语法错误 |
| `readlink <link>` | 读取 symlink 目标，用于幂等验证 |
| `which <cmd>` | 检测命令是否在 PATH 中 |

## 关键约束

- **路径**: 用 `BASH_SOURCE[0]` 获取脚本路径，不用 `$0`（`$0` 在 source 时不可靠）
- **幂等**: 先检查 symlink 是否已存在且目标正确，是则跳过，否则重建（先删后建）
- **set -euo pipefail**: 任何错误立即退出，避免静默失败

## 示例

`skills/mk2video/install.sh` 是标准实现参考，可直接作为模板复制后修改 `SKILL_NAME` 变量。
