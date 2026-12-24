import os, json

base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cases')
os.makedirs(base, exist_ok=True)
cases = {}


def add(name, tpl, data=None):
    cases[name] = (tpl, data)


add('01_text', "Hello, plain text template.\nSecond line with { braces } and % percents.\n")
add('02_var', "Hello {{ name }}! You have {{ count }} messages.\n", {"name": "World", "count": 3})
add('03_comment', "A{# this is a comment #}B{# another\nmultiline #}C\n")
add('04_ws_var', "Hello   {{- name -}}   !\n", {"name": "World"})
add('05_ws_stmt', "start\n{%- for x in xs -%}\n  [{{ x }}]\n{%- endfor -%}\nend\n", {"xs": [1, 2, 3]})
add('06_if', "{% if n > 10 %}big{% elif n > 5 %}medium{% elif n > 0 %}small{% else %}zero or less{% endif %}\n", {"n": 7})
add('07_if_nested', "{% if a %}{% if b %}both{% else %}only a{% endif %}{% else %}{% if b %}only b{% else %}neither{% endif %}{% endif %}\n", {"a": True, "b": False})
add('08_for', "{% for x in xs %}{{ loop.index }}:{{ loop.index0 }}:{{ x }}:{{ loop.first }}:{{ loop.last }}:{{ loop.length }}:{{ loop.revindex }}:{{ loop.revindex0 }}\n{% endfor %}", {"xs": ["a", "b", "c"]})
add('09_for_else', "{% for x in xs %}[{{ x }}]{% else %}empty!{% endfor %}\n", {"xs": []})
add('10_for_dict', "{% for k in d %}{{ k }}={{ d[k] }};{% endfor %}\n", {"d": {"b": 2, "a": 1, "c": 3}})
add('11_for_str', "{% for c in word %}({{ c }}){% endfor %}\n", {"word": "héllo"})
add('12_for_nested', "{% for row in rows %}{% for cell in row %}{{ loop.depth }}.{{ loop.index }}:{{ cell }} {% endfor %}| {% endfor %}\n", {"rows": [[1, 2], [3, 4, 5]]})
add('13_set', "{% set greeting = 'Hello' %}{% set target = name | upper %}{{ greeting }}, {{ target }}!\n", {"name": "ada"})
add('14_set_loop', "{% set x = 'outer' %}{% for i in [1, 2] %}{% set x = 'inner' %}{{ x }}{% endfor %}-{{ x }}\n")
add('15_include', "before {% include '_partial.html' %} after\n", {"who": "Ada"})
add('_partial', "partial({{ who | upper }})")
add('16_extends', "{% extends '_layout.html' %}{% block title %}Child Title{% endblock %}{% block content %}Child content for {{ page }}{% endblock %}\n", {"page": "home"})
add('_layout', "{% extends '_root.html' %}{% block title %}Layout Title{% endblock %}{% block content %}layout content{% endblock %}")
add('_root', "<html><head><title>{% block title %}Root{% endblock %}</title></head><body>{% block content %}root body{% endblock %}</body></html>\n")
add('17_raw', "{% raw %}{{ not_a_var }} {% if x %} {# comment #}{% endraw %}\n")
add('18_autoescape', "{{ html }}|{{ html | safe }}|{{ html | escape }}|{{ '<b>' }}|{{ 5 }}\n", {"html": "<b>bold & 'quoted'</b>"})
add('19_autoescape_block', "{{ html }}|{% autoescape false %}{{ html }}{% endautoescape %}|{{ html }}\n", {"html": "<i>x</i>"})
add('20_literals', "{{ 'single' }} {{ \"double\" }} {{ 42 }} {{ 3.5 }} {{ true }} {{ false }} {{ none }} {{ [1, 2, 3] }} {{ {'a': 1, 'b': 'two'} }}\n")
add('21_arith', "{{ 1 + 2 }} {{ 7 - 10 }} {{ 3 * 4 }} {{ 7 / 2 }} {{ 7 // 2 }} {{ -7 // 2 }} {{ 7 % 3 }} {{ -7 % 3 }} {{ 2 ** 10 }} {{ 1.5 + 2 }} {{ 2 * 3.5 }} {{ 10 / 4 }}\n")
add('22_logic', "{{ 1 < 2 }} {{ 2 <= 2 }} {{ 3 > 4 }} {{ 4 >= 4 }} {{ 1 == 1.0 }} {{ 'a' != 'b' }} {{ true and false }} {{ true or false }} {{ not true }} {{ 1 < 2 < 3 }} {{ 1 < 3 < 2 }}\n")
add('23_in', "{{ 2 in [1, 2, 3] }} {{ 5 in [1, 2, 3] }} {{ 'ell' in 'hello' }} {{ 'a' in d }} {{ 'z' in d }} {{ 2 not in [1, 2] }} {{ 'x' not in 'abc' }}\n", {"d": {"a": 1}})
add('24_tests', "{{ x is defined }} {{ y is defined }} {{ y is undefined }} {{ n is none }} {{ n is defined }} {{ 5 is number }} {{ 'a' is number }} {{ 'a' is string }} {{ 5 is string }} {{ [1] is iterable }} {{ 5 is iterable }} {{ true is boolean }} {{ 5 is integer }} {{ true is integer }} {{ 5.0 is float }} {{ d is mapping }} {{ [1] is sequence }} {{ 4 is even }} {{ 3 is odd }} {{ 9 is divisibleby(3) }} {{ 'abc' is lower }} {{ 'ABC' is upper }} {{ 5 is eq(5) }} {{ 5 is ne(6) }} {{ 3 is lt(5) }} {{ 5 is ge(5) }} {{ 2 is in([1, 2]) }} {{ true is true }} {{ false is false }}\n", {"x": 1, "n": None, "d": {}})
add('25_filters_str', "{{ 'hello world' | upper }}|{{ 'Hello World' | lower }}|{{ \"they're bill's friends\" | title }}|{{ 'hELLO wORLD' | capitalize }}|{{ '  padded  ' | trim }}|{{ 'xxhixx' | trim('x') }}\n")
add('26_filters_misc', "{{ [1, 2, 3] | length }}|{{ 'hello' | length }}|{{ d | length }}|{{ ['a', 'b', 'c'] | join(', ') }}|{{ [1, 2, 3] | join('|') }}|{{ missing | default('fallback') }}|{{ '' | default('empty', true) }}|{{ 'a-b-a' | replace('a', 'X') }}|{{ 'aaaa' | replace('a', 'b', 2) }}\n", {"d": {"a": 1, "b": 2}})
add('27_filters_num', "{{ '42' | int }}|{{ '3.9' | int }}|{{ 'abc' | int }}|{{ 'abc' | int(7) }}|{{ 'ff' | int(0, 16) }}|{{ '3.5' | float }}|{{ 'x' | float }}|{{ 5 | string }}|{{ -5 | abs }}|{{ -2.5 | abs }}|{{ 2.6 | round }}|{{ 2.1234 | round(2) }}|{{ 42.55 | round(1, 'floor') }}|{{ 42.01 | round(1, 'ceil') }}\n")
add('28_filters_seq', "{{ [3, 1, 2] | first }}|{{ [3, 1, 2] | last }}|{{ 'abc' | first }}|{{ 'abc' | last }}|{{ 'abc' | reverse }}|{{ [1, 2, 3] | reverse | list }}|{{ ['b', 'A', 'c'] | sort | join(',') }}|{{ ['b', 'A', 'c'] | sort(case_sensitive=true) | join(',') }}|{{ [3, 1, 2] | sort(reverse=true) | join(',') }}|{{ ['a', 'b', 'a', 'c', 'B'] | unique | join(',') }}|{{ [3, 1, 2] | min }}|{{ [3, 1, 2] | max }}|{{ 'abc' | list | join('-') }}\n")
add('29_filters_json', "{{ d | tojson }}|{{ [1, 'a', true, none] | tojson }}|{{ 'a b/c?d=e&f' | urlencode }}|{{ d | urlencode }}\n", {"d": {"b": 2, "a": "<x>"}})
add('30_filters_text', "{{ 'a\\nb\\nc' | indent }}|{{ 'a\\nb\\nc' | indent(2, true) }}|{{ 'a\\n\\nb' | indent(2, false, true) }}|{{ 'foo bar baz qux' | truncate(9) }}|{{ 'foo bar baz qux' | truncate(9, true) }}|{{ 'foo bar baz qux' | truncate(11) }}|{{ 'foo bar baz qux' | truncate(11, false, '...', 0) }}|{{ 'one two  three' | wordcount }}\n")
add('31_filters_batch', "{{ [1, 2, 3, 4, 5] | batch(2) | list }}|{{ [1, 2, 3, 4, 5] | batch(2, 0) | list }}|{{ [1, 2, 3, 4, 5] | slice(3) | list }}|{{ [1, 2, 3, 4, 5] | slice(3, 'x') | list }}\n")
add('32_filters_func', "{{ ['a', 'b'] | map('upper') | join(',') }}|{{ users | map(attribute='name') | join(',') }}|{{ [1, 2, 3, 4] | select('odd') | list }}|{{ [1, 2, 3, 4] | reject('odd') | list }}|{{ [0, 1, '', 'x'] | select | list }}|{% for k, v in d | items %}{{ k }}={{ v }};{% endfor %}|{{ d.keys() | list }}|{{ d.values() | list }}\n", {"users": [{"name": "Ada"}, {"name": "Bob"}], "d": {"a": 1, "b": 2}})
add('33_range', "{{ range(5) | list }}|{{ range(1, 5) | list }}|{{ range(0, 10, 2) | list }}|{{ range(5, 0, -2) | list }}|{% for i in range(3) %}{{ i }}{% endfor %}\n")
add('34_index', "{{ xs[0] }}|{{ xs[-1] }}|{{ xs[1] }}|{{ d['a'] }}|{{ d.b }}|{{ user.name }}|{{ user['name'] }}|{{ user.missing }}|{{ xs[99] }}|{{ 'hello'[1] }}|{{ 'hello'[-1] }}\n", {"xs": [10, 20, 30], "d": {"a": 1, "b": 2}, "user": {"name": "Ada"}})
add('35_default', "{{ missing | default('d') }}|{{ missing | d('d2') }}|{{ none | default('n') }}|{{ '' | default('e', true) }}|{{ 0 | default('z', true) }}|{{ false | default('f', true) }}|{{ 'x' | default('y') }}\n")
add('36_concat', "{{ 'a' ~ 'b' }}|{{ 1 ~ 2 }}|{{ 'x=' ~ 3.5 }}|{{ 'n=' ~ none }}|{{ 'b=' ~ true }}|{{ 'l=' ~ [1, 2] }}\n")
add('37_cond', "{{ 'yes' if flag else 'no' }}|{{ 'yes' if not flag else 'no' }}|{{ (a if a else b) }}\n", {"flag": True, "a": 0, "b": 5})
add('38_precedence', "{{ 1 + 2 * 3 }}|{{ (1 + 2) * 3 }}|{{ not false and true }}|{{ not (false and true) }}|{{ 'a' ~ (1 + 2) }}|{{ 1 ~ 2 ~ 3 }}|{{ 10 - 2 - 3 }}|{{ 2 * 3 % 4 }}|{{ -5 | abs }}|{{ -2 * 3 }}\n")
add('39_unicode', "héllo wörld — {{ 'héllo' | length }} {{ 'héllo' | upper }} {{ 'ÜBER' | lower }} {{ '日本語' | length }}\n")
add('40_table', "<table>\n{% for row in rows %}<tr><td>{{ loop.index }}</td><td>{{ row.name }}</td><td>{{ row.email }}</td><td>{{ row.score | round(1) }}</td><td>{{ row.note }}</td></tr>\n{% endfor %}</table>\n", {"rows": [{"name": "Ada Lovelace", "email": "ada@example.com", "score": 98.76, "note": "<top> & \"best\""}, {"name": "Bob & Co", "email": "bob@example.com", "score": 87.5, "note": "ok"}]})
add('41_ws_comment', "A  {#- c -#}  B\n")
add('42_for_items', "{% for k, v in d | items %}{{ k }}={{ v }};{% endfor %}\n", {"d": {"x": 1, "y": 2}})
add('43_set_filter', "{% set x = name | upper %}{{ x }}|{% set y = [1, 2, 3] | sum %}{{ y }}\n", {"name": "ada"})
add('44_methods', "{% for k, v in d.items() %}{{ k }}={{ v }};{% endfor %}|{{ 'abc'.upper() }}|{{ '  x '.strip() }}|{{ 'a,b,c'.split(',') | join('-') }}|{{ d.get('a') }}|{{ d.get('z', 'none') }}\n", {"d": {"a": 1, "b": 2}})
add('45_undefined', "{{ missing }}|{{ missing is defined }}|{{ missing | default('d') }}|{{ d.missing }}|{{ d.missing is defined }}\n", {"d": {"a": 1}})
add('46_nested_attr', "{{ user.address.city }}|{{ user.address.zip }}|{{ users[1].name }}\n", {"user": {"address": {"city": "Paris", "zip": "75001"}}, "users": [{"name": "A"}, {"name": "B"}]})
add('47_trim_blocks', "{% for x in xs %}\n{{ x }}\n{% endfor %}\n", {"xs": [1, 2]})
add('48_escape_filter', "{{ '<b>' | escape }}|{{ '<b>' | e }}|{{ '<b>' | safe }}|{{ '<b>' | escape | escape }}\n")
add('49_big_expr', "{{ (items | select('even') | map('string') | join('-')) if items else 'none' }}|{{ items | length > 2 and items[0] is number }}\n", {"items": [1, 2, 3, 4]})
add('50_loop_scoping', "{% for x in xs %}{{ x }}{% if loop.last %}!{% endif %}{% endfor %}|{{ x is defined }}\n", {"xs": ["a", "b"]})

auto = {'18_autoescape', '19_autoescape_block', '40_table'}
for name, (tpl, data) in cases.items():
    if name.startswith('_'):
        ext = '.html'
    else:
        ext = '.auto.j2' if name in auto else '.j2'
    with open(os.path.join(base, name + ext), 'w', encoding='utf-8', newline='\n') as f:
        f.write(tpl)
    if data is not None:
        with open(os.path.join(base, name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
print("wrote", len(cases), "templates")
