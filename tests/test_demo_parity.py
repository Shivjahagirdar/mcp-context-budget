"""The browser demo's analyzer must give the same numbers as the Python CLI."""
import json, os, re, shutil, subprocess, sys
import pytest

HERE = os.path.dirname(__file__); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import mcp_budget as m  # noqa: E402


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
@pytest.mark.parametrize("fx", ["synthetic-lean.json", "synthetic-bloated.json"])
def test_js_matches_python(fx, tmp_path):
    html = open(os.path.join(ROOT, "demo", "index.html"), encoding="utf-8").read()
    js = re.search(r'<script id="analyzer">(.*?)</script>', html, re.S).group(1)
    tools = m.normalize(json.load(open(os.path.join(HERE, "fixtures", fx))))
    runner = tmp_path / "run.js"
    runner.write_text(js + "\nconst fs=require('fs');const t=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));"
                      "console.log(JSON.stringify(analyzeServer('s',normalize(t),{})));")
    r = subprocess.run(["node", str(runner), os.path.join(HERE, "fixtures", fx)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    js_rep = json.loads(r.stdout)
    py_rep = m.analyze_server("s", tools)
    assert js_rep["total_tokens"] == py_rep["total_tokens"]
    assert [t["tokens"] for t in js_rep["tools"]] == [t["tokens"] for t in py_rep["tools"]]
    js_codes = sorted(s["code"] for t in js_rep["tools"] for s in t["smells"])
    py_codes = sorted(s["code"] for t in py_rep["tools"] for s in t["smells"])
    assert js_codes == py_codes
