# commonmark-java 0.22.0 -> 0.26.0: what our tests call

`RELEASE-NOTES.md` is the changelog of 0.23.0, 0.24.0, 0.25.0, 0.25.1 and 0.26.0 (the repository's own `CHANGELOG.md` ends at 0.22.0). `api-additions.txt` lists the public and protected declarations (one line each, per file)
that were added or changed in the main sources between 0.22.0 and 0.26.0; `README-0.26.0.md` is the 0.26.0 README. The repository's own README and Javadoc describe 0.22.0.

## Layout and build

- Maven multi-module project; modules: `commonmark` (core), `commonmark-ext-autolink`, `commonmark-ext-footnotes` (**new**), `commonmark-ext-gfm-strikethrough`, `commonmark-ext-gfm-tables`, `commonmark-ext-heading-anchor`,
  `commonmark-ext-image-attributes`, `commonmark-ext-ins`, `commonmark-ext-task-list-items`, `commonmark-ext-yaml-front-matter`, and the test helper module `commonmark-test-util`.
- The new module `commonmark-ext-footnotes` has the package `org.commonmark.ext.footnotes` (classes `FootnotesExtension`, `FootnoteReference`, `FootnoteDefinition`, `InlineFootnote`, ... see `api-additions.txt` and the changelog)
  and a Java module descriptor like the other extensions. You create its sources (`src/main/java`, `src/main/resources` if any); its `pom.xml` comes from us.
- Our checks replace the root `pom.xml`, every module's `pom.xml`, every module's `src/test` and the module `commonmark-test-util` (shared test helpers: `RenderingTestCase`, `SpecReader`, ...) with our 0.26.0 copies and run
  `mvn -o -fae test` (JDK 25, Maven 3.9, offline; the artifacts of the 0.26.0 build are cached). A test class or method of ours that does not compile against your code is skipped and counts as failed; main sources that do not
  compile score 0. The `commonmark-integration-test` and `commonmark-android-test` modules are not part of the checks.
- Rendered HTML / text / Markdown output is compared as exact strings, spec examples (CommonMark 0.31.2 plus the extension examples) included.

## Exact output formats the tests check

- `rendering-examples.md` lists, as Markdown input -> expected output pairs taken from the new tests, (1) the HTML of the footnotes extension (the `<sup class="footnote-ref">` reference, the
  `<section class="footnotes" data-footnotes>` list, ids `fn-<label>` / `fnref-<label>` for named footnotes and `fn1`, `fnref1`, ... for inline footnotes, the backref `<a>` with `class="footnote-backref"`,
  `data-footnote-backref`, `data-footnote-backref-idx` and `aria-label="Back to reference N"`, added at the end of the last paragraph of the definition, several backrefs when a definition is referenced more than once,
  numbering by order of first reference, label normalisation, nested and unreferenced footnotes), and (2) the text content rendering of GFM tables for the line break rendering modes of `TextContentRenderer`. Inline
  footnotes (`^[...]`) are enabled with `FootnotesExtension.builder().inlineFootnotes(true).build()`.
- `LineReader` (`org.commonmark.internal.util.LineReader`, package-private use in tests): its constant `CHAR_BUFFER_SIZE` (the size of the internal character buffer, readable from the test) is part of the contract; `readLine()` returns
  the next line without its terminator (`\n`, `\r` and `\r\n` all end a line) or `null` at the end of the input, including lines longer than the buffer, and `close()` closes the underlying reader.
- Custom inline content parsers (`InlineContentParserFactory`, `InlineContentParser`, `InlineParserState`, ...; see `api-additions.txt`): a factory declares the trigger characters it is interested in, and `tryParse` returns
  `ParsedInline.of(node, position)` or `ParsedInline.none()`; the HTML renderer's output for the tests (a `!` handled by a custom parser, a custom `{` parser) follows from the changelog entries.
