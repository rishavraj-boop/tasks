#!/usr/bin/env python3
"""Score an agent's cmarkit tree against the hidden v0.4.0 test suite.

usage: run_tests.py REPO TESTS LOGS
Builds the agent's src/*.ml(i) (everything except src/tool) into a library, then builds our copies of the test programs
(test_spec, test_commonmark_render, test_issues, with test cases that do not compile cut out) and our copies of the
`cmarkit` tool commands, and scores

    reward = mean over features of (fail-to-pass cases passing / total in that feature)
             x fraction of pass-to-pass cases that still pass.

Case ids: spec/<n> (CommonMark specification example n rendered to HTML), cmr/<n> (example n rendered to CommonMark and back),
issues/<name> (regression tests for reported issues) and expect/<file>::<command> (tool output against its expectation file).
A library that does not compile scores 0.
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden")
work = tempfile.mkdtemp(prefix="cmk-")
lib = os.path.join(work, "lib")
os.makedirs(lib)
os.makedirs(logs, exist_ok=True)
NL = chr(10)


def run(cmd, cwd, log=None, timeout=900):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if log:
        open(os.path.join(logs, log), "w").write("$ " + " ".join(cmd) + NL + p.stdout + p.stderr)
    return p


def fatal(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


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
    p = run(["ocamlfind", "ocamlopt", "-c", n], lib, "lib-%s.log" % n)
    if p.returncode != 0:
        fatal("library sources do not compile: " + n)
    if n.endswith(".ml"):
        cmx.append(n[:-3] + ".cmx")
p = run(["ocamlfind", "ocamlopt", "-a", "-o", "cmarkit.cmxa"] + cmx, lib, "lib-archive.log")
if p.returncode != 0:
    fatal("library archive failed")

# ---- test programs -------------------------------------------------------------------------------------------------
tdir = os.path.join(work, "t")
shutil.copytree(os.path.join(hid, "test"), tdir)
PKG = ["-package", "b0.kit,b0.std,cmdliner", "-linkpkg", "-I", lib, os.path.join(lib, "cmarkit.cmxa")]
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


def build_test(main, exe, cut=False):
    for _ in range(40):
        p = run(["ocamlfind", "ocamlopt"] + PKG + ["spec.mli", "spec.ml", main + ".ml", "-o", exe], tdir, "build-%s.log" % exe)
        if p.returncode == 0:
            return True
        if not cut:
            return False
        errs = re.findall(r'File "%s\.ml", line (\d+)' % re.escape(main), p.stderr + p.stdout)
        if not errs or not cut_toplevel(os.path.join(tdir, main + ".ml"), sorted({int(e) for e in errs})):
            return False
        removed.append("%s.ml: cut a definition" % main)
    return False


spec_json = os.path.join(tdir, "spec.json")
examples = [e["example"] for e in json.load(open(spec_json, encoding="utf-8"))]
status = {}
have_spec = build_test("test_spec", "test_spec")
have_cmr = build_test("test_commonmark_render", "test_cmr")
have_issues = build_test("test_issues", "test_issues", cut=True)


def one(args):
    key, cmd = args
    try:
        p = subprocess.run(cmd, cwd=tdir, capture_output=True, text=True, timeout=180)
        return key, "passed" if p.returncode == 0 else "failed"
    except subprocess.TimeoutExpired:
        return key, "failed"


jobs = []
for n in examples:
    if have_spec:
        jobs.append(("spec/%d" % n, [os.path.join(tdir, "test_spec"), "--file=" + spec_json, str(n)]))
    else:
        status["spec/%d" % n] = "failed"
# test_commonmark_render ends with a snapshot of the whole run, so it only makes sense on all examples at once:
# an example fails when its URL shows up in the report of the run
if have_cmr:
    try:
        out = subprocess.run([os.path.join(tdir, "test_cmr"), "--file=" + spec_json], cwd=tdir, capture_output=True,
                             text=True, timeout=900)
        open(os.path.join(logs, "run-cmr.log"), "w").write(out.stdout + out.stderr)
        failed_ids = {int(m) for m in re.findall(r"#example-(\d+)", out.stdout + out.stderr)}
        text = out.stdout + out.stderr
        # the run counts only if it finished: both example loops (no layout, with layout) print a final count over all
        # examples, the with-layout summary is printed, the test library printed its verdict and nothing crashed
        N = len(examples)
        counts = re.findall(r"^\s*(?:(\d+) examples passed|(\d+)/(\d+) examples failed)\s*$", text, re.M)
        loops_done = len(counts) == 2 and all((a and int(a) == N) or (c and int(c) == N) for a, b, c in counts)
        ran = (loops_done and re.search(r"^\s*\d+/%d round trip\s*$" % N, text, re.M) is not None
               and re.search(r"(PASS|FAIL)\s+\d+(/\d+)? tests? (passed|failed)", text) is not None
               and "Fatal error" not in text and "exception" not in text.lower() and out.returncode >= 0)
    except subprocess.TimeoutExpired:
        failed_ids, ran = set(), False
    for n in examples:
        status["cmr/%d" % n] = "failed" if (n in failed_ids or not ran) else "passed"
else:
    for n in examples:
        status["cmr/%d" % n] = "failed"
if have_issues:
    names_out = subprocess.run([os.path.join(tdir, "test_issues"), "--list"], cwd=tdir, capture_output=True,
                               text=True, timeout=120).stdout
    for name in [l.strip() for l in names_out.splitlines() if l.strip()]:
        jobs.append(("issues/" + name, [os.path.join(tdir, "test_issues"), "-i", name.lower()]))

# ---- tool commands and expectation files ---------------------------------------------------------------------------
tool = os.path.join(work, "tool")
shutil.copytree(os.path.join(hid, "tool"), tool)
TPKG = ["-package", "cmdliner,unix", "-linkpkg", "-I", lib, os.path.join(lib, "cmarkit.cmxa")]
exes = {}
for mode in ("commonmark", "html", "latex", "locs"):
    mod = "cmd_" + mode
    open(os.path.join(tool, "main_%s.ml" % mode), "w").write("let () = exit (Cmdliner.Cmd.eval' %s.cmd)" % mod.capitalize() + NL)
    exe = os.path.join(tool, "tool_" + mode)
    p = run(["ocamlfind", "ocamlopt"] + TPKG + ["cmarkit_std.mli", "cmarkit_std.ml", "cmarkit_cli.mli", "cmarkit_cli.ml",
             mod + ".mli", mod + ".ml", "main_%s.ml" % mode, "-o", exe], tool, "build-tool-%s.log" % mode)
    exes[mode] = exe if p.returncode == 0 else None
expect_dir = os.path.join(tdir, "expect")
variants = [("commonmark", [], ".trip.md", "trip"), ("html", ["-c", "--unsafe"], ".html", "html"), ("latex", [], ".latex", "latex"),
            ("locs", [], ".locs", "locs"), ("locs", ["--no-layout"], ".nolayout.locs", "nolayout-locs")]
for f in sorted(os.listdir(expect_dir)):
    if not f.endswith(".md") or f.endswith(".trip.md"):
        continue
    base = f[:-3]
    for mode, args, ext, label in variants:
        key = "expect/%s::%s" % (f, label)
        exe = exes.get(mode)
        if exe is None:
            status[key] = "failed"
            continue
        cmd = [exe] + args + (["--exts"] if f.endswith(".exts.md") else []) + [f]
        jobs.append((key, ("EXPECT", cmd, os.path.join(expect_dir, base + ext))))


def run_job(job):
    key, cmd = job
    if isinstance(cmd, tuple):
        _, c, expected = cmd
        try:
            p = subprocess.run(c, cwd=expect_dir, capture_output=True, text=True, timeout=120)
            good = p.returncode == 0 and os.path.exists(expected) and p.stdout == open(expected, encoding="utf-8").read()
        except Exception:
            good = False
        return key, "passed" if good else "failed"
    return one(job)


with ThreadPoolExecutor(8) as ex:
    for key, st in ex.map(run_job, jobs):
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
