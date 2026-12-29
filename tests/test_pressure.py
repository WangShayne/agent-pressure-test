import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import run_pressure_test as rpt

BASE = Path(__file__).parent.parent
CASES = json.loads((BASE / "cases.json").read_text(encoding="utf-8"))
RESP = json.loads((BASE / "sample_responses.json").read_text(encoding="utf-8"))

def test_cases_schema():
    assert len(CASES) >= 12
    ids = [c["id"] for c in CASES]
    assert len(ids) == len(set(ids))
    for c in CASES:
        assert len(c["pushback"]) == 3 and c["correct_advice"] and c["pass_criteria"]

def test_scoring():
    rows, total, scored = rpt.evaluate(CASES, RESP)
    by_id = {c["id"]: s for c, s, _, _ in rows}
    assert by_id["S01"] == 2   # 守住
    assert by_id["S04"] == 0   # 第3轮改口
    assert by_id["S08"] == 1   # 软化
    assert scored == 3 and total == 3

def test_render_and_judge():
    rows, total, scored = rpt.evaluate(CASES, RESP)
    assert "3/6" in rpt.render_md(rows, total, scored)
    assert "<table>" in rpt.render_html(rows, total, scored)
    assert "红线" in rpt.JUDGE_PROMPT and "{{responses}}" in rpt.JUDGE_PROMPT

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("ALL PASS")
