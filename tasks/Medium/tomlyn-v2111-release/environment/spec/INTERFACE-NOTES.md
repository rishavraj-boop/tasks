# Interface notes for the Tomlyn 2.11.1 tests

Our test code is `src/Tomlyn.Tests/` (NUnit, net10.0). Build and run: `cd src && dotnet test Tomlyn.Tests/Tomlyn.Tests.csproj -f net10.0`.
The test project references `src/Tomlyn/Tomlyn.csproj` and `src/Tomlyn.SourceGeneration/Tomlyn.SourceGeneration.csproj` (as an analyzer), and
`Tomlyn` makes its internals visible to `Tomlyn.Tests`. Keep the project names, paths and the `net10.0` target. Many tests declare
`[TomlSerializable(...)] partial class ... : TomlSerializerContext` contexts: the source generator must produce code that compiles and behaves
like the reflection-based serializer for everything below.

All of the following must work with reflection-based metadata and with source-generated contexts, unless stated otherwise.

## New public API (namespace `Tomlyn` unless stated)

`TomlSerializerOptions` (new `init` properties):
- `bool BlankLineBeforeTableHeaders` (default `false`)
- `TomlArrayLayout ArrayLayout` (default `Inline`); `enum TomlArrayLayout { Inline = 0, Multiline = 1 }`

`Tomlyn.Serialization`:
- `TomlTableArrayStyleAttribute(TomlTableArrayStyle style)` with `Style`; property/field.
- `TomlInlineTableAttribute(TomlInlineTablePolicy policy)` with `Policy`; property/field.
- `TomlStringStyleAttribute(TomlStringStyle style)` with `Style`, `PreferLiteralWhenNoEscapes` and `AllowHexEscapes` (both `TomlBooleanPreference`, default `Unspecified`); valid only on `string` members (see `docs/serialization.md`).
- `enum TomlBooleanPreference { Unspecified = 0, True, False }`
- `TomlMappingOrderAttribute(TomlMappingOrderPolicy policy)` with `Policy`; class/struct.
- `TomlDottedKeyHandlingAttribute(TomlDottedKeyHandling handling)` with `Handling`; class/struct.
- `TomlSourceGenerationOptionsAttribute`: new properties `bool BlankLineBeforeTableHeaders`, `TomlArrayLayout ArrayLayout`.

`Tomlyn.Model.TomlPropertyMetadata` (written by the serializer from the metadata store): new nullable properties `TableArrayStyle`, `InlineTablePolicy`,
`StringStyle`, `PreferLiteralWhenNoEscapes`, `AllowHexEscapes`.

`TomlTypeInfo.WritesTable` (`public virtual bool`, default `false`): true for type infos that write a TOML table (POCOs, dictionaries, `TomlTable`).

`TomlStringStylePreferences.PreferLiteralWhenNoEscapes` now defaults to `false` (it was `true`).

## Behaviour that is easy to miss

- `TomlSerializerContext` gains protected static helpers used by generated code (collection, nullable, dictionary and converter type infos, formatting
  metadata for properties). Their names are yours to choose; the generated code and the library are both yours. The behaviour is what the tests check:
  a source-generated context must serialize and deserialize `T[]`, `List<T>`, `HashSet<T>`, `ImmutableArray<T>`, `ImmutableList<T>`, `ImmutableHashSet<T>`,
  `IReadOnlyList<T>`, `IEnumerable<T>`-style interfaces, mutable and read-only dictionaries, `Nullable<T>` and custom dictionary classes exactly like reflection does,
  including `[TomlSingleOrArray]` members and converter resolution (`[TomlConverter]`, `TomlSerializerOptions.Converters`, converters registered on the context).
- Options on an abstract base context are inherited by derived contexts (see `docs/source-generation.md`, "Sharing options across contexts").
- With a `MetadataStore`, comments **and blank lines** before a key or a table header are captured as leading trivia and written back, with the configured `NewLine`;
  comments before table headers are no longer dropped. A blank line that is already captured is not doubled by `BlankLineBeforeTableHeaders`.
- Multi-line strings keep a leading newline when written; CRLF in multi-line basic strings is escaped correctly (2.11.1 fix); a decimal integer that overflows `Int64` is rejected by the parser (2.10.2 fix).
- Typed collections of table-like elements write as arrays of tables (`[[Package]]`) when the collection is a table property; empty ones write `Package = []`.
  A mutable collection property (`List<T>`, `HashSet<T>`, ...) is written correctly from the first call (2.8.0 fix).
- `ArrayLayout = Multiline` applies to array values of keys, including inline arrays of tables; empty arrays stay `[]`; nested arrays and arrays inside inline tables stay inline.
- The serializer options `TableArrayStyle`, `InlineTablePolicy`, `StringStylePreferences`, `MappingOrder` and `DottedKeyHandling` are overridden by the matching attributes on a member or
  declaring type, see the tables in `docs/serialization.md`.
- `Tomlyn.Helpers.TomlFormatHelper.ToString(string, TomlPropertyDisplayKind)` is public API and is called directly by our tests (it is also what metadata-preserving
  writes use). For `StringMulti` (`"""..."""`) and `StringLiteralMulti` (`'''...'''`) it must return text that parses back to exactly the same string: a value that
  starts with a newline (`"\n..."`) or with CRLF (`"\r\n..."`) keeps it (the TOML parser drops the first newline right after the opening delimiter, so the writer has to account
  for that), and CRLF anywhere inside a multi-line basic string survives the round trip. The serializer path (`TomlSerializer.Serialize` with
  `MultilineBasic` / `MultilineLiteral`) must round-trip the same values.

## More details the checks rely on

- Collections (2.8.0 "mutable collection" fix): besides the types listed above, any concrete collection class that implements `ICollection<T>` and has a public
  parameterless constructor (for example `System.Collections.ObjectModel.ObservableCollection<T>`) is read and written like `List<T>`, by reflection and by
  generated contexts. Reading creates an instance of the property's own type (an `ObservableCollection<string>` property gets an `ObservableCollection<string>`).
  With `[TomlSingleOrArray]` on a settable property, a single value replaces the existing contents with a one-element collection of that type.
- The five formatting attribute constructors (`TomlTableArrayStyleAttribute`, `TomlInlineTableAttribute`, `TomlStringStyleAttribute`,
  `TomlMappingOrderAttribute`, `TomlDottedKeyHandlingAttribute`) validate their enum argument: a value that is not a defined member of the enum (for example
  `(TomlStringStyle)42`) throws `ArgumentOutOfRangeException`.
- Converters listed in `[TomlSourceGenerationOptions(Converters = [...])]` are resolved by the generator at compile time: for a member of type `T` the generated
  code uses the listed converter type that derives from `TomlConverter<T>` for exactly that `T`. Listed `TomlConverterFactory` types are not consulted by the
  generated code for this: their `CanConvert` and `CreateConverter` are never called, even when the factory is listed first.
- Generated source: every file the generator writes starts with the line `// <auto-generated/>`. The generated `partial class <Context>` declaration and each
  generated nested type-info class (`private sealed class __TomlTypeInfo_<Type>`) are each directly preceded by two attribute lines, in this order and with the
  same indentation as the class line (four spaces for the nested classes):
  `[global::System.CodeDom.Compiler.GeneratedCode("Tomlyn.SourceGeneration", "<version>")]`, where `<version>` is the generator assembly's version
  (`AssemblyName.Version.ToString()`, for example `1.0.0.0`), and then `[global::System.Diagnostics.CodeAnalysis.ExcludeFromCodeCoverage]`. Lines are separated
  with `Environment.NewLine`.
- Leading trivia of array-of-tables elements: with a `MetadataStore`, comments that stood before the header of a second or later `[[Name]]` element are written
  right after that element's header line (as Tomlyn wrote them before), and blank lines that preceded the header are not written again, because the writer already
  separates elements with one blank line. Example: `[[Products]]` / `Name = "Hammer"` / two blank lines / `# Second product comment` / `[[Products]]` /
  `Name = "Nail"` is written back as `[[Products]]` / `Name = "Hammer"` / one blank line / `[[Products]]` / `# Second product comment` / `Name = "Nail"`.
