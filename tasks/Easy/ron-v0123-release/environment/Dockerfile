# ron-v0123-release: ron-rs/ron at 0.11.0 as the agent source and the 0.12.x changelog/docs as the specification.
# A Rust toolchain and the crates of both the 0.11.0 and 0.12.3 builds are cached; offline at run time.
FROM rust:1-bookworm
ENV LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive CARGO_TERM_COLOR=never
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
RUN git clone -q https://github.com/ron-rs/ron.git /tmp/ref && cd /tmp/ref && \
    for t in v0.11.0 v0.12.3; do git checkout -q $t && rm -f Cargo.lock && \
      (cargo fetch 2>&1 | tail -1; cargo test --no-run --features integer128,indexmap,internal-span-substring-test 2>&1 | tail -1); git checkout -q -- . ; done; \
    cd / && rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN git init -q -b main && git add -A && \
    git -c user.name=m -c user.email=m@localhost commit -qm "ron 0.11.0 (branch point)" && git gc -q
