# gjf-v137-release: google/google-java-format at v1.35.0 as the agent source and the v1.36.0 .. v1.37.0 release notes as the specification.
# Maven artifacts for both the v1.35.0 and the v1.37.0 build files are cached in the image; offline at run time.
FROM maven:3.9-eclipse-temurin-25
ENV MAVEN_OPTS="-Xmx2g" LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
# warm the local repository with third-party artifacts for the target build (no google-java-format sources are kept)
RUN git clone -q --depth 1 --branch v1.37.0 https://github.com/google/google-java-format /tmp/ref && \
    cd /tmp/ref && (mvn -B -q -pl core dependency:go-offline >/dev/null 2>&1; mvn -B -q -pl core test -Dmaven.test.failure.ignore=true >/dev/null 2>&1; true) && \
    cd / && rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
RUN (mvn -B -q -pl core dependency:go-offline >/dev/null 2>&1; mvn -B -q -pl core test -Dmaven.test.failure.ignore=true >/dev/null 2>&1; true) && rm -rf core/target
COPY spec/ /workspace/spec/
RUN find /workspace/repo -type f -not -path '*/.git/*' -exec chmod 644 {} + && git init -q -b main && git add -A && \
    git -c user.name=j -c user.email=j@localhost commit -qm "google-java-format v1.35.0 (branch point)" && git gc -q
