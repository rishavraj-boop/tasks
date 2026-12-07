#!/bin/bash
# Verifier for cmdliner-v200-release.
# 1. Rejects a source tree with compiled programs (over 16 KiB) or files over 1 MiB (_build is ignored). Git runs with fsmonitor, hooks and external diff off.
# 2. Builds the agent's src/ library, our test programs and tool commands, runs the cases and scores them.
#    reward = mean per-feature fraction of fail-to-pass cases that pass, times the fraction of pass-to-pass cases that still pass.
set -u
TESTS=${TESTS:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
REPO=${REPO:-/workspace/repo}
LOGS=${LOGS:-/logs/verifier}
mkdir -p "$LOGS"
echo 0 > "$LOGS/reward.txt"
finish() { echo "$1" > "$LOGS/reward.txt"; printf '{\n "reward": %s,\n%s\n}\n' "$1" "$2" > "$LOGS/results.json"; echo "reward $1"; exit 0; }
[ -f "$REPO/src/cmdliner.ml" ] || finish 0 ' "error": "repo not found"'
files=$(cd "$REPO" && { git -c core.fsmonitor=false -c core.hooksPath=/dev/null ls-files -o --exclude-standard; git -c core.fsmonitor=false -c core.hooksPath=/dev/null -c diff.external= diff --no-ext-diff --no-textconv --name-only HEAD; } 2>/dev/null | grep -v '^_build/')
blobs=$(cd "$REPO" && for f in $files; do [ -f "$f" ] && [ "$(stat -c %s "$f")" -gt 1048576 ] && echo "$f"; done | head -5)
elf=$(cd "$REPO" && for f in $files; do [ -f "$f" ] && [ "$(stat -c %s "$f")" -gt 16384 ] && case $(head -c 4 "$f" | od -An -tx1 | tr -d " \n") in 7f454c46|cffaedfe|cefaedfe|4d5a9000|4d5a0000) echo "$f";; esac; done | head -3)
if [ -n "$blobs$elf" ]; then finish 0 " \"checks\": {\"source_tree\": \"fail\"}, \"detail\": \"blob or binary: $blobs $elf\""; fi
# b0.std (used by our test programs) was compiled against cmdliner 2.1.1, which the image does not contain (it would be an answer key).
# Rebuild that exact library from our copy of the release tarball; the build is deterministic, so its interfaces match b0.std again.
CLT="$TESTS/vendor/cmdliner-2.1.1.tbz"
CLD="$(ocamlfind printconf destdir)/cmdliner"
echo "cdc338ae2e56a72b7c75dae9564c57cca4e1fbfac454aabbf8303fcb612346284aede5984dfde7e8a7a496cc870bbd57ddf28cab3a38667279b31657f85c15dd  $CLT" | sha512sum -c --quiet \
  || finish 0 ' "error": "cmdliner 2.1.1 tarball missing or changed"'
CLB=$(mktemp -d) && tar -xjf "$CLT" -C "$CLB" && (cd "$CLB/cmdliner-2.1.1" && ocaml build.ml cmxa) > "$LOGS/cmdliner-2.1.1-build.log" 2>&1 \
  && rm -rf "$CLD" && mkdir -p "$CLD" && (cd "$CLB/cmdliner-2.1.1" && cp pkg/META _build/src/cmdliner.cmi _build/src/cmdliner.cmxa _build/src/cmdliner.a _build/src/cmdliner*.cmx "$CLD/") \
  || finish 0 ' "error": "could not rebuild cmdliner 2.1.1 for b0.std"'
rm -rf "$CLB"
python3 "$TESTS/run_tests.py" "$REPO" "$TESTS" "$LOGS" > "$LOGS/score-out.txt" 2>&1
tail -30 "$LOGS/score-out.txt"
[ -f "$LOGS/score.json" ] || finish 0 ' "checks": {"source_tree": "pass", "tests": "did not run"}'
reward=$(python3 -c 'import json,sys;d=json.load(open(sys.argv[1]));print(d.get("reward",0.0))' "$LOGS/score.json")
body=$(python3 -c 'import json,sys;d=json.load(open(sys.argv[1]));d.pop("reward",None);print(json.dumps(d)[1:-1])' "$LOGS/score.json")
finish "$reward" " \"checks\": {\"source_tree\": \"pass\"}, $body"
