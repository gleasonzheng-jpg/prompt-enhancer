# Capability evidence · 2026-12-20

Discovery means a skill is listed. CLI means a local help surface was read. Docs means official guidance only. Unknown covers every omitted control, native choice widget, context limit, sampling parameter, model switch and effective setting. No inference session was started to verify those controls. A CLI flag alone does not prove that a provider honored it.

|Host|Skill and interaction evidence|Tools and context|Model and reasoning|
|---|---|---|---|
|Hermes|Candidate enabled in isolated CLI list, disappeared after removal|CLI --skills, --toolsets|CLI --model, --reasoning|
|[Codex](https://developers.openai.com/codex/skills/)|Existing entry visible, candidate invocation unknown|CLI mcp and sandbox, current shell access tested|CLI --model, effort application unknown|
|Antigravity|CLI interactive and print modes, skill expansion flag|CLI mcp, --add-dir, schema for streamed result|CLI --model, --effort, session settings|
|[OpenCode](https://opencode.ai/docs/skills/)|Docs describe on-demand loading|CLI mcp, run --file and --agent|CLI run --model provider/model#variant, mapping unknown|
|[Claude Code](https://code.claude.com/docs/en/skills)|Docs only, explicit invocation|Docs cover skill tool restrictions|Effective settings unknown|
|[Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/)|Docs only, skill management|Activation subject to host permissions|Unknown|
|WorkBuddy|Existing files only|Unknown|Unknown|
|Kimi Code|Existing files only|Unknown|Unknown|
|DeepSeek Harness|Existing files only|Unknown|Unknown|
|MiniMax Code|Existing files only|Unknown|API evidence does not establish desktop controls|
|Qwen Workbench|Existing files only|Unknown|Unknown|
|Orca (optional)|CLI worker communication exercised, no adapter required|Agent-provided tools only|Worker configuration is distinct from target API settings|

For the candidate run `sh tests/smoke.sh` in a clean checkout. With Hermes installed, `sh tests/smoke.sh hermes` also lists enabled local skills before, during and after a disposable install. Hermes may download runtime dependencies into this fresh home. The test leaves the printed disposable directory for inspection. Remove that directory after review. With skills-ref on PATH the script also validates the package. Reference check used [agentskills at 83021e2](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref). No model call is required.

## Integration roadmap

P0 supplies static recommendations and text fallback. P1 should test native choices and Learning feedback, select a model and reasoning budget, minimize context and granted tools, and profile API settings. Apply only after an authorized controller proves capability and reads back effective values. Identification alone permits suggestions. Unknown capability retains generic behavior. Never silently reissue a consequential action to test a setting.

P1 daily review belongs to an existing scheduler if enabled separately. Record official URL, retrieval date, prior and new version, substantive change, affected strategies, counterexample and paired rerun. Version the registry independently. Require approval, retain the previous artifact and revert if constraints, safety or outcomes degrade. P2 can reuse host quota, routing, recovery and existing skill or MCP integrations. No additional infrastructure is required.
