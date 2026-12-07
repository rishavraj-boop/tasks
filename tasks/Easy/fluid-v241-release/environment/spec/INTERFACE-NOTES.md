# Interface notes for Fluid v2.41.0

These notes list the project layout and names that our test code (the v2.41.0 `Fluid.Tests` project) relies on.
`RELEASE-NOTES.md` is the project's list of changes, `README-2.41.md` and `TimeZones.md` are the documentation of the finished release;
where those are silent the behaviour is that of the existing library.

## Layout

- Our test project is `Fluid.Tests/Fluid.Tests.csproj` (xUnit, targets net8.0, net9.0 and net10.0; we run net10.0). It references
  `Fluid`, `Fluid.ViewEngine`, `Fluid.MvcViewEngine` and, when the directory exists, `Fluid.SourceGenerator/Fluid.SourceGenerator.csproj`
  as an analyzer (`OutputItemType="Analyzer"`). The `Fluid` library gets a `net10.0` target framework next to its existing ones.
- `Fluid.SourceGenerator` is a Roslyn incremental source generator project (target `netstandard2.0`, package `Microsoft.CodeAnalysis.CSharp`,
  version 4.13.0 in `Directory.Packages.props`). It generates member accessors for the models that user code marks for generation,
  as described in the README; our tests compile test models with it and render templates against them.
- `Directory.Packages.props` is replaced by our copy (it pins Parlot 1.5.9, Scriban 7.2.6 and Microsoft.CodeAnalysis.CSharp 4.13.0).

## Names the tests use for member accessors

- `Fluid.ITemplateOptionsMemberAccessorRegistrar` is a public interface with one method, `void RegisterMemberAccessors(TemplateOptions options)`.
  A `TemplateOptions` subclass that implements it (explicitly or not) has `RegisterMemberAccessors(this)` called for every instance: when the
  instance is created and again whenever its `MemberAccessStrategy` is replaced, so that registrations survive the replacement. Registrations
  that user code adds at run time to `options.MemberAccessStrategy` afterwards win over the ones made by the registrar. This is the hook that the
  generated code for `[FluidRegister(typeof(Model))]` partial `TemplateOptions` subclasses uses.
- `MemberAccessStrategy.Register(Type type, IEnumerable<KeyValuePair<string, IMemberAccessor>> accessors)` registers several accessors for a type
  at once; the member name `"*"` means "any member of that type".
- `TemplateContext.AllowModelMembers` is a settable `bool` (see the README, `allowModelMembers`): when `false` the root model's members are only
  reachable through explicit registrations.
- Accessors created by the reflection fallback when dynamic code is unavailable (`RuntimeFeature.IsDynamicCodeSupported` is false) are instances of
  public classes named `Fluid.Accessors.ReflectionPropertyInfoAccessor` and `Fluid.Accessors.ReflectionFieldInfoAccessor`; when dynamic code is
  supported they are the existing `PropertyInfoAccessor` and `DelegateAccessor` types. Accessors that the source generator emits live in the
  namespace `Fluid.SourceGenerated`; the accessors Fluid builds itself for `Task`/`ValueTask` members live in `Fluid.Accessors`.

## Details the checks rely on

- Parse errors of templates loaded by `include` and `render` (and by the ViewEngine) are `Fluid.ParseException`s whose message is
  `Failed to parse template '<name>'.` + a newline + the parser's error text (the `errors` string that `TryParse` returns for the same
  source). `<name>` is the resolved path of the template with its default extension (for example `partials/invalid.liquid`); when that path is
  rooted (starts with `/` or `\`, or with a drive letter such as `C:`, including UNC paths like `\server\x`) only the file name after the last
  separator is shown (`invalid.liquid`), so absolute paths never reach the message. `IncludeStatement(parser, expression)` and
  `RenderStatement(parser, path)` are public constructors the tests call directly.
- `Fluid.FluidException` is a public exception type (a message-only constructor is enough). It is what the new argument checks in these notes throw
  (for example the `money` filters and `map` below). Filters that already rejected invalid arguments in 2.31 keep the exception type they threw
  there: `slice` with an offset or length that is not a number still throws `ArgumentException`.
- `Fluid.Filters.MoneyFilters` is a public static class with `Money`, `MoneyWithCurrency`, `MoneyWithoutCurrency` and `MoneyWithoutTrailingZeros`,
  each `ValueTask<FluidValue> (FluidValue input, FilterArguments arguments, TemplateContext context)`, registered as the filters `money`,
  `money_with_currency`, `money_without_currency` and `money_without_trailing_zeros` by `WithMoneyFilters()`. A nil, blank or empty input renders as
  the empty string (`{{ nil | money }}` is ``). More than one argument (counting positional and named ones) throws a `FluidException`.
- `map` on a number uses integer indexing: `{{ 2 | map: 1 }}` is `1` and `{{ (1..5) | map: 1 | join: '' }}` is `01100`, because indexing a number with
  `n` gives bit `n` of its integer value, least significant bit first (`1`, `10`, `11`, `100`, `101` have bit 1 equal to 0, 1, 1, 0, 0). A number
  or other non-object input with a non-numeric selector throws a `FluidException` with the message `cannot select the property 'z'`; a nil or undefined input is the exception: it gives an empty array (`{{ nosuchthing | map: 'title' | join: '#' }}` renders as the empty string).
- `blank == empty` and `empty == blank` are `false` (they compare as different keywords); `empty` and `blank` still never equal a number.
- `format_string` with no arguments returns the input unchanged. `slice` of a string with an offset of `int.MinValue` returns
  `BlankValue.Instance` (renders as the empty string); `slice` of an array with that offset returns an empty `ArrayValue` (see the slice section below). `hmac_sha1` and `hmac_sha256` of a nil input return the empty string.
- `TemplateOptions.TimeZoneResolver` is a `Func<string, TimeZoneInfo?>`; when it returns `null` the `time_zone` filter (C# method `MiscFilters.ChangeTimeZone`) throws an
  `ArgumentNullException`; the ids `local`/`LOCAL` bypass the resolver.
- `FunctionArguments.ValuesToObjectArray()` is a non-public instance method that returns the cached `Array.Empty<object>()` for empty arguments
  and a new `object[]` of the converted values otherwise.
- `Fluid.Parser.CompositeFluidTemplate` renders the statements of its `Statements` property (not the templates it was built from), so edited statements
  are what get rendered; `TemplateParsed` callbacks fire for templates loaded by `render` and `include`.
- `Fluid.Ast.TableRowStatement(IReadOnlyList<Statement> statements, string identifier, Expression source, Expression limit, Expression offset, Expression cols)`
  renders nothing at all for an empty collection.
- A lazily enumerated collection (an `IEnumerable<T>` that can be enumerated only once) given to `FluidValue.Create` becomes an `ArrayValue` that is
  materialized once and then behaves like the array of the same items: same values, hash code and string form, truthy, number value equal to the
  count, `Equals(NilValue)` and `Equals(EmptyValue)` true only when it is empty.

## `tablerow` output (Shopify-compatible)

`{% tablerow item in collection cols:2 limit:3 offset:1 %}...{% endtablerow %}`; the source can be an array or a range such as `(1..4)`; `cols`, `limit`
and `offset` are optional and any order is accepted; a fractional `cols` is truncated (`cols:2.6` is 2); `{% break %}` stops the loop; no `cols` means
all items in one row. The markup is exactly: for each row, `<tr class="rowN">` (the first row's tag is followed by a newline `\n`, the other rows' tags are
not), then for each cell `<td class="colM">` + the body output + `</td>`, then `</tr>` + `\n`. Example for `[a,b,c,d]` with `cols:2`:
`<tr class="row1">\n<td class="col1">a</td><td class="col2">b</td></tr>\n<tr class="row2"><td class="col1">c</td><td class="col2">d</td></tr>\n`.
Inside the body `tablerowloop` has `col`, `col0`, `col_first`, `col_last`, `first`, `index`, `index0`, `last`, `length`, `rindex`, `rindex0` and `row`
(1-based, as in Shopify); `limit` and `offset` are applied before the rows are laid out, and `length` is the number of items that are rendered.

## Include and render extensions, slice

- `{% include 'name' %}` and `{% render 'name' %}` append `TemplateOptions.DefaultFileExtension` (`.liquid` by default) only when the name has no
  extension of its own; a name that carries an explicit extension (`'template.html'`) is loaded exactly as written, even when a file with the default
  extension exists next to it.
- `slice` on an array clamps the length at the end of the array and treats a negative offset as counted from the end; an offset before the start
  after that adjustment (`-6` or `int.MinValue` on five items) gives an empty array (an `ArrayValue`), and a length of zero or less gives an empty array.
- `where` with a single property argument keeps the items for which the property is truthy.

## More details the checks rely on

- `include` / `render` lookup: with a default file extension set, a name without that extension is first looked up as `name + extension`; when that file does not
  exist, the name is looked up again exactly as written. The `Failed to parse template '<name>'` message names the path that was actually loaded (for example
  `partials/invalid` when only that file exists, `partials/invalid.liquid` when that one exists).
- Money formats: placeholders may have spaces inside the braces (`{{ amount }}` is the same as `{{amount}}`). Negative amounts get a leading minus sign
  (`{{ -10 | money }}` in `en-US` is `-$10.00`, not `($10.00)`). A neutral culture such as `de` resolves its currency through its default specific culture
  (`de` gives `EUR`).
- `Fluid.Ast.IfChangedStatement(IReadOnlyList<Statement> statements)` is the public constructor of the `ifchanged` tag's statement.
- `TemplateOptions.StrictVariables` is read from `context.Options` when a variable is looked up, so changing it on the options after a `TemplateContext` was
  created applies to that context too.

## Source generator and generated accessors

- The generator class is `Fluid.SourceGenerator.MemberAccessorGenerator`: public, with a public parameterless constructor, marked `[Generator]` and implementing
  `IIncrementalGenerator`. Our tests run it directly with `CSharpGeneratorDriver` on small compilations and read the generated text.
- For every compilation it emits at least one and at most two files: the `FluidRegisterAttribute` source (always; `namespace Fluid { internal sealed class
  FluidRegisterAttribute : global::System.Attribute { ... } }`, with a constructor taking a `global::System.Type`, allowed several times on classes and methods),
  and one file with everything else (when there is anything else). The generated code must compile without errors. Type names in generated code are written in
  full with `global::` (`global::Person`, `global::Fluid.TemplateOptions`).
- `[FluidRegister(typeof(T))]` on a `static partial void Name(TemplateOptions options)` method: the generator writes the implementation with the declared modifiers
  and a fully qualified parameter type (`public static partial void ApplyPublic(global::Fluid.TemplateOptions options)`). For each attribute it registers the
  generated accessor for all members of `T` with exactly this statement, where `strategy` is a local holding `options.MemberAccessStrategy`:
  `global::Fluid.MemberAccessStrategyExtensions.Register(strategy, typeof(global::T), "*", new global::Fluid.SourceGenerated.T_GeneratedMemberAccessor());`
- `[FluidRegister(typeof(T))]` on a partial `TemplateOptions` subclass `C`: the generator writes
  `public partial class C : global::Fluid.ITemplateOptionsMemberAccessorRegistrar` with the explicit implementation
  `void global::Fluid.ITemplateOptionsMemberAccessorRegistrar.RegisterMemberAccessors(global::Fluid.TemplateOptions options)`, which first throws
  `throw new global::System.ArgumentNullException(nameof(options));` for a null argument and then makes the same `Register(strategy, ...)` calls.
- Explicit accessors are classes named `<Type>_GeneratedMemberAccessor` in the namespace `Fluid.SourceGenerated` that implement
  `global::Fluid.IAsyncMemberAccessor`. They cover the public instance properties and fields and the public parameterless instance methods of the type (called as
  `typed.Method()`).
- Inferred accessors: when user code creates a `TemplateContext` from a model whose static type is a concrete class that the generated code can access (not a
  `private` nested class, not a `file` class, not `object` or an interface) together with an options argument other than `TemplateOptions.Default` (any of
  `new TemplateContext(model, options)`, `new TemplateContext(model, options, false)`, named arguments, or target-typed `new(model, options)`), the generator emits
  a class `<Type>_GeneratedMemberAccessor_Inferred<N>` (`N` counts from 0) implementing `global::Fluid.IMemberAccessor`, and a
  `[global::System.Runtime.CompilerServices.ModuleInitializer]` method that calls
  `global::Fluid.DefaultMemberAccessStrategy.RegisterSourceGeneratedAccessor(typeof(global::<Type>), <accessor>, "<member>", ...)`. Inferred accessors cover public
  readable instance properties and fields and `Task<T>` properties only: no methods, no properties with a non-public getter, no static members, and no
  non-generic `Task` or `ValueTask` / `ValueTask<T>` members. When nothing is inferred, the text `RegisterSourceGeneratedAccessor` does not appear in the output.
  The same model type can get both an explicit and an inferred accessor; they are separate classes.
- Generated accessor bodies: the target object is cast to a local named `typed`; a member name is matched with `comparer.Equals(name, "<Member>")`; a plain member
  is returned as `return typed.<Member>;`; an accessible member declared on a base class (and not hidden in the derived class) is read through a cast,
  `return ((global::<Base>)typed).<Member>;`. When several members share a name (a derived member hiding a base member with `new`), an inferred accessor must
  pick the same one as the existing reflection-based member access of a `DefaultMemberAccessStrategy` subclass does for that model: public instance properties
  are gathered first and public instance fields after them, each walking from the model type up through its base classes, and a later member replaces an
  earlier one of the same name. So a field wins over a property of the same name, and a base member replaces a derived `new` member, with one exception: a
  base property whose name and type equal those of a property already seen on a more derived class (whatever that property's accessibility) is skipped.
  Consequences: a derived `new` property of the same type is used; a derived `new` property of a different type, or a derived `new` field over a base
  field, loses to the base member; a derived `new` field over a base property is used; a public base property hidden by a non-public derived property of
  the same type is left out entirely. Awaitable members go through a local: `var task = typed.<Member>;` (or `typed.<Method>()`) followed by
  `await task.ConfigureAwait(false);` for `Task` / `Task<T>` (`await task!.ConfigureAwait(false);` when the member's type is nullable), and
  `var valueTask = typed.<Method>();` with `await valueTask.ConfigureAwait(false);` for `ValueTask`; a non-generic `Task` / `ValueTask` then yields `null`, a
  generic one its result. An unknown name ends with `return null;`. No `var task =` is written for a type whose accessor has no awaitable member.
- `DefaultMemberAccessStrategy.RegisterSourceGeneratedAccessor(Type type, IMemberAccessor accessor, params string[] memberNames)` is public and static (the
  generated module initializers call it). It records the accessor for those member names (copied at the call) in a process-wide registry. A strategy does not
  use the registry on its own: a `TemplateContext` constructor given a model and an options instance other than `TemplateOptions.Default` activates the
  registered accessors of the model's runtime type on that options' `MemberAccessStrategy`, and only when that strategy is exactly
  `DefaultMemberAccessStrategy` (not a subclass). From then on that strategy uses them (with the default member name strategy only) for root-model
  members of that runtime type, in every context that shares it, including contexts created earlier. A `TemplateOptions` that was never passed to such a
  constructor (or passed only with a model of another runtime type) keeps the reflection accessor. A registration made after the activation is picked up the
  next time a `TemplateContext` is created with those options and a model of that type. It does not allow-list anything: `strategy.GetAccessor(type, name)` still returns
  `null`, and with `AllowModelMembers = false` the member is not reachable.
- `MemberAccessStrategy` has a non-public instance method `IMemberAccessor GetModelAccessor(Type type, string name)` (internal virtual, overridden by
  `DefaultMemberAccessStrategy`) that returns the accessor used for a member of the root model: the source-generated one when one applies (its type is in the
  namespace `Fluid.SourceGenerated`), otherwise the reflection-based one (namespace `Fluid.Accessors`). Our tests call it through reflection.
