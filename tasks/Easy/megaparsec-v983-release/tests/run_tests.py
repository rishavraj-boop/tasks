#!/usr/bin/env python3
"""Score an agent's megaparsec tree against the hidden 9.8.3 test suite.

usage: run_tests.py REPO TESTS LOGS
Replaces REPO/megaparsec-tests with the hidden copy (its dependency on the exact megaparsec version is relaxed), builds the
`megaparsec` library of the tree and the test suite with cabal against the cached Hackage packages (examples and helper
definitions of the test modules that do not compile against the agent's library are cut out, see below), runs the hspec
suite and scores
reward = mean over features of (fail-to-pass examples passing / total in that feature)
         x fraction of pass-to-pass examples that still pass.
A library that does not build scores 0. Test ids: the hspec path of an example, "Module/describe/.../it".
"""
import json, os, re, shutil, subprocess, sys

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden")
NL = chr(10)
shutil.rmtree(os.path.join(repo, "megaparsec-tests"), ignore_errors=True)
shutil.copytree(os.path.join(hid, "megaparsec-tests"), os.path.join(repo, "megaparsec-tests"))
tcabal = os.path.join(repo, "megaparsec-tests", "megaparsec-tests.cabal")
txt = open(tcabal, encoding="utf-8").read()
txt = re.sub(r"megaparsec\s*==\s*[0-9.]+", "megaparsec", txt)
open(tcabal, "w", encoding="utf-8", newline="").write(txt)
open(os.path.join(repo, "cabal.project.verify"), "w").write(
    "packages: . megaparsec-tests /opt/hspec-megaparsec-2.2.1" + NL + "index-state: 2026-10-30T00:00:00Z" + NL + "tests: True" + NL + "optimization: False" + NL)
shutil.rmtree(os.path.join(repo, "dist-newstyle"), ignore_errors=True)
common = ["--offline", "--project-file=cabal.project.verify"]


def fail(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


def run(cmd, log, timeout):
    p = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, timeout=timeout)
    open(os.path.join(logs, log), "w").write(p.stdout + p.stderr)
    return p


# the library on its own: an error there is fatal
p = run(["cabal", "build"] + common + ["megaparsec"], "build-lib.log", 3000)
if p.returncode != 0:
    fail("library does not build")

HEADER = re.compile(r"\s*(it|prop|describe|context|specify|xit|xdescribe|before|beforeAll|around|aroundWith|runIO)\b")
ERR = re.compile(r"^(\S+\.hs):(\d+):(\d+)(?:-\d+)?: error")
removed = []


def indent_of(line):
    return len(line) - len(line.lstrip(" "))


def cut(path, err_lines):
    """Replace the innermost example/group around each error line (or the helper definition, or the import) by `return ()`."""
    lines = open(path, encoding="utf-8").read().split(NL)
    drops = []  # (start, end_exclusive, replacement)
    for ln in sorted(set(err_lines)):
        i = ln - 1
        if i >= len(lines):
            continue
        if re.match(r"import\s", lines[i]) or (i > 0 and re.match(r"import\s", lines[i].lstrip()) is None and lines[i].startswith(" ") and False):
            j = i + 1
            while j < len(lines) and lines[j].startswith(" ") and lines[j].strip():
                j += 1
            drops.append((i, j, None))
            continue
        # innermost enclosing header with a smaller indentation (or the header line itself)
        cur = indent_of(lines[i])
        k = i
        found = None
        while k >= 0:
            l = lines[k]
            if l.strip() and not l.lstrip().startswith("--"):
                ind = indent_of(l)
                if HEADER.match(l) and (ind < cur or k == i or ind <= cur and k < i and False):
                    found = k
                    break
                if ind < cur:
                    cur = ind
                if ind == 0 and k < i:
                    break
            k -= 1
        if found is None:
            # a top-level helper: drop the whole item (signature and definition)
            k = i
            while k > 0 and (not lines[k].strip() or lines[k].startswith(" ")):
                k -= 1
            name = lines[k].split()[0] if lines[k].strip() else None
            s = k
            while s > 0 and lines[s - 1].strip() and not lines[s - 1].startswith(" ") and name and lines[s - 1].split()[0] == name:
                s -= 1
            e = i + 1
            while e < len(lines) and (not lines[e].strip() or lines[e].startswith(" ") or (name and lines[e].split()[0] == name)):
                e += 1
            if lines[k].startswith("spec") or lines[k].startswith("module"):
                return False
            drops.append((s, e, None))
            continue
        ind = indent_of(lines[found])
        e = found + 1
        while e < len(lines) and (not lines[e].strip() or indent_of(lines[e]) > ind or lines[e].lstrip().startswith("--")):
            e += 1
        while e > found + 1 and not lines[e - 1].strip():
            e -= 1
        drops.append((found, e, " " * ind + "return ()"))
    if not drops:
        return False
    drops.sort(reverse=True)
    last_start = None
    for s, e, rep in drops:
        if last_start is not None and e > last_start:
            continue  # overlaps one that was already handled (the enclosing one was applied first)
        lines[s:e] = [rep] if rep is not None else []
        last_start = s
    open(path, "w", encoding="utf-8", newline="").write(NL.join(lines))
    removed.append("%s (%d cuts)" % (os.path.relpath(path, repo), len(drops)))
    return True


built = False
for _ in range(60):
    p = run(["cabal", "build", "--keep-going"] + common + ["--enable-tests", "megaparsec-tests:test:tests"], "build.log", 3000)
    if p.returncode == 0:
        built = True
        break
    out = p.stdout + p.stderr
    errs = {}
    other = False
    for line in out.splitlines():
        m = ERR.match(line)
        if m:
            f = os.path.normpath(os.path.join(repo, m.group(1)))
            alt = os.path.normpath(os.path.join(repo, "megaparsec-tests", m.group(1)))
            if not os.path.exists(f) and os.path.exists(alt):
                f = alt  # GHC reports paths relative to the package directory
            errs.setdefault(f, set()).add(int(m.group(2)))
    if not errs:
        fail("build failed without a source error")
    tdir = os.path.join(repo, "megaparsec-tests") + os.sep
    if any(not f.startswith(tdir) for f in errs):
        fail("library or build description does not compile against the tests")
    progressed = False
    for f, lns in errs.items():
        if f.endswith("Spec.hs") or f.endswith("AdHoc.hs"):
            if cut(f, lns):
                progressed = True
            elif f.endswith("Spec.hs"):
                # no way to cut around the errors: the module has no examples left
                mod = re.sub(r"[^A-Za-z0-9_.]", "", os.path.relpath(f, os.path.join(repo, "megaparsec-tests", "tests")).replace(os.sep, ".")[:-3])
                open(f, "w", encoding="utf-8").write("module %s (spec) where" % mod + NL + "import Test.Hspec" + NL + "spec :: Spec" + NL + "spec = return ()" + NL)
                removed.append(os.path.relpath(f, repo) + " (whole)")
                progressed = True
    if not progressed:
        fail("tests do not compile")
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed))
if not built:
    fail("tests do not compile")

p = run(["cabal", "test"] + common + ["--test-show-details=direct", "megaparsec-tests:test:tests"], "test.log", 2400)
status = {}
leaf = re.compile(r"^(\s*)(.*?) \[(✔|✘)\]\s*$")
stack = []  # (indent, text)
for line in open(os.path.join(logs, "test.log"), encoding="utf-8", errors="replace"):
    line = line.rstrip(NL)
    m = leaf.match(line)
    if m:
        ind, name = len(m.group(1)), m.group(2)
        while stack and stack[-1][0] >= ind:
            stack.pop()
        key = "/".join([t for _, t in stack] + [name])
        k, n = key, 1
        while k in status:
            n += 1
            k = "%s#%d" % (key, n)
        status[k] = "passed" if m.group(3) == "✔" else "failed"
        continue
    s = line.strip()
    if s and not s.startswith(("Test suite", "Running", "Randomized", "Finished", "Failures", "Examples", "Test suite logged")) \
            and re.match(r"^\s{0,40}\S", line) and not re.match(r"^\s*\d+\)", line):
        ind = len(line) - len(line.lstrip(" "))
        if ind >= 0 and (not stack or ind > stack[-1][0] or True):
            while stack and stack[-1][0] >= ind:
                stack.pop()
            stack.append((ind, s))
json.dump(status, open(os.path.join(logs, "status.json"), "w"), ensure_ascii=False)

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("examples seen:", len(status), "passed:", sum(v == "passed" for v in status.values()))
    sys.exit(0)
ids = json.load(open(ids_path, encoding="utf-8"))


def frac(keys):
    return sum(status.get(k) == "passed" for k in keys) / len(keys) if keys else 1.0


feature_scores = {k: frac(v) for k, v in ids["features"].items()}
reg = frac(ids["p2p"])
reward = sum(feature_scores.values()) / len(feature_scores) * reg
res = {"reward": round(reward, 4), "features": {k: round(v, 3) for k, v in feature_scores.items()}, "regression": round(reg, 4)}
json.dump(res, open(os.path.join(logs, "score.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
