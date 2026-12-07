# Interface notes for megaparsec 9.8.3

These notes list what our test code relies on. `RELEASE-NOTES.md` is the project's changelog for 9.7.0 to 9.8.3; where it is silent the
behaviour is that of the existing library.

## Layout

- The library is the package `megaparsec` (`megaparsec.cabal`, modules under `Text/`). New public modules are `Text.Megaparsec.Unicode` and the
  internal-looking `Text.Megaparsec.Unicode.Tables`, both exposed; `array` becomes a dependency of the library.
- Our tests are the package `megaparsec-tests` (library `Test.Hspec.Megaparsec.AdHoc` in `src/`, test suite `tests` driven by `hspec-discover` with one
  `*Spec.hs` module per library module, including `Text.Megaparsec.UnicodeSpec`). It depends on `megaparsec`, `hspec`, `hspec-megaparsec`,
  `QuickCheck`, `mtl`, `scientific`, `text`, `bytestring`, `containers`, `case-insensitive`, `temporary` and `transformers`; we build it with the
  `megaparsec` package of your tree whatever its version number is. The tests are built without optimisation and without the `dev` flag.

## Unicode widths (`Text.Megaparsec.Unicode`)

- `charLength :: Char -> Int` is 0, 1 or 2; `isWideChar` is true exactly when it is 2 and `isZeroWidthChar` exactly when it is 0, for every code point.
  `stringLength :: Traversable t => t Char -> Int` sums `charLength`.
- Zero width: the characters of general category Cc, Mn, Me and Cf in `ucd/DerivedGeneralCategory.txt`, plus the conjoining Hangul jamo U+1160 to U+11FF.
  Wide: the characters whose East Asian Width in `ucd/EastAsianWidth.txt` is W or F, minus the ones that are zero width (for example U+302A is
  Wide but a non-spacing mark, so it is not wide). Everything else is 1. The U+00AD soft hyphen and the C0, DEL and C1 control characters are zero width.
- `Text.Megaparsec.Unicode.Tables` is generated from those two files; it also exposes a `unicodeVersion` value, which is `"17.0.0"`.
