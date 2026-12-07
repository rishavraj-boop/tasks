# sqlp-v062-release: apache/datafusion-sqlparser-rs at v0.61.0 as the agent source and the 0.62.0 changelog/AST listing as the specification.
# A Rust toolchain and the crates of both the v0.61.0 and v0.62.0 builds are cached; offline at run time.
FROM rust:1-bookworm
ENV LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive CARGO_TERM_COLOR=never
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
RUN git clone -q https://github.com/apache/datafusion-sqlparser-rs.git /tmp/ref && cd /tmp/ref && \
    for t in v0.61.0 v0.62.0; do git checkout -q $t && rm -f Cargo.lock && \
      (cargo fetch 2>&1 | tail -1; cargo test --no-run --all-features 2>&1 | tail -1); git checkout -q -- . ; done; \
    cd / && rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN git init -q -b main && git add -A && \
    git -c user.name=m -c user.email=m@localhost commit -qm "sqlparser-rs 0.61.0 (branch point)" && git gc -q
