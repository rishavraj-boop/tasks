# cmarkit-v040-release: dbuenzli/cmarkit at v0.3.0 as the agent source and the v0.4.0 change log as the specification.
# OCaml 5.3 with ocamlfind, ocamlbuild, topkg, cmdliner, uucp (to regenerate the Unicode data) and b0 (the test support library
# used by our tests, pinned to the revision that matches the cmarkit v0.4.0 tests) are installed; offline at run time.
FROM ocaml/opam:debian-12-ocaml-5.3
USER root
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
USER opam
RUN git clone -q https://erratique.ch/repos/b0.git /home/opam/b0src && cd /home/opam/b0src && git checkout -q c52e469 && rm -rf .git
RUN eval $(opam env) && opam pin add -y -n b0 /home/opam/b0src >/dev/null 2>&1 && \
    opam install -y b0 cmdliner.2.1.1 uucp.17.0.0 ocamlbuild.0.16.1 topkg.1.1.1 ocamlfind.1.9.8 >/tmp/opam-install.log 2>&1 || (tail -30 /tmp/opam-install.log; exit 1)
# Remove downloaded package sources (readable source trees the agent does not need) and the cmarkit package metadata.
RUN rm -rf /home/opam/b0src /home/opam/.opam/5.3/.opam-switch/sources/* /home/opam/opam-repository/packages/cmarkit /home/opam/.opam/repo/default/packages/cmarkit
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
    git -c user.name=c -c user.email=c@localhost commit -qm "cmarkit v0.3.0 (branch point)" && git gc -q
