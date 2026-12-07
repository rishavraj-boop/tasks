#!/usr/bin/env python3
"""Score an agent's Fluid tree against the hidden 2.41.0 test suite.

usage: run_tests.py REPO TESTS LOGS
Replaces Fluid.Tests, Directory.Packages.props and Versions.props with the hidden copies, builds with
the agent's library sources (test code that does not compile against the agent's API is cut out, see
cutcompile.py), runs the net10.0 test run, and scores
reward = mean over features of (fail-to-pass tests passing / total in that feature)
         x fraction of pass-to-pass tests that still pass.
Test ids: "<class>.<test name>" ("#k" suffix for the k-th repeat).
"""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cutcompile

repo, tests, logs = sys.argv[1:4]
hid = os.path.join(tests, "hidden")
src = repo
shutil.rmtree(os.path.join(repo, "Fluid.Tests"), ignore_errors=True)
shutil.copytree(os.path.join(hid, "Fluid.Tests"), os.path.join(repo, "Fluid.Tests"))
shutil.copy(os.path.join(hid, "Directory.Packages.props"), os.path.join(repo, "Directory.Packages.props"))
shutil.copy(os.path.join(hid, "Versions.props"), os.path.join(repo, "Versions.props"))
for root, dirs, _ in os.walk(src):
    for d in list(dirs):
        if d in ("bin", "obj"):
            shutil.rmtree(os.path.join(root, d), ignore_errors=True)
            dirs.remove(d)

proj = "Fluid.Tests/Fluid.Tests.csproj"
fw = "net10.0"
with open(os.path.join(logs, "restore.log"), "w") as fh:
    rc = subprocess.run(["dotnet", "restore", proj], cwd=repo, stdout=fh, stderr=subprocess.STDOUT, timeout=900).returncode
if rc != 0:
    json.dump({"reward": 0.0, "error": "restore failed"}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)

ok, removed, msg = cutcompile.cut_until_compiles(repo, proj, fw, os.path.join(repo, "Fluid.Tests"))
open(os.path.join(logs, "removed_tests.txt"), "w").write(chr(10).join(removed))
if not ok:
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)

# one `dotnet test` per test class, so that a crashing test host (stack overflow, process exit) only loses its own class
with open(os.path.join(logs, "list.log"), "w") as fh:
    try:
        lst = subprocess.run(["dotnet", "test", proj, "-f", fw, "--no-build", "--list-tests"], cwd=repo,
                             capture_output=True, text=True, timeout=900).stdout
        fh.write(lst)
    except subprocess.TimeoutExpired:
        lst = ""
classes = []
for line in lst.splitlines():
    if line.startswith("    ") and line.strip():
        c = line.strip().split("(")[0].rsplit(".", 1)[0]
        if c and c not in classes:
            classes.append(c)


def run_class(item):
    i, c = item
    trx = os.path.join(logs, "results_%03d.trx" % i)
    with open(os.path.join(logs, "test_%03d.log" % i), "w") as fh:
        try:
            subprocess.run(["dotnet", "test", proj, "-f", fw, "--no-build", "--filter", "FullyQualifiedName~" + c + ".",
                            "--logger", "trx;LogFileName=" + trx], cwd=repo, stdout=fh, stderr=subprocess.STDOUT, timeout=900)
        except subprocess.TimeoutExpired:
            pass
    return trx


status = {}
ns = {"t": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"}
seen = {}
with ThreadPoolExecutor(2) as ex:
    trxs = list(ex.map(run_class, enumerate(classes)))
for trx in trxs:
    if not os.path.exists(trx):
        continue
    try:
        root = ET.parse(trx).getroot()
    except ET.ParseError:
        continue
    cls = {}
    for ut in root.iter("{%s}UnitTest" % ns["t"]):
        tm = ut.find("t:TestMethod", ns)
        if tm is not None:
            cls[ut.get("id")] = tm.get("className", "")
    for r in root.iter("{%s}UnitTestResult" % ns["t"]):
        name = cls.get(r.get("testId"), "") + "." + r.get("testName", "")
        k = seen.get(name, 0)
        seen[name] = k + 1
        key = name if k == 0 else "%s#%d" % (name, k)
        status[key] = "passed" if r.get("outcome") == "Passed" else "failed"
json.dump(status, open(os.path.join(logs, "status.json"), "w"))

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("tests seen:", len(status), "passed:", sum(v == "passed" for v in status.values()))
    sys.exit(0)
ids = json.load(open(ids_path))


def frac(keys):
    return sum(status.get(k) == "passed" for k in keys) / len(keys) if keys else 1.0


feature_scores = {k: frac(v) for k, v in ids["features"].items()}
reg = frac(ids["p2p"])
reward = sum(feature_scores.values()) / len(feature_scores) * reg
res = {"reward": round(reward, 4), "features": {k: round(v, 3) for k, v in feature_scores.items()}, "regression": round(reg, 4)}
json.dump(res, open(os.path.join(logs, "score.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
