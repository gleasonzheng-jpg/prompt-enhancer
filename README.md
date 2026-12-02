<div align="center">

# prompt-enhancer

**An AI Agent Skill (`SKILL.md`) that rewrites vague prompts into clear, executable specs without altering user intent or fabricating facts · AI 提示词增强 Skill**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3](https://img.shields.io/badge/Python-3%20Stdlib%20Only-3776AB?logo=python&logoColor=white)](./scripts/validate_output.py)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-10B981)](./SKILL.md)
[![Compatible](https://img.shields.io/badge/Works%20With-Claude%20Code%20%7C%20Codex%20%7C%20Antigravity-6366F1)](#quick-start)

<p>
  <strong>English</strong> · <a href="./README.zh-CN.md">简体中文</a>
</p>

</div>

---

## Why This Exists

Most prompt optimizers over-rewrite your request — adding unasked goals, changing technical names, or guessing missing facts instead of asking. **prompt-enhancer** acts as a disciplined pre-execution filter: it locks your core intent first, fills only structural gaps (task, constraints, output format, acceptance criteria), marks every unknown with `【待确认：…】`, and validates the output deterministically before delivery.

![prompt-enhancer preview](./assets/preview.svg)

---

## Key Features & Workflow

- **Dual Execution Modes**:
  - **Auto Mode**: Lightweight in-memory pass triggered by global rules (`GEMINI.md` / `CLAUDE.md`) — outputs a brief enhanced prompt and runs immediately when no open questions exist, or pauses for confirmation when critical gaps are detected.
  - **Full Review Mode** (`/增强` or `增强提示词：`): Strictly runs the 5-step pipeline, reads rule/template references, executes `scripts/validate_output.py`, and renders the 3-block audit format.
- **Zero-Hallucination Guardrails**: Never invents URLs, library choices, dates, or requirements; every user decision becomes an explicit `【待确认：…】` item.
- **Configurable Tiers & Targets**: Supports `light` / `standard` / `deep` tiers, `generic` / `coding` / `writing` / `research` templates, `markdown` / `json` output formats, and `local-only` / `redact` privacy modes (`config.md`).
- **Deterministic Self-Check (`scripts/validate_output.py`)**: Pure Python 3 standard-library validator verifying block order, non-empty task line, banned fluff phrases, verifiable output sections, orphan placeholders, change traceability, and character growth limits (`max(60%, 200 chars)` for `light`/`standard`, `100%` for `deep`).

```mermaid
flowchart LR
    A["Raw Prompt + Optional Context"] --> B["1. Capture Input & Mode"]
    B --> C["2. Lock 1-Sentence Core Intent"]
    C --> D["3. Gap Scan (Task / Rules / Output / Ambiguity)"]
    D --> E["4. Targeted Rewrite + Unknown Placeholders"]
    E --> F["5. Render 3-Block Output"]
    F --> G{"scripts/validate_output.py"}
    G -->|"Pass"| H["Deliver Enhanced Spec"]
    G -->|"Fail once"| E
    G -->|"Fail twice"| I["Return Raw Prompt + Error"]
```

---

## Example Output (Before & After)

**Before (Raw Input)**

```text
增强提示词：用 Python 写一个函数，读 CSV 统计每行的词数
```

**After (Full Mode Output — from `references/output-template.md`)**

```markdown
## 增强版

用 Python 编写一个函数，读取 CSV 文件并统计每一行的词数。
约束：仅用标准库（csv、re）；函数需可直接调用，不执行顶层代码。
输出：一个函数定义（含类型注解与 docstring）+ 一段调用示例；语言：中文注释。
验收：对空行返回 0；对含标点的行按空白分词计数。

## 变更说明

| 位置 | 原文 | 改动 | 依据 |
|---|---|---|---|
| 约束 | 无 | 补齐仅用标准库与无顶层代码约束 | 规则 3 明确约束（默认假设，可改） |
| 输出 | 无 | 明确函数定义、类型注解、docstring 与示例 | 规则 3 明确输出格式（可推断） |
| 验收 | 无 | 补充空行与标点分词可判定规则 | 规则 3 明确验收标准 |

## 待确认项

- 【待确认：是否必须用 pandas？默认按标准库处理】
```

<details>
<summary>View deterministic self-check JSON report (validate_output.py)</summary>

```json
{
  "passed": true,
  "summary": {
    "passed": 8,
    "failed": 0,
    "total": 8
  },
  "checks": [
    {"name": "三块齐全", "passed": true, "detail": "增强版/变更说明/待确认项 均在"},
    {"name": "三块顺序正确", "passed": true, "detail": "实际顺序: 增强版 → 变更说明 → 待确认项"},
    {"name": "增强版首行为有效任务行", "passed": true, "detail": "首行: 用 Python 编写一个函数，读取 CSV 文件并统计每一行的词数。"},
    {"name": "无禁用套话", "passed": true, "detail": ""},
    {"name": "输出格式可判定", "passed": true, "detail": "含输出/格式/验收段"},
    {"name": "增强版占位逐条列入待确认项", "passed": true, "detail": "增强版占位 0 处,均已列出"},
    {"name": "变更逐条可追溯", "passed": true, "detail": "3 行四列变更"},
    {"name": "新增未超限(standard: max(原文×60%, 200字))", "passed": true, "detail": "原文 27 字 → 增强 136 字,新增 109 字(404%),预算 200 字"}
  ]
}
```

</details>

---

## Quick Start

### 1. Install into Your Agent Skills Directory

```bash
git clone https://github.com/gleasonzheng-jpg/prompt-enhancer.git

# Symlink for Antigravity / Gemini CLI
ln -s "$(pwd)/prompt-enhancer" ~/.gemini/config/skills/prompt-enhancer

# Or copy to Claude Code / Codex / WorkBuddy
cp -R prompt-enhancer ~/.claude/skills/prompt-enhancer
```

### 2. Optional: Enable Auto Mode in Global Rules

Add to your global `GEMINI.md`, `CLAUDE.md`, or user rules:

```markdown
Before executing non-trivial user requests, run `prompt-enhancer` (`SKILL.md`):
- If open questions (`【待确认：…】`) remain, present the enhanced prompt and questions for confirmation first.
- If intent is clear, briefly show the enhanced prompt and proceed immediately.
```

### 3. Run the Standalone Validator

```bash
python3 scripts/validate_output.py \
  --input output.md \
  --original raw_prompt.txt \
  --tier standard \
  --mode markdown
```

Exit code `0` means all checks passed; `1` means one or more guardrails failed.

---

## Repository Structure

```text
prompt-enhancer/
├── SKILL.md                          # Main skill workflow (Auto & Full modes, 5-step pipeline)
├── config.md                         # Default tiers, target templates, banned phrases, glossary
├── assets/
│   └── preview.svg                   # Architecture preview graphic
├── references/
│   ├── enhancement-rules.md          # 5 prioritized rewriting rules with positive/negative examples
│   └── output-template.md            # Markdown & JSON handoff templates and reference examples
├── scripts/
│   └── validate_output.py            # Deterministic output validator (Python 3 stdlib only)
├── evals/
│   └── evals.json                    # Regression test cases (typical, boundary, empty input)
├── LICENSE
├── README.md
└── README.zh-CN.md
```

---

## Privacy & Boundaries

- Zero external network calls, zero telemetry, zero local logging or file writes from the skill itself.
- `local-only` means no extra data leaves your session beyond sending the prompt to your active LLM; for sensitive secrets (API keys, phone numbers, IDs), use `隐私: redact` or mask before sending.

---

## Related Agent Skills

Explore the complete suite at [gleasonzheng-jpg](https://github.com/gleasonzheng-jpg):

| Skill | Focus | Links |
|---|---|---|
| **prompt-enhancer** | Intent-preserving prompt optimizer & deterministic validator | [Repo](https://github.com/gleasonzheng-jpg/prompt-enhancer) · [中文](./README.zh-CN.md) |
| **wechat-video-digest** | WeChat articles & videos → fact-checked Obsidian notes | [Repo](https://github.com/gleasonzheng-jpg/wechat-video-digest) · [中文](https://github.com/gleasonzheng-jpg/wechat-video-digest/blob/main/README.zh-CN.md) |
| **xhs-science-digest** | Xiaohongshu science posts → verified Obsidian cards | [Repo](https://github.com/gleasonzheng-jpg/xhs-science-digest) · [中文](https://github.com/gleasonzheng-jpg/xhs-science-digest/blob/main/README.zh-CN.md) |
| **chat-digest** | Cross-platform WeChat & QQ local daily chat digest | [Repo](https://github.com/gleasonzheng-jpg/chat-digest) · [中文](https://github.com/gleasonzheng-jpg/chat-digest/blob/main/README.zh-CN.md) |
| **todo-sync** | Actionable todo extractor, outbox contract & guarded QQ bot | [Repo](https://github.com/gleasonzheng-jpg/todo-sync) · [中文](https://github.com/gleasonzheng-jpg/todo-sync/blob/main/README.zh-CN.md) |

## License

[MIT](./LICENSE)
