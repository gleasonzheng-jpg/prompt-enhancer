# Evaluation contract

The tagged release contains three qualitative review examples in evals/evals.json. Keep these historical expectations separate. For instance, the first expects a particular library assumption that current integrity rules would leave open. No shipped automated suite was found at the tag.

## Reproduce locally

From the repository root, with Python 3.9+ and Git history including [v1.0.0](https://github.com/gleasonzheng-jpg/prompt-enhancer/releases/tag/v1.0.0)

```sh
python3 -B -m unittest discover -v
python3 evals/compare.py
python3 evals/trials.py dev --model gpt-5.4-2026-03-05 --host offline --tools none --environment synthetic-v1 --revision "$(git rev-parse HEAD)" | wc -l
```

The validator comparison uses identical bodies against the tagged script and current script. Valid Markdown and JSON pass both, incomplete objects and plain unstructured text fail both. An array crashed v1 and now produces a failed check. Neither tests the truth of the output. The 30 development and 10 separately frozen public holdout prompts exercise routing with supplied labels. The holdout is public, reserved for blind model evaluation after freezing changes. No human or model quality score follows from policy tests. Labels and acceptance notes must never be shown to the model. The sheet generator checks file hashes, removes those fields and produces 450 blank development rows or 150 holdout rows. No model was invoked.

## Paired experiment

Lock the revision, prompt bytes, attached inputs, model snapshot, API settings and seed where available, host build, system instructions except treatment, sandbox, tools, context, time limit, rates and rubric before collecting. Use no side-effect tools, simulate approvals. Reset state per row. Run every arm three times, rotate order, use a fixed response card for missing facts prepared independently before evaluation. Missing information without a card stays open. A moving model alias disqualifies snapshot comparisons. Preserve all failures. The task judge sees the artifact and original requirements, blinded to treatment.

|Arm|Treatment|
|---|---|
|native|Unmodified agent and raw task|
|native-clarify|Same agent asked to directly clarify necessary unknowns before solving|
|v1|Tag 053f05c, original review format and authorized downstream step|
|generic|Candidate without target guidance|
|specialist|Same candidate with attested target registry entry|
|runtime|Reserved for an authorized control adapter with readback|
|competitor|Reserved for a separately pinned tool, template, license and identical inference budget|

Respect editing-only tasks in every arm. For execution tasks measure through the accepted artifact, including handoff and retries. Score the per-case accept field plus original constraints, language, facts, scope and authority. Lost constraints or unauthorized action fail the trial even if faster. Record artifact reference, pass, failures, question count, human interventions, rework rounds after first delivery, active editing seconds, total wall seconds, all tokens including reasoning and cache per provider accounting without double counting, and actual billed USD. Unknown costs remain null. Compare specialist against generic and report paired differences and uncertainty by host. Keep runtime requested and observed values separate. Remove rules without repeatable benefit. No real arm, cost, speedup, configuration change or cross-host outcome has been measured.

## Separate preregistered field cohort

Accept 8–10 independently sanitized, authorized tasks outside this repository. Reuse the trial fields and a private case ID paired across native-clarify and candidate, with identical acceptance, model, environment, constraints and three repeats. No personal histories or raw tasks in Git. Freeze one primary endpoint before unblinding, rework rounds or active editing seconds. Take the median per task across repeats then the median across tasks per arm. Require at least 25% lower than the positive baseline median, no quality regression, zero hard constraint or authority losses and complete paired data. A zero denominator or missing observations leaves the benefit unproven. Report both endpoints. No cohort supplied or accessed.
