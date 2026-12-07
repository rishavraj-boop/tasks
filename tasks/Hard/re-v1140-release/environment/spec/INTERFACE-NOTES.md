# ocaml-re 1.11.0 -> 1.14.0: what our tests call

`RELEASE-NOTES.md` is the changelog of 1.12.0, 1.13.0 (and its patch releases) and 1.14.0, `api-changes.diff` is the diff of every `.mli` file in `lib/` between 1.11.0 and 1.14.0 (new modules,
new and changed signatures with their documentation comments), `README-1.14.0.md` is the 1.14.0 README. The repository's own README and `lib_test` describe 1.11.0.

## Layout and build

- Same layout: the library `re` (`lib/`, modules `Re`, `Re.Perl`, `Re.Pcre`, `Re.Posix`, `Re.Emacs`, `Re.Glob`, `Re.Str`, `Re.Stream`, ...). The tests are ppx_expect blocks (`let%expect_test`) in `lib_test/expect/`;
  `lib_test/expect/dune` builds the test library `re_tests` against a private copy of every `lib/*.ml` and `lib/*.mli` (`re_private`, through `copy_files`), so all modules of `lib/` take part in the build and every
  module the tests use is reached through the library's public name `Re` or through the private copy (`Re_private.*`; the tests use `Re_private.Re`, `Re_private.Pcre` and `Re_private.Emacs`:
  keep the internal module names and the functions the tests call).
- Our checks replace `lib_test/` with our copy (native mode only, warnings are not errors) and run every `let%expect_test` block on its own with the inline test runner (OCaml 5.3, dune, `ppx_expect`, offline).
  A block of ours that does not compile against your library counts as failed; a library that does not compile scores 0.
- The expected output of each block is compared exactly, character by character. Error messages, `Invalid_argument` texts and printed regex structures are part of the expectation where the changelog or the
  documentation comments in `api-changes.diff` state them; otherwise keep the existing behaviour and message style of the library.

## Exact behaviour our tests check (not spelled out in the changelog)

- **Bounds errors.** The matching functions of `Re` (`exec`, `exec_opt`, `execp`, `exec_partial`, ...) raise
  `Invalid_argument "Re.exec: out of bounds"` (this exact text, whatever the function) when `pos < 0`, `len < -1` or `pos + len > String.length s`,
  where `len` defaults to `-1` meaning "up to the end" (so `Re.execp re ~pos:4 "foo"` does not raise and `~pos:1 ~len:3` on `"foo"` raises).
  `Re.Stream.feed`, `Re.Stream.finalize`, `Re.Stream.Group.feed` and `Re.Stream.Group.finalize` raise `Invalid_argument "index out of bounds"`
  (this exact text) when `pos`/`len` do not describe a substring of the given string.
- **Printing of character sets.** Sets printed by `Re.pp` / `Re.Perl.re` etc. now separate their ranges with a comma and a space
  (a break hint): `.` prints `(Set 0-9, 11-255)` (1.11.0 printed `(Set 0-911-255)`), `\s` prints `(Set 9-13, 32)`, `[a\s]` prints
  `(Alternative (Set 9-13, 32)(Set 97))`, and `\w` prints
  `(Alternative (Set 48-57, 65-90, 97-122, 170, 181, 186, 192-214, 216-246, 248-255) (Set 95))` (with a line break before `(Set 95)` when the
  line is too long, as `Format` decides). Nothing else in the printed structures changes.
- **Empty matches** (`Re.matches`, `Re.all`, `Re.replace`, `Re.split_full`, `Re.Pcre.substitute`, ...): an empty match is reported at the end of
  the text, but an empty match that starts right where a non-empty match ended is skipped. For `Re.rep (Re.char 'a')` on `"cat"`:
  `Re.matches` gives `[""; "a"; ""]`, `Re.replace ~f:(fun _ -> "*")` gives `*c*t*`, `Re.split_full` gives
  ``[`D ""; `T "c"; `D "a"; `T "t"; `D ""]`` and `Re.Pcre.substitute ~rex:(regexp "a*") ~subst:(fun _ -> "*")` gives `*c*t*`.
- **`Re.Pcre.split`** follows `Re.split`: no empty piece at the start or the end. With a whitespace regexp, `" a full_word bc   "` gives
  `["a"; "full_word"; "bc"]`; with `Re.bow`, `"a b"` gives `["a "; "b"]`; with the empty regexp, `"xx"` gives `["x"; "x"]`.
- **`\Q...\E`** (Perl and Pcre): `\Q` with no closing `\E` (e.g. `\Qbar`, or `\Qbaz\` ending in a backslash) is a parse error.
  Inside the quote a backslash is literal (`\Qba\Xz\E` matches `ba\Xz`).
- **Octal**: `\ddd` is octal (`\111` matches `I`, `\999` is a parse error); `\o{...}` with no closing brace is a parse error.
- **`Re.Str`**: our Str tests run the same pattern and input through OCaml's own `Str` library and through `Re.Str` and print only
  differences, so `Re.Str` must behave like `Str` on them. In particular a backward range such as `[9-0]` matches nothing (in 1.11.0 it meant
  `[0-9]`), and the Emacs-only escapes `\<`, `\>`, `\B`, `` \` `` and `\'` are not special in `Re.Str`: like in `Str`, they stand for the
  character itself (`\<foo` does not match `"foo"`). `\b` keeps its `Str` meaning.
- **Exceptions of `Re.Emacs`**: `Re.Emacs.Parse_error` stays an exception defined in the `Emacs` module itself (its printed name is
  `Re_private.Emacs.Parse_error` in our private copy); do not make it an alias of another module's exception.
- `Re.Posix.re_result` (in `api-changes.diff`) is the result-returning parser of `Re.Posix`, like those of `Re.{Perl,Pcre,Emacs,Glob}`.
