# Interface notes for argparse v3.1

These notes list what our test code (the v3.1 `test/` directory) relies on. `RELEASE-NOTES.md` is the project's list of changes for
v3.0 and v3.1 and `README-3.1.md` is the project's documentation of the finished release; where the two are silent the behaviour is
that of the existing library.

## Files

- The library is the single header `include/argparse/argparse.hpp`, included as `<argparse/argparse.hpp>`. `module/argparse.cppm`
  (the C++20 module) and the Bazel/Conan/CMake packaging are not tested.
- Our tests are compiled as C++17 together with the doctest header `test/doctest.hpp`; they use `argparse::ArgumentParser`,
  `argparse::Argument` and the free names `argparse::nargs_pattern`, `argparse::default_arguments`.

## Behaviour the tests check

- `ArgumentParser` is explicitly convertible to `bool` after `parse_args`/`parse_known_args`: it is `true` when at least one of its
  arguments (or the subcommand it dispatched to) was used on the command line, and `false` when nothing was used, including for a
  parser that only saw unknown arguments. A subparser that was not selected stays `false`.
- `ArgumentParser` copy and move construction and assignment are deleted; a subparser is registered by reference with
  `add_subparser(parser)` and the registered object itself is the one that is filled in by parsing.
- The error for an option that gets fewer values than its `nargs` asks for is `Too few arguments for '--name'.` (the name as
  it was written on the command line).

## Number scanning (`Argument::scan<Spec, T>()`)

- `'d'` decimal, `'i'` auto-detected (a `0x`/`0X` prefix is hexadecimal, a `0b`/`0B` prefix is binary, a leading `0` is octal, otherwise
  decimal), `'o'` octal, `'u'` unsigned decimal, `'x'`/`'X'` hexadecimal, and the new `'b'` binary; `'a'`, `'e'`, `'f'`, `'g'` are
  the floating point forms. Binary notation means digits `0` and `1` after a `0b` or `0B` prefix (`scan<'b', T>` and `scan<'i', T>`
  accept `0b101`).
- `'x'`/`'X'` accept hexadecimal digits with or without a `0x` prefix: `1a` and `0x1a` both give 26, also for every element of a
  `nargs(1, N)` list.
- A value that is not a valid number in the requested form (a `+` sign, surrounding white space, trailing characters, a binary prefix
  given to a floating point spec) throws `std::invalid_argument`; a value that does not fit in `T` throws `std::range_error`.
- Tokens that start with `-` keep the existing rule of the library: a `-` followed by a plain decimal literal (`-1`, `-39`, `-128`,
  `-0.12`) is taken as a value, while any other token starting with `-` (`-003`, `-0777`, `-0x1`, `-0X2A`, `-0b101`, `-0x0.12p1`)
  looks like an option and gives an unknown-option `std::runtime_error`. A negative value that was taken as a value but cannot be
  scanned in the requested form throws `std::invalid_argument` (not `std::range_error`): for example `-1` for `scan<'x', unsigned>`
  and `-39` or `-135` for `scan<'d', T>` with an unsigned `T`.

## Messages and layouts the tests check

Errors are `std::runtime_error` unless said otherwise.

- Constructor: `ArgumentParser(program_name = {}, version = "1.0", default_arguments = default_arguments::all,
  exit_on_default_arguments = true, std::ostream &os = std::cout)`. Output of `--help` and `--version` is written to `os`;
  `--version` prints the version string and a newline (`"1.0\n"`); with `exit_on_default_arguments` false the program is not exited.
- `choices()` with no value throws `Zero choices provided` at the call. A default value that is not one of the choices throws
  `Invalid default value "yellow" - allowed options: {red, green, blue}` from `parse_args`; a command-line value that is not one
  throws `Invalid argument "red2" - allowed options: {red, green, blue}`.
- An argument that has a default value may be given without a value: `-g` followed by another option, or at the end of the command
  line, is used with its default value; `-g other` consumes `other` and replaces the default. (`-inc_chr -lo my.log` with a default
  on `-inc_chr` and a positional `filename` gives `-inc_chr` its default and `my.log` goes to `filename`.)
  This does not apply to an argument marked `.required()`: as in 2.9, a required option that is given on the command line with no
  value makes `parse_args` throw `-o: no value provided.` (the name as written), even when it has a default value
  (`add_argument("--output", "-o").required().default_value(std::string("filename"))` with `./main -o`). A required option with a
  default that is not given at all still takes its default.
- A positional token that no positional argument can take:
  - the parser has no positional arguments (and no subcommands): `Zero positional arguments expected`, followed by
    `, did you mean ` + the first optional argument, in declaration order, that has not been used yet and takes a value + ` VAR`,
    when there is one. The optional argument is written with all its names joined by `/` (`-a/--number-of-apples VAR`), and `VAR` is
    its metavar when it has one. Example: arguments `-a -b`, input `1 2` gives `Zero positional arguments expected, did you mean -a VAR`;
    flags that were already given (also inside a compound like `-abc`) and used arguments are skipped.
  - the parser has positional arguments but they are all filled: `Maximum number of positional arguments exceeded, failed to parse '3'`
    with the first token that did not fit.
  - the parser has subcommands and the token is none of them: `Failed to parse 'tote', did you mean 'notes'` where the suggestion is
    the registered subcommand with the smallest Levenshtein distance to the token (ties go to the one that sorts first by name).
- `Too few arguments for '--config'.` as in the section above.
- The error for an argument that ends up with the wrong number of values (`<count> argument(s) expected. <n> provided.`, and the
  `1 to 3` / `1 or more` forms) always starts with a name and `: `: the name as it was written on the command line, or, when the
  argument was not given at all, its first declared name. A required positional `input` that is missing gives
  `input: 1 argument(s) expected. 0 provided.`.
- `store_into(T &var)` works for every integral type `T`, not only `int` (for example `uint8_t`): a default value of that type
  (`default_value((uint8_t)3)`) is copied into the variable, and a command-line value is parsed as a decimal number (`5` stores 5).
- `parser.at<argparse::ArgumentParser>("fly")` returns the registered subparser; an unknown name throws `std::logic_error`
  `No such subparser: fly`. `parser.at<argparse::Argument>(name)` (the default) is the same as `parser[name]`.
- Usage line (`parser.usage()`): arguments that may be repeated (`append()`) end in `...` (`Usage: program [--help] [--version] [-a]...`);
  an argument with `nargs(2)` and a metavar such as `<x> <y>` shows the metavar once (`[-foo <x> <y>]`); hidden arguments are left out.
- Help line layout: each argument line is its name column (two-space indent, names, metavar) padded with spaces to the width of
  the parser's longest name column, then exactly two spaces (no tab), then the help text. With only `--help`, `--version` and a
  flag `-a` with help `help_a`, the line is `  -a             help_a ` followed by the newline (the column is as wide as
  `  -v, --version`). As in 2.9, a non-empty help text is always followed by one space (before any `[nargs...]`, `[default: ...]`
  or `[required]` tag, and also when no tag follows), so such a line ends in a space before its `\n`. Every further line
  of a multi-line help text starts at the same column as the first. The sample outputs in `README-3.1.md` show a tab or a single
  space there; the tests follow this rule.
- Help (`std::cout << parser`): an argument that may be repeated gets `[may be repeated]` at the end of its description line, after
  `[default: ...]` or `[required]` and one space when one of those is present. Arguments added after `add_group("Name")` are listed
  after the other optional arguments under a blank line and the heading `Name (detailed usage):`; the usage line lists them with
  the others unless `set_usage_max_line_width(...)` makes it wrap, where each group starts a new line headed `Name:`.
