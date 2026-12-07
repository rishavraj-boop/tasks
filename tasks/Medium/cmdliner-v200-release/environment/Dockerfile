# cmdliner-v200-release: dbuenzli/cmdliner at v1.3.0 as the agent source and the v2.0.0 change log, documentation and public interface as the specification.
# OCaml 5.3 with ocamlfind and b0 (b0.std provides B0_std/B0_testing, the test support library used by our tests, same revision as the cmarkit task) are
# installed; offline at run time.
FROM ocaml/opam:debian-12-ocaml-5.3
USER root
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
USER opam
RUN git clone -q https://erratique.ch/repos/b0.git /home/opam/b0src && cd /home/opam/b0src && git checkout -q c52e469 && rm -rf .git
RUN eval $(opam env) && opam pin add -y -n b0 /home/opam/b0src >/dev/null 2>&1 && \
    opam install -y b0 cmdliner.2.1.1 uucp.17.0.0 ocamlbuild.0.16.1 topkg.1.1.1 ocamlfind.1.9.8 >/tmp/opam-install.log 2>&1 || (tail -30 /tmp/opam-install.log; exit 1)
# b0 needs a cmdliner 2.x, which is newer than the release to build and would be a working answer key. b0.std (the test support
# library) is compiled against cmdliner 2.1.1 above; then every installed piece of cmdliner 2.1.1 (library, the cmdliner and b0
# programs that link it, man pages, completion scripts, sources, docs) and all package sources, build dirs and caches are removed, and the build
# fails if any of it is left. The verifier rebuilds the identical cmdliner 2.1.1 library from its own copy at grading time.
RUN P=/home/opam/.opam/5.3 && rm -rf $P/lib/cmdliner $P/bin/cmdliner $P/bin/b0 $P/bin/b0-* $P/bin/show-url \
           /home/opam/b0src $P/.opam-switch/sources $P/.opam-switch/build /home/opam/.opam/download-cache $P/doc/cmdliner $P/share/cmdliner && \
    { find $P/share $P/man \( -iname '*cmdliner*' -o -name 'b0*.1' \) -exec rm -rf {} + 2>/dev/null || true; } && \
    mkdir -p $P/.opam-switch/sources && \
    ! find / -xdev \( -path /proc -o -path /sys \) -prune -o -type f \( -name "cmdliner*.ml" -o -name "cmdliner*.mli" -o -name "cmdliner*.cm*" \
           -o -name "cmdliner.a" -o -iname "*cmdliner*.sh" -o -iname "*cmdliner*.ps1" -o -name "cmdliner*.1" -o -name "b0*.1" \) -print 2>/dev/null | grep -q . && \
    ! ls $P/bin | grep -q -e '^cmdliner' -e '^b0' -e '^show-url' && \
    ! grep -rlaq 'cmdliner\.2\.1\.1/_build' $P/bin $P/lib/stublibs /usr/local/bin
USER root
ENV OPAM_SWITCH_PREFIX=/home/opam/.opam/5.3 \
    PATH=/home/opam/.opam/5.3/bin:/usr/local/bin:/usr/bin:/bin \
    CAML_LD_LIBRARY_PATH=/home/opam/.opam/5.3/lib/stublibs:/home/opam/.opam/5.3/lib/ocaml/stublibs:/home/opam/.opam/5.3/lib/ocaml \
    OCAML_TOPLEVEL_PATH=/home/opam/.opam/5.3/lib/toplevel \
    OPAMROOTISOK=1 OPAMYES=1
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN find /workspace/repo -type f -exec chmod 644 {} + && git init -q -b main && git add -A && \
    git -c user.name=c -c user.email=c@localhost commit -qm "cmdliner v1.3.0 (branch point)" && git gc -q
