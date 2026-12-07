# jaq-v312-release: 01mf02/jaq at 2.3.0 as the agent source and the 3.x release notes + manual as the specification.
# A Rust toolchain and the crates of both the 2.3.0 and 3.1.2 workspaces are cached; offline at run time.
FROM rust:1.91-bookworm
ENV LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive CARGO_TERM_COLOR=never
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
# warm the cargo registry for both workspaces (no jaq sources are kept)
RUN git clone -q https://github.com/01mf02/jaq.git /tmp/ref && cd /tmp/ref && \
    git checkout -q v2.3.0 && cargo fetch 2>&1 | tail -1; \
    git checkout -q v3.1.2 && cargo fetch 2>&1 | tail -1; \
    sed -i 's/, *version *= *"[^"]*"//; /"jaq-play",/d' Cargo.toml && rm -f Cargo.lock && \
    (cargo fetch 2>&1 | tail -1; cargo test --workspace --no-run 2>&1 | tail -2); \
    cd / && rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN git init -q -b main && git add -A && \
    git -c user.name=m -c user.email=m@localhost commit -qm "jaq 2.3.0 (branch point)" && git gc -q
