"""Run public synthetic wire probes against the tagged and working validators."""
from pathlib import Path
import json
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
tag = "053f05cac0429c5a88812c3b0aa2b64a2b4abb93"
script = "scripts/validate_output.py"
old = subprocess.check_output(["git", "show", tag + ":" + script], cwd=root, text=True)
before = subprocess.check_output(["git", "show", tag + ":SKILL.md"], cwd=root, text=True)
for entry in ("/增强", "增强提示词：", "name: prompt-enhancer"):
    assert entry in before and entry in (root / "SKILL.md").read_text()
cases = [
    ("json", '{"enhanced":"生成清单。输出：文本","changes":[],"open_questions":[]}', 0),
    ("markdown", "## 增强版\n列清单。输出：文本\n## 变更说明\n无\n## 待确认项\n无", 0),
    ("json", "{}", 1), ("json", "[]", 1), ("markdown", "无", 1),
]
for label, source in [("v1", old), ("candidate", (root / script).read_text())]:
    for mode, body, expected in cases:
        proc = subprocess.run([sys.executable, "-c", source, "--mode", mode],
                              text=True, capture_output=True, input=body)
        result = json.loads(proc.stdout)["passed"] if proc.stdout else "crash"
        print(label, mode, body[:4], result)
        if label == "candidate" or body != "[]":
            assert proc.returncode == expected and result is (expected == 0)
