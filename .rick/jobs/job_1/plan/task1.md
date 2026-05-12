# 依赖关系


# 任务名称
开发 `duration-check` Python CLI 工具

# 任务目标
实现一个 Python 命令行工具，读取 HyperFrames HTML 中每个带 `data-duration` 属性的元素，与对应 TTS 音频文件的实际时长进行比对，输出偏差报告。偏差 ≤200ms 为通过，否则列出需要修正的段落 ID 和偏差值，供 Claude Code 后续修正 HTML。

工具路径：`.rick/tools/duration_check.py`

# 关键结果
1. 完成 `duration_check.py`，支持命令行参数：`--html <index.html路径>` 和 `--audio-dir <音频目录路径>`
2. 工具能从 HTML 中解析所有 `data-segment-id` + `data-duration` 属性对
3. 工具能用 `soundfile` 或 `wave` 读取对应音频文件时长（秒），与 `data-duration` 对比
4. 偏差 ≤200ms 的段落输出 PASS，超出的输出 FAIL 并显示实际偏差值
5. 所有段落通过时退出码为 0，有 FAIL 时退出码为 1（方便脚本自动化）

# 测试方法
1. 创建一个包含两个段落的测试 HTML（`data-segment-id="s1" data-duration="2.5"` 和 `data-segment-id="s2" data-duration="3.0"`），准备对应音频文件，运行工具验证输出格式
2. 制造一个故意偏差 300ms 的音频，验证该段落输出 FAIL 且退出码为 1
3. 运行 `python .rick/tools/duration_check.py --help` 验证帮助信息完整可读
