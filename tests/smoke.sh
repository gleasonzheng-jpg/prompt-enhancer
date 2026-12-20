#!/bin/sh
# Run from repository root. All mutable settings are confined to a new directory.
set -eu
mkdir -p .local-p0
base=$(mktemp -d "$PWD/.local-p0/smoke.XXXXXXXX")
export HOME="$base" HERMES_HOME="$base/.hermes" XDG_CONFIG_HOME="$base/config"
export PYTHONDONTWRITEBYTECODE=1
skill="$HERMES_HOME/skills/prompt-enhancer"
echo "Sandbox $base"
discover() {
    env -i PATH="$PATH" HOME="$HOME" HERMES_HOME="$HERMES_HOME" \
        PYTHONDONTWRITEBYTECODE=1 XDG_CONFIG_HOME="$XDG_CONFIG_HOME" \
        hermes skills list --source local --enabled-only > "$base/list"
}
if [ "${1:-}" = hermes ]; then
    discover
    if grep -q prompt-enhancer "$base/list"; then exit 1; fi
    echo "Absent before install"
fi
mkdir -p "$skill"
cp -R SKILL.md config.md LICENSE scripts references "$skill/"
cd "$skill"
if command -v skills-ref >/dev/null; then skills-ref validate "$skill"; fi
python3 -I scripts/policy.py plan --legacy --authorized --intent direct | grep '"decision": "draft"'
python3 -I scripts/policy.py set --values '{"execution":"confirm"}' >/dev/null
python3 -I scripts/policy.py plan --intent direct --authorized --target MiniMax-M4 | grep -E '"decision": "preview"|"applied": false|disabled thinking' > "$base/result"
cat "$base/result"
test "$(wc -l < "$base/result")" -eq 3
python3 -I scripts/policy.py reset | grep '"personal": {}'
echo '{"enhanced":"输出：文本","changes":[],"open_questions":[]}' | python3 -I scripts/validate_output.py --mode json > "$base/report"
grep -m 1 '"passed": true' "$base/report"
cd "$base"
if [ "${1:-}" = hermes ]; then
    discover
    grep prompt-enhancer "$base/list"
fi
mv "$skill" "$base/prompt-enhancer"
if [ "${1:-}" = hermes ]; then
    discover
    if grep -q prompt-enhancer "$base/list"; then exit 1; fi
    echo "Absent after rollback"
fi
