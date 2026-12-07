#!/usr/bin/env python3
"""Score an agent's ron tree against the hidden ron 0.12.3 test suite.

usage: run_tests.py REPO TESTS LOGS
Replaces REPO/tests with the hidden copy, replaces the [dev-dependencies] section of Cargo.toml with the one of 0.12.3, builds the
integration-test binaries offline with the features integer128, indexmap and internal-span-substring-test (test functions that do
not compile against the agent's API are cut out, see cutcompile.py), runs every test function in a process of its own (some tests
overflow the stack on purpose) together with the crate's own unit tests and scores
reward = mean over features of (fail-to-pass cases passing / total in that feature)
         x fraction of pass-to-pass cases that still pass.
A case is a libtest function "<file>::<name>". A crate that does not compile scores 0.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cutcompile

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden", "tests")
os.makedirs(logs, exist_ok=True)
NL = chr(10)
FEATURES = cutcompile.FEATURES

shutil.rmtree(os.path.join(repo, "tests"), ignore_errors=True)
shutil.copytree(hid, os.path.join(repo, "tests"))
lock = os.path.join(repo, "Cargo.lock")
if os.path.exists(lock):
    os.remove(lock)
cargo = os.path.join(repo, "Cargo.toml")
txt = open(cargo, encoding="utf-8").read()
DEV = '''[dev-dependencies]
base64 = { version = "0.22", default-features = false, features = ["std"] }
bytes = { version = "1.3", default-features = false, features = ["serde"] }
option_set = { version = "0.3", default-features = false }
serde = { version = "1.0.193", default-features = false, features = ["std", "derive"] }
serde_bytes = { version = "0.11", default-features = false, features = ["std"] }
serde_json = { version = "1.0.60", default-features = false, features = ["std"] }
typetag = { version = "0.2.14", default-features = false }

'''
m = re.search(r"(?ms)^\[dev-dependencies\]\s*$.*?(?=^\[|\Z)", txt)
if m:
    txt = txt[:m.start()] + DEV + txt[m.end():]
else:
    txt = txt.rstrip(NL) + NL + NL + DEV
open(cargo, "w", encoding="utf-8", newline="").write(txt)

env = dict(os.environ, CARGO_NET_OFFLINE="true", CARGO_TARGET_DIR=tempfile.mkdtemp(prefix="cargo-target-"))


def fatal(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


lib = subprocess.run(["cargo", "build", "--offline"] + FEATURES, cwd=repo, capture_output=True, text=True, env=env, timeout=3000)
open(os.path.join(logs, "build-lib.log"), "w").write(lib.stdout + lib.stderr)
if lib.returncode != 0:
    fatal("library does not compile")

bins = sorted(f[:-3] for f in os.listdir(os.path.join(repo, "tests")) if f.endswith(".rs"))
targets = []
for b in bins:
    targets += ["--test", b]
ok, removed, msg = cutcompile.cut_until_compiles(repo, targets, env)
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed))
if not ok:
    fatal(msg)

# executables of the integration tests
build = subprocess.run(["cargo", "test", "--offline", "--no-run", "--message-format=json"] + FEATURES + targets, cwd=repo,
                       capture_output=True, text=True, env=env, timeout=3000)
exes = {}
for line in build.stdout.splitlines():
    try:
        mm = json.loads(line)
    except ValueError:
        continue
    if mm.get("reason") == "compiler-artifact" and mm.get("executable") and mm.get("profile", {}).get("test") \
            and mm["target"]["kind"] == ["test"]:
        exes[mm["target"]["name"]] = mm["executable"]

jobs = []
for b, exe in sorted(exes.items()):
    out = subprocess.run([exe, "--list", "--format", "terse"], cwd=repo, capture_output=True, text=True, env=env, timeout=300).stdout
    for line in out.splitlines():
        if line.endswith(": test"):
            jobs.append((b, exe, line[:-len(": test")]))


def run_one(job):
    b, exe, name = job
    try:
        p = subprocess.run([exe, "--exact", name, "--test-threads", "1"], cwd=repo, capture_output=True, text=True, env=env, timeout=240)
        res = "passed" if p.returncode == 0 and re.search(r"test result: ok. 1 passed", p.stdout) else "failed"
    except subprocess.TimeoutExpired:
        res = "failed"
    return "%s::%s" % (b, name), res


status = {}
with ThreadPoolExecutor(6) as ex:
    for k, v in ex.map(run_one, jobs):
        status[k] = v

# the crate's own unit tests (they live in the agent's sources)
test_pat = re.compile(r"^test (\S+) \.\.\. (ok|FAILED|ignored)")
try:
    p = subprocess.run(["cargo", "test", "--offline", "--no-fail-fast", "--lib"] + FEATURES + ["--", "--test-threads", "4"], cwd=repo,
                       capture_output=True, text=True, env=env, timeout=1500)
    out = p.stdout + NL + p.stderr
except subprocess.TimeoutExpired as e:
    out = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
open(os.path.join(logs, "test-lib.log"), "w").write(out)
for line in out.splitlines():
    mm = test_pat.match(line)
    if mm and mm.group(2) != "ignored":
        status["lib::%s" % mm.group(1)] = "passed" if mm.group(2) == "ok" else "failed"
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
