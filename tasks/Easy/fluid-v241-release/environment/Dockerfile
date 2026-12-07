# fluid-v241-release: sebastienros/fluid at v2.31.0 as the agent source and the v2.40.0 / v2.41.0 release notes as the specification.
# The .NET SDK and the NuGet packages for both the v2.31.0 and the v2.41.0 builds are cached in the image; offline at run time.
FROM mcr.microsoft.com/dotnet/sdk:10.0
ENV NuGetAudit=false DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
# warm the NuGet cache with third-party packages for the target build (no Fluid sources are kept)
RUN git clone -q --depth 1 --branch v2.41.0 https://github.com/sebastienros/fluid.git /tmp/ref && \
    cd /tmp/ref && (dotnet restore Fluid.Tests/Fluid.Tests.csproj >/dev/null 2>&1; dotnet build Fluid.Tests/Fluid.Tests.csproj -f net10.0 --no-restore >/dev/null 2>&1; true) && \
    cd / && rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
RUN (dotnet restore Fluid.Tests/Fluid.Tests.csproj >/dev/null 2>&1; dotnet build Fluid.Tests/Fluid.Tests.csproj -f net10.0 --no-restore >/dev/null 2>&1; true) && \
    find /workspace/repo -name bin -o -name obj | xargs rm -rf
COPY spec/ /workspace/spec/
RUN git init -q -b main && git add -A && \
    git -c user.name=f -c user.email=f@localhost commit -qm "fluid v2.31.0 (branch point)" && git gc -q
