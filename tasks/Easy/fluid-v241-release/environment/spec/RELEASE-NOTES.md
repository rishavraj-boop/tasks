# Fluid release notes: v2.40.0 and v2.41.0

Taken from the GitHub release pages of the project. v2.40.0 covers everything since v2.31.0.

## v2.41.0 (2026-10-03)

## What's Changed
* [2.x] Add built-in JsonNode value conversion by @sebastienros in https://github.com/sebastienros/fluid/pull/1016
* [2.x] Fix date filtering for object-backed JSON strings by @sebastienros in https://github.com/sebastienros/fluid/pull/1019
* [2.x] Report included template paths in parse errors by @sebastienros in https://github.com/sebastienros/fluid/pull/1013
* [2.x] Correctly convert dictionary keys to string by @sebastienros in https://github.com/sebastienros/fluid/pull/1014
* [2.x] Add extensible time zone resolution by @sebastienros in https://github.com/sebastienros/fluid/pull/1015
* [2.x] Support property access on enumerable objects by @sebastienros in https://github.com/sebastienros/fluid/pull/1017
* [2.x] Fix slice and handleize filter regressions by @sebastienros in https://github.com/sebastienros/fluid/pull/1018
* [2.x] Generate accessors for custom context models by @sebastienros in https://github.com/sebastienros/fluid/pull/1020
* Update Parlot to 1.5.9 on release/2.x by @sebastienros in https://github.com/sebastienros/fluid/pull/1025



## v2.40.0 (2026-08-20)

## What's Changed
Using `v2.31.0..release/2.x`:

- [#900](https://github.com/sebastienros/fluid/pull/900) Fix value comparisons between types.
- [#855](https://github.com/sebastienros/fluid/pull/855) Add .NET 10 target framework support.
- [#974](https://github.com/sebastienros/fluid/pull/974) Update Scriban to 7.2.6.
- [#858](https://github.com/sebastienros/fluid/pull/858) Add configurable default template file extensions.
- [#859](https://github.com/sebastienros/fluid/pull/859) Render enums as strings by default.
- [#866](https://github.com/sebastienros/fluid/pull/866) Fix double encoding when using the `escape` filter with `HtmlEncoder`.
- [#869](https://github.com/sebastienros/fluid/pull/869) Add a `TemplateParsed` callback for ViewEngine AST integration.
- [#873](https://github.com/sebastienros/fluid/pull/873) Emit `TemplateParsed` events for templates loaded by `render` and `include`.
- [#874](https://github.com/sebastienros/fluid/pull/874) Add `null` as an alias for `nil`.
- [#880](https://github.com/sebastienros/fluid/pull/880) Add strict variable and filter options.
- [#924](https://github.com/sebastienros/fluid/pull/924) Fix named-argument shadowing in `render`.
- [#925](https://github.com/sebastienros/fluid/pull/925) Preserve `StringValue.Encode` across string filters.
- [#906](https://github.com/sebastienros/fluid/pull/906) Add support for the `tablerow` tag.
- [#910](https://github.com/sebastienros/fluid/pull/910) Add support for the `ifchanged` tag.
- [#934](https://github.com/sebastienros/fluid/pull/934) Add integer indexing.
- [#943](https://github.com/sebastienros/fluid/pull/943) Correct the `capitalize` filter behavior.
- [#949](https://github.com/sebastienros/fluid/pull/949) Fix `blank` and `empty` semantics.
- [#963](https://github.com/sebastienros/fluid/pull/963) Add Shopify-compatible money filters.
- [#935](https://github.com/sebastienros/fluid/pull/935) Add AOT-safe member access and source generation.
- [#973](https://github.com/sebastienros/fluid/pull/973) Fix source-generator NuGet packaging.

