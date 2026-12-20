# Change history and migration

## 1.1.0-rc.1 · local candidate, unreleased

Proposed minor increment for additive workflows with a preserved review surface. Reassess the major version before publication if a supported consumer needs an incompatible change. No published tag created.

- Keep the prompt-enhancer folder, frontmatter name, review triggers, three sections, JSON keys, tiers and validator arguments. Reject malformed JSON types cleanly. Validator diagnostics and some false positive behavior change.
- On-demand review remains Enhance Only. Guard optional Auto preprocessing with live consent. The former example that supplies an unrequested library is superseded. Use current integrity rules even for legacy calls.
- Back up the original directory including edited config.md, host settings and personal preferences before switching. Install the candidate separately. Review old settings field by field using [the map](config.md). Keep custom instructions in trusted host context. There is no automatic import of arbitrary Markdown. To pin prior review behavior in a new profile use `python3 scripts/policy.py set --values '{"execution":"only"}'` in that profile. Inspect with show. No required setup.
- Rehearse old inputs and compare with `python3 evals/compare.py`. Verify model output separately. To undo an isolated trial remove the candidate from discovery, restore the preserved folder and settings if switched, reload and verify a single entry. Reset only a disposable profile. Never overlay a managed installation.

## [1.0.0](https://github.com/gleasonzheng-jpg/prompt-enhancer/releases/tag/v1.0.0) · 2026-12-02

Initial public release at 053f05c following 19acfe2. Added bilingual documentation and preview to the original review workflow and validator.
