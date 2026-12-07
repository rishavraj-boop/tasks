# Changelog for [`containers` package](http://github.com/haskell/containers)

## 0.8.1  *October 2026*

### Additions

* Add `compareSize` for `IntSet` and `IntMap`. (Soumik Sarkar)
  ([#1135](https://github.com/haskell/containers/pull/1135),
  [#1139](https://github.com/haskell/containers/pull/1139))

* Add `mapMaybe` for `Seq`, `Set` and `IntSet`. (Phil Hazelden)
  ([#1159](https://github.com/haskell/containers/pull/1159))

* Add `fromSetA`, `fromSetMaybe`, and `fromSetMaybeA` for `Map` and `IntMap`.
  (L0neGamer, Soumik Sarkar)
  ([#1163](https://github.com/haskell/containers/pull/1163),
  [#1165](https://github.com/haskell/containers/pull/1165),
  [#1234](https://github.com/haskell/containers/pull/1234))

* Export `Tree` field selectors from `Data.Graph`. (Soumik Sarkar)
  ([#1144](https://github.com/haskell/containers/pull/1144))

* Add `upsert`, `fromListUpsert`, `fromAscListUpsert`, and `fromDescListUpsert`
  for `Map` and `IntMap`. (Soumik Sarkar)
  ([#1145](https://github.com/haskell/containers/pull/1145),
  [#1190](https://github.com/haskell/containers/pull/1190),
  [#1199](https://github.com/haskell/containers/pull/1199))

* Add `pop` for `Map`, `Set`, `IntMap`, `IntSet`. (Soumik Sarkar)
  ([#1152](https://github.com/haskell/containers/pull/1152))

* Add `Data.Sequence.toList`. (Soumik Sarkar)
  ([#1192](https://github.com/haskell/containers/pull/1192))

* Add `fromDescList` for `IntSet` and `IntMap` (Soumik Sarkar)
  ([#1194](https://github.com/haskell/containers/pull/1194))

* Add `takeR`, `dropR` and `splitAtR` for `Seq`. (Phil Crissman)
  (see [#159](https://github.com/haskell/containers/issues/159))
  ([#1222](https://github.com/haskell/containers/pull/1222))

* Add `mapAssocsMonotonic` for `Map`. (Soumik Sarkar)
  ([#1230](https://github.com/haskell/containers/pull/1230))

* Add `Data.Set.Merge`, a merge API for `Set`s. (Soumik Sarkar)
  ([#1169](https://github.com/haskell/containers/pull/1169))

* Add `Data.Map.Merge.Set.Lazy` and `Data.Map.Merge.Set.Strict`, an API to
  merge a `Map` and a `Set` into a `Map`. (Soumik Sarkar)
  ([#1227](https://github.com/haskell/containers/pull/1227))

* Add the `dropMatched` and `whenMissing` merge strategies for `Map` and
  `IntMap`. Add `filterA` for `Set`. (Soumik Sarkar)
  ([#1240](https://github.com/haskell/containers/pull/1240),
  [#1185](https://github.com/haskell/containers/pull/1185))

### Performance improvements

* Improve performance of `Data.IntMap.fromAscList` and
  `Data.IntSet.fromAscList`. (Soumik Sarkar)
  ([#1123](https://github.com/haskell/containers/pull/1123))

* Improve performance of `Data.IntMap.fromList` and `Data.IntSet.fromList`.
  (Soumik Sarkar)
  ([#1129](https://github.com/haskell/containers/pull/1129),
  [#1137](https://github.com/haskell/containers/pull/1137))

* Improved performance for `Data.IntMap.restrictKeys` and
  `Data.IntMap.withoutKeys`. (Soumik Sarkar)
  ([#1131](https://github.com/haskell/containers/pull/1131))

* Minor performance improvements for `IntMap` and `IntSet` by skipping some
  unnecessary checks. (Soumik Sarkar)
  ([#1136](https://github.com/haskell/containers/pull/1136))

* Improve performance of folds over `IntMap` and `IntSet`. (Soumik Sarkar)
  ([#1149](https://github.com/haskell/containers/pull/1149))

* Improve performance of mapping for keys for `IntMap` and `IntSet`.
  (Soumik Sarkar)
  ([#1148](https://github.com/haskell/containers/pull/1148))

* Improve performance of `graphFromEdges`. (Soumik Sarkar)
  ([#1151](https://github.com/haskell/containers/pull/1151))

* Improve performance of `Map`-`Map` and `Set`-`Set` operations.
  (Soumik Sarkar)
  ([#1141](https://github.com/haskell/containers/pull/1141))

* Improve performance of `Set` intersection. (Soumik Sarkar)
  ([#1170](https://github.com/haskell/containers/pull/1170),
  [#1172](https://github.com/haskell/containers/pull/1172))

* Improve performance of `nubOrdOn` and `nubIntOn`. (Soumik Sarkar)
  ([#1206](https://github.com/haskell/containers/pull/1206),
  [#1228](https://github.com/haskell/containers/pull/1228),
  [#1229](https://github.com/haskell/containers/pull/1229))

* Use a different strategy for `Data.Set.alterF`, improving performance in
  typical scenarios. (Soumik Sarkar)
  ([#1215](https://github.com/haskell/containers/pull/1215))

* Reduce allocations when using `Data.Map.alterF`. (Soumik Sarkar)
  ([#1219](https://github.com/haskell/containers/pull/1219))

* Improve performance of `Data.Tree`'s `leaves`, `edges`, and `foldr` for
  `PostOrder`. (Soumik Sarkar)
  ([#1245](https://github.com/haskell/containers/pull/1245))

* Allow specialization of `Data.Tree`'s `unfoldTreeM`, `unfoldForestM`,
  `unfoldTreeM_BF`, and `unfoldForestM_BF`. (Soumik Sarkar)
  ([#1257](https://github.com/haskell/containers/pull/1257))

* Improve performance of `Data.Tree.PostOrder`'s `foldl`, `foldr'`, `foldlMap1`,
  `foldrMap1'`. (Soumik Sarkar)
  ([#1259](https://github.com/haskell/containers/pull/1259))

### Documentation

* Update contributing instructions. (Soumik Sarkar)
  ([#1125](https://github.com/haskell/containers/pull/1125),
  [#1150](https://github.com/haskell/containers/pull/1150),
  [#1225](https://github.com/haskell/containers/pull/1225))

* Add and improve documentation (Jonathan Knowles, Soumik Sarkar, Tom Smeding,
  Alexey Kuleshevich, RikuMinamiyama, Steve Shuck)
  ([#1127](https://github.com/haskell/containers/pull/1127),
  [#1138](https://github.com/haskell/containers/pull/1138),
  [#1140](https://github.com/haskell/containers/pull/1140),
  [#1143](https://github.com/haskell/containers/pull/1143),
  [#1158](https://github.com/haskell/containers/pull/1158),
  [#1164](https://github.com/haskell/containers/pull/1164),
  [#1161](https://github.com/haskell/containers/pull/1161),
  [#1168](https://github.com/haskell/containers/pull/1168),
  [#1179](https://github.com/haskell/containers/pull/1179),
  [#1189](https://github.com/haskell/containers/pull/1189),
  [#1204](https://github.com/haskell/containers/pull/1204),
  [#1218](https://github.com/haskell/containers/pull/1218),
  [#1216](https://github.com/haskell/containers/pull/1216),
  [#1231](https://github.com/haskell/containers/pull/1231),
  [#1235](https://github.com/haskell/containers/pull/1235))

### Miscellaneous/internal

* Fix bounds for `deepseq`. (Soumik Sarkar)
  ([#1119](https://github.com/haskell/containers/pull/1119))

* Remove redundant `mappend` definitions in preparation for
  [CLC #328](https://github.com/haskell/core-libraries-committee/issues/328).
  (Soumik Sarkar)
  ([#1142](https://github.com/haskell/containers/pull/1142))

* CI maintenance and improvements. (Soumik Sarkar, Lennart Augustsson)
  ([#1147](https://github.com/haskell/containers/pull/1147),
  [#1173](https://github.com/haskell/containers/pull/1173),
  [#1177](https://github.com/haskell/containers/pull/1177),
  [#1183](https://github.com/haskell/containers/pull/1183),
  [#1180](https://github.com/haskell/containers/pull/1180),
  [#1196](https://github.com/haskell/containers/pull/1196),
  [#1207](https://github.com/haskell/containers/pull/1207),
  [#1224](https://github.com/haskell/containers/pull/1224),
  [#1236](https://github.com/haskell/containers/pull/1236),
  [#1249](https://github.com/haskell/containers/pull/1249))

* Miscellaneous internal improvements. (Soumik Sarkar, Simon Hengel, konsumlamm)
  ([#1126](https://github.com/haskell/containers/pull/1126),
  [#1167](https://github.com/haskell/containers/pull/1167),
  [#1175](https://github.com/haskell/containers/pull/1175),
  [#1211](https://github.com/haskell/containers/pull/1211),
  [#1210](https://github.com/haskell/containers/pull/1210),
  [#1212](https://github.com/haskell/containers/pull/1212),
  [#1213](https://github.com/haskell/containers/pull/1213),
  [#1217](https://github.com/haskell/containers/pull/1217),
  [#1223](https://github.com/haskell/containers/pull/1223),
  [#1246](https://github.com/haskell/containers/pull/1246),
  [#970](https://github.com/haskell/containers/pull/970))

* Additional exports from `Data.Set.Internal`. (Frank Staals)
  ([#1178](https://github.com/haskell/containers/pull/1178))

* Test and benchmark improvements. (Soumik Sarkar, Alexandre Esteves)
  ([#1181](https://github.com/haskell/containers/pull/1181),
  [#1182](https://github.com/haskell/containers/pull/1182),
  [#1188](https://github.com/haskell/containers/pull/1188),
  [#1191](https://github.com/haskell/containers/pull/1191),
  [#1198](https://github.com/haskell/containers/pull/1198),
  [#1197](https://github.com/haskell/containers/pull/1197),
  [#1203](https://github.com/haskell/containers/pull/1203),
  [#1254](https://github.com/haskell/containers/pull/1254),
  [#1255](https://github.com/haskell/containers/pull/1255))

* Use template-haskell-lift for GHC>=9.14 (Teo Camarasu)
  ([#1162](https://github.com/haskell/containers/pull/1162))

* Drop redundant Applicative constraints. (Soumik Sarkar)
  ([#1193](https://github.com/haskell/containers/pull/1193))

* Drop symlinks to make development easier on Windows. (AndreasPK)
  ([#886](https://github.com/haskell/containers/pull/886))

* Expose unfoldings of some functions to make it possible to force-inline them.
  (Soumik Sarkar)
  ([#1252](https://github.com/haskell/containers/pull/1252))

## 0.8  *March 2025*

### Breaking changes

* `Data.IntMap.Lazy.split`, `Data.IntMap.Strict.split`,
  `Data.IntMap.Lazy.splitLookup`, `Data.IntMap.Strict.splitLookup` and
  `Data.IntSet.splitMember` are now strict in the key. Previously, the key was
  ignored for an empty map or set. (Soumik Sarkar)
  ([#982](https://github.com/haskell/containers/pull/982),
  [#983](https://github.com/haskell/containers/pull/983))

* These functions have been updated to match the strictness of their
  `fromList` counterparts:

  * `Data.Map.Strict`: `fromAscList`, `fromAscListWith`, `fromAscListWithKey`
    `fromDescList`, `fromDescListWith`, `fromDescListWithKey`
  * `Data.IntMap.Strict`: `fromAscList`, `fromAscListWith`, `fromAscListWithKey`

  Previously they were lazier and did not force the first value in runs of at
  least 2 entries with equal keys. (Soumik Sarkar)
  ([#1023](https://github.com/haskell/containers/pull/1023))

* `Data.Set.fold` and `Data.IntSet.fold` are deprecated. One should instead use
  `Data.Set.foldr` and `Data.IntSet.foldr`. (Soumik Sarkar)
  ([#1049](https://github.com/haskell/containers/pull/1049))

* For `Data.IntMap.{Lazy,Strict}`, `updateMin`, `updateMax`, `updateMinWithKey`,
  `updateMaxWithKey` now return an empty map for an input empty map instead of
  calling `error`. This matches the behavior of `Data.Map`. (Kushagra Gupta)
  ([#1065](https://github.com/haskell/containers/pull/1065))

* `foldl'` and `foldr'` for `Seq` are now strict in the initial value. This
  matches the behavior of the default implementations and of other structures in
  the library. (Soumik Sarkar)
  ([#1077](https://github.com/haskell/containers/pull/1077))

* Some long deprecated functions, whose definitions currently cause type errors,
  have been removed. (Soumik Sarkar)
  ([#1046](https://github.com/haskell/containers/pull/1046))

### Bug fixes

* Make the package compile with [MicroHs](https://github.com/augustss/MicroHs).
  (Lennart Augustsson)
  ([#1043](https://github.com/haskell/containers/pull/1043),
  [#1081](https://github.com/haskell/containers/pull/1081))

* Fix a strictness bug in `Data.Map.Strict.fromDistinctAscList` and
  `Data.Map.Strict.fromDistinctDescList` where all values were not forced to
  WHNF. This bug affects versions 0.6.8 and 0.7. (Neil Mayhew)
  ([#996](https://github.com/haskell/containers/pull/996))

* Fix a bug in `Data.IntMap`'s `isProperSubmapOfBy` where it could incorrectly
  return `False`. (Soumik Sarkar)
  ([#1008](https://github.com/haskell/containers/pull/1008))

* Make `Data.Map.Merge.{Lazy,Strict}.filterAMissing` sequence effects in the
  correct order. (j6carey)
  ([#1005](https://github.com/haskell/containers/pull/1005))

* `Data.Map.Strict.mergeWithKey` now forces the result of the combining function
  to WHNF. (Soumik Sarkar)
  ([#1024](https://github.com/haskell/containers/pull/1024))

* Fix an issue where `Data.Map.mergeWithKey`, `Data.Map.Strict.mergeWithKey`,
  `Data.IntMap.mergeWithKey`, `Data.IntMap.Strict.mergeWithKey` could call the
  provided `only2` function with empty maps, contrary to documentation.
  (Soumik Sarkar) ([#1025](https://github.com/haskell/containers/pull/1025))

### Additions

* Add `Data.Graph.flattenSCC1`. (Andreas Abel)
  ([#987](https://github.com/haskell/containers/pull/987))

* Add `symmetricDifference` for `Set`, `Map`, `IntSet`, `IntMap`.
  (Soumik Sarkar) ([#1009](https://github.com/haskell/containers/pull/1009))

* Add `lookupMin` and `lookupMax` for `Data.IntSet`. (Soumik Sarkar)
  ([#976](https://github.com/haskell/containers/pull/976))

* Add `Intersection` and `intersections` for `Data.Set` and `Data.IntSet`.
  (Reed Mullanix, Soumik Sarkar)
  ([#756](https://github.com/haskell/containers/pull/756),
  [#1040](https://github.com/haskell/containers/pull/1040),
  [#1052](https://github.com/haskell/containers/pull/1052),
  [#1080](https://github.com/haskell/containers/pull/1080))

* Add `foldMap` for `Data.IntSet`. (Soumik Sarkar)
  ([#1048](https://github.com/haskell/containers/pull/1048))

* Add `filterKeys` for `Data.Map` and `Data.IntMap`. (flip111)
  ([#972](https://github.com/haskell/containers/pull/972))

* `NFData1`, `NFData2` instances for `SCC`, `IntMap`, `Map`, `Sequence`, `Set`,
  `Tree` and relevant internal dependencies (David Beacham)
  ([#992](https://github.com/haskell/containers/pull/992))

* Add `leaves`, `edges`, `pathsToRoot`, `pathsFromRoot`, `PostOrder` to
  `Data.Tree`. (Soumik Sarkar)
  ([#1109](https://github.com/haskell/containers/pull/1109))

### Performance improvements

* The internal representations of `IntMap` and `IntSet` have been changed
  to be a little more memory efficient. Consequently, many functions on
  `IntMap`s and `IntSet`s are a little faster now. (Soumik Sarkar)
  ([#995](https://github.com/haskell/containers/pull/995),
  [#998](https://github.com/haskell/containers/pull/998))

* Improved performance for `Data.Map`'s `minView`, `maxView`, `difference`.
  (Soumik Sarkar) ([#1001](https://github.com/haskell/containers/pull/1001))

* For `Data.Graph.SCC`, `Foldable.toList` and `Foldable1.toNonEmpty` now
  do not perform an unnecessary copy. (Soumik Sarkar)
  ([#1057](https://github.com/haskell/containers/pull/1057))

* Improved performance for `Data.Intset`'s `foldr`, `foldl'`, `foldl`, `foldr'`.
  (Soumik Sarkar) ([#1079](https://github.com/haskell/containers/pull/1079))

* Improved performance for `Data.Set` and `Data.Map`'s `fromAscList*` and
  `fromDescList*` functions. (Soumik Sarkar)
  ([#1083](https://github.com/haskell/containers/pull/1083))

* Improved performance for `Data.Set`'s `fromList`, `map` and `Data.Map`'s
  `fromList`, `fromListWith`, `fromListWithKey`, `mapKeys`, `mapKeysWith`.
  (Soumik Sarkar) ([#1042](https://github.com/haskell/containers/pull/1042))

* Improved performance for many `Set` and `Map` modification operations,
  including `insert` and `delete`, by inlining part of the balancing
  routine. (Soumik Sarkar)
  ([#1056](https://github.com/haskell/containers/pull/1056))

* Improved performance for `Eq` and `Ord` instances of `Set`, `Map`, `IntSet`,
  `IntMap`, `Seq`. (Soumik Sarkar)
  ([#1028](https://github.com/haskell/containers/pull/1028),
  [#1017](https://github.com/haskell/containers/pull/1017),
  [#1035](https://github.com/haskell/containers/pull/1035),
  [#1086](https://github.com/haskell/containers/pull/1086),
  [#1112](https://github.com/haskell/containers/pull/1112))

### Documentation

* Add and improve documentation (Bodigrim, konsumlamm, Toni Dietze, alexfmpe,
  Soumik Sarkar, Jonathan Knowles, Xavier Góngora, Xia Li-yao, eyelash)
  ([#957](https://github.com/haskell/containers/pull/957),
  [#1006](https://github.com/haskell/containers/pull/1006),
  [#877](https://github.com/haskell/containers/pull/877),
  [#960](https://github.com/haskell/containers/pull/960),
  [#1033](https://github.com/haskell/containers/pull/1033),
  [#1041](https://github.com/haskell/containers/pull/1041),
  [#1039](https://github.com/haskell/containers/pull/1039),
  [#1050](https://github.com/haskell/containers/pull/1050),
  [#1088](https://github.com/haskell/containers/pull/1088),
  [#1087](https://github.com/haskell/containers/pull/1087),
  [#1098](https://github.com/haskell/containers/pull/1098),
  [#1106](https://github.com/haskell/containers/pull/1106),
  [#1104](https://github.com/haskell/containers/pull/1104),
  [#1105](https://github.com/haskell/containers/pull/1105),
  [#1111](https://github.com/haskell/containers/pull/1111),
  [#1110](https://github.com/haskell/containers/pull/1110),
  [#1114](https://github.com/haskell/containers/pull/1114),
  [#1115](https://github.com/haskell/containers/pull/1115))

### Miscellaneous/internal

* Internal modules `Utils.Containers.Internal.BitUtil`,
  `Utils.Containers.Internal.BitQueue`, `Utils.Containers.Internal.StrictPair`
  are no longer exposed. (Soumik Sarkar)
  ([#1101](https://github.com/haskell/containers/pull/1101))

* Test and CI maintenance. (Andreas Abel, Soumik Sarkar)
  ([#986](https://github.com/haskell/containers/pull/986),
  [#1015](https://github.com/haskell/containers/pull/1015),
  [#1030](https://github.com/haskell/containers/pull/1030),
  [#1055](https://github.com/haskell/containers/pull/1055),
  [#1067](https://github.com/haskell/containers/pull/1067))

* Internal cleanups and improvements. (Soumik Sarkar, alexfmpe)
  ([#1000](https://github.com/haskell/containers/pull/1000),
  [#959](https://github.com/haskell/containers/pull/959),
  [#1020](https://github.com/haskell/containers/pull/1020),
  [#1029](https://github.com/haskell/containers/pull/1029),
  [#1031](https://github.com/haskell/containers/pull/1031),
  [#1037](https://github.com/haskell/containers/pull/1037),
  [#1058](https://github.com/haskell/containers/pull/1058),
  [#1076](https://github.com/haskell/containers/pull/1076),
  [#1084](https://github.com/haskell/containers/pull/1084),
  [#1085](https://github.com/haskell/containers/pull/1085),
  [#1093](https://github.com/haskell/containers/pull/1093),
  [#1094](https://github.com/haskell/containers/pull/1094),
  [#1095](https://github.com/haskell/containers/pull/1095),
  [#1097](https://github.com/haskell/containers/pull/1097),
  [#1103](https://github.com/haskell/containers/pull/1103),
  [#1117](https://github.com/haskell/containers/pull/1117))

* Add new tests and benchmarks (Soumik Sarkar)
  ([#962](https://github.com/haskell/containers/pull/962),
  [#1021](https://github.com/haskell/containers/pull/1021),
  [#1063](https://github.com/haskell/containers/pull/1063),
  [#1068](https://github.com/haskell/containers/pull/1068),
  [#1071](https://github.com/haskell/containers/pull/1071),
  [#1075](https://github.com/haskell/containers/pull/1075),
  [#1082](https://github.com/haskell/containers/pull/1082))

* Fix the Read the Docs tutorial (Soumik Sarkar)
  ([#1091](https://github.com/haskell/containers/pull/1091),
  [#1099](https://github.com/haskell/containers/pull/1099))

