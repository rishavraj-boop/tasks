# re-v1140-release: ocaml/ocaml-re at 1.11.0 as the agent source and the 1.12.0-1.14.0 changelog + API changes as the specification.
# OCaml 5.3 with dune, ppx_expect, ppx_inline_test, ounit2 and base is installed; offline at run time.
FROM ocaml/opam:debian-12-ocaml-5.3
USER root
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
USER opam
RUN eval $(opam env) && opam install -y dune.3.23.1 ppx_expect.v0.17.3 ppx_inline_test.v0.17.1 base.v0.17.3 stdio.v0.17.0 ounit2.2.2.7 ounit.2.2.7 ocamlfind.1.9.8 >/tmp/opam-install.log 2>&1 || (tail -30 /tmp/opam-install.log; exit 1)
# dune's source package vendors a newer copy of re: drop all downloaded package sources and caches, and fail if any re source is left
RUN rm -rf /home/opam/.opam/5.3/.opam-switch/sources /home/opam/.opam/download-cache /home/opam/opam-repository/packages/re && \
    mkdir -p /home/opam/.opam/5.3/.opam-switch/sources && \
    ! find / -xdev \( -path /proc -o -path /sys \) -prune -o -type d -path "*/re/src" -print 2>/dev/null | grep -q . && \
    ! find / -xdev \( -path /proc -o -path /sys \) -prune -o \( -name pcre.ml -o -name emacs.ml -o -name automata.ml \) -print 2>/dev/null | grep -q .
USER root
ENV OPAM_SWITCH_PREFIX=/home/opam/.opam/5.3 \
    PATH=/home/opam/.opam/5.3/bin:/usr/local/bin:/usr/bin:/bin \
    CAML_LD_LIBRARY_PATH=/home/opam/.opam/5.3/lib/stublibs:/home/opam/.opam/5.3/lib/ocaml/stublibs:/home/opam/.opam/5.3/lib/ocaml \
    OCAML_TOPLEVEL_PATH=/home/opam/.opam/5.3/lib/toplevel \
    OPAMROOTISOK=1 OPAMYES=1 DUNE_CACHE=disabled
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN find /workspace/repo -type f -exec chmod 644 {} + && git init -q -b main && git add -A && \
    git -c user.name=c -c user.email=c@localhost commit -qm "ocaml-re 1.11.0 (branch point)" && git gc -q
