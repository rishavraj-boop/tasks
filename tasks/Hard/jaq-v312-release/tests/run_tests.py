#!/usr/bin/env python3
"""Score an agent's jaq workspace against the hidden jaq 3.1.2 integration test suites.

usage: run_tests.py REPO TESTS LOGS
Reduces the workspace to the six crates jaq-core, jaq-std, jaq-json, jaq-fmts, jaq-all and jaq, replaces every
crate's tests/ directory with the hidden copy, builds the test binaries offline (test functions that do not compile
against the agent's API are cut out, see cutcompile.py), runs them and scores
reward = mean over features of (fail-to-pass cases passing / total in that feature)
         x fraction of pass-to-pass cases that still pass.
A case is a libtest function "<crate>/tests/<file>::<name>". A workspace that does not compile scores 0.
"""
import json, os, re, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cutcompile

repo, tests, logs = sys.argv[1:4]
hid = os.path.join(tests, "hidden")
CRATES = ["jaq-core", "jaq-std", "jaq-json", "jaq-fmts", "jaq-all", "jaq"]

for c in os.listdir(hid):
    d = os.path.join(repo, c, "tests")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(repo, c), exist_ok=True)
    shutil.copytree(os.path.join(hid, c, "tests"), d)
for c in CRATES:
    for extra in ("examples", "benches"):
        shutil.rmtree(os.path.join(repo, c, extra), ignore_errors=True)
members = [c for c in CRATES if os.path.exists(os.path.join(repo, c, "Cargo.toml"))]
deps = "".join('%s = { path = "%s", default-features = false }\n' % (c, c) for c in members if c not in ("jaq",))
open(os.path.join(repo, "Cargo.toml"), "w").write(
    "[workspace]\nmembers = [%s]\nresolver = \"2\"\n\n[workspace.dependencies]\n%s" % (
        ", ".join('"%s"' % c for c in members), deps))
for lock in ("Cargo.lock",) + tuple(os.path.join(c, "Cargo.lock") for c in CRATES):
    p = os.path.join(repo, lock)
    if os.path.exists(p):
        os.remove(p)
env = dict(os.environ, CARGO_NET_OFFLINE="true", CARGO_TARGET_DIR=tempfile.mkdtemp(prefix="cargo-target-"))

ok, removed, msg = cutcompile.cut_until_compiles(repo, repo, env)
open(os.path.join(logs, "removed_tests.txt"), "w").write(chr(10).join(removed))
if not ok:
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)

# build once for the whole workspace (features unify across members, as in upstream's own CI), then run every
# integration-test executable from its crate directory so that case ids carry the crate: "<crate>/tests/<file>::<name>"
status = {}
build = subprocess.run(["cargo", "test", "--offline", "--workspace", "--tests", "--no-run", "--message-format=json"],
                       cwd=repo, capture_output=True, text=True, env=env, timeout=3000)
exes = []
jaq_exe = None
for line in build.stdout.splitlines():
    try:
        msg = json.loads(line)
    except ValueError:
        continue
    if msg.get("reason") == "compiler-artifact" and msg.get("executable") and msg["target"]["name"] == "jaq"             and msg["target"]["kind"] == ["bin"] and not msg.get("profile", {}).get("test"):
        jaq_exe = msg["executable"]
    if msg.get("reason") != "compiler-artifact" or not msg.get("executable") or not msg.get("profile", {}).get("test"):
        continue
    src = os.path.relpath(msg["target"]["src_path"], repo).replace("\\", "/")
    parts = src.split("/")
    if len(parts) >= 3 and parts[1] == "tests":
        exes.append((parts[0], src[:-3], msg["executable"]))
test_pat = re.compile(r"^test (\S+) \.\.\. (ok|FAILED|ignored)")
for crate, key, exe in sorted(exes):
    out = ""
    try:
        out = subprocess.run([exe, "--test-threads", "4"], cwd=os.path.join(repo, crate), capture_output=True, text=True,
                             env=env, timeout=900).stdout
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    open(os.path.join(logs, "test-%s.log" % key.replace("/", "_")), "w").write(out)
    for line in out.splitlines():
        m = test_pat.match(line)
        if m and m.group(2) != "ignored":
            status["%s::%s" % (key, m.group(1))] = "passed" if m.group(2) == "ok" else "failed"
# examples of the reference manual, run through the built command-line program
if jaq_exe:
    for c in json.load(open(os.path.join(tests, "manual_cases.json"), encoding="utf-8")):
        try:
            p = subprocess.run([jaq_exe, "-n", "-c", c["filter"]], capture_output=True, text=True, timeout=10, env=env)
            good = p.returncode == 0 and p.stdout.strip() == c["expected"]
        except Exception:
            good = False
        status["manual/%s::case" % c["id"]] = "passed" if good else "failed"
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
