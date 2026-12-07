# tomlyn-v2111-release: xoofx/Tomlyn at 2.6.0 as the agent source and the 2.7.0 .. 2.11.1 release notes + 2.11.1 docs as the specification.
# The .NET SDK and the NuGet packages (including the targeting packs of every Tomlyn target framework) are cached in the image; offline at run time.
FROM mcr.microsoft.com/dotnet/sdk:10.0
ENV NuGetAudit=false DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
# warm the NuGet cache with the packages of the target build (no Tomlyn sources are kept)
RUN git clone -q --depth 1 --branch 2.11.1 https://github.com/xoofx/Tomlyn.git /tmp/ref && \
    cd /tmp/ref/src && (dotnet restore Tomlyn.Tests/Tomlyn.Tests.csproj >/dev/null 2>&1; dotnet build Tomlyn.Tests/Tomlyn.Tests.csproj -f net10.0 --no-restore >/dev/null 2>&1; true) && \
    cd / && rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
RUN cd src && (dotnet restore Tomlyn.Tests/Tomlyn.Tests.csproj >/dev/null 2>&1; dotnet build Tomlyn.Tests/Tomlyn.Tests.csproj -f net10.0 --no-restore >/dev/null 2>&1; true) && \
    cd /workspace/repo && find /workspace/repo -name bin -o -name obj | xargs rm -rf
COPY spec/ /workspace/spec/
RUN git init -q -b main && git add -A && \
    git -c user.name=f -c user.email=f@localhost commit -qm "tomlyn 2.6.0 (branch point)" && git gc -q
