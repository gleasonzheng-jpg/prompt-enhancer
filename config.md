# Preferences and compatibility

Interpret settings only from the live user. “这次只给成稿” selects minimal for one turn. “以后增强都先确认” saves confirm. “查看偏好” shows stored and effective settings. “重置个人偏好” clears only this skill's personal file. Ask only if scope or value is unclear. Offer the defaults without blocking first use. No storage without a request to remember. Without filesystem support use session settings and disclose the limitation. Cross-agent transfer is opt-in, export only validated settings.

Python 3.9+ optional helper, from this skill directory. Only pass allowlisted values. Never interpolate source text into shell commands.

```sh
python3 scripts/policy.py show
python3 scripts/policy.py set --values '{"execution":"confirm"}'
python3 scripts/policy.py plan --intent direct --authorized --values '{"display":"minimal"}'
python3 scripts/policy.py reset
```

Personal file is `$XDG_CONFIG_HOME/prompt-enhancer/preferences.json` (default root `~/.config`). Read it before resolving choices if permitted. Pass trusted project settings via --workspace as JSON, current overrides via --values. A host may supply existing user preferences as the personal layer. Keep modified v1 config values and original files during migration. With corrupt settings stop at review and offer repair. No persistence of live authorization.

|Key|Default first|Meaning|
|---|---|---|
|display|balanced, minimal, learning|Depth of explanation|
|execution|adaptive, only, execute, confirm|Enhance Only, Enhance & Execute and Enhance & Confirm use the short codes after adaptive|
|tier / 档位|standard, light, deep|Fill real gaps, disambiguate and specify format only, or allow restructuring respectively|
|target_agent / 目标 Agent|generic, coding, writing, research|Focus on artifact, interface, audience or evidence respectively|
|output / 输出|markdown, json|JSON uses v1 handoff only|
|privacy / 隐私|local-only, redact|No extra transmission. In redact replace identifiers before processing. The current host still sees supplied input.|

Accept 领域 as one-turn context. Keep v1 growth budget max(200 characters, 60% of original or 100% for deep). Preserve language, numbers and meaning regardless of tier. Do not invent facts. Mark unresolved items in v1 as 【待确认：…】.

For plan classify first. Use --legacy for review prefixes and migrated review calls, --intent edit for draft requests, direct only for an actual live task, discuss for exploration and skip for bypass. Set --blocked for unresolved essentials and --sensitive for action requiring preview. Only set --authorized from the live scope. eligible still requires host checks. --running identifies the current model, --target the destination, --vendor and --family are attested fallback keys, --effort is destination API evidence, --host is the integration environment. Output contains conditional advice, never proof of applying it.
