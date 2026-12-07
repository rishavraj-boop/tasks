#!/usr/bin/env python3
"""Score an agent's containers tree against the hidden containers-0.8.1 test suites.

usage: run_tests.py REPO TESTS LOGS
Replaces REPO/containers-tests with the hidden copy (benchmarks removed), builds the `containers` library of the tree and every
test suite of containers-tests with cabal (no optimisation; the package tarballs are cached). Test code that does not compile against the agent's library
is cut out (an import item that does not exist is removed, a binding that does not type-check is replaced by `error "cut"`, a
reference to a missing name is removed from its list), the suites are run with tasty and scored:
reward = mean over features of (fail-to-pass properties passing / total in that feature)
         x fraction of pass-to-pass properties that still pass.
Test id: "<suite>/<group>/.../<test name>". A library that does not build scores 0.
"""
import json, os, re, shutil, subprocess, sys

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden")
os.makedirs(logs, exist_ok=True)
NL = chr(10)

shutil.rmtree(os.path.join(repo, "containers-tests"), ignore_errors=True)
shutil.copytree(os.path.join(hid, "containers-tests"), os.path.join(repo, "containers-tests"))
shutil.rmtree(os.path.join(repo, "dist-newstyle"), ignore_errors=True)


def patch_cabal():
    """The test package compiles a copy of the library sources with -DTESTING: drop the modules the tree has no source file for,
    the -Werror flags and the -O2 flags (the tree is built without optimisation)."""
    cp = os.path.join(repo, "containers-tests", "containers-tests.cabal")
    txt = open(cp, encoding="utf-8").read()
    m = re.search(r"(?ms)^library\s*$.*?(?=^\S)", txt)
    if m:
        block = m.group(0)
        out = []
        for line in block.split(NL):
            mm = re.match(r"^(\s+)([A-Z][A-Za-z0-9_.]*)\s*$", line)
            if mm:
                f = os.path.join(repo, "containers", "src", mm.group(2).replace(".", os.sep) + ".hs")
                if not os.path.exists(f):
                    continue
            out.append(line)
        # library sources that the module lists do not mention (internal modules of the tree) are linked in as other-modules
        listed = set(re.findall(r"(?m)^\s+([A-Z][A-Za-z0-9_.]*)\s*$", NL.join(out)))
        extra = []
        srcroot = os.path.join(repo, "containers", "src")
        for dp, _, fns in os.walk(srcroot):
            for fn in fns:
                if fn.endswith(".hs"):
                    mod = os.path.relpath(os.path.join(dp, fn), srcroot)[:-3].replace(os.sep, ".")
                    if mod not in listed:
                        extra.append("    " + mod)
        if extra:
            for k, line in enumerate(out):
                if re.match(r"^\s*other-modules:\s*$", line):
                    out[k + 1:k + 1] = sorted(extra)
                    break
        txt = txt[:m.start()] + NL.join(out) + txt[m.end():]
    txt = re.sub(r"(?m)^\s*-Werror\S*\s*$", "", txt)
    txt = re.sub(r"(?m)^(\s*)ghc-options:\s*-Werror\s*$", lambda mm: mm.group(1) + "ghc-options: -w", txt)
    txt = txt.replace("-O2", "-O0")
    open(cp, "w", encoding="utf-8", newline="").write(txt)


patch_cabal()
open(os.path.join(repo, "cabal.project.verify"), "w").write(
    "packages: containers containers-tests" + NL + "index-state: 2026-10-30T00:00:00Z" + NL + "tests: True" + NL +
    "benchmarks: False" + NL + "optimization: False" + NL + "allow-newer: all:containers" + NL)
common = ["--project-file=cabal.project.verify"]
removed = []


def fatal(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


def run(cmd, log, timeout):
    try:
        p = subprocess.run(cmd, cwd=repo, capture_output=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired as ex:
        out = ex.stdout.decode("utf-8", "replace") if isinstance(ex.stdout, bytes) else (ex.stdout or "")
        p = subprocess.CompletedProcess(cmd, 124, out, "timeout")
    open(os.path.join(logs, log), "w").write(p.stdout + p.stderr)
    return p


p = run(["cabal", "build"] + common + ["containers:lib:containers"], "build-lib.log", 3400)
if p.returncode != 0:
    fatal("containers library does not build")

cabal_txt = open(os.path.join(repo, "containers-tests", "containers-tests.cabal"), encoding="utf-8").read()
suites = re.findall(r"(?m)^test-suite\s+(\S+)", cabal_txt)

# ---- cutting -----------------------------------------------------------------------------------------------------------
ERR = re.compile(r"^(\S+\.hs):(\d+):(\d+)(?:-\d+)?: error")


def chunks(lines):
    """top-level chunks as (start, end_exclusive); a chunk starts at a column-0 line that is not blank, a comment or a closer."""
    starts = [i for i, l in enumerate(lines) if l and not l[0].isspace() and not l.startswith(("--", "{-", "-}", ")", "]", "}", "#"))]
    out = []
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(lines)
        out.append((s, e))
    return out


def head_name(line):
    m = re.match(r"([a-z_][A-Za-z0-9_']*)\b", line)
    return m.group(1) if m else None


SIG = re.compile(r"[a-z_][A-Za-z0-9_']*\s*(,\s*[a-z_][A-Za-z0-9_']*\s*)*::")
NAMES_ONLY = re.compile(r"[a-z_][A-Za-z0-9_']*\s*(,\s*[a-z_][A-Za-z0-9_']*\s*)*$")


def is_sig(lines, s, e):
    """A type-signature chunk: `name :: ...` on one line, or `name` alone with `:: ...` on the next line (multi-line signature)."""
    if SIG.match(lines[s]):
        return True
    if NAMES_ONLY.match(lines[s]):
        for k in range(s + 1, e):
            if lines[k].strip():
                return lines[k].lstrip().startswith("::")
    return False


def drop_export(chunk, name):
    """Remove `name` from the export list of a module header chunk (keeps the number of lines)."""
    i0 = chunk.find("(")
    w = re.search(r"\)\s*where\b", chunk)
    if i0 < 0 or not w or w.start() < i0:
        return chunk
    body = chunk[i0 + 1:w.start()]
    parts, depth, cur = [], 0, ""
    for ch in body:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    pat = re.compile(r"\s*(?:type\s+|pattern\s+)?\(?%s\)?\s*(?:\(.*\))?\s*$" % re.escape(name), re.S)
    keep = [p for p in parts if not pat.match(re.sub(r"--[^\n]*", "", p))]
    if len(keep) == len(parts):
        return chunk
    new = chunk[:i0 + 1] + ",".join(keep) + chunk[w.start():]
    return new + NL * (chunk.count(NL) - new.count(NL))


def fix_file(path, items):
    """items: list of (line, message). Returns True when changed."""
    lines = open(path, encoding="utf-8", errors="replace").read().split(NL)
    cs = chunks(lines)
    orig = list(lines)
    changed = False
    for ln, msg in sorted(items, key=lambda t: -t[0]):
        i = ln - 1
        hit = [(s, e) for s, e in cs if s <= i < e]
        if not hit:
            continue
        s, e = hit[0]
        first = lines[s]
        m = re.search(r"does not export [‘']([^’']+)[’']", msg)
        if first.startswith("import") and m:
            name = re.escape(m.group(1))
            chunk = NL.join(lines[s:e])
            new = re.sub(r"\s*,?\s*(?:type\s+|pattern\s+)?\(?%s\)?(?:\([^)]*\))?\s*(?=[,)])" % name, "", chunk, count=1)
            if new == chunk:
                new = ""
            nl = new.split(NL) if new else []
            lines[s:e] = nl + [""] * (e - s - len(nl))
            changed = True
            continue
        if first.startswith("module"):
            # an exported name that no longer exists (its definition was cut): drop it from the export list
            mx = re.search(r"[Nn]ot in scope:\s*(?:type constructor or class\s*|data constructor\s*)?[‘'`]([^’'`]+)[’'`]", msg)
            if mx:
                chunk = NL.join(lines[s:e])
                new = drop_export(chunk, mx.group(1).split(".")[-1])
                if new != chunk:
                    nl = new.split(NL)
                    lines[s:e] = nl[:e - s] + [""] * (e - s - len(nl))
                    changed = True
            continue
        if first.startswith("import") or first.startswith(("module", "{-#")):
            if first.startswith("import"):
                lines[s:e] = [""] * (e - s)
                changed = True
            continue
        nm = head_name(first)
        # a reference to a missing name inside a list entry: drop the entry line
        if (nm == "main" or re.search(r"[Nn]ot in scope|Data constructor", msg)) and i != s:
            # drop the list entry (a `, entry` / `[ entry` item with its continuation lines) that holds the missing name
            j = i
            while j > s and not lines[j].lstrip().startswith((",", "[")):
                j -= 1
            if lines[j].lstrip().startswith((",", "[")) and j != s:
                k = i + 1
                while k < e and lines[k].strip() and not lines[k].lstrip().startswith((",", "]", ")")):
                    k += 1
                if lines[j].lstrip().startswith(","):
                    lines[j:k] = [""] * (k - j)
                else:
                    head = lines[j][:lines[j].index("[") + 1]
                    lines[j:k] = [head] + [""] * (k - j - 1)
                    if k < len(lines) and lines[k].lstrip().startswith(","):
                        lines[k] = lines[k].replace(",", " ", 1)
                changed = True
                continue
        if nm and nm not in ("data", "newtype", "type", "class", "instance", "deriving", "infixl", "infixr", "infix"):
            # replace every chunk defining this name (clauses), keep a type signature chunk
            for s2, e2 in cs:
                if head_name(lines[s2]) == nm and "::" not in lines[s2].split("=")[0]:
                    if s2 == s or s2 != s:
                        pass
            targets = [(s2, e2) for s2, e2 in cs if head_name(lines[s2]) == nm and not is_sig(lines, s2, e2)]
            if is_sig(lines, s, e):
                # error in the signature: drop the signature and every definition
                for s2, e2 in cs:
                    if head_name(lines[s2]) == nm:
                        lines[s2:e2] = [""] * (e2 - s2)
                changed = True
                continue
            if nm == "main":
                lines[s:e] = [""] * (e - s)
                changed = True
                continue
            for k, (s2, e2) in enumerate(targets):
                lines[s2:e2] = ([nm + ' = error "cut: did not compile against the submitted library"'] + [""] * (e2 - s2 - 1)) if k == 0 else [""] * (e2 - s2)
            changed = True
        else:
            lines[s:e] = [""] * (e - s)
            changed = True
    if changed:
        for ix, ol in enumerate(orig):
            if ol.startswith("#") and ix < len(lines) and lines[ix] == "":
                lines[ix] = ol
        open(path, "w", encoding="utf-8", newline="").write(NL.join(lines))
    return changed


def build_suite(name):
    for rnd in range(80):
        p = run(["cabal", "build"] + common + ["--enable-tests", "containers-tests:test:" + name], "build-%s-%d.log" % (name, rnd), 3400)
        if p.returncode == 0:
            return True
        out = (p.stdout + p.stderr).split(NL)
        items = {}
        for i, line in enumerate(out):
            m = ERR.match(line)
            if not m:
                continue
            f = m.group(1)
            fp = os.path.normpath(os.path.join(repo, f))
            alt = os.path.normpath(os.path.join(repo, "containers-tests", f))
            if not os.path.exists(fp):
                fp = alt
            if not os.path.exists(fp) or os.path.join(repo, "containers-tests") + os.sep not in fp + "":
                if not fp.startswith(os.path.join(repo, "containers-tests") + os.sep):
                    return False  # error outside the tests (library or build description)
            items.setdefault(fp, []).append((int(m.group(2)), " ".join(out[i:i + 8])))
        if not items:
            return False
        progressed = False
        for fp, its in items.items():
            if fix_file(fp, its):
                progressed = True
        if not progressed:
            return False
        removed.append("%s round %d" % (name, rnd))
    return False


built = {}
for name in suites:
    built[name] = build_suite(name)
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed) + NL + "not built: " + ",".join(n for n, ok in built.items() if not ok))

leaf = re.compile(r"^(\s*)(.*?):\s+(OK|FAIL)(?:\s+\(.*?s\))?\s*$")


def parse_tasty(name, out):
    """Hierarchical test ids from the console output of a tasty run."""
    res = {}
    stack = []
    for line in out.splitlines():
        m = leaf.match(line)
        if m:
            ind, nm = len(m.group(1)), m.group(2)
            while stack and stack[-1][0] >= ind:
                stack.pop()
            key = name + "/" + "/".join([t for _, t in stack] + [nm])
            k, n = key, 1
            while k in res:
                n += 1
                k = "%s#%d" % (key, n)
            res[k] = "passed" if m.group(3) == "OK" else "failed"
            continue
        s2 = line.strip()
        if s2 and not re.search(r":\s+(OK|FAIL)", line) and not s2.startswith(("+++", "Use ", "Falsifiable", "Exception", "Failed", "Test failed", "Gave up", "*** ", "All ", "1 out of", "Replay"))                 and len(line) - len(line.lstrip()) <= 12 and not re.match(r"^\s*[\[\(\{<]", line) and not re.match(r"^\s*\d+%", line):
            ind = len(line) - len(line.lstrip(" "))
            while stack and stack[-1][0] >= ind:
                stack.pop()
            stack.append((ind, s2))
    return res


# ---- run -----------------------------------------------------------------------------------------------------------
status = {}
for name in suites:
    if not built[name]:
        continue
    p = subprocess.run(["cabal", "list-bin"] + common + ["containers-tests:test:" + name], cwd=repo, capture_output=True, encoding="utf-8", errors="replace")
    exe = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
    if not exe or not os.path.exists(exe):
        continue
    try:
        r = subprocess.run([exe, "--color", "never", "--ansi-tricks", "false", "-j", "2"], cwd=os.path.join(repo, "containers-tests"),
                           capture_output=True, encoding="utf-8", errors="replace", timeout=1800)
        out = r.stdout + NL + r.stderr
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    open(os.path.join(logs, "test-%s.log" % name), "w").write(out)
    status.update(parse_tasty(name, out))
json.dump(status, open(os.path.join(logs, "status.json"), "w"), ensure_ascii=False)

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("tests seen:", len(status), "passed:", sum(v == "passed" for v in status.values()))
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
