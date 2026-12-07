# ron 0.11.0 -> 0.12.3: what our tests call

Release notes: `RELEASE-NOTES.md` (all entries from 0.12.0 up to and including the entries listed under "Unreleased" at the 0.12.3 tag; the code
we compare against includes them). `README-0.12.3.md`, `grammar-0.12.3.md` and `extensions-0.12.3.md` are the finished README and the
format documents `docs/grammar.md` and `docs/extensions.md`. The repository's own README and docs describe 0.11.0.

## Crate layout

Same crate (`ron`), same module layout, features unchanged (`std` default, `integer128`, `indexmap`, `internal-span-substring-test`).
Our checks build and run the tests with `--features integer128,indexmap,internal-span-substring-test` against your `Cargo.toml`
(offline; all the crates 0.11.0 and 0.12.3 need are cached). The `base64` crate is no longer a normal dependency of 0.12 (in 0.11.0 it
is a normal dependency; in 0.12 it is only a dev-dependency; our checks replace your `[dev-dependencies]` section with the one of 0.12.3).

## API the tests use that is new in 0.12

```rust
pub fn ron::de::from_value<T: serde::de::DeserializeOwned>(value: ron::Value) -> ron::error::Result<T>;
impl ron::ser::Serializer<W> { pub fn into_inner(self) -> W; }
pub struct ron::ser::PrettyConfig { pub compact_ranges: bool, /* ... */ }   // builder: PrettyConfig::compact_ranges(self, bool) -> Self
ron::error::Error::ExpectedRangeSyntax          // Display: "Expected `..` or `..=` for range syntax"
// removed: ron::error::Error::Base64Error
```

## Details the checks rely on

- Number ranges (`601_support_for_number_ranges.rs`): the new `range` rule of the grammar (`a..b`, `a..=b`, `a.. `, `..b`, `..=b`, `..`) is
  read into Rust range types (and the compact form is written when `PrettyConfig::compact_ranges(true)` is set; without it, ranges
  are written in the struct form as before). The exact reading/writing rules are in the grammar, the 0.12.x changelog entries about
  ranges, and the examples there. `ExpectedRangeSyntax` is the error when a typed range has its start number but no `..` / `..=` after it.
- Floats: finite `f32`/`f64` values are written exactly as Rust's `Debug` formatting (`{:?}`) writes them, so very large and very small
  floats use exponent notation (`1e300`, not 303 digits; `0.00000000000000005` is written `5e-17`, which changes the result the shipped
  `tests/floats.rs::decimal_floats` expects) while ordinary values keep a `.0` (`1.0`). The parser accepts exponents as in the grammar.
  Integers keep reading with underscores and suffixes as in the grammar.
- Integer suffix error position (#600): when an integer with a non-decimal base prefix **and** a type suffix has an underscore right after
  the prefix, e.g. `0o_52_i32`, the error is `UnderscoreAtBeginning` with a span that starts at the first character of the type suffix
  (line 1, col 7 here) and ends at that underscore (line 1, col 3) — the end lies before the start; upstream keeps this quirk. Without a
  suffix (`0o_1`) the span stays col 1 to col 3 as before.
- `RawValue::from_ron` / `from_boxed_ron` with a `#![type = ...]` or `#![schema = ...]` attribute (#642) fail with
  `Error::Message(String::from("ron::value::RawValue cannot contain attributes"))` (exactly this text).
- String continuation escapes (a backslash before a newline skips the newline and the following whitespace) are parsed as in Rust.
- Error positions and messages follow the existing conventions of the crate (`SpannedError { code, span }`); where a fix in the changelog
  changes which error code or position is reported, it is stated there.
