# Tomlyn release notes 2.7.0 to 2.11.1 (GitHub releases)

The repository you have is Tomlyn 2.6.0. Behaviour described here, in docs/ and in INTERFACE-NOTES.md is what the 2.11.1 tests check.

## 2.7.0
# Changes

## ✨ New Features

- Add table-array style attributes (2ce2271f)

## 🧰 Misc

- Use NuGet Trusted Publishing (dbc7084e)




## 2.8.0
# Changes

## 🐛 Bug Fixes

- Fix mutable collection TOML serialization (9ce3f0ea)




## 2.9.0
# Changes

## ✨ New Features

- Add source generation parity coverage (d7289dd5)

## 🐛 Bug Fixes

- Fix source-generated converter resolution (9cd7dc74)




## 2.10.1
# Changes

## 🧰 Maintenance

- Fix ci (6cc82dd2)




## 2.10.2
# Changes

## 🐛 Bug Fixes

- Fix comments before table headers being dropped with MetadataStore (PR #140) by @ewerton336

## 🧰 Misc

- Reject a decimal integer that overflows Int64 (PR #135) by @dngr2




## 2.11.0
# Changes

## ✨ New Features

- Add BlankLineBeforeTableHeaders serializer option (#138) (79c8a0ad)
- Add ArrayLayout option for multi-line arrays (#136) (439a2dc2)

## 🐛 Bug Fixes

- Fix MetadataStore comment tests failing on Windows (0a7edcde)

## 🧰 Misc

- Preserve leading newline when writing multi-line strings (PR #141) by @ewerton336
- Support custom dictionary types in serialization (#139) (6c394ac6)
- Inherit source generation options from base contexts (#133) (9ce196a9)
- Write preserved trivia newlines with the configured NewLine (46367fda)
- Preserve blank lines through MetadataStore round trips (9c2f0b03)




## 2.11.1
# Changes

## 🐛 Bug Fixes

- Fix CRLF escaping in multi-line basic strings (PR #142) by @ewerton336




## 2.10.0
(no release notes; part of the 2.9.0 to 2.10.1 range)
