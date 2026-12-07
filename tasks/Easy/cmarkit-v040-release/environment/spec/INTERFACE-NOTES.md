# Interface notes for cmarkit v0.4.0

These notes list what our test code relies on. `RELEASE-NOTES.md` is the project's change log for v0.4.0 and `mli/` the documented interfaces
of the finished library; where those are silent the behaviour is that of the existing library.

## Layout and build

- The library is every `src/*.ml` and `src/*.mli` file except those in `src/tool/`, compiled with `ocamlfind ocamlopt` in dependency order
  (`ocamlfind ocamldep -sort`) and archived as one `cmarkit.cmxa`. The modules are `Cmarkit`, `Cmarkit_base`, `Cmarkit_renderer`, `Cmarkit_html`,
  `Cmarkit_commonmark`, `Cmarkit_latex`, `Cmarkit_data` and the data modules `Cmarkit_data_uchar`, `Cmarkit_data_html`. The library has no
  dependencies besides the OCaml standard library.
- The `cmarkit` command line tool now lives in `src/tool/` (one module per sub-command: `Cmd_commonmark`, `Cmd_html`, `Cmd_latex`, `Cmd_locs`,
  with the shared `Cmarkit_cli` and `Cmarkit_std`); our copy of those files is what we run, so the tool is built from our sources against your library.
- Our test programs are `test_spec` (each CommonMark 0.31.2 example is rendered with `Cmarkit_html.xhtml_renderer ~safe:false ()` and compared with
  the specification's HTML), `test_commonmark_render` (each example is rendered back to CommonMark and the re-parse must give the same HTML) and
  `test_issues` (regression tests for reported issues). The expectation files in `test/expect/` hold the output of `cmarkit html -c --unsafe`,
  `cmarkit latex`, `cmarkit commonmark`, `cmarkit locs` and `cmarkit locs --no-layout` for each `.md` file (`--exts` for the `.exts.md` files).
- `test_commonmark_render` also checks round trips byte for byte. With a layout parse, an example whose CommonMark rendering is not
  byte-identical to its source passes only if the test lists a reason why it cannot round trip, and an example that does round trip must not
  be listed. Our list follows the escaping rules exactly as documented in `mli/cmarkit_commonmark.mli`, so follow those rules exactly (for
  example, with the less eager `#` escaping, the ATX heading examples 64 and 65 now round trip byte for byte).

## CommonMark 0.31.2: what changed since 0.30

The repository's `test/spec.json` holds the 0.30 examples; our copy holds the 0.31.2 examples (same format, some examples renumbered).
The changes from 0.30 that matter to cmarkit are:

- **Unicode punctuation.** A *Unicode punctuation character* is now a character in the Unicode general categories `P` (`Pc`, `Pd`, `Pe`,
  `Pf`, `Pi`, `Po`, `Ps`) **or `S` (`Sc`, `Sk`, `Sm`, `So`)**, plus the ASCII punctuation characters. So currency signs such as `$`, `£` and `€`
  now count as punctuation for the emphasis delimiter-run rules (left/right flanking): `*£*bravo.` and `*€*charlie.` render as plain text
  `<p>*£*bravo.</p>`, `<p>*€*charlie.</p>`, like `*$*alpha.`. `Cmarkit_data.is_unicode_punctuation` and the generated data in
  `src/cmarkit_data_uchar.ml` must follow this definition (the shipped generator `support/unicode_data.ml` only keeps `P*` and ASCII).
- **HTML comments (raw HTML inline).** An HTML comment is now `<!-->`, `<!--->`, or `<!--` followed by any text not containing `-->`,
  followed by `-->` (the text may contain `--`). So
  `foo <!--> foo -->` renders as `<p>foo <!--> foo --&gt;</p>` and `foo <!---> foo -->` as `<p>foo <!---> foo --&gt;</p>`, and
  `foo <!-- this is a --` / `comment - with hyphens -->` is one comment. (The 0.30 rule, still in the shipped `spec.json` and in the comments of
  `src/cmarkit_base.ml`, rejected `<!-->`, `<!--->` and `--` inside comments; that rule no longer applies.)
- **HTML block start condition 6.** In the list of tag names, `source` is removed and `search` is added.
- Several examples switched their URLs from `http://` to `https://` and some examples were added or renumbered; these need no code change.

## Source locations

- An empty list item whose marker is alone on its line (for example a line holding only `*`, followed by a newline) contains a blank line
  that is now located at the end of the marker's line, not past the line's end: in `cmarkit locs` (with or without `--no-layout`) the blank
  line of the item on line 166 of `test/expect/basic.md` is reported as `characters 1-1` where the shipped `basic.locs` and
  `basic.nolayout.locs` (line 834) still show `characters 2-1`. The same rule gives the locations for a list that is ended by the end of the
  file (#18): parsing never looks past the end of the current line.
