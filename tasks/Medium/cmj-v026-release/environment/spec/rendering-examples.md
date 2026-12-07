# Examples taken from the new tests (input -> expected output), to pin down the exact output formats

## Footnotes: Markdown -> HTML (`assertRendering` uses the footnotes extension; `assertRenderingInline` additionally enables inline footnotes `^[...]` via `FootnotesExtension.builder().inlineFootnotes(true)`)

### assertRendering
```markdown
Test [^foo]

[^foo]: note

```
```html
<p>Test <sup class="footnote-ref"><a href="#fn-foo" id="fnref-foo" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-foo">
<p>note <a href="#fnref-foo" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
</ol>
</section>

```

### assertRendering
```markdown
Test [^bar]

[^BAR]: note

```
```html
<p>Test <sup class="footnote-ref"><a href="#fn-BAR" id="fnref-BAR" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-BAR">
<p>note <a href="#fnref-BAR" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
</ol>
</section>

```

### assertRendering
```markdown
First [^foo]

Then [^bar]

Then [^foo] again

[^bar]: b
[^foo]: f

```
```html
<p>First <sup class="footnote-ref"><a href="#fn-foo" id="fnref-foo" data-footnote-ref>1</a></sup></p>
<p>Then <sup class="footnote-ref"><a href="#fn-bar" id="fnref-bar" data-footnote-ref>2</a></sup></p>
<p>Then <sup class="footnote-ref"><a href="#fn-foo" id="fnref-foo-2" data-footnote-ref>1</a></sup> again</p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-foo">
<p>f <a href="#fnref-foo" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a> <a href="#fnref-foo-2" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1-2" aria-label="Back to reference 1-2"><sup class="footnote-ref">2</sup>↩</a></p>
</li>
<li id="fn-bar">
<p>b <a href="#fnref-bar" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="2" aria-label="Back to reference 2">↩</a></p>
</li>
</ol>
</section>

```

### assertRendering
```markdown
Test [^foo]

[^foo]: one
    
    two

```
```html
<p>Test <sup class="footnote-ref"><a href="#fn-foo" id="fnref-foo" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-foo">
<p>one</p>
<p>two <a href="#fnref-foo" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
</ol>
</section>

```

### assertRendering
```markdown
Test [^foo]

[^foo]:
    - one
    - two

```
```html
<p>Test <sup class="footnote-ref"><a href="#fn-foo" id="fnref-foo" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-foo">
<ul>
<li>one</li>
<li>two</li>
</ul>
<a href="#fnref-foo" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></li>
</ol>
</section>

```

### assertRendering
```markdown
[^foo1]

[^foo1]: one [^foo2]
[^foo2]: two

```
```html
<p><sup class="footnote-ref"><a href="#fn-foo1" id="fnref-foo1" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-foo1">
<p>one <sup class="footnote-ref"><a href="#fn-foo2" id="fnref-foo2" data-footnote-ref>2</a></sup> <a href="#fnref-foo1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
<li id="fn-foo2">
<p>two <a href="#fnref-foo2" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="2" aria-label="Back to reference 2">↩</a></p>
</li>
</ol>
</section>

```

### assertRendering
```markdown
[^foo]: foo [^bar]

[^foo]

[^bar]: bar

```
```html
<p><sup class="footnote-ref"><a href="#fn-foo" id="fnref-foo" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-foo">
<p>foo <sup class="footnote-ref"><a href="#fn-bar" id="fnref-bar" data-footnote-ref>2</a></sup> <a href="#fnref-foo" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
<li id="fn-bar">
<p>bar <a href="#fnref-bar" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="2" aria-label="Back to reference 2">↩</a></p>
</li>
</ol>
</section>

```

### assertRendering
```markdown
[^1]

[^4]: four
[^3]: three [^4]
[^2]: two [^4]
[^1]: one [^2][^3]

```
```html
<p><sup class="footnote-ref"><a href="#fn-1" id="fnref-1" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-1">
<p>one <sup class="footnote-ref"><a href="#fn-2" id="fnref-2" data-footnote-ref>2</a></sup><sup class="footnote-ref"><a href="#fn-3" id="fnref-3" data-footnote-ref>3</a></sup> <a href="#fnref-1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
<li id="fn-2">
<p>two <sup class="footnote-ref"><a href="#fn-4" id="fnref-4" data-footnote-ref>4</a></sup> <a href="#fnref-2" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="2" aria-label="Back to reference 2">↩</a></p>
</li>
<li id="fn-3">
<p>three <sup class="footnote-ref"><a href="#fn-4" id="fnref-4-2" data-footnote-ref>4</a></sup> <a href="#fnref-3" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="3" aria-label="Back to reference 3">↩</a></p>
</li>
<li id="fn-4">
<p>four <a href="#fnref-4" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="4" aria-label="Back to reference 4">↩</a> <a href="#fnref-4-2" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="4-2" aria-label="Back to reference 4-2"><sup class="footnote-ref">2</sup>↩</a></p>
</li>
</ol>
</section>

```

### assertRendering
```markdown
[^foo1]

[^foo1]: one [^foo2]
[^foo2]: two [^foo1]

```
```html
<p><sup class="footnote-ref"><a href="#fn-foo1" id="fnref-foo1" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-foo1">
<p>one <sup class="footnote-ref"><a href="#fn-foo2" id="fnref-foo2" data-footnote-ref>2</a></sup> <a href="#fnref-foo1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a> <a href="#fnref-foo1-2" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1-2" aria-label="Back to reference 1-2"><sup class="footnote-ref">2</sup>↩</a></p>
</li>
<li id="fn-foo2">
<p>two <sup class="footnote-ref"><a href="#fn-foo1" id="fnref-foo1-2" data-footnote-ref>1</a></sup> <a href="#fnref-foo2" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="2" aria-label="Back to reference 2">↩</a></p>
</li>
</ol>
</section>

```

### assertRendering
```markdown
[^foo]: foo[^bar]
[^bar]: bar

```
```html

```

### assertRendering
```markdown
[^1]

[^1]: one
[^foo]: foo[^bar]
[^bar]: bar

```
```html
<p><sup class="footnote-ref"><a href="#fn-1" id="fnref-1" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-1">
<p>one <a href="#fnref-1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
</ol>
</section>

```

### assertRenderingInline
```markdown
Test ^[inline *footnote*]
```
```html
<p>Test <sup class="footnote-ref"><a href="#fn1" id="fnref1" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn1">
<p>inline <em>footnote</em> <a href="#fnref1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
</ol>
</section>

```

### assertRenderingInline
```markdown
Test ^[inline ^[nested]]
```
```html
<p>Test <sup class="footnote-ref"><a href="#fn1" id="fnref1" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn1">
<p>inline <sup class="footnote-ref"><a href="#fn2" id="fnref2" data-footnote-ref>2</a></sup> <a href="#fnref1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
<li id="fn2">
<p>nested <a href="#fnref2" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="2" aria-label="Back to reference 2">↩</a></p>
</li>
</ol>
</section>

```

### assertRenderingInline
```markdown
Test ^[inline [^1]]

[^1]: normal
```
```html
<p>Test <sup class="footnote-ref"><a href="#fn1" id="fnref1" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn1">
<p>inline <sup class="footnote-ref"><a href="#fn-1" id="fnref-1" data-footnote-ref>2</a></sup> <a href="#fnref1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
<li id="fn-1">
<p>normal <a href="#fnref-1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="2" aria-label="Back to reference 2">↩</a></p>
</li>
</ol>
</section>

```

### assertRenderingInline
```markdown
Test [^1]

[^1]: Definition ^[inline]

```
```html
<p>Test <sup class="footnote-ref"><a href="#fn-1" id="fnref-1" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-1">
<p>Definition <sup class="footnote-ref"><a href="#fn2" id="fnref2" data-footnote-ref>2</a></sup> <a href="#fnref-1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
<li id="fn2">
<p>inline <a href="#fnref2" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="2" aria-label="Back to reference 2">↩</a></p>
</li>
</ol>
</section>

```

### assertRenderingInline
```markdown
Test [^1]

[^1]: Definition ^[inline ^[nested]] ^[foo]

```
```html
<p>Test <sup class="footnote-ref"><a href="#fn-1" id="fnref-1" data-footnote-ref>1</a></sup></p>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-1">
<p>Definition <sup class="footnote-ref"><a href="#fn2" id="fnref2" data-footnote-ref>2</a></sup> <sup class="footnote-ref"><a href="#fn3" id="fnref3" data-footnote-ref>3</a></sup> <a href="#fnref-1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
<li id="fn2">
<p>inline <sup class="footnote-ref"><a href="#fn4" id="fnref4" data-footnote-ref>4</a></sup> <a href="#fnref2" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="2" aria-label="Back to reference 2">↩</a></p>
</li>
<li id="fn3">
<p>foo <a href="#fnref3" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="3" aria-label="Back to reference 3">↩</a></p>
</li>
<li id="fn4">
<p>nested <a href="#fnref4" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="4" aria-label="Back to reference 4">↩</a></p>
</li>
</ol>
</section>

```

## Tables: Markdown -> text content (`TextContentRenderer`)

assertCompact = default line break rendering (`LineBreakRendering.COMPACT`), assertSeparate = `SEPARATE_BLOCKS`, assertStripped = `STRIP`

- assertCompact: `Abc|Def\n---|---` -> `Abc| Def`
- assertCompact: `|Abc\n---\n` -> `|Abc`
- assertCompact: `Abc\n|---\n` -> `Abc\n|---`
- assertCompact: `|Abc\n---\n|1` -> `|Abc\n|1`
- assertCompact: `Abc|Def\n---|---\n1|2` -> `Abc| Def\n1| 2`
- assertCompact: `Abc|Def|Ghi\n---|---\n1|2|3` -> `Abc|Def|Ghi\n---|---\n1|2|3`
- assertCompact: ` Abc  | Def \n --- | --- \n 1 | 2 ` -> `Abc| Def\n1| 2`
- assertCompact: `Abc|Def\n---|---\n    1|2` -> `Abc| Def\n1| 2`
- assertCompact: `|Abc|Def|\n|---|---|\n|1|2|` -> `Abc| Def\n1| 2`
- assertCompact: `*Abc*|Def\n---|---\n1|2` -> `Abc| Def\n1| 2`
- assertCompact: `Abc|Def\n---|---\n1\\|2|20` -> `Abc| Def\n1|2| 20`
- assertCompact: `Abc|Def\n:---|---\n1|2` -> `Abc| Def\n1| 2`
- assertCompact: `Abc|Def\n---:|---\n1|2` -> `Abc| Def\n1| 2`
- assertCompact: `Abc|Def\n:---:|---\n1|2` -> `Abc| Def\n1| 2`
- assertCompact: `Abc|Def\n---|:---:\n1|2` -> `Abc| Def\n1| 2`
- assertCompact: `Abc|Def\n :--- |---\n1|2` -> `Abc| Def\n1| 2`
- assertCompact: `Abc|Def\n: ---|---` -> `Abc|Def\n: ---|---`
- assertCompact: `Abc|Def\n--- :|---` -> `Abc|Def\n--- :|---`
- assertCompact: `Abc|Def\n---|: ---` -> `Abc|Def\n---|: ---`
- assertCompact: `Abc|Def\n---|--- :` -> `Abc|Def\n---|--- :`
- assertCompact: `Abc|Def\n---|---\n1|2|3` -> `Abc| Def\n1| 2`
- assertCompact: `Abc|Def|Ghi\n---|---|---\n1|2` -> `Abc| Def| Ghi\n1| 2| `
- assertCompact: `> Abc|Def\n> ---|---\n> 1|2` -> `«Abc| Def\n1| 2»`
- assertCompact: `Abc|Def\n---|---\n1|2\nlazy` -> `Abc| Def\n1| 2\nlazy| `