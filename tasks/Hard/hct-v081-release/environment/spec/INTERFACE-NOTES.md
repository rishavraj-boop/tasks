# containers 0.7 -> 0.8.1: what our tests call

`RELEASE-NOTES.md` is the changelog of 0.8 and 0.8.1 (the `containers` package changelog). `api-additions.txt` lists the type signatures that were added to the library between 0.7 and 0.8.1 (taken from the diff of
`containers/src`, per module; the public names and the modules they are exported from are given by the changelog). The repository's own docs and haddocks describe 0.7.

## Layout and build

- Same repository layout: the package `containers/` (library `containers`, modules `Data.Map`, `Data.Map.Strict`, `Data.Map.Merge.*`, `Data.IntMap*`, `Data.Set`, `Data.IntSet`, `Data.Sequence`, `Data.Tree`, `Data.Graph`,
  `Data.Containers.ListUtils`, and the internal modules under `Data.*.Internal` / `Utils.Containers.Internal.*`) and the test package `containers-tests/`.
- Our checks replace `containers-tests/` (test-utils library and the tasty test suites `map-lazy-properties`, `map-strict-properties`, `set-properties`, `intmap-*-properties`, `intset-properties`, `seq-properties`,
  `tree-properties`, `graph-properties`, `*-strictness-properties`, `bitqueue-properties`, `listutils-properties`) with our 0.8.1 copy, write a cabal project over `containers/` and `containers-tests/`
  (`allow-newer: all:containers`, no optimisation, no benchmarks) and build and run the suites against your `containers/`. GHC 9.12, cabal and the Hackage dependencies (QuickCheck, tasty, quickcheck-classes-base, ...)
  are cached; there is no network.
- A top-level definition of our test code that does not compile against your library (for example a property that uses a function you did not add) is replaced by an error and its test counts as failed; an import item that
  does not exist is dropped; a library that does not compile scores 0. Keep the exported names, the module they are exported from and the types as in `api-additions.txt` and the changelog; the internal
  modules the tests import (`Data.Map.Internal`, `Data.IntMap.Internal`, `Data.Set.Internal`, `Data.IntSet.Internal`, `Data.Sequence.Internal`, `Utils.Containers.Internal.*`) need to keep exporting what the tests use.
- Properties compare the new functions with simple models (lists, `foldr`/`fromList` constructions) and check strictness behaviour of the `Data.*.Strict` functions with `ChasingBottoms`-style bottom values
  where the strictness suites do.

## Required module layout (the test package builds a copy of your library sources)

`containers-tests` has a library stanza that compiles `../containers/src` with `-DTESTING` and lists these modules (a listed module whose source file does not exist is skipped, and every test that imports it fails).
New in 0.8.x compared with 0.7 and used by the tests: `Data.IntSet.Internal.IntTreeCommons` (the shared `IntSet`/`IntMap` tree helpers: `Key`, `Prefix(..)`, `nomatch`, `left`, `mask`, `branchMask`, `branchPrefix`, ...; see "IntMap / IntSet representation" below — there is no separate `Mask` type any more, and `BitMap` stays in `Data.IntSet.Internal`), `Data.Map.Merge.Set.Internal`,
`Data.Map.Merge.Set.Lazy`, `Data.Map.Merge.Set.Strict`, `Data.Set.Merge`, `Utils.Containers.Internal.EqOrdUtil` and `Utils.Containers.Internal.Strict`; `Data.Map.Internal.Debug`, `Data.IntMap.Internal.Debug`,
`Data.Map.Strict.Internal`, `Data.IntMap.Strict.Internal`, `Data.Sequence.Internal.Sorting`, `Utils.Containers.Internal.{BitQueue,BitUtil,Prelude,PtrEquality,State}` keep their 0.7 names.
Our checks build the library part of the test package without `-Werror` and without optimisation, so warnings do not matter.

## IntMap / IntSet representation (the validity checks of our tests read it directly)

In 0.8 the prefix and the mask of an `IntMap`/`IntSet` branch are packed into one value:

- `Data.IntSet.Internal.IntTreeCommons` exports `newtype Prefix = Prefix { unPrefix :: Int }` (constructor `Prefix`, field `unPrefix`) and
  `nomatch :: Int -> Prefix -> Bool`. The `Int` inside a `Prefix` holds the bits that all keys of the branch share, **with the branching
  ("mask") bit set** and every bit below it clear. So the mask bit of a branch is the lowest set bit of `unPrefix p`
  (`unPrefix p .&. negate (unPrefix p)`), and `unPrefix p` is never 0 for a branch. `nomatch i p` is `True` exactly when key `i` does not
  share the bits above the mask bit. For the branch that separates negative from non-negative keys, `unPrefix p == minBound`.
- `data IntMap a = Bin !Prefix !(IntMap a) !(IntMap a) | Tip !Key a | Nil` (three fields in `Bin`; no separate mask field).
  `data IntSet = Bin !Prefix !IntSet !IntSet | Tip !Int !BitMap | Nil`, with the same `Prefix` type in `Bin`; a `Tip`'s `Int` is a key prefix
  whose low 6 bits (5 on 32-bit) are zero, and its `BitMap` is non-zero.
- Invariants checked: `Nil` is never a child of `Bin`; every key below `Bin p l r` matches `p` (`not (nomatch k p)`); keys in `l` have the
  mask bit clear and keys in `r` have it set.
- Our helpers import `Data.IntSet.Internal.IntTreeCommons (Prefix(..), nomatch)` **and** the whole of `Data.IntMap.Internal` /
  `Data.IntSet.Internal` unqualified. The internal modules therefore must not define or export their own, different `Prefix`, `Mask`,
  `nomatch` or `mask` (0.7 exported `Mask, Prefix, Nat`, `nomatch`, `mask`, ... from `Data.IntMap.Internal`; in 0.8 these come only from
  `IntTreeCommons`, and the internal modules import them from there). Exporting nothing under these names, or re-exporting the very same
  `IntTreeCommons` entities, both work; a second definition makes the names ambiguous and our helper fails to compile.

## Other names the tests use that the changelog does not spell out

- `Data.Tree`: `newtype PostOrder a = PostOrder { unPostOrder :: Tree a }` (constructor `PostOrder`, field `unPostOrder`, both exported),
  with `Eq`, `Ord`, `Read`, `Show` instances (plus the instances the changelog lists).
- `Data.Map.Merge.Set.Lazy` and `Data.Map.Merge.Set.Strict` also export
  `generateMaybeMissingSet :: Applicative f => (k -> Maybe a) -> WhenMissingSet f k a` and
  `generateMaybeAMissingSet :: Applicative f => (k -> f (Maybe a)) -> WhenMissingSet f k a` (a key of the set that is missing from the map is
  given the value returned for it, or left out on `Nothing`; the strict version forces the value to WHNF), and
  `merge :: Ord k => SimpleWhenMissing k a b -> SimpleWhenMissingSet k b -> SimpleWhenMatched k a b -> Map k a -> Set k -> Map k b` /
  `mergeA :: (Applicative f, Ord k) => WhenMissing f k a b -> WhenMissingSet f k b -> WhenMatched f k a b -> Map k a -> Set k -> f (Map k b)`
  (the first two argument types are the ones of `Data.Map.Merge.*`).
- `Data.Map.Merge.Set.Lazy` / `Data.Map.Merge.Set.Strict` are meant to be the only merge import a user needs, so besides their own
  functions they also re-export, from `Data.Map.Merge.Lazy` / `Data.Map.Merge.Strict` respectively, the map-side types and tactics for keys
  that are only in the map: `SimpleWhenMissing`, `WhenMissing`, `dropMissing`, `preserveMissing`, `mapMissing`, `filterMissing`,
  `mapMaybeMissing`, `filterAMissing`, `traverseMissing`, `traverseMaybeMissing` and `whenMissing`; and, from `Data.Map.Merge.Set.Internal`,
  the types `SimpleWhenMissingSet`, `SimpleWhenMatched`, `WhenMissingSet`, `WhenMatched` and the functions listed for that module in
  `api-additions.txt` (`runWhenMatched`, `runWhenMissingSet`, `dropMatched`, `filterMatched`, `filterAMatched`, `dropMissingSet`).
- `Data.Set` in 0.8 no longer has the `#if defined(TESTING)` export block of 0.7 (`bin`, `balanced`, `link`, `merge`); tests that need
  internals import them from `Data.Set.Internal`. Our Set suite imports `Data.Set` and `Data.Set.Merge` both unqualified, so `merge` there
  must mean `Data.Set.Merge.merge`: `Data.Set` must not export another `merge`, even when built with `-DTESTING`.
- `Data.Set.intersections` and `Data.IntSet.intersections` must stop as soon as the running intersection is empty: they return `empty`
  without looking at the rest of the `NonEmpty` list (the tests pass a list whose tail after an empty set is `undefined`).
- `Data.Sequence.splitAtR i xs = (dropR i xs, takeR i xs)`: the remaining prefix comes first and the last `i` elements second, the same
  order as `splitAt` (not the right-part-first order of `spanr`/`breakr`).
- `Data.Set.Merge`: `merge :: Ord a => SimpleWhenMissing a -> SimpleWhenMissing a -> SimpleWhenMatched a -> Set a -> Set a -> Set a` and
  `mergeA :: (Applicative f, Ord a) => WhenMissing f a -> WhenMissing f a -> WhenMatched f a -> Set a -> Set a -> f (Set a)`.
- `api-additions.txt` lists only signatures written on one line; the ones above were written over several lines in the release and were
  missed by that list.

## Building and testing locally

`cabal build --offline --project-file=cabal.project.lib containers` builds the library (`cabal.project.lib` lists only `containers/`; the
default `cabal.project` also lists the 0.7 test package, whose dependencies cannot be resolved offline, so a plain `cabal build` fails before
compiling anything). The shipped 0.7 test package does **not** build offline as it stands: it asks for
`deepseq < 1.5` (GHC 9.12 ships 1.5.x) and for `nothunks` (not cached), `cabal.project` turns benchmarks on although their sources are not
in the repository, and its library stanza compiles its own old copy of the library (`containers-tests/src`) instead of `../containers/src`.
`containers-tests/` and `cabal.project` are not graded (we replace the test package and write our own project file, see above), so you may
change them to run tests yourself, for example by relaxing that bound, dropping `nothunks`, turning benchmarks off and pointing the library
stanza at `../containers/src`.
