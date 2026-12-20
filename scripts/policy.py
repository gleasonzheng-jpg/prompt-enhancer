"""Offline helper for a host-classified intent. Never executes the proposed task."""

import argparse
import json
import os
from pathlib import Path
import tempfile

OPTIONS = {
    "display": ("balanced", "minimal", "learning"),
    "execution": ("adaptive", "only", "execute", "confirm"),
    "tier": ("standard", "light", "deep"),
    "target_agent": ("generic", "coding", "writing", "research"),
    "output": ("markdown", "json"),
    "privacy": ("local-only", "redact"),
}
PREVIEW = ["execute", "modify", "clarify", "copy", "cancel"]


def validate(values):
    if not isinstance(values, dict) or any(
        key not in OPTIONS or value not in OPTIONS[key] for key, value in values.items()
    ):
        raise ValueError("Expected a JSON object of supported preferences")
    return values


def resolve(workspace, personal, turn, legacy=False):
    prefs = {key: values[0] for key, values in OPTIONS.items()}
    for layer in (workspace, personal, turn):
        prefs.update(validate(layer))
    if legacy and "execution" not in turn:
        prefs["execution"] = "only"
    if prefs["output"] == "json":
        prefs["execution"] = "only"
    return prefs


def strategy(target="", vendor="", family="", effort="", host=""):
    path = Path(__file__).resolve().parents[1] / "references" / "registry.json"
    registry = json.loads(path.read_text(encoding="utf-8"))
    # Only use a parent supplied by the host or linked by a known child.
    chain = []
    for kind, key in (("models", target), ("families", family), ("vendors", vendor)):
        entry = registry[kind].get(key)
        if entry:
            while entry and entry not in chain:
                chain.append(entry)
                parent = entry["parent"]
                entry = (registry["models"].get(parent)
                         or registry["families"].get(parent)
                         or registry["vendors"].get(parent))
            break
    result = [registry["generic"], *reversed(chain)]
    tier = registry["efforts"].get(target, {}).get(effort)
    overlay = registry["hosts"].get(host)
    return result + [item for item in (tier, overlay) if item]


def route(prefs, intent, authorized=False, blocked=False, sensitive=False):
    if intent in ("skip", "discuss"):
        return intent
    if blocked:
        return "clarify"
    mode = prefs["execution"]
    if mode == "only":
        return "draft"
    if mode == "confirm":
        return "preview"
    if intent == "edit" or not authorized:
        return "draft"
    return "preview" if sensitive else "eligible"


def read(path):
    if path.is_symlink():
        raise ValueError("Refusing linked preferences")
    try:
        return validate(json.loads(path.read_text(encoding="utf-8")))
    except FileNotFoundError:
        return {}


def save(path, values):
    validate(values)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as f:
        json.dump(values, f, sort_keys=True)
    try:
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["show", "set", "reset", "plan"])
    parser.add_argument("--workspace", type=json.loads, default={})
    parser.add_argument("--values", type=json.loads, default={})
    parser.add_argument("--legacy", action="store_true")
    parser.add_argument("--intent", choices=["skip", "discuss", "edit", "direct"], default="edit")
    for flag in ("authorized", "blocked", "sensitive"):
        parser.add_argument("--" + flag, action="store_true")
    for key in ("running", "target", "vendor", "family", "effort", "host"):
        parser.add_argument("--" + key, default="")
    args = parser.parse_args()
    root = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    if not root.is_absolute():
        parser.error("Use an absolute XDG_CONFIG_HOME")
    path = root / "prompt-enhancer" / "preferences.json"
    try:
        validate(args.workspace)
        turn = validate(args.values)
        if args.action == "reset":
            path.unlink(missing_ok=True)
        personal = read(path)
        if args.action == "set":
            personal.update(turn)
            save(path, personal)
        prefs = resolve(args.workspace, personal, turn, args.legacy)
        result = {"personal": personal, "effective": prefs}
        if args.action == "plan":
            decision = route(prefs, args.intent, args.authorized, args.blocked, args.sensitive)
            result.update(decision=decision, running=args.running, target=args.target,
                          applied=False, strategy=strategy(args.target, args.vendor,
                                                           args.family, args.effort, args.host))
            if decision == "preview":
                result["choices"] = PREVIEW
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
