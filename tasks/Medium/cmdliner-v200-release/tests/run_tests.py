#!/usr/bin/env python3
"""Score an agent's cmdliner tree against the hidden v2.0.0 test programs.

usage: run_tests.py REPO TESTS LOGS
Builds the agent's src/*.ml(i) (everything except src/tool) into a library that is packed under the module name Cmdlinerx (the
b0 test support library has its own cmdliner), then builds our copies of the test programs (test_arg, test_cmd, test_completion,
test_deprecation, test_legacy_prefix, test_man, test_term; `Cmdliner` is renamed `Cmdlinerx.Cmdliner`; test definitions that
do not compile against the agent's library are cut out) and runs every test case with TERM=xterm, and scores

    reward = mean over features of (fail-to-pass cases passing / total in that feature)
             x fraction of pass-to-pass cases that still pass.

Case id: "<test program>::<test name>". A test passes when its program exits 0 with only that test selected.
A library that does not compile scores 0.
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden", "test")
work = tempfile.mkdtemp(prefix="cmdl-")
lib = os.path.join(work, "lib")
pk = os.path.join(work, "pk")
tdir = os.path.join(work, "t")
os.makedirs(lib)
os.makedirs(pk)
os.makedirs(logs, exist_ok=True)
NL = chr(10)
PROGRAMS = ["test_arg", "test_cmd", "test_completion", "test_deprecation", "test_legacy_prefix", "test_man", "test_term"]


def run(cmd, cwd, log=None, timeout=900, env=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    if log:
        open(os.path.join(logs, log), "w").write("$ " + " ".join(cmd) + NL + p.stdout + p.stderr)
    return p


def fatal(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


def rename(path):
    s = open(path, encoding="utf-8").read()
    open(path, "w", encoding="utf-8").write(re.sub(r"\bCmdliner\b", "Cmdlinerx.Cmdliner", s))


# ---- library -------------------------------------------------------------------------------------------------------
files = glob.glob(os.path.join(repo, "src", "*.ml")) + glob.glob(os.path.join(repo, "src", "*.mli"))
for f in files:
    shutil.copy(f, lib)
names = sorted(os.path.basename(f) for f in files)
if not names:
    fatal("no library sources in src/")
dep = run(["ocamlfind", "ocamldep", "-sort"] + names, lib, "dep.log")
order = dep.stdout.split()
if dep.returncode != 0 or not order:
    fatal("cannot order the library sources")
cmx = []
for n in order:
    p = run(["ocamlfind", "ocamlopt", "-for-pack", "Cmdlinerx", "-c", n], lib, "lib-%s.log" % n)
    if p.returncode != 0:
        fatal("library sources do not compile: " + n)
    if n.endswith(".ml"):
        cmx.append(n[:-3] + ".cmx")
if "cmdliner.cmx" not in cmx:
    fatal("no cmdliner.ml in src/")
p = run(["ocamlfind", "ocamlopt", "-pack", "-o", "cmdlinerx.cmx"] + cmx, lib, "lib-pack.log")
if p.returncode != 0:
    fatal("library pack failed")
p = run(["ocamlfind", "ocamlopt", "-a", "-o", "cmdlinerx.cmxa", "cmdlinerx.cmx"], lib, "lib-archive.log")
if p.returncode != 0:
    fatal("library archive failed")
for f in ("cmdlinerx.cmi", "cmdlinerx.cmx", "cmdlinerx.cmxa", "cmdlinerx.a"):
    shutil.copy(os.path.join(lib, f), pk)

# ---- test programs -------------------------------------------------------------------------------------------------
shutil.copytree(hid, tdir)
for f in glob.glob(os.path.join(tdir, "*.ml")):
    rename(f)
PKG = ["-package", "b0.std", "-linkpkg", "-I", pk, os.path.join(pk, "cmdlinerx.cmxa")]
removed = []


def cut_toplevel(path, lines_with_errors):
    text = open(path, encoding="utf-8").read().split(NL)
    starts = [i for i, l in enumerate(text) if re.match(r"(let|open|module|type|exception|external)\b", l)]
    drop = set()
    for ln in lines_with_errors:
        k = max((s for s in starts if s <= ln - 1), default=None)
        if k is None or text[k].startswith("open"):
            return False
        nxt = min((s for s in starts if s > k), default=len(text))
        drop.update(range(k, nxt))
    open(path, "w", encoding="utf-8").write(NL.join(l for i, l in enumerate(text) if i not in drop))
    return True


def build_test(prog):
    for _ in range(60):
        p = run(["ocamlfind", "ocamlopt"] + PKG + ["testing_cmdliner.ml", prog + ".ml", "-o", prog], tdir, "build-%s.log" % prog)
        if p.returncode == 0:
            return True
        out = p.stderr + p.stdout
        errs = re.findall(r'File "([a-z_]+)\.ml", line (\d+)', out)
        if not errs:
            return False
        by = {}
        for f, ln in errs:
            by.setdefault(f, set()).add(int(ln))
        for f, lns in by.items():
            if f not in ("testing_cmdliner", prog) or not cut_toplevel(os.path.join(tdir, f + ".ml"), sorted(lns)):
                return False
            removed.append("%s.ml: cut a definition" % f)
    return False


env = dict(os.environ, TERM="xterm")
env.pop("NO_COLOR", None)
env.pop("CORRECT", None)
status = {}
jobs = []
for prog in PROGRAMS:
    # cuts are per program: testing_cmdliner.ml is restored for every program
    tc = os.path.join(tdir, "testing_cmdliner.ml")
    shutil.copy(os.path.join(hid, "testing_cmdliner.ml"), tc)
    rename(tc)
    if not build_test(prog):
        continue
    lst = subprocess.run([os.path.join(tdir, prog), "--list"], cwd=tdir, capture_output=True, text=True, timeout=120, env=env).stdout
    tnames = [l for l in lst.splitlines() if l.strip()]
    for nm in tnames:
        low = nm.lower()
        cmd = [os.path.join(tdir, prog), "-i", low]
        for other in tnames:
            if other != nm and other.lower().startswith(low):
                cmd += ["-x", other.lower()]
        jobs.append(("%s::%s" % (prog, nm), cmd))


def one(job):
    key, cmd = job
    try:
        p = subprocess.run(cmd, cwd=tdir, capture_output=True, text=True, timeout=120, env=env)
        return key, "passed" if p.returncode == 0 else "failed"
    except subprocess.TimeoutExpired:
        return key, "failed"


with ThreadPoolExecutor(6) as ex:
    for key, st in ex.map(one, jobs):
        status[key] = st
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed))
json.dump(status, open(os.path.join(logs, "status.json"), "w"))

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("cases:", len(status), "passed:", sum(v == "passed" for v in status.values()))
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
