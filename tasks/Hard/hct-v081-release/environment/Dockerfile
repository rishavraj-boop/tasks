# hct-v081-release: haskell/containers at v0.7 as the agent source and the 0.8 / 0.8.1 changelog as the specification.
# GHC 9.12, cabal and every Hackage dependency of the 0.8.1 library and test suites are installed; offline at run time.
FROM haskell:9.12
ENV LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
# warm the cabal store with the third-party dependencies of the target build (no containers sources are kept)
RUN git clone -q --depth 1 --branch v0.8.1 https://github.com/haskell/containers.git /tmp/ref && \
    cd /tmp/ref && cabal update >/dev/null 2>&1; \
    cd /tmp/ref && printf 'packages: containers containers-tests\nindex-state: 2026-10-30T00:00:00Z\ntests: True\nbenchmarks: False\noptimization: False\nallow-newer: all:containers\n' > cabal.project.warm && \
    cabal build --project-file=cabal.project.warm --enable-tests containers-tests:tests 2>&1 | tail -3; \
    rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN find /workspace/repo -type f -exec chmod 644 {} + && git init -q -b main && git add -A && \
    git -c user.name=h -c user.email=h@localhost commit -qm "containers 0.7 (branch point)" && git gc -q
