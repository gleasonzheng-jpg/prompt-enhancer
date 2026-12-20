# Prompt Enhancer · AEON

**One intent. Any model.**
Adaptive AI Intent & Execution Optimization Layer

[简体中文](README.zh-CN.md) · [MIT](LICENSE) · [Migration](CHANGELOG.md) · [Evidence](docs/evaluation.md) · [Compatibility](docs/compatibility.md)

Prompt Enhancer helps an agent decide when to leave a request alone, ask a question or prepare a clearer handoff. A request to improve a prompt grants no permission to carry out its contents. Adaptive, Efficient, Educational, Portable and Faithful are design goals. Efficiency gains remain unmeasured.

## Install from this checkout

Use a fresh directory under a trusted [Agent Skills](https://agentskills.io/specification) root. The example uses an isolated directory. Replace the root only when installing deliberately. Keep the final directory name.

```sh
root="$(mktemp -d)"
dest="$root/prompt-enhancer"
mkdir "$dest" && cp -R SKILL.md LICENSE config.md references scripts "$dest/"
python3 "$dest/scripts/policy.py" plan --legacy --intent edit --target gpt-5.4
```

The core is a Markdown skill for an existing agent. Reload that agent and check its skill list after installing into its documented root. No special IDE, account, sync service, MCP server or model gateway required. The optional standard-library helpers use Python 3.9+. The plan command classifies supplied flags and returns advice. It never invokes a model or performs a task. To test a clean installation and removal use `sh tests/smoke.sh`. The optional Hermes test is described in [compatibility](docs/compatibility.md).

## Demo

Ask “Improve this prompt for a colleague — Polish the introduction, keep Figure 2 and the word ‘may’.” Expect a copyable draft preserving those two constraints, a trace of changes and any open questions. The introduction itself can be attached later. No document is edited.

For a new workflow try “Use Learning this time. Refine ‘Summarize for my team’ using the supplied brief.” Expect the source, draft, rationale and one transferable lesson. If two teams are plausible the agent should ask which one before tailoring the draft. Choose Enhance & Confirm for a complete preview before execution. Copy and cancel never run the task.

New workflows default to Balanced and Adaptive. Legacy `/增强`, `增强提示词：` and explicit review requests remain draft-only. See [preferences](config.md), [output format](references/output-template.md) and [behavior](SKILL.md). No global trigger is installed.

The active host sees submitted text. Mask secrets upstream. The skill sends no extra requests during enhancement and stores only requested preference values. Provide synthetic input to the optional checker via stdin. Its diagnostic text may contain input excerpts.

[Contributing](CONTRIBUTING.md) · [Related skills by the maintainer](https://github.com/gleasonzheng-jpg)
