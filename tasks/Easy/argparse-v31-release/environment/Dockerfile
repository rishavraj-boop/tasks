# argparse-v31-release: p-ranav/argparse at v2.9 as the agent source and the v3.0 and v3.1 release notes as the specification.
# Compiler toolchain and CMake are installed; offline at run time. doctest is vendored in the repository's test/ directory.
FROM debian:bookworm
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update -qq && apt-get install -y -qq build-essential cmake ninja-build python3 git patch >/dev/null 2>&1
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN find /workspace/repo -type f -exec chmod 644 {} + && git init -q -b main && git add -A && \
    git -c user.name=c -c user.email=c@localhost commit -qm "argparse v2.9 (branch point)" && git gc -q
