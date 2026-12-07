#!/usr/bin/env python3
"""Score an agent's ocaml-re tree against the hidden re 1.14.0 test suite.

usage: run_tests.py REPO TESTS LOGS
Replaces REPO/lib_test and dune-project with the hidden copies (the ppx_expect suite lib_test/expect, native mode, no warnings as errors), builds the
inline test runner with dune (offline). Test blocks (`let%expect_test`) that do not compile against the agent's API are blanked
(the line numbers of the other blocks do not change); a block that is blanked or whose expectation differs from the output counts
as failed. Every expect test is run on its own with the inline test runner. Case id: "<file>:<line>:<name>". Then
reward = mean over features of (fail-to-pass blocks passing / total in that feature)
         x fraction of pass-to-pass blocks that still pass.
A tree whose library does not compile scores 0.
"""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden")
os.makedirs(logs, exist_ok=True)
NL = chr(10)

shutil.rmtree(os.path.join(repo, "lib_test"), ignore_errors=True)
shutil.copytree(os.path.join(hid, "lib_test"), os.path.join(repo, "lib_test"))
shutil.copy(os.path.join(hid, "dune-project"), os.path.join(repo, "dune-project"))
for extra in ("benchmarks",):
    shutil.rmtree(os.path.join(repo, extra), ignore_errors=True)
shutil.rmtree(os.path.join(repo, "_build"), ignore_errors=True)
removed = []
TARGET = "lib_test/expect/.re_tests.inline-tests/inline-test-runner.exe"


def fatal(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


def dune_build(log):
    p = subprocess.run(["dune", "build", "--root", ".", "-j", "4", "--display", "short", "--cache=disabled", TARGET], cwd=repo,
                       capture_output=True, encoding="utf-8", errors="replace", timeout=3000)
    open(os.path.join(logs, log), "w").write(p.stdout + p.stderr)
    return p


START = re.compile(r"(let|open|module|type|include|exception|external|\[%%|;;|\(\*)")


def chunk_spans(lines):
    """(first_line, last_line) 0-based inclusive spans of top-level items, items start in column 0."""
    starts = [i for i, l in enumerate(lines) if START.match(l)]
    spans = []
    for k, s in enumerate(starts):
        e = (starts[k + 1] - 1) if k + 1 < len(starts) else len(lines) - 1
        spans.append((s, e))
    return spans


def fix_errors(errs, unbound):
    changed = False
    for rel, lns in errs.items():
        fp = os.path.join(repo, rel)
        if not os.path.exists(fp):
            continue
        lines = open(fp, encoding="utf-8", errors="replace").read().split(NL)
        spans = chunk_spans(lines)
        blank = set()
        whole = False
        for ln in lns:
            i = ln - 1
            hit = [(s, e) for s, e in spans if s <= i <= e]
            if not hit:
                whole = True
                break
            s, e = hit[0]
            if re.match(r"(open|module|type|include|exception|external|\[%%)", lines[s]):
                whole = True
                break
            blank.update(range(s, e + 1))
        for name in unbound.get(rel, ()):
            pat = re.compile((r"(?<![\w.'])" if "." not in name else "") + re.escape(name) + r"(?![\w'])")
            for s, e in spans:
                body = NL.join(lines[s:e + 1])
                if not re.match(r"(open|module|type|include|exception|external|\[%%)", lines[s]) and pat.search(body):
                    blank.update(range(s, e + 1))
        if whole:
            open(fp, "w").write(NL * len(lines))
            removed.append("%s (whole file)" % rel)
        else:
            open(fp, "w", encoding="utf-8", newline="").write(NL.join("" if i in blank else l for i, l in enumerate(lines)))
            removed.append("%s (%d lines)" % (rel, len(blank)))
        changed = True
    return changed


ERR = re.compile(r'^File "([^"]+)", lines? (\d+)(?:-\d+)?, characters')
UNB = re.compile(r"Unbound (?:value|module|constructor|type|record field|label|module type)\s+(\S+)")
built = False
for rnd in range(150):
    p = dune_build("build-%d.log" % rnd)
    if p.returncode == 0:
        built = True
        break
    out = (p.stdout + p.stderr).split(NL)
    errs, unbound, nontest = {}, {}, []
    for i, line in enumerate(out):
        m = ERR.match(line)
        if not m:
            continue
        nxt = " ".join(out[i + 1:i + 7])
        if "Error" not in nxt:
            continue
        f, ln = m.group(1).replace(".pp.ml", ".ml"), int(m.group(2))
        if f.startswith("lib_test/") and f.endswith(".ml") and "/ppx_expect_common/" not in f and "/private_re/" not in f:
            errs.setdefault(f, set()).add(ln)
            mu = UNB.search(nxt)
            if mu:
                unbound.setdefault(f, set()).add(mu.group(1))
        else:
            nontest.append(f)
    if nontest and not errs:
        fatal("library does not compile: " + ",".join(sorted(set(nontest))[:3]))
    if not errs or not fix_errors(errs, unbound):
        fatal("tests do not build and could not be cut")
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed))
if not built:
    fatal("tests do not build")

rundir = os.path.join(repo, "_build", "default", "lib_test", "expect")
runner = "./.re_tests.inline-tests/inline-test-runner.exe"
lst = subprocess.run([runner, "inline-test-runner", "re_tests", "-list-test-names"], cwd=rundir, capture_output=True, encoding="utf-8", errors="replace", timeout=600)
open(os.path.join(logs, "list.log"), "w").write(lst.stdout + lst.stderr)
pat = re.compile(r'^File "([^"]+)", line (\d+), characters [\d-]+: (.*?)(?: \([\d.]+ sec\))?\s*$')
jobs = []
for line in lst.stdout.splitlines():
    m = pat.match(line)
    if m:
        jobs.append((m.group(1), int(m.group(2)), m.group(3)))


def run_one(job):
    f, ln, name = job
    key = "%s:%d:%s" % (f, ln, name)
    try:
        p = subprocess.run([runner, "inline-test-runner", "re_tests", "-only-test", 'File "%s", line %d' % (f, ln)], cwd=rundir,
                           capture_output=True, encoding="utf-8", errors="replace", timeout=300)
        return key, ("passed" if p.returncode == 0 else "failed")
    except subprocess.TimeoutExpired:
        return key, "failed"


status = {}
with ThreadPoolExecutor(6) as ex:
    for k, v in ex.map(run_one, jobs):
        status[k] = v
json.dump(status, open(os.path.join(logs, "status.json"), "w"))

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("blocks:", len(status), "passed:", sum(v == "passed" for v in status.values()))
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
