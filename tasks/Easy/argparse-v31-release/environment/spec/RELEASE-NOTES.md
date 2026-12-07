# argparse release notes: v3.0 and v3.1

Taken from the GitHub release pages of the project.

## v3.1 (2024-07-17)

* Bug fix on choices. #310 
* Fix for C++23 standard library module usage. #326 
* Make clang `-fsanitize=unsigned-integer-overflow` happy #328 
* Add ways to substitute strtof/strtod/strtold with custom functions #329 
* Add a `ArgumentParser::add_hidden_alias_for()` method #330
* Add `Argument::store_into()` functions #331
* Add a `dry_run` argument to `Argument::consume()`, and change `ArgumentParser` private section to protected #332
* Several bug fixes in usage, and improvement in usage and help #334    
* Add a `Argument::hidden()` method to prevent an argument from appearing in usage or help #336
* Add `Argument::store_into(std::vector<int> &var)` method #343 
* Fix parsing of a program that accepts a positional argument with `1:*` cardinality followed by another positional argument with 1:1 #344 
* Store ints #346
* Add `Argument::store_into(std::set<int||string> &var)` method #348
* Add Bazel support #352 
* `do_from_chars()`: initialize variable to fix Coverity Scan warning #353
* Module improvement. #357 
* `parse_args()`: work around GCC 12 warning bug. #359  
* Add argument name after 'Too few arguments' error #360 
* Correct Parent Parser errors in README.md #361 
* Allow to install when argparse is a subproject #364 

## v3.0 (2023-11-06)

## Features / Enhancements

- Added support for `mutually_exclusive_arguments` #301,  [README](https://github.com/p-ranav/argparse#mutually-exclusive-group)
- Added C++20 module #290
- Added built-in `choices` argument support. #277, [README](https://github.com/p-ranav/argparse#restricting-the-set-of-values-for-an-argument)
- Added support for binary notation, e.g., `0b101` #306
- Added `is_subcommand_used` overload that accepts a subcommand parser #233
- Added `exit_on_default_arguments` parameter to ArgumentParser #264
- A (hide-from-help) suppress flag for subcommands #273
- Allowed check to see if ArgumentParser has parsed values https://github.com/p-ranav/argparse/pull/218
- Implemented column-aligned multi-line help message for arguments #259

## Fixes

- Marked `ArgumentParser` copy and move constructors as deleted #304
- Fixed error text when multiple positional arguments are expected https://github.com/p-ranav/argparse/pull/209
- Fixed `std::string_view` being identified as a container https://github.com/p-ranav/argparse/pull/229
- Fixed crash with `char[]` default values #253
- Resolves a `std::numeric_limits<std::size_t>::max)()}` error #263
- Fixed issue #248: Align multiline help messages #268
- Various maintenance fixes #254

## Other
- Added `clang-tidy` to PRs https://github.com/p-ranav/argparse/pull/215
- No install when used as third party #231
- Install cmake export file in CMAKE_INSTALL_DIR #255
- CMakefile: Use `-Wpedantic`, `-Werror` and `-Wextra` for compilation in gcc. Fixed warnings #292
- Updates to README cmake FetchContent section #293
- More descriptive parse_number errors #297

