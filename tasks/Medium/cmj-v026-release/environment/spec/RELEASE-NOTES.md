# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/).
This project adheres to [Semantic Versioning](http://semver.org/spec/v2.0.0.html),
with the exception that 0.x versions can break between minor versions.

## [0.26.0] - 2025-09-13
### Changed
- A `LinkProcessor` using `replaceWith` now also stops outer links from being
  parsed as links, same as with `wrapTextIn`. This prevents nested links, see
  footnotes change below.
### Fixed
- Fix rendering of image alt text to include contents of code spans (`` `code` ``). (#398)
- footnotes: Fix footnotes nested within links. Before, both the link and the
  footnote reference would be parsed and lead to nested `<a>` elements, which
  is disallowed. Now, only the footnote is parsed and the outer link becomes
  plain text; this matches the behavior of links. (#400)

## [0.25.1] - 2025-08-01
### Fixed
- footnotes: Fix parsing of footnote definitions containing multiple paragraphs
  separated by blank lines. Before it only worked if paragraphs were separated
  by lines of 4 spaces. (#388)

## [0.25.0] - 2025-06-20
### Added
- Include OSGi metadata in jars (`META-INF/MANIFEST.MF` files) (#378)
- More documentation with examples for `Node` classes (#370)
### Changed
- GitHub tables: Tables are now parsed even if there's no blank line before the
  table heading, matching GitHub's behavior. (#381)
### Fixed
- `MarkdownRenderer`: Fix precedence for `nodeRendererFactory`: Factories passed
  to the builder can now override rendering for core node types. (#368)
- `MarkdownRenderer`: Fix exception with ordered lists with a long first number
  followed by a shorter one (#382)
- Fix warning in Eclipse about "missing 'requires transitive'" (#358)
- Fix Android incompatibility with `requireNonNullElseGet` (#369)

## [0.24.0] - 2024-10-21
### Added
- `SourceSpan` on nodes now have a `getInputIndex` to get the index within the
  original input string (in addition to the existing line/column indexes).
  This is useful when looking up the input source: It can now be done using
  `substring` instead of having to split the input into lines first (#348)
- Configurable line break rendering for `TextContentRenderer` via `lineBreakRendering`
  on the builder; e.g. `LineBreakRendering.SEPARATE_BLOCKS` will render an empty
  line between blocks (#344)
### Changed
- Adopted small changes from OpenJDK vendoring to make updates easier for them (#343)
### Fixed
- Enable overriding of built-in node rendering for `TextContentRenderer` (#346)

## [0.23.0] - 2024-09-16
### Added
- New extension for footnotes!
  - Syntax:
    ```
    Main text[^1]
    
    [^1]: Additional text in a footnote
    ```
  - Inline footnotes like `^[inline footnote]` are also supported when enabled
    via an option in `FootnotesExtension.Builder`
  - Use class `FootnotesExtension` in artifact `commonmark-ext-footnotes` (#332)
- New option `omitSingleParagraphP` in `HtmlRenderer.Builder` for not using `<p>` 
  tags for when a document only has one paragraph (#150)
- Support for custom link processing during inline parsing (e.g. `[foo]`),
  see `Parser.Builder#linkProcessor`
- Support for extending inline parsing with custom inline content parsers. See
  `Parser.Builder#customInlineContentParserFactory`. This allows users/extensions
  to hook into inline parsing on a deeper level than before (e.g. with delimiter
  processors). It can be used to add support for math/latex formulas or other inline
  syntax. (#321)
### Changed
- The default `DefaultUrlSanitizer` now also allows `data` as a protocol. Use the
  constructor with a list to customize this. (#329)
- `LinkReferenceDefinition` now extends `Block` (it was extending `Node`
  directly before)
- `MarkdownRenderer`: Don't escape `=` text if it's the first node in a block (#335)
### Fixed
- Fix parsing of link reference definitions with incorrect title syntax (followed
  by characters other than space/tab). In that case, the title was set to the
  partially-parsed title and the source spans were wrong. (#315)
- Fix source spans of blocks with lazy continuation lines (#337)
- `MarkdownRenderer`: Preserve thematic break literals (#331)

