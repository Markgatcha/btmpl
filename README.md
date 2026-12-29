# btmpl

[![BloodPkg](https://bloodpkg.org/badge/markgatcha/btmpl.svg)](https://bloodpkg.org/pkg/markgatcha/btmpl/)

A Jinja2-compatible template engine written in [Blood](https://github.com/blood-lang/blood). Library, CLI, compatibility suite and benchmarks.

- **Compatible** — renders the 50-case compatibility suite byte-for-byte identically to Python Jinja2 3.1.6 (50/50), and matches Jinja2 byte-for-byte on both benchmark workloads.
- **Fast** — 130–150 MB/s of rendered output, 8–9× faster than Python Jinja2 and on par with (or faster than) Rust minijinja on the included benchmarks.
- **Small** — a single ~625 KB native binary with no runtime dependencies beyond the Blood standard library.
- **Practical** — expressions, control flow, template inheritance, includes, filters, tests, autoescaping, whitespace control and JSON data loading.

## Quick start

Requires the Blood 0.0.22 toolchain (`blood` on `PATH`).

```sh
blood build btmpl.main --release --lto full -o btmpl.exe
./btmpl.exe --help
```

Render a template with a JSON data file:

```sh
$ cat list.html
<h1>{{ title }}</h1>
<ul>
{% for item in items %}<li>{{ loop.index }}. {{ item }}</li>
{% endfor %}</ul>

$ cat data.json
{"title": "Todo", "items": ["write lexer", "write parser", "ship it"]}

$ btmpl render list.html data.json
<h1>Todo</h1>
<ul>
<li>1. write lexer</li>
<li>2. write parser</li>
<li>3. ship it</li>
</ul>
```

Data can also come from stdin (`btmpl render list.html -`), and `--autoescape` / `-e` enables HTML escaping:

```sh
$ echo '{"title": "<b>Hi</b>", "items": []}' | btmpl render list.html - --autoescape
<h1>&lt;b&gt;Hi&lt;/b&gt;</h1>
<ul>
</ul>
```

## CLI

```
btmpl render <template> [data.json|-] [--autoescape|-e] [--root DIR]
btmpl check <template>
btmpl --version
btmpl --help
```

- `render` parses the template, loads JSON data (from a file, or stdin when the path is `-` or omitted) and writes the rendered output to stdout. `--autoescape` escapes `{{ ... }}` output as HTML.
- `--root DIR` resolves the template name, `{% include %}` and `{% extends %}` relative to `DIR` (the default is the template file's own folder). Use it to render a page inside a site whose layouts live at the site root:

  ```sh
  btmpl render pages/blog-01.html data.json --root bench/templates/site --autoescape
  ```
- `check` parses a template and reports syntax errors as `template:line:col: message`.
- Exit codes: `0` success, `1` template/data/runtime error, `2` usage error.

## Library

Add the package to a Blood project:

```sh
blood pkg add github:Markgatcha/btmpl@v0.1.0 --caps Fs,Stdio,Env,Clock
```

Blood grants external packages no capabilities by default. The library itself only needs `.Fs`; the package also ships the CLI and benchmark drivers, which need `.Stdio`, `.Env` and `.Clock`, so the dependency is granted all four.

Then call the `btmpl` namespace directly (no import statement; functions that render need `std.sys.Fs`):

```blood
fn run() -> u8 needs { std.sys.Fs, std.sys.Stdio } {
    let ctx = btmpl.Context.from_json("{\"name\": \"World\", \"items\": [1, 2, 3]}") catch {
        btmpl.Error { message, .. } => { std.sys.Stdio.eprintln(message); return 1 },
    }
    let out = btmpl.render_str("Hello {{ name }}! {{ items | join(', ') }}", ctx) catch {
        btmpl.Error { message, .. } => { std.sys.Stdio.eprintln(message); return 1 },
    }
    std.sys.Stdio.write_out(out) catch { std.sys.IoError { .. } => return 1 }
    0
}

pub fn main() -> u8 {
    provide { std.sys.Host } {
        run()
    }
}
```

### Public API

| Item | Description |
| --- | --- |
| `parse(src) -> Template` | Parse a template string (named `<string>`). |
| `parse_named(name, src) -> Template` | Parse a template string with a name used in error messages. |
| `parse_file(path) -> Template` | Parse a template file; includes/extends resolve relative to its folder. |
| `Template.render(mut ctx) -> str` | Render the template. |
| `Template.render_html(ctx) -> str` | Render with HTML autoescaping enabled. |
| `render_str(src, ctx) -> str` | Parse and render a string. |
| `render_html(src, ctx) -> str` | Parse and render a string with autoescaping. |
| `render_file(path, ctx) -> str` | Render a file. |
| `render_file_html(path, ctx) -> str` | Render a file with autoescaping. |
| `Env.new()` / `Env.with_autoescape(bool)` / `Env.with_root(root)` | Template environment: a root folder for template names plus a parsed-template cache shared across renders. |
| `Env.get_template(mut env, name) -> Template` | Load a template through the cache, preloading its layouts and includes. |
| `Env.render_file(mut env, name, mut ctx) -> str` | Render a template file through the cache. |
| `Env.render_str(mut env, src, mut ctx) -> str` | Render a string through the cache. |
| `Context.new()` / `Context.from_map(Map<str, Value>)` / `Context.from_json(str)` | Build a render context. `Context.set_var(name, value)` adds a variable; `Context.enable_autoescape()` turns on HTML escaping. |
| `Value` | `None`, `Undefined`, `Bool`, `Int`, `Float`, `Str`, `Safe`, `List`, `Map`, `Loop`. |
| `Error { message, template, line, col }` | Parse/render error with `.format()` (`template:line:col: message`). |

All parse/render functions fail with `Error`; file-based ones also need `std.sys.Fs`.

`Env` is the recommended entry point when rendering the same files more than once: templates, layouts and includes are parsed once and reused, and `{% include %}` / `{% extends %}` paths resolve relative to `Env.root`.

## Compatibility

`compat/run.py` renders every case in `compat/cases/` with Python Jinja2 3.1.6 and with btmpl and compares the output byte-for-byte:

```
$ python compat/run.py
compat: 50/50 passed (100.0%)
```

The suite covers:

- **Syntax** — `{{ ... }}` expressions, `{% ... %}` statements, `{# ... #}` comments, whitespace control (`{%-`, `-%}`, `{{-`, `-}}`, `{#-`, `-#}`), `{% raw %}`, newline handling after block tags.
- **Statements** — `if`/`elif`/`else`, `for`/`else` (lists, maps, strings, nested loops, `for k, v in ...` unpacking), `set name = expr`, `include`, `extends` + `block`/`endblock`, `autoescape`/`endautoescape`, `raw`.
- **Expressions** — literals (strings with escapes, numbers, booleans, `none`, lists, tuples, dicts), arithmetic (`+ - * / // % **`), string concatenation (`~`), comparisons and chaining, `and`/`or`/`not`, `in`/`not in`, `is`/`is not` tests, conditional expressions (`a if c else b`), attribute/index/slice access, function and method calls, filters with positional and keyword arguments.
- **Loop variable** — `loop.index`, `loop.index0`, `loop.first`, `loop.last`, `loop.length`, `loop.revindex`, `loop.revindex0`, `loop.depth`, `loop.depth0`.
- **Filters** — `abs`, `attr`, `batch`, `capitalize`, `count`, `d`, `default`, `dictsort`, `e`, `escape`, `first`, `float`, `forceescape`, `indent`, `int`, `items`, `join`, `keys`, `last`, `length`, `list`, `lower`, `map`, `max`, `min`, `reject`, `rejectattr`, `replace`, `reverse`, `round`, `safe`, `select`, `selectattr`, `slice`, `sort`, `string`, `sum`, `title`, `tojson`, `trim`, `truncate`, `unique`, `upper`, `urlencode`, `values`, `wordcount`.
- **Tests** — `boolean`, `defined`, `divisibleby`, `eq`/`equalto`/`==`, `escaped`, `even`, `false`, `float`, `ge`/`>=`, `greaterthan`/`gt`/`>`, `in`, `integer`, `iterable`, `le`/`<=`, `lessthan`/`lt`/`<`, `lower`, `mapping`, `ne`/`!=`, `none`, `number`, `odd`, `sameas`, `sequence`, `string`, `true`, `undefined`, `upper`.
- **Methods** — maps: `get`, `items`, `keys`, `values`; strings: `upper`, `lower`, `strip`, `lstrip`, `rstrip`, `title`, `capitalize`, `replace`, `split`, `startswith`, `endswith`, `find`, `count`, `join`; lists: `count`, `index`.
- **Builtins** — `range(...)`, `dict(...)`, `namespace(...)` (a plain map).
- **Autoescaping** — `{{ ... }}` output escapes `& < > " '` as `&amp; &lt; &gt; &#34; &#39;`; `|safe`, `|escape`, `|forceescape`, `{% autoescape %}` blocks and `{% raw %}` interact as in Jinja2.
- **Undefined** — undefined variables render as empty strings and are falsy; `|default` and `is defined` work as in Jinja2.
- **Unicode** — UTF-8 templates and data; `upper`/`lower`/`title`/`capitalize` handle Latin-1, Latin Extended-A, Greek and Cyrillic; `length` counts characters, not bytes.

### Differences from Jinja2

- **Trailing newline** — btmpl keeps a template's trailing newline; Jinja2 strips one by default. The compatibility harness sets `keep_trailing_newline=True` to compare like for like.
- **Include/extends resolution** — paths resolve relative to the render root (the entry template's folder, or `Env.root`), matching Jinja2's `FileSystemLoader`, not relative to the including file.
- **`keys` / `values` filters** — btmpl extensions; Jinja2 3.1 has no `keys` or `values` filters (use `| items` or `dict.keys()`).
- **`attr` filter** — btmpl's `attr` also indexes maps (`user | attr('name')` works on dicts); Jinja2's `attr` only looks up attributes.
- **`loop.depth`** — always 1 (recursive loops are not supported).
- **Not implemented** — `{% macro %}` / `{% call %}`, `{% filter %}` blocks, `{% with %}`, `{% do %}`, `{% import %}` / `{% from ... import %}`, `{% trans %}`, `{% break %}` / `{% continue %}`, block-form `{% set %}`, `{% block scoped %}`, `{% include ... ignore missing %}`, `super()`, `loop.cycle`, `loop.changed`, `loop.previtem` / `loop.nextitem`, recursive loops, `lipsum()`, `cycler` / `joiner`, and registering custom filters, tests or globals from Blood. Anything outside the lists above should be assumed unsupported until tested.

## Benchmarks

Three engines render the same two workloads from the same JSON data:

1. **table** — a 500-row HTML table (`bench/templates/table.html`, 13,177 bytes of output) with a `for` loop, conditionals, attribute lookups and autoescaping.
2. **site** — a 15-page static site (`bench/templates/site/`) with a shared base layout, two child layouts (`blog.html`, `docs.html`), nav/footer includes, blocks, filters and autoescaping; 25,861 bytes of output per pass.

Each engine renders in-process, reusing parsed templates (btmpl and minijinja use their environment/template caches; Jinja2 uses a `FileSystemLoader` environment with `autoescape=True` and `keep_trailing_newline=True`). `bench/run_all.py` runs each engine 5 times and reports the median.

Median of 5 runs (Windows 11 x86_64, Blood 0.0.22 `--release --lto full`, Rust 1.99 release, Python 3.14 + Jinja2 3.1.6; table 10,000 iterations, site 1,000 iterations):

| Engine | Workload | ns / render | ns / page | MB/s | bytes / render |
| --- | --- | ---: | ---: | ---: | ---: |
| **btmpl** | table | **98,791** | — | **133.4** | 13,177 |
| minijinja 2.24 | table | 99,492 | — | 132.9 | 13,218 |
| Jinja2 3.1.6 | table | 823,929 | — | 16.0 | 13,177 |
| **btmpl** | site | **173,047** | **11,536** | **149.4** | 25,861 |
| minijinja 2.24 | site | 260,359 | 17,357 | 100.3 | 26,116 |
| Jinja2 3.1.6 | site | 1,578,128 | 105,208 | 16.4 | 25,809 |

- btmpl is **8.3×** faster than Python Jinja2 on the table and **9.1×** faster on the site.
- btmpl is at parity with Rust minijinja on the table (1.01×) and **1.50×** faster on the site.
- btmpl's output matches Jinja2 byte-for-byte on both workloads (25,861 bytes per site pass). The Jinja2 driver reports 25,809 because Python's `len(str)` counts characters while the native drivers count UTF-8 bytes. minijinja's output is 255 bytes larger per site pass, reflecting escaping/whitespace differences in its renderer.

Raw medians, min and max are in [`bench/results.json`](bench/results.json).

### Reproducing

```sh
# btmpl benchmark binary
blood build btmpl.bench.main --release --lto full -o bench/btmpl_bench.exe

# minijinja benchmark binary
cargo build --release --manifest-path bench/minijinja_bench/Cargo.toml

# run all three engines (5 runs, medians)
python bench/run_all.py --runs 5 --table-iters 10000 --site-iters 1000 --json-out bench/results.json
```

`bench/make_data.py` regenerates `bench/data/table.json` and `bench/data/site.json`; `bench/bench.py` is the Python Jinja2 driver; `bench/minijinja_bench/` is the Rust minijinja driver.

## Project layout

```
btmpl/
  package.blood        package manifest (name, version, entry, toolchain)
  lib.blood            public API: Template, Env, Context, render helpers
  main.blood           CLI entry point
  lexer.blood          tokenizer ({{ }}, {% %}, {# #}, whitespace control, raw)
  parser.blood         AST parser for expressions and statements
  eval.blood           evaluator, scoping, loops, blocks/inheritance, builtins
  filters.blood        filters, tests, methods, HTML escaping, JSON encoding
  value.blood          Value type, truthiness, comparisons, formatting, JSON parsing
  error.blood          Error type and formatting
  btmpl_tests.blood    unit, property and fuzz tests (37 tests)
  compat/
    cases/             50 Jinja2 compatibility cases + JSON data + partials
    run.py             compares btmpl output with Python Jinja2 byte-for-byte
    make_cases.py      regenerates the case files
  bench/
    bench.blood        btmpl benchmark driver (standalone binary)
    bench.py           Python Jinja2 benchmark driver
    minijinja_bench/   Rust minijinja benchmark driver
    run_all.py         runs all engines, reports medians, writes results.json
    templates/         table.html and the 15-page site
    data/              table.json and site.json
    results.json       latest benchmark medians
  LICENSE              MIT
```

## Tests

```sh
blood test            # 37 unit, property and fuzz tests
python compat/run.py  # 50/50 Jinja2 compatibility cases
```

The Blood test suite includes property tests for the lexer/parser (arbitrary input never panics), JSON round-trips, filter behavior, autoescaping, inheritance, includes, the `Env` template cache, and a deterministic fuzz test over random templates.

## Building notes (Windows)

- Blood 0.0.22 needs LLVM on `PATH` (`C:\Program Files\LLVM\bin`) and the Blood `bin` folder.
- Native Windows binaries need Windows paths for file arguments; Git Bash `/tmp/...` paths are not understood by the binary.
- `blood build btmpl.main --release --lto full -o btmpl.exe` produces a ~625 KB standalone executable.
- `std.path.parent` does not handle backslash-separated paths in Blood 0.0.22, so btmpl uses its own `dir_of` helper.

## License

MIT © 2026 Mark Gatcha. See [LICENSE](LICENSE).
