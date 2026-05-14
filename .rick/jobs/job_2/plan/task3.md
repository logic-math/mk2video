# 依赖关系
task2

# 任务名称
编写 install.sh 安装脚本

# 任务目标
编写 `skills/mk2video/install.sh`，自动检测当前机器上是否安装了 Claude Code 和/或 Codex CLI，并分别将 skill 注册到对应系统中。Claude Code 通过 symlink 注册到 `~/.claude/skills/mk2video`，Codex CLI 通过 symlink 注册到 `~/.codex/skills/mk2video`。脚本需要幂等（重复执行不出错）且有清晰的输出提示。

安装逻辑：
- 检测 Claude Code：`which claude` 或 `ls ~/.claude/` 
- 检测 Codex CLI：`which codex` 或 `ls ~/.codex/`
- 对每个检测到的平台，创建 symlink（如目标已存在则先删除再创建）
- 如果两者都未检测到，打印警告并退出（exit 1）
- 打印每步操作的状态（✓ 或 ✗）

# 关键结果
1. `skills/mk2video/install.sh` 文件存在，有可执行权限（chmod +x）
2. 脚本正确检测 claude 和 codex 的安装状态（检测逻辑：`which claude 2>/dev/null` + `[ -d ~/.claude ]`）
3. 当 Claude Code 存在时，创建 `~/.claude/skills/mk2video -> <skill_dir>` symlink
4. 当 Codex CLI 存在时，创建 `~/.codex/skills/mk2video -> <skill_dir>` symlink
5. 脚本幂等：重复运行时先检查 symlink 是否已存在且指向正确，正确则打印"已安装"跳过，不正确则重建

# 测试方法
1. 运行 `ls -la skills/mk2video/install.sh` 确认文件存在且可执行（权限包含 x）
2. 运行 `bash -n skills/mk2video/install.sh` 确认脚本语法无错误（exit 0）
3. 在测试目录中模拟 claude 存在：`mkdir -p /tmp/test_claude_install && HOME=/tmp/test_claude_install mkdir -p /tmp/test_claude_install/.claude && bash skills/mk2video/install.sh`，确认 `/tmp/test_claude_install/.claude/skills/mk2video` symlink 被创建
4. 重复运行上述命令，确认脚本幂等（不报错，输出"已安装"或类似）
5. 运行 `bash skills/mk2video/install.sh` 在实际环境中确认至少安装到 claude（因当前机器有 claude）
