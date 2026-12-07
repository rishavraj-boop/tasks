"""Cut test code that does not compile out of a C# test project.

An error inside a method removes just that method (with the attributes and comments directly above it);
an error anywhere else in a file (usings, fields, class level) removes the whole file.
"""
import os
import re
import shutil
import subprocess

NL = chr(10)
BS = chr(92)
Q = chr(34)


def find_spans(text):
    """Brace blocks as (open_line, close_line, depth_before), ignoring braces in comments, strings and chars."""
    spans, stack = [], []
    depth = 0
    line_no = 0
    state = None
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
            if text[j:j + 3] == Q * 3:
                state = "raw"
                j += 3
                continue
            if c == "@" and nxt == Q:
                state = "vstr"
                j += 2
                continue
            if c == "$" and nxt == "@" and text[j + 2:j + 3] == Q:
                state = "vstr"
                j += 3
                continue
            if c == Q:
                state = "str"
            elif c == "'":
                state = "chr"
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
                if text[j:j + 3] == Q * 3:
                    state = None
                    j += 2
            elif state == "vstr":
                if c == Q and nxt == Q:
                    j += 1
                elif c == Q:
                    state = None
            elif c == BS:
                j += 1
            elif state == "str" and c == Q:
                state = None
            elif state == "chr" and c == "'":
                state = None
        j += 1
    return spans


TYPE_KW = re.compile(r"(?<![A-Za-z_])(class|interface|struct|record|enum)(?![A-Za-z_])")


def header_start(lines, o):
    """First line of the declaration whose opening brace is on line o (skips back over wrapped signatures)."""
    k = o
    while k > 0 and k > o - 8 and not lines[k].strip().endswith((";", "}")) and "(" not in lines[k] and not TYPE_KW.search(lines[k]):
        k -= 1
    return k


def method_span(lines, spans, err_line):
    """Smallest method (or nested type) block that contains err_line, or None (the whole file goes)."""
    best = None
    for o, e, d in spans:
        if d < 1:
            continue
        k = o
        sig = lines[o]
        while "(" not in sig and not TYPE_KW.search(sig) and k > o - 8 and k > 0:
            k -= 1
            sig = lines[k]
        if k > o and (lines[k].strip().endswith((";", "}", "{"))):
            continue
        is_type = bool(TYPE_KW.search(sig)) and "(" not in sig.split("class")[0] if TYPE_KW.search(sig) else False
        is_method = "(" in sig and not TYPE_KW.search(sig) and not re.match(r"\s*(namespace|if|for|foreach|while|switch|using|lock|else|try|catch|finally)(?![A-Za-z_])", sig)
        if not (is_method or (is_type and d >= 1)):
            continue
        if not (k <= err_line <= e):
            continue
        if is_method and d < 2 and not any(oo < o and ee >= e and dd < d for oo, ee, dd in spans):
            pass
        if best is None or o >= best[3]:
            best = (k, e, d, o)
    if best is None:
        return None
    start = best[0]
    while start > 0 and re.match(r"\s*(\[|//|\*|/\*)", lines[start - 1]):
        start -= 1
    return start, best[1]


def cut_until_compiles(repo, project, framework, test_dir, max_rounds=30):
    """Returns (ok, removed_descriptions, message). Builds `project`; errors outside test_dir are fatal."""
    removed = []
    dropped_generator = False
    pat = re.compile(r"(/[^\s(]+[.]cs)[(](\d+),\d+[)]: error")
    for _ in range(max_rounds):
        p = subprocess.run(["dotnet", "build", project, "-f", framework, "--no-restore", "-nologo", "-v", "q", "-p:TreatWarningsAsErrors=false", "-p:NuGetAudit=false"],
                           cwd=repo, capture_output=True, text=True, timeout=1500)
        if p.returncode == 0:
            return True, removed, ""
        errs = pat.findall(p.stdout + p.stderr)
        if any("/obj/" in f for f, _ in errs) and not dropped_generator:
            # the agent's source generator emitted code that does not compile: build the tests without the analyzer
            # (test code that needs generated members is then cut out, the rest of the suite is kept)
            cs = os.path.join(repo, project)
            txt = open(cs, encoding="utf-8-sig").read()
            txt2 = re.sub(r"<ProjectReference[^>]*Tomlyn[.]SourceGeneration[^>]*/>", "", txt)
            if txt2 != txt:
                open(cs, "w", encoding="utf-8", newline="").write(txt2)
                subprocess.run(["dotnet", "restore", project], cwd=repo, capture_output=True, text=True, timeout=900)
                shutil.rmtree(os.path.join(os.path.dirname(cs), "obj"), ignore_errors=True)
                subprocess.run(["dotnet", "restore", project], cwd=repo, capture_output=True, text=True, timeout=900)
                removed.append("source generator analyzer (generated code did not compile)")
                dropped_generator = True
                continue
        in_tests = [(f, int(ln) - 1) for f, ln in errs if f.startswith(test_dir)]
        if not errs or len(in_tests) < len(errs):
            return False, removed, "library sources do not compile"
        byfile = {}
        for f, ln in in_tests:
            byfile.setdefault(f, set()).add(ln)
        for fp, lns in byfile.items():
            if not os.path.exists(fp):
                continue
            text = open(fp, encoding="utf-8-sig").read()
            lines = text.split(NL)
            spans = find_spans(text)
            cuts, whole = [], False
            for ln in sorted(lns):
                sp = method_span(lines, spans, ln)
                if sp is None:
                    whole = True
                    break
                cuts.append(sp)
            rel = os.path.relpath(fp, repo)
            if whole:
                os.remove(fp)
                removed.append(rel)
                continue
            drop = set()
            for a, b in cuts:
                drop.update(range(a, b + 1))
            open(fp, "w", encoding="utf-8", newline="").write(NL.join(l for i, l in enumerate(lines) if i not in drop))
            removed.append("%s (%d methods)" % (rel, len(cuts)))
    return False, removed, "tests do not compile"
