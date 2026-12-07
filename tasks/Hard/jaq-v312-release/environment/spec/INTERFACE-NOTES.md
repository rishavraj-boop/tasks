# Interface notes for the jaq 3.x workspace

The release notes and the manual in `manual/` describe behaviour. The test suites that check your work are
ordinary cargo integration tests, so they also need these names, signatures and crate layout to exist exactly.
`harness/<crate>/common_mod.rs` are the verbatim `tests/common/mod.rs` files those suites use; they must compile
against your crates unchanged.

## Workspace

Members (directory = package name): `jaq-core`, `jaq-std`, `jaq-json`, `jaq-fmts` (new), `jaq-all` (new), `jaq`
(the command-line program, binary name `jaq`). `jaq-play` is not part of this task. Our checks replace the root
`Cargo.toml` with a workspace over the six members above and make the cross-crate dependencies path-only, delete
`Cargo.lock`, delete every `examples/` directory and replace each crate's `tests/` directory with ours. Build is
offline. Crate-level `Cargo.toml` files (features, dependencies, dev-dependencies) are yours.

Dev-dependencies the tests rely on: `serde_json` in every library crate; `jaq-std` and `jaq-json` (with its
`serde` feature) in `jaq-core`; `jaq-json` (with `serde`) in `jaq-std`, `jaq-fmts`; `jaq-core`, `jaq-std`,
`jaq-json` in `jaq-json` and `jaq-fmts`. The `jaq` package must build a binary named `jaq` (the golden tests use
`CARGO_BIN_EXE_jaq`).

Features that tests use: `jaq-json` has a `serde` feature that makes `jaq_json::Val` (de)serialisable with serde
(`serde_json::from_value::<Val>` must work); `jaq-fmts` default features enable all formats
(`cbor`, `toml`, `xml`, `yaml`, `tabular`, aggregated as `all`).

## Library API used by the tests

- `jaq_core::defs()` and `jaq_std::defs()` and `jaq_json::defs()`: `impl Iterator<Item = jaq_core::load::parse::Def<&'static str>>`.
  `jaq_core::load::Loader::new(defs_iter)` accepts the (chained) iterator.
- `jaq_core::funs()`, `jaq_std::funs()`, `jaq_json::funs()`, `jaq_fmts::funs()`: native function tables, generic over
  the data type, chained and passed to `jaq_core::Compiler::default().with_funs(...)`.
  `jaq_core::funs()` is new: it holds native filters that previously lived in `jaq_std`.
  The `jaq-core` tests load **only** `jaq_core::defs()` and `jaq_core::funs()`, so these filters must be available from
  `jaq-core` alone (they no longer need to be in `jaq_std`; behaviour is as documented in the manual):
  - `jaq_core::defs()` (jq definitions): `empty`, `error`, `error(msgs)`, `true`, `false`, `not`, `select(f)`, `tostring`,
    `range(to)`, `range(from; to)`, `repeat(f)`, `recurse`, `recurse(f)`, `recurse(f; cond)`, `while(cond; update)`,
    `until(cond; update)`, `paths`, `paths(f)`, `getpath($path)`, `setpath($path; $x)`, `delpaths($paths)`, `map(f)`,
    `map_values(f)`, `walk(f)`, `del(f)`, `first`, `last`, `nth(n)`, `nth(n; g)`, `join($s)`, `combinations`,
    `combinations($n)`, `to_entries`, `from_entries`, `with_entries(f)`, `isempty(g)`, `all`, `all(cond)`, `all(g; cond)`,
    `any`, `any(cond)`, `any(g; cond)`.
  - `jaq_core::funs()` (native): `path(f)`, `path_value(f)`, `range(from; to; by)`, `keys_unsorted`, `first(f)`, `last(f)`,
    `limit(n; f)`, `skip(n; f)` (plus any internal helpers your definitions need).
- `jaq_core::load::{Arena, File, Loader}`; `Loader::load(&arena, File { path: (), code })` then
  `Compiler::compile(modules)` giving a filter with `filter.yields(input_val, expected_results_iter)`
  (asserts the produced results equal the expected `ValR` items).
- `jaq_json::{Val, ValR, Error}`; `Val` implements `PartialEq`, `Debug` and, with `serde`, `Deserialize`.
  `jaq_json::read::{parse_single, parse_many}` take `&[u8]`/`&str` input as in the upstream 3.1 API
  (`parse_many(&[u8])` yields `Result<Val, _>` items, `parse_single` returns `Result<Val, _>`).
- `jaq_fmts::read::json` is a re-export of `jaq_json::read`. Other readers: `jaq_fmts::read::cbor::parse_many(&[u8])`
  yielding `Result<Val, _>` where the error is `Debug`; `jaq_fmts::read::xml::parse_many(&str)`;
  `jaq_fmts::read::toml::parse(&str) -> Result<Val, _>`; also `yaml::parse_many(&str)`.
- `jaq_fmts::write::cbor::write(&mut dyn std::io::Write, &Val) -> std::io::Result<()>`;
  `jaq_fmts::write::xml::Xml` with `TryFrom<&Val>` (value or reference, `Result` error is `Debug`) and a `Display` impl
  that writes the XHTML/XML text.

## Command line used by the golden tests

`jaq` reads values from stdin when no file is given, and supports the options described in `manual/cli.dj`
(`--arg`, `--argjson`, `--args`, `--jsonargs`, `-c`, `-j`, `-r`, `-n`, `-s`, `--from`, `--to`, `-f`, `-L`,
`--seq`, `--indent`, `--tab`, …). Exit status and output formatting follow the manual.

## Details the checks rely on

- Type errors raised by native filters are `jaq_json::Error::typ(value, expected)` where `expected` is the phrase used in
  jaq 2.3 for the same filter; the new `keys_unsorted` core filter reports `"iterable (array or object)"`.
- `path_value(f)` (a `jaq_core` filter) yields, for every output of `f`, the array `[path, value]` of its path and value, so that
  `[{a: 1} | path_value(.a)]` is `[[["a"], 1]]`.
- Compact YAML output (the `toyaml` filter and `--to yaml -c`) is single-line flow style: `[0.0, abc]`, `{a: 1, true: 2}`
  (items separated by `, `, keys from values by `: `), text strings are plain scalars when YAML allows it, byte strings are
  `!!binary BASE64`, and non-finite floats are `.inf`, `-.inf`, `.nan`.
- Every `filter --> outputs` example in the manual is one of our checks: it is run with `jaq -n -c 'filter'` and
  the output must equal the documented outputs.
- A path update whose left side is not a path expression fails with `jaq_core::Error::path_expr(value)`, where `value` is
  the value that was reached (`0 |= .+1` fails with `Error::path_expr(Val::from(0usize))`).
- Updating an index that is out of range with a trailing `?` leaves the input unchanged (`[0,1,2] | .[3]? |= .+1` is `[0,1,2]`);
  `keys_unsorted` on an array yields its indices in order.
- Text strings may hold bytes that are not valid UTF-8 (`[255] | tobytes | tostring`). Such a string keeps those bytes
  through `@urid` (`"%FF" | @urid` equals `[255] | tobytes | tostring`) and through `toyaml`; `explode` reports an
  invalid byte `b` as the negative number `-b` (`255 | tobytes | tostring | toyaml | explode` is `[-255]`).
- `round`, `floor` and `ceil` of a float beyond 2^53 print all integer digits: `2e22 | round | tostring` is
  `"20000000000000000000000"`.
