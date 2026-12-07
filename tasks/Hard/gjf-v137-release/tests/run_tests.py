#!/usr/bin/env python3
"""Score an agent's google-java-format tree against the hidden 1.37.0 test suite.

usage: run_tests.py REPO TESTS LOGS
Replaces REPO/core/src/test, REPO/pom.xml and REPO/core/pom.xml with the hidden copies, cuts out test code that does not compile
against the agent's API (see cutcompile.py), runs `mvn -o test`, and scores
reward = mean over features of (fail-to-pass tests passing / total in that feature)
         x fraction of pass-to-pass tests that still pass.
"""
import glob, json, os, shutil, subprocess, sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cutcompile

repo, tests, logs = sys.argv[1:4]
hid = os.path.join(tests, "hidden")
shutil.rmtree(os.path.join(repo, "core", "src", "test"), ignore_errors=True)
shutil.copytree(os.path.join(hid, "core", "src", "test"), os.path.join(repo, "core", "src", "test"))
import re
root_pom = open(os.path.join(hid, "pom.xml"), encoding="utf-8").read()
# the Eclipse plug-in module is not part of this task
root_pom = re.sub(r"<profile>\s*<id>eclipse</id>.*?</profile>", "", root_pom, flags=re.S)
open(os.path.join(repo, "pom.xml"), "w", encoding="utf-8", newline="").write(root_pom)
shutil.copy(os.path.join(hid, "core", "pom.xml"), os.path.join(repo, "core", "pom.xml"))
shutil.rmtree(os.path.join(repo, "core", "target"), ignore_errors=True)

ok, removed, msg = cutcompile.cut_until_compiles(repo)
open(os.path.join(logs, "removed_tests.txt"), "w").write(chr(10).join(removed))
if not ok:
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)

out = os.path.join(logs, "mvn.log")
with open(out, "w") as fh:
    try:
        subprocess.run(["mvn", "-o", "-B", "-pl", "core", "test", "-Dmaven.test.failure.ignore=true"], cwd=repo,
                       stdout=fh, stderr=subprocess.STDOUT, timeout=1700)
    except subprocess.TimeoutExpired:
        pass

status = {}
for f in glob.glob(os.path.join(repo, "core", "target", "surefire-reports", "TEST-*.xml")):
    try:
        root = ET.parse(f).getroot()
    except ET.ParseError:
        continue
    for tc in root.iter("testcase"):
        key = tc.get("classname", "") + "#" + tc.get("name", "")
        bad = any(tc.find(t) is not None for t in ("failure", "error", "skipped"))
        status[key] = "failed" if bad else "passed"
json.dump(status, open(os.path.join(logs, "status.json"), "w"))

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("tests seen:", len(status))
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
