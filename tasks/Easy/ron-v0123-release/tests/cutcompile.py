"""Cut test code that does not compile out of the integration-test files (tests/*.rs) of the kdl crate.

An error inside a function removes just that function (with the attributes and comments directly above it);
an error anywhere else in a test file (imports, type definitions, statics) removes the whole file; errors in the
library (src/) are fatal.
"""
import os
import re
import subprocess

NL = chr(10)
FEATURES = ["--features", "integer128,indexmap,internal-span-substring-test"]
BS = chr(92)
Q = chr(34)


def find_spans(text):
    """Brace blocks as (open_line, close_line, depth_before), ignoring braces in comments, strings, raw strings and chars."""
    spans, stack = [], []
    depth = 0
    line_no = 0
    state = None
    raw_end = None
    j = 0
    n = len(text)
    while j < n:
        c = text[j]
        nxt = text[j + 1] if j + 1 < n else ""
        if state is None:
            if c == "/" and nxt == "/":
                state = "line"
                j += 2
                continue
            if c == "/" and nxt == "*":
                state = "block"
                j += 2
                continue
            m = re.match(r'b?r(#*)"', text[j:j + 24]) if c in "br" else None
            if m and (j == 0 or not (text[j - 1].isalnum() or text[j - 1] == "_")):
                raw_end = Q + m.group(1)
                state = "raw"
                j += m.end()
                continue
            if c == Q:
                state = "str"
            elif c == "'":
                if re.match(r"'(?:[^'\\]|\\.[^']*)'", text[j:j + 12]):
                    k = text.find("'", j + 2 if text[j + 1] != BS else j + 3)
                    j = k if k > 0 else j
            elif c == "{":
                stack.append((line_no, depth))
                depth += 1
            elif c == "}":
                depth -= 1
                if stack:
                    o, d = stack.pop()
                    spans.append((o, line_no, d))
            elif c == NL:
                line_no += 1
        else:
            if c == NL:
                line_no += 1
            if state == "line":
                if c == NL:
                    state = None
            elif state == "block":
                if c == "*" and nxt == "/":
                    state = None
                    j += 1
            elif state == "raw":
                if text.startswith(raw_end, j):
                    state = None
                    j += len(raw_end) - 1
            elif c == BS:
                j += 1
            elif state == "str" and c == Q:
                state = None
        j += 1
    return spans


def fn_span(lines, spans, err_line):
    """Outermost `fn` block containing err_line (modules do not count), extended over its attributes; None if outside any fn."""
    best = None
    for o, e, d in spans:
        if not (o <= err_line <= e):
            continue
        k = o
        hdr = lines[o]
        while not re.search(r"\bfn\b", hdr) and k > o - 8 and k > 0:
            if lines[k].rstrip().endswith((";", "}")) and k != o:
                break
            k -= 1
            hdr = lines[k]
        if re.search(r"\bfn\b", hdr) and not re.search(r"\bmod\b", lines[o]):
            if best is None or o < best[2]:
                best = (k, e, o)
    if best is None:
        return None
    start = best[0]
    while start > 0 and re.match(r"\s*(#\[|#!\[|//|///)", lines[start - 1]):
        start -= 1
    return start, best[1]


def cut_until_compiles(repo, targets, env, max_rounds=40):
    """targets: list of `--test name` cargo arguments. Returns (ok, removed_descriptions, message)."""
    removed = []
    pat = re.compile(r"^\s*--> (\S+?):(\d+):(\d+)\s*$")
    err_hdr = re.compile(r"^error(\[E\d+\])?: ")
    for _ in range(max_rounds):
        p = subprocess.run(["cargo", "build", "--offline", "--keep-going"] + FEATURES + targets,
                           cwd=repo, capture_output=True, text=True, env=env, timeout=3000)
        if p.returncode == 0:
            return True, removed, ""
        out = (p.stdout + p.stderr).split(NL)
        errs = []
        i = 0
        while i < len(out):
            if err_hdr.match(out[i]) and not out[i].startswith("error: could not compile") and "aborting due to" not in out[i]:
                for k in range(i + 1, min(i + 6, len(out))):
                    m = pat.match(out[k])
                    if m:
                        errs.append((m.group(1), int(m.group(2)) - 1))
                        break
            i += 1
        if not errs:
            return False, removed, "build failed without a located source error"
        for f, _ln in errs:
            if not f.replace(BS, "/").startswith("tests/"):
                return False, removed, "library sources do not compile: " + f
        byfile = {}
        for f, ln in errs:
            byfile.setdefault(f, set()).add(ln)
        changed = False
        for f, lns in byfile.items():
            fp = os.path.join(repo, f)
            if not os.path.exists(fp):
                continue
            text = open(fp, encoding="utf-8", errors="replace").read()
            lines = text.split(NL)
            spans = find_spans(text)
            cuts, whole = [], False
            for ln in sorted(lns):
                sp = fn_span(lines, spans, ln)
                if sp is None:
                    whole = True
                    break
                cuts.append(sp)
            if whole:
                open(fp, "w").write("// removed: did not compile against the submitted library" + NL)
                removed.append(f)
                changed = True
                continue
            drop = set()
            for a, b in cuts:
                drop.update(range(a, b + 1))
            open(fp, "w", encoding="utf-8", newline="").write(NL.join(l for i2, l in enumerate(lines) if i2 not in drop))
            removed.append("%s (%d fns)" % (f, len(cuts)))
            changed = True
        if not changed:
            return False, removed, "could not cut the failing tests"
    return False, removed, "tests do not compile"
