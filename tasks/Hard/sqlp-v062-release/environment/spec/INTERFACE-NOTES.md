# sqlparser-rs 0.61.0 -> 0.62.0: what our tests call

`RELEASE-NOTES.md` is the 0.62.0 changelog (the list of merged pull requests; each pull request title names a feature or a fix). Almost all of the release is new SQL syntax per dialect, new `Dialect` capability
methods and new AST nodes. Because the tests compare parsed ASTs with expected ones and round-trip statements through `Display`, the exact shape of the new AST types matters:

- `ast-and-api-changes.rs` lists every public enum / struct / type / trait that was added or changed in `src/ast/`, `src/dialect/`, `src/tokenizer.rs`, `src/keywords.rs` and `src/parser/mod.rs` between 0.61.0 and 0.62.0,
  as full definitions with their doc comments and attributes (method bodies and `Display` implementations are not shown). Field names, variant names, field types and the order of the fields are what the tests use.
- `new-syntax-examples.md` lists the SQL text of the statements used by the new and changed tests, per test file (which is also the dialect: `sqlparser_snowflake.rs` runs them with `SnowflakeDialect`, `sqlparser_common.rs`
  with the dialect set named in the test; the examples do not say which dialects accept a statement, the changelog and the dialect-capability methods do).
- Round trips: the tests call `verified_stmt(sql)` (the text parsed and printed back must be identical), `one_statement_parses_to(sql, canonical)` (printed text equals the canonical form) and compare the AST to the expected
  value. The text printed by `Display` follows the upstream convention of the existing nodes: keywords in upper case, single spaces, no trailing whitespace, parentheses and commas exactly as in the statements of the examples
  file; wherever the text of an example differs only in case or spacing from the printed one, the example is not the canonical form (`one_statement_parses_to`).

## Build

- Same crate (`sqlparser`) and the proc-macro crate in `derive/` (`sqlparser_derive`, the `derive-dialect` and `visitor` features). Our checks replace `tests/` with our copy (0.62.0), delete `Cargo.lock` and run every test
  function of every `tests/*.rs` file in a process of its own with `--all-features` (`cargo`, offline; the crates of 0.61.0 and 0.62.0 are cached). The test helpers live in `src/test_utils.rs` (a module of the library, not replaced):
  the new tests expect `all_dialects()` to include `TeradataDialect {}` (the new dialect `sqlparser::dialect::TeradataDialect`) and the helper `table_alias(explicit, name)` to build a `TableAlias { explicit, name, columns: vec![], at: None }`.
- A test function of ours that does not compile against your API is cut out and counts as failed; a crate that does not compile scores 0. `Display` output, `Debug`-comparable AST values (`PartialEq`) and `Span`
  computation (`src/ast/spans.rs`, the `Spanned` trait) are all checked by tests.

## Details the tests rely on that the other files do not show

- `Parens<T>` (see `ast-and-api-changes.rs`) also gets a constructor and a `Deref`, which the tests call directly:
  `impl<T> Parens<T> { pub fn with_empty_span(content: T) -> Self }` wraps `content` with empty opening and closing tokens (`AttachedToken::empty()`),
  and `impl<T> Deref for Parens<T> { type Target = T; }` gives access to `content`.
- `all_dialects()` in `src/test_utils.rs` gains exactly one dialect, `TeradataDialect {}` (added after `OracleDialect {}`). The new `SparkSqlDialect` is not added to it (tests count the dialects that `all_dialects_where(...)` selects).
- `TeradataDialect`: identifiers are quoted with `"` (`identifier_quote_style` returns `Some('"')`, and only `"` starts a delimited identifier, not a backtick);
  an identifier may start with a letter, `_`, `#` or `$` and continue with those or digits (so `#baz`, `$qux`, `a$1`, `a#1` are identifiers).
  These capability methods return `true`: `supports_group_by_expr`, `require_interval_qualifier`, `supports_comment_on`, `supports_create_table_select`,
  `supports_execute_immediate`, `supports_top_before_distinct`, `supports_window_function_null_treatment_arg`, `supports_string_literal_concatenation`;
  `supports_boolean_literals` returns `false`; every other method keeps the trait default.
- `GenericDialect` returns `true` for these new capability methods: `supports_partition_by_after_order_by`, `supports_array_join_syntax`, `supports_update_order_by`,
  `supports_key_column_option`, `supports_comma_separated_trim`, `supports_cte_without_as` (so `WITH cte (SELECT 1) ...` parses with Generic as well as Databricks),
  `supports_select_item_multi_column_alias` and `supports_xml_expressions`. The new capability methods of the `Dialect` trait default to `false`, except `supports_dollar_as_money_prefix`, which defaults to `true`.
- `TRIM(expr, characters)` with a comma parses only where `supports_comma_separated_trim()` is true. Every other dialect rejects `SELECT TRIM('xyz', 'a')` at the comma
  with `Expected: ), found: ,` (the 0.61.0 test that expected `found: 'a'` changes accordingly).
- A `TEXT` type with a modifier, such as `ID::TEXT(16777216)`, parses in every dialect (not only Snowflake) as `DataType::Custom(ObjectName [TEXT], vec!["16777216"])`;
  a plain `TEXT` stays `DataType::Text`.
- Some lines of `new-syntax-examples.md` are negative cases; they are marked there in square brackets.
