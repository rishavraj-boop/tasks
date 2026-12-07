#!/usr/bin/env python3
"""Score an agent's argparse tree against the hidden v3.1 test suite.

usage: run_tests.py REPO TESTS LOGS
Replaces REPO/test with the hidden copy, builds one test executable from test/*.cpp against the agent's
include/ (test cases and sub-cases that do not compile against the agent's API are cut out, see cutcompile.py),
runs it with doctest's JUnit reporter and scores
reward = mean over features of (fail-to-pass cases passing / total in that feature)
         x fraction of pass-to-pass cases that still pass.
Test ids: "<file>::<test case name>".
"""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cutcompile

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden")
shutil.rmtree(os.path.join(repo, "test"), ignore_errors=True)
shutil.copytree(os.path.join(hid, "test"), os.path.join(repo, "test"), symlinks=True)
build = os.path.join(repo, "build")
shutil.rmtree(build, ignore_errors=True)
vt = os.path.join(repo, "_verify")
shutil.rmtree(vt, ignore_errors=True)
os.makedirs(vt)
shutil.copy(os.path.join(tests, "verify_cmake.txt"), os.path.join(vt, "CMakeLists.txt"))

cfg = ["cmake", "-S", vt, "-B", build, "-G", "Ninja", "-DAP_REPO=" + repo]
with open(os.path.join(logs, "configure.log"), "w") as fh:
    rc = subprocess.run(cfg, cwd=repo, stdout=fh, stderr=subprocess.STDOUT, timeout=900).returncode
if rc != 0:
    json.dump({"reward": 0.0, "error": "configure failed"}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)

ok, removed, msg = cutcompile.cut_until_compiles(repo, build, os.path.join(repo, "test"))
open(os.path.join(logs, "removed_tests.txt"), "w").write(chr(10).join(removed))
if not ok:
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)

status = {}
exe = os.path.join(build, "ap_tests")
tdir = os.path.join(repo, "test")
# one process per test case, so that a crash (segmentation fault, abort) only fails the case that caused it
cnt = subprocess.run([exe, "--count"], cwd=tdir, capture_output=True, text=True, timeout=300).stdout
m = re.search(r"filters:\s*(\d+)", cnt)
n = int(m.group(1)) if m else 0


def run_case(i):
    xml = os.path.join(logs, "tc_%04d.xml" % i)
    try:
        subprocess.run([exe, "-r=junit", "-o=" + xml, "--first=%d" % i, "--last=%d" % i], cwd=tdir,
                       capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        pass
    return i, xml


with ThreadPoolExecutor(8) as ex:
    results = sorted(ex.map(run_case, range(1, n + 1)))
seen = {}
for i, xml in results:
    if not os.path.exists(xml):
        continue
    try:
        root = ET.parse(xml).getroot()
    except ET.ParseError:
        continue
    for tc in root.iter("testcase"):
        key = "%s::%s" % (os.path.basename(tc.get("classname", "")), tc.get("name", ""))
        k = seen.get(key, 0)
        seen[key] = k + 1
        if k:
            key = "%s#%d" % (key, k)
        bad = tc.find("failure") is not None or tc.find("error") is not None
        status[key] = "failed" if bad else "passed"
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
