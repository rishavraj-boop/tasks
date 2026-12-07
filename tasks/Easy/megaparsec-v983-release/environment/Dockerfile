# megaparsec-v983-release: mrkkrp/megaparsec at 9.6.1 as the agent source and the 9.7.0 .. 9.8.3 changelog as the specification.
# GHC 9.12, cabal and every Hackage dependency of the 9.8.3 library and test suite are installed; offline at run time.
FROM haskell:9.12
ENV LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
# warm the cabal store with the third-party dependencies of the target build (no megaparsec sources are kept)
RUN git clone -q --depth 1 --branch 9.8.3 https://github.com/mrkkrp/megaparsec.git /tmp/ref && \
    cd /tmp/ref && cabal update >/dev/null 2>&1; \
    cd /tmp/ref && printf 'packages: . megaparsec-tests\nindex-state: 2026-10-30T00:00:00Z\ntests: True\noptimization: False\n' > cabal.project.warm && \
    cabal build --project-file=cabal.project.warm --enable-tests all 2>&1 | tail -3; \
    rm -rf /tmp/ref
# hspec-megaparsec depends on the library under test, so cabal would build it from its source tarball: keep an unpacked copy
RUN cd /opt && cabal get hspec-megaparsec-2.2.1 >/dev/null 2>&1; ls /opt
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN find /workspace/repo -type f -exec chmod 644 {} + && git init -q -b main && git add -A && \
    git -c user.name=h -c user.email=h@localhost commit -qm "megaparsec 9.6.1 (branch point)" && git gc -q
