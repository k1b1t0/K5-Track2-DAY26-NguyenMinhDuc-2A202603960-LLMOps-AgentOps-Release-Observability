import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lab.canary import StickyRouter


def test_assignment_sticky_when_percent_rises():
    r = StickyRouter()
    r.set_percent(5)
    first = {f"s{i}": r.assign(f"s{i}") for i in range(200)}
    r.set_percent(50)
    assert all(r.assign(s) == c for s, c in first.items())


def test_abort_drains_canary_and_new_sessions_stable():
    r = StickyRouter()
    r.set_percent(100)
    for i in range(5):
        r.assign(f"s{i}")
    drained = r.abort()
    assert drained == sorted(drained) and len(drained) == 5
    assert r.assign("new") == "stable"
    assert r.assign("s0") == "canary"
