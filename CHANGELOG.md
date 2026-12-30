# Change history and migration

## 1.1.0-beta.1 · pre-release candidate, unreleased

Recommended minor pre-release increment over `v1.0.0` (history and rollback preserved; never overwrite `v1.0.0`). Additive workflows keep the v1.0.0 review surface intact; marked `-beta.1` (replacing local `1.1.0-rc.1`) because the >=25% rework-reduction benchmark is **not yet proven**. No published tag created yet.

- Keep the `prompt-enhancer` folder, frontmatter name, review triggers, three sections, JSON keys, tiers and validator arguments. Reject malformed JSON types cleanly. Validator diagnostics and some false positive behavior change.
- On-demand review remains Enhance Only. Guard optional Auto preprocessing with live consent. The former example that supplies an unrequested library is superseded. Use current integrity rules even for legacy calls.
- Verified locally: 9/9 unit tests (`unittest discover`), 40-case intent routing split (30 dev + 10 public holdout), Skill format validation (`skills-ref validate`), isolated Codex install discovery (0 -> 1 -> 0) and two rounds of natural loading in new threads, and zero hard-constraint or authorization violations observed in checked runs.
- Known limitation: **>=25% rework reduction (or active editing time reduction) has not yet been demonstrated** in a complete paired benchmark. This beta release collects voluntary, opt-in user feedback via GitHub Issues (no telemetry, no automatic uploads).
- Back up the original directory including edited `config.md`, host settings and personal preferences before switching. Install the candidate separately. Review old settings field by field using [the map](config.md). Keep custom instructions in trusted host context. There is no automatic import of arbitrary Markdown. To pin prior review behavior in a new profile use `python3 scripts/policy.py set --values '{"execution":"only"}'` in that profile. Inspect with `show`. No required setup.
- Rehearse old inputs and compare with `python3 evals/compare.py`. Verify model output separately. To undo an isolated trial remove the candidate from discovery, restore the preserved folder and settings if switched, reload and verify a single entry. Reset only a disposable profile. Never overlay a managed installation.

## [1.0.0](https://github.com/gleasonzheng-jpg/prompt-enhancer/releases/tag/v1.0.0) · 2026-12-02

Initial public release at 053f05c following 19acfe2. Added bilingual documentation and preview to the original review workflow and validator.
