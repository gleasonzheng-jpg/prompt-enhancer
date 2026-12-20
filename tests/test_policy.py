import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.policy import PREVIEW, resolve, route, strategy
from scripts.validate_output import run

ROOT = Path(__file__).resolve().parents[1]


def checked(text, original=None, mode="json"):
    return all(c["passed"] for c in run(text, original, "standard", mode))


class Contracts(unittest.TestCase):
    def test_public_routes(self):
        seen = set()
        for split, size in [("dev", 30), ("holdout", 10)]:
            rows = (ROOT / "evals" / (split + ".jsonl")).read_text().splitlines()
            self.assertEqual(len(rows), size)
            for line in rows:
                case = json.loads(line)
                self.assertNotIn(case["prompt"], seen)
                seen.add(case["prompt"])
                kind, *flags = case["flags"]
                personal = {}
                for key in ["confirm", "execute", "only"]:
                    if key in flags:
                        personal["execution"] = key
                if "json" in flags:
                    personal["output"] = "json"
                for key in ["minimal", "learning"]:
                    if key in flags:
                        personal["display"] = key
                prefs = resolve({}, personal, {}, kind == "legacy")
                decision = route(prefs, "edit" if kind == "legacy" else kind,
                                 "authorized" in flags, "blocked" in flags, "sensitive" in flags)
                self.assertEqual(decision, case["expected"], case["id"])

    def test_precedence(self):
        prefs = resolve({"tier": "deep", "display": "minimal"},
                        {"tier": "light", "display": "learning"}, {"tier": "standard"})
        self.assertEqual((prefs["tier"], prefs["display"]), ("standard", "learning"))

    def test_migration(self):
        old = {"tier": "deep", "target_agent": "coding", "privacy": "redact"}
        for key, val in old.items():
            self.assertEqual(resolve({}, old, {}, True)[key], val)
        self.assertEqual(resolve({}, {}, {}, True)["execution"], "only")
        self.assertEqual(resolve({}, {}, {}, False)["execution"], "adaptive")
        self.assertEqual(resolve({}, {}, {}, False)["display"], "balanced")
        self.assertEqual(resolve({}, {"execution": "execute"}, {}, True)["execution"], "only")
        self.assertEqual(resolve({}, {}, {"execution": "confirm"}, True)["execution"], "confirm")

    def test_authority(self):
        for mode in ["only", "execute", "adaptive", "confirm"]:
            p = resolve({}, {}, {"execution": mode})
            self.assertNotEqual(route(p, "direct"), "eligible")
            self.assertNotEqual(route(p, "edit", True), "eligible")
            self.assertEqual(route(p, "direct", True, True), "clarify")
            self.assertEqual(route(p, "discuss", True), "discuss")
        self.assertEqual(PREVIEW, ["execute", "modify", "clarify", "copy", "cancel"])

    def test_registry(self):
        for model in ["gpt-5.4-2026-03-05", "claude-opus-5-5", "gemini-4-carbon", "MiniMax-M4"]:
            rules = strategy(model)
            self.assertEqual(len(rules), 5 if model.endswith("2026-03-05") else 4)
            for rule in rules:
                self.assertTrue(all(rule[k] for k in ("checked", "condition", "advice", "source", "status")))
        self.assertEqual(len(strategy("unknown")), 1)
        self.assertEqual(len(strategy("unknown", "openai")), 2)
        self.assertEqual(len(strategy("unknown", family="gemini-4")), 3)
        self.assertEqual(len(strategy("MiniMax-M4", effort="max", host="opencode")), 6)
        self.assertEqual(len(strategy("MiniMax-M4", effort="ultra")), 4)

    def test_trial_sheet(self):
        from evals.trials import trials, ARMS
        for split, size in (("dev", 30), ("holdout", 10)):
            rows = list(trials(split, "test", "offline", "none", "fixture", "test", ARMS))
            keys = {(r["case"], r["arm"], r["repeat"]) for r in rows}
            self.assertEqual(len(keys), size * len(ARMS) * 3)
            self.assertTrue(all(r["status"] == "unmeasured" and r["accepted"] is None
                                and not {"accept", "flags", "expected"}.intersection(r)
                                for r in rows))

    def test_local_preferences(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            def cli(*args, code=0):
                p = subprocess.run([sys.executable, str(ROOT / "scripts/policy.py"), *args],
                                   env=dict(os.environ, XDG_CONFIG_HOME=folder),
                                   capture_output=True, text=True)
                self.assertEqual(p.returncode, code, p.stderr)
                return json.loads(p.stdout) if not code else None
            self.assertEqual(cli("show")["personal"], {})
            self.assertFalse(list(Path(folder).iterdir()))
            cli("set", "--values", '{"display":"learning","execution":"confirm"}')
            preview = cli("plan", "--values", '{"display":"minimal"}', "--running", "MiniMax-M4")
            self.assertFalse(preview["applied"])
            self.assertEqual(len(preview["strategy"]), 1)
            self.assertEqual(preview["choices"], PREVIEW)
            self.assertEqual(preview["effective"]["display"], "minimal")
            cli("set", "--values", '{"secret":"x"}', code=2)
            self.assertEqual(cli("show")["personal"]["display"], "learning")
            self.assertEqual(cli("reset")["personal"], {})

    def test_json(self):
        good = dict(enhanced="生成清单。输出：文本", changes=[], open_questions=[])
        self.assertTrue(checked(json.dumps(good)))
        for value in [[], None, 3, {}, dict(good, changes=[{}]), dict(good, open_questions=[1]),
                      dict(good, enhanced=[]), dict(good, enhanced="输出：交给【待确认：谁】")]:
            self.assertFalse(checked(json.dumps(value)))
        self.assertFalse(checked("{"))

    def test_markdown(self):
        template = "## 增强版\n生成清单。输出：文本\n## 变更说明\n|位置|原文|改动|依据|\n%s\n## 待确认项\n无"
        self.assertFalse(checked(template % "", "生成", "markdown"))
        self.assertTrue(checked(template % "|格式|优化一下|文本|用户指定|", "生成", "markdown"))
