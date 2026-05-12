# mk2video 系统设计 RFC

- **文档编号**：RFC-mk2video-001
- **创建时间**：2026-05-10
- **思考主体**：sunquan
- **状态**：草稿，待用户审核

---

## 1. Subject（澄清问题）

### 现状

用户写完讲稿后亲自录制视频、做成课程，整个过程人工完成，感到疲惫。

### 期望

只写 Markdown 讲稿，专注于思考；录制视频及后续传播完全自动化；要求有复杂演示动画、音画同步等专业视频体验。

### 差距

缺少一套从 Markdown 自动生成可对外传播的视频课程的工作流程。

---

## 2. Perspective（假设视角）

### 选定工具

HyperFrames（HeyGen 开源，14,100+ stars，Apache 2.0，v0.4.4）

### 核心假设

HTML 比 PPT 更灵活，可以渲染出更自由的内容，适合制作高质量视频。

### 系统分工

- HyperFrames 提供 CLI 基础设施（TTS、转录、渲染）
- Claude Code 承担胶水层角色（Markdown 解析、HTML+GSAP 生成、时长映射）

### 概念地图（用户描述）

```
markdown → 脚本段落列表（旁白文字 + 动画描述）→ TTS音频文件 → HTML合成文件 → 视频
```

### 关键设计决策

1. **粒度**：一段旁白文字配一段动画区间
2. **Single source of truth**：Markdown
3. **TTS 方案**：HyperFrames 内置 Kokoro，中文声音 `zf_xiaoni`
4. **音画同步精度**：人发现不了为标准（≤200ms 偏差可接受）
5. **流水线顺序**：先 TTS 获得实际时长 → 再填入 HTML `data-duration`（这是音画同步的核心依赖）

### 融贯性检验

- **自洽**：动画描述完全由 Markdown 语义决定，不依赖 TTS 时长；TTS 只影响 `data-duration` 的值，不影响动画内容
- **他洽**：Kokoro TTS 完全 deterministic（同一文本三次生成，时长/样本数/MD5 完全一致，差值为0）
- **续洽**：HyperFrames 有完整工作流支持 TTS → transcript.json → `data-duration` 映射

---

## 3. Judgment（矛盾判断）

### 主要矛盾

"AI 生成动画质量的不确定性" 与 "用户期望低干预成本" 之间的张力。

具体：Claude Code 生成 HTML+GSAP 动画的质量不稳定，用户需要审查和修改，但每次修改成本必须足够低。

### 矛盾验证

- **根本性**：解决了"修改成本"，整个自动化目标才成立
- **全局性**：影响整条流水线的可用性
- **决定性**：用户是否愿意使用这个系统，取决于修改成本是否可接受

### 选择的控制手段

- **首次生成**：全量生成（Markdown → TTS 全量 → HTML 全量 → render）
- **迭代修改**：局部修改（只改有问题的段落 HTML+GSAP，不重跑 TTS）
- **修改成本目标**：10 分钟内

### 排除的选项

- **排除"模板约束动画"**：牺牲动画灵活性，与"复杂演示动画"的原始需求冲突
- **排除"Markdown 加动画指令"**：让用户在写讲稿时额外思考动画，偏离"只专注思考内容"的目标
- **排除"全量重生成用于迭代"**：修改一处就重跑全部 TTS 成本太高

---

## 4. Critique（过程批判）

### 核心假设清单

1. Kokoro 中文 TTS 质量足够好（未实际试听验证）
2. Claude Code 生成的 GSAP 动画首次质量可接受（未实际测试）
3. 局部修改不破坏音画同步（依赖 duration-check 工具保证）
4. kokoro-onnx 版本兼容性（`lang="zh"` 参数支持取决于版本）

### 逻辑漏洞及处理

- **漏洞1（局部修改时间对齐）**：解决方案是新增 `duration-check` CLI 工具，验证每段 `data-duration` 与实际 TTS 音频时长是否一致（≤200ms），不一致则 Claude Code 修正
- **漏洞2（Kokoro CLI 中文支持）**：Python 脚本已有版本兼容保护逻辑，问题是 kokoro-onnx 版本兼容性，不是 HyperFrames 设计缺陷；风险可接受

### 良质确认

- **用户喜欢的**：写讲稿，与 AI 深度对话
- **用户不喜欢的**：排版、对着镜头录制
- **关于"调试 AI 流水线"的判断**：完全异步化操作，可以用手机/电脑，在对话中完成，比直接操作效率高太多——不是把一个麻烦换成另一个麻烦，而是把"同步/必须在镜头前"换成了"异步/随时随地的对话式工作"，符合用户真正喜欢的工作方式。

### 传播问题

[本阶段未完成，需补充]

---

## 5. 完整流水线架构

```
首次生成（全量）：
Markdown
  → [Claude Code] 解析段落，生成脚本段落列表（旁白文字 + 动画描述）
  → [hyperframes tts] 每段旁白生成音频，获得实际时长（durationSeconds）
  → [Claude Code] 生成 HTML + GSAP 动画（data-duration = TTS实际时长）
  → [duration-check] 验证每段 data-duration ≤200ms 偏差
  → [hyperframes render] 渲染 MP4

修改迭代（局部）：
用户指出问题段落
  → [Claude Code] 只修改对应段落 HTML+GSAP（不重跑 TTS）
  → [duration-check] 重新验证对齐
  → [hyperframes render] 重新渲染 MP4
```

---

## 6. 下一步行动

- [ ] 实际测试 Kokoro `zf_xiaoni` 中文声音质量
- [ ] 开发 `duration-check` CLI 工具（验证 `data-duration` 与 TTS 实际时长对齐）
- [ ] 实现 Claude Code skill：Markdown → 脚本段落列表 → TTS → HTML+GSAP → render 完整流水线
- [ ] 处理 kokoro-onnx 版本兼容性问题（确保 `lang="zh"` 正确传递或回退）
- [ ] 后续：解决"传播"自动化问题 [本阶段未完成，需补充]
