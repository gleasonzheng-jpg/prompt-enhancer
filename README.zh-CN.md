<div align="center">

# prompt-enhancer

**面向 AI Agent 的结构化提示词增强 Skill（`SKILL.md`）：补齐执行缺口、绝不篡改原意、绝不臆造事实**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3](https://img.shields.io/badge/Python-3%20纯标准库-3776AB?logo=python&logoColor=white)](./scripts/validate_output.py)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-10B981)](./SKILL.md)
[![Compatible](https://img.shields.io/badge/支持-Claude%20Code%20%7C%20Codex%20%7C%20Antigravity-6366F1)](#快速开始)

<p>
  <a href="./README.md">English</a> · <strong>简体中文</strong>
</p>

</div>

---

## 为什么需要它

市面上大多数提示词优化工具会“过度发挥”——擅自帮用户加需求、把简单查询扩写成深度报告，甚至用脑补填补缺失事实。**prompt-enhancer** 遵循严格克制的预处理原则：先锁定核心意图，只补齐影响执行的缺口（任务、约束、输出、验收），所有未知事实一律标为 `【待确认：…】`，并通过纯标准库脚本做确定性自检后再交付。

![prompt-enhancer 架构预览](./assets/preview.svg)

---

## 核心特性与流程

- **双模式运行**：
  - **自动预处理模式（Auto 模式）**：配合全局规则（如 `GEMINI.md` / `CLAUDE.md`）在日常对话自动触发，轻量化改写后即刻执行；遇到关键缺失则先列待确认清单。
  - **完整审阅模式（Full 模式）**：以 `/增强`、`增强提示词：` 开头时触发，严格执行五步流程、读取规则/模板、运行 `scripts/validate_output.py` 自检，并按固定三块输出。
- **不臆造、不越权**：只补“不补会导致目标 Agent 猜错”的信息；需要用户拍板或缺失的事实一律进 `【待确认：…】`。
- **多档位与多目标适配**：支持 `light` / `standard` / `deep` 三档改写、四大目标模板（`generic` / `coding` / `writing` / `research`）、`markdown` / `json` 输出及 `redact` 隐私打码模式（见 [config.md](./config.md)）。
- **确定性自检脚本（[validate_output.py](./scripts/validate_output.py)）**：纯 Python 3 标准库实现，校验三块顺序、首行有效任务、禁用套话、可判定输出、孤立占位、四列变更追溯与增幅预算。

```mermaid
flowchart LR
    A["原始提示词 + 可选上下文"] --> B["1. 接收输入与模式"]
    B --> C["2. 一句话锁定核心意图"]
    C --> D["3. 四类缺口扫描 (任务/约束/输出/歧义)"]
    D --> E["4. 定向改写 + 缺失占位"]
    E --> F["5. 生成固定三块结果"]
    F --> G{"scripts/validate_output.py"}
    G -->|"通过"| H["交付增强版提示词"]
    G -->|"首次未过"| E
    G -->|"二次仍未过"| I["输出原文 + 失败原因"]
```

---

## 效果样例（改写前后对比）

**原始输入**

```text
增强提示词：用 Python 写一个函数，读 CSV 统计每行的词数
```

**完整模式输出（节选自 [output-template.md](./references/output-template.md)）**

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
<summary>查看确定性自检脚本输出示例（validate_output.py JSON 报告）</summary>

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

## 快速开始

### 1. 安装到 Agent Skills 目录

```bash
git clone https://github.com/gleasonzheng-jpg/prompt-enhancer.git

# 软链到 Antigravity / Gemini 配置目录
ln -s "$(pwd)/prompt-enhancer" ~/.gemini/config/skills/prompt-enhancer

# 或复制到 Claude Code / Codex / WorkBuddy
cp -R prompt-enhancer ~/.claude/skills/prompt-enhancer
```

### 2. 可选：配置全局自动预处理规则（Auto 模式）

在全局 `GEMINI.md`、`CLAUDE.md` 或用户规则中添加：

```markdown
在每次收到非闲聊指令时，先调用 `prompt-enhancer` Skill（`SKILL.md`）对输入做结构化增强：
- 若存在 `【待确认：…】` 待确认项，先展示增强版与待确认清单，确认后再执行。
- 若无待确认项且意图明确，简短展示增强版后直接继续执行任务。
```

### 3. 单独运行自检脚本

```bash
python3 scripts/validate_output.py \
  --input output.md \
  --original raw_prompt.txt \
  --tier standard \
  --mode markdown
```

退出码 `0` 表示全部校验通过，`1` 表示存在未达标项。

---

## 目录结构

```text
prompt-enhancer/
├── SKILL.md                          # Skill 主指令（Auto / Full 双模式与五步流程）
├── config.md                         # 默认参数、档位对照、目标模板、禁用套话与术语表
├── assets/
│   └── preview.svg                   # 架构预览图
├── references/
│   ├── enhancement-rules.md          # 五条优先级增强规则与正/反例
│   └── output-template.md            # Markdown / JSON 输出模板与示例对照
├── scripts/
│   └── validate_output.py            # 确定性输出自检脚本（Python 3 纯标准库）
├── evals/
│   └── evals.json                    # 典型、边界、异常三类回归测试用例
├── LICENSE
├── README.md
└── README.zh-CN.md
```

---

## 隐私与边界

- 本 Skill 本身不联网、不写文件、不调用第三方接口、不记录日志。
- `local-only` 指不产生额外外发与留存（原文交给当前会话模型处理不可避免）；若原文含密钥、手机号、身份证号等敏感信息，请使用 `隐私: redact` 模式或自行打码。

---

## 系列 Skill 导航

完整合集见 [gleasonzheng-jpg](https://github.com/gleasonzheng-jpg)：

| Skill | 核心功能 | 传送门 |
|---|---|---|
| **prompt-enhancer** | 结构化提示词增强器与确定性自检 | [仓库](./README.zh-CN.md) · [English](./README.md) |
| **wechat-video-digest** | 微信公众号视频与长文深度总结沉淀（Obsidian） | [仓库](https://github.com/gleasonzheng-jpg/wechat-video-digest/blob/main/README.zh-CN.md) · [English](https://github.com/gleasonzheng-jpg/wechat-video-digest) |
| **xhs-science-digest** | 小红书科普视频与图文深度核查沉淀（Obsidian） | [仓库](https://github.com/gleasonzheng-jpg/xhs-science-digest/blob/main/README.zh-CN.md) · [English](https://github.com/gleasonzheng-jpg/xhs-science-digest) |
| **chat-digest** | 微信 / QQ 跨平台本地聊天日报与信号提取 | [仓库](https://github.com/gleasonzheng-jpg/chat-digest/blob/main/README.zh-CN.md) · [English](https://github.com/gleasonzheng-jpg/chat-digest) |
| **todo-sync** | 聊天待办自动抽取去重、标准 outbox 与 QQ 官方机器人 | [仓库](https://github.com/gleasonzheng-jpg/todo-sync/blob/main/README.zh-CN.md) · [English](https://github.com/gleasonzheng-jpg/todo-sync) |

## License

[MIT](./LICENSE)
