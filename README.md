# prompt-enhancer

一个面向 AI Agent 的**提示词增强 Skill**：把表达不清、过于口语化或遗漏关键约束的原始提示词，在不改变核心意图的前提下，改写为清晰、具体、可直接交给目标 Agent 执行的版本。

> **核心原则**：不改变原始意图、不替用户拍板、不臆造事实——所有缺失的关键信息一律用 `【待确认：…】` 占位。

## 核心特性

- **双模式运行**：
  - **自动预处理模式（Auto 模式）**：配合全局规则在每轮对话自动触发，轻量化完成意图锁定与缺口补齐；无待确认项时简短展示后直接执行，有待确认项时先确认再执行。
  - **完整审阅模式（Full 模式）**：以 `/增强`、`增强提示词：` 开头，或明确要求改写提示词时触发；严格执行五步流程与确定性自检，按固定三块（**增强版 → 变更说明 → 待确认项**）输出。
- **五步顺序流程**：接收输入 → 锁定意图 → 缺口扫描（任务/约束/输出/歧义）→ 定向改写（五条优先级规则）→ 输出与自检。
- **可控改写幅度**：支持 `light` / `standard` / `deep` 三档增强，并设置改写增幅上限，防止过度扩写或跑偏。
- **多目标 Agent 适配**：内置 `generic` / `coding` / `writing` / `research` 四类输出模板，支持 `markdown`（人读复制）与 `json`（pipeline handoff）两种输出格式。
- **确定性自检脚本**：自带纯 Python 标准库编写的 `scripts/validate_output.py`，自动校验结构顺序、有效任务行、禁用套话、可判定输出、孤立占位、变更追溯及增幅预算。

## 目录结构

```text
prompt-enhancer/
├── SKILL.md                          # Skill 主指令（触发条件、运行模式、五步流程、错误处理）
├── config.md                         # 默认参数、档位对照、目标 Agent 模板、禁用套话与术语表
├── references/
│   ├── enhancement-rules.md          # 五条增强规则、正/反例与冲突优先级
│   └── output-template.md            # Markdown / JSON 输出模板、异常场景与示例对照
├── scripts/
│   └── validate_output.py            # 确定性输出自检脚本（Python 3 纯标准库）
├── evals/
│   └── evals.json                    # 典型、边界、异常三类回归测试用例
├── LICENSE
└── README.md
```

## 安装方式

将本仓库克隆或复制到你的 Agent Skills 目录中即可：

```bash
# 示例：克隆到本地（以实际 Agent 的 skills 目录为准）
git clone https://github.com/gleasonzheng-jpg/prompt-enhancer.git

# 例如安装到 Antigravity / Gemini 配置目录
ln -s "$(pwd)/prompt-enhancer" ~/.gemini/config/skills/prompt-enhancer

# 或复制到 Claude Code / WorkBuddy 等支持 SKILL.md 规范的 skills 目录
cp -R prompt-enhancer ~/.claude/skills/prompt-enhancer
```

### 可选：配置全局自动预处理规则（Auto 模式）

如果希望 Agent 在每次收到非闲聊指令时自动执行预处理，可在全局规则（如 `GEMINI.md`、`CLAUDE.md` 或用户规则）中加入：

```markdown
# 自动提示词增强规则

在每次收到用户消息时（纯闲聊或用户明确要求跳过增强时除外），先调用 `prompt-enhancer` Skill 对原始输入做结构化增强：
1. 若包含关键待确认项（`【待确认：…】`），先展示增强版提示词与待确认清单，等待确认后再执行。
2. 若无待确认项且意图明确，简短展示增强后的提示词，随后直接继续执行任务。
```

## 使用示例

### 1. 完整审阅模式

直接输入触发前缀（可附可选上下文行）：

```text
增强提示词：用 Python 写一个函数，读 CSV 统计每行的词数
目标 Agent: coding; 档位: standard; 输出: markdown
```

Agent 会按固定三块顺序输出：
1. **增强版**：完整、可直接整段复制给目标 Agent 的提示词
2. **变更说明**：四列表格（位置 / 原文 / 改动 / 依据），逐条可追溯
3. **待确认项**：所有需要补充或拍板的 `【待确认：…】` 清单

### 2. 运行确定性自检脚本

`scripts/validate_output.py` 仅依赖 Python 3 标准库，可直接校验模型生成的增强结果：

```bash
python3 scripts/validate_output.py \
  --input output.md \
  --original raw_prompt.txt \
  --tier standard \
  --mode markdown
```

退出码 `0` 表示全部检查通过，`1` 表示存在未达标项，同时在 stdout 输出 JSON 报告。

## 隐私边界

- 本 Skill 本身不额外联网、不写文件、不调用第三方接口、不记录日志。
- `local-only` 模式指不产生额外的外发与留存；由于增强过程本身需由当前会话模型完成，若原文包含密钥、手机号、身份证号等敏感信息，请先使用 `隐私: redact` 模式或自行打码。

## License

[MIT](./LICENSE)
