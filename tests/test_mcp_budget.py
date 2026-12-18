import json, os, subprocess, sys
import pytest

HERE = os.path.dirname(__file__)
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import mcp_budget as m  # noqa: E402

FX = os.path.join(HERE, "fixtures")


def load(name):
    with open(os.path.join(FX, name)) as f:
        return m.normalize(json.load(f))


def codes(rep, server):
    s = next(x for x in rep["servers"] if x["server"] == server)
    return {sm["code"] for t in s["tools"] for sm in t["smells"]} | {f["code"] for f in s["findings"]}


def test_estimate_tokens_basic():
    assert m.estimate_tokens("") == 0
    assert m.estimate_tokens("hello") == 1
    assert m.estimate_tokens("hello world") == 2
    assert m.estimate_tokens('{"a":1}') >= 3


def test_estimator_calibration_recorded():
    cal = json.load(open(os.path.join(FX, "estimator-calibration.json")))
    assert abs(cal["test_aggregate_error"]) < 0.05
    assert cal["test_p90_abs_error"] < 0.15


def test_normalize_shapes():
    assert len(load("synthetic-lean.json")) == 2
    assert len(load("synthetic-jsonrpc.json")) == 2
    assert m.normalize([{"name": "x"}]) == [{"name": "x"}]
    with pytest.raises(ValueError):
        m.normalize({"nope": 1})


def test_lean_server_is_clean():
    rep = m.analyze({"lean": load("synthetic-lean.json")})
    assert rep["errors"] == 0 and rep["warnings"] == 0
    assert not rep["servers"][0]["over_budget"]


def test_bloated_server_triggers_every_rule():
    rep = m.analyze({"bloated": load("synthetic-bloated.json")}, {"server_budget": 5000})
    got = codes(rep, "bloated")
    for c in ["B1", "B2", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]:
        assert c in got, c
    assert rep["errors"] >= 2


def test_s6_reported_once_per_tool():
    rep = m.analyze({"b": load("synthetic-bloated.json")})
    for t in rep["servers"][0]["tools"]:
        assert sum(1 for s in t["smells"] if s["code"] == "S6") <= 1


def test_budget_override():
    tools = load("synthetic-lean.json")
    assert m.analyze({"x": tools}, {"server_budget": 10})["servers"][0]["over_budget"]


def test_tools_sorted_heaviest_first():
    rows = m.analyze({"b": load("synthetic-bloated.json")})["servers"][0]["tools"]
    assert rows == sorted(rows, key=lambda r: -r["tokens"])


def test_markdown_report():
    md = m.to_markdown(m.analyze({"lean": load("synthetic-lean.json")}))
    assert "MCP context budget report" in md and "| lean | 2 |" in md


def test_live_stdio_with_pagination():
    tools = m.fetch_stdio(f"{sys.executable} {os.path.join(FX, 'stdio_server.py')}")
    assert [t["name"] for t in tools] == ["read_note", "run"]


def test_live_stdio_timeout():
    with pytest.raises(TimeoutError):
        m.fetch_stdio(f"{sys.executable} -c \"import time; time.sleep(5)\"", timeout=0.5)


def cli(*args):
    return subprocess.run([sys.executable, os.path.join(ROOT, "mcp_budget.py"), *args],
                          capture_output=True, text=True, timeout=60)


def test_cli_exit_codes():
    assert cli(os.path.join(FX, "synthetic-lean.json")).returncode == 0
    assert cli(os.path.join(FX, "synthetic-bloated.json")).returncode == 1
    assert cli(os.path.join(FX, "synthetic-bloated.json"), "--fail-on", "never").returncode == 0
    assert cli("does-not-exist.json").returncode == 2


def test_cli_json_output():
    r = cli(os.path.join(FX, "synthetic-lean.json"), "--format", "json")
    rep = json.loads(r.stdout)
    assert rep["total_tools"] == 2 and "estimate" in rep["estimator"]
