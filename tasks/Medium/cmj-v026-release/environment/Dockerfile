# cmj-v026-release: commonmark/commonmark-java at 0.22.0 as the agent source and the 0.23.0 .. 0.26.0 changelog as the specification.
# Maven artifacts for both the 0.22.0 and the 0.26.0 build files are cached in the image; offline at run time.
FROM maven:3.9-eclipse-temurin-25
ENV MAVEN_OPTS="-Xmx2g" LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
# warm the local repository with third-party artifacts for the target build (no commonmark sources are kept)
RUN git clone -q https://github.com/commonmark/commonmark-java /tmp/ref && cd /tmp/ref && git checkout -q commonmark-parent-0.26.0 && \
    rm -rf commonmark-android-test commonmark-integration-test && sed -i '/commonmark-integration-test/d; /commonmark-android-test/d' pom.xml; \
    cd /tmp/ref && (mvn -B -q -fae dependency:go-offline >/dev/null 2>&1; mvn -B -q -fae test -Dmaven.test.failure.ignore=true >/dev/null 2>&1; true) && \
    cd / && rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN find /workspace/repo -type f -not -path '*/.git/*' -exec chmod 644 {} + && git init -q -b main && git add -A && \
    git -c user.name=j -c user.email=j@localhost commit -qm "commonmark-java 0.22.0 (branch point)" && git gc -q
