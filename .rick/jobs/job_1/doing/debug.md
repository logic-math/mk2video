## task1: 开发 duration-check Python CLI 工具

**分析过程 (Analysis)**:
- 项目根目录仅有 `hyperframes/` 目录，`.rick/tools/` 尚未存在，需新建
- 任务要求解析 HTML 中 `data-segment-id` + `data-duration` 属性对，与音频文件实际时长对比
- 选用标准库 `html.parser` + `wave` 解析，可选依赖 `soundfile`（优先使用），避免强依赖外部包
- 偏差阈值 200ms，超出则 FAIL，退出码 1；全部通过退出码 0

**实现步骤 (Implementation)**:
1. 创建目录 `.rick/tools/`
2. 实现 `duration_check.py`：`DurationParser`（HTMLParser 子类）提取所有 `(segment_id, duration)` 对
3. `get_audio_duration()` 优先用 `soundfile`，回退 `wave` 标准库
4. `find_audio_file()` 支持 .wav/.mp3/.ogg/.flac/.aac/.m4a 扩展名自动探测
5. 输出对齐表格：Segment / Status / Expected / Actual / Deviation(ms)
6. 缺失音频输出 MISSING，读取异常输出 ERROR，均计为 FAIL

**遇到的问题 (Issues)**:
- 无

**验证结果 (Verification)**:
- 测试命令：`python3 .rick/tools/duration_check.py --html /tmp/rick_test.html --audio-dir /tmp/rick_test_audio`
- 测试输出：
  ```
  Segment              Status   Expected(s)    Actual(s)    Deviation(ms)
  ----------------------------------------------------------------------
  s1                   PASS     2.500          2.500        0.0
  s2                   PASS     3.000          3.000        0.0
  s3                   FAIL     2.000          2.350        350.0
  Exit code: 1
  ```
  全部通过场景（去掉 s3）退出码为 0
- 结论：✅ 通过
