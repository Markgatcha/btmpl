#!/usr/bin/env python3
"""Generate the benchmark templates and data (deterministic, no network)."""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, "templates")
DATA = os.path.join(HERE, "data")
os.makedirs(os.path.join(TPL, "site", "partials"), exist_ok=True)
os.makedirs(os.path.join(TPL, "site", "layouts"), exist_ok=True)
os.makedirs(os.path.join(TPL, "site", "pages"), exist_ok=True)
os.makedirs(DATA, exist_ok=True)


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------------------------------------------------------------- table workload
TABLE_TPL = """<table class="report">
<thead><tr><th>#</th><th>Name</th><th>Email</th><th>Score</th><th>Active</th><th>Note</th></tr></thead>
<tbody>
{% for row in rows %}<tr class="{% if row.active %}on{% else %}off{% endif %}"><td>{{ loop.index }}</td><td>{{ row.name }}</td><td>{{ row.email }}</td><td>{{ row.score }}</td><td>{{ "yes" if row.active else "no" }}</td><td>{{ row.note }}</td></tr>
{% endfor %}</tbody>
</table>
"""
write(os.path.join(TPL, "table.html"), TABLE_TPL)

rng = random.Random(20261224)
first = ["Ada", "Bob", "Cam", "Dee", "Eve", "Finn", "Gus", "Hana", "Ivan", "Jo", "Kai", "Lena", "Milo", "Nia", "Omar", "Pia", "Quin", "Rex", "Sara", "Tom"]
last = ["Lovelace", "Turing", "Hopper", "Knuth", "Dijkstra", "Ritchie", "Thompson", "Kay", "Backus", "Liskov"]
notes = ["ok", "needs <review>", "a & b", "\"quoted\"", "plain text", "x < y > z", "it's fine"]
rows = []
for i in range(100):
    name = f"{first[i % len(first)]} {last[(i * 7) % len(last)]}"
    rows.append({
        "name": name,
        "email": name.lower().replace(" ", ".") + "@example.com",
        "score": round(rng.uniform(50, 100), 2),
        "active": (i % 3) != 0,
        "note": notes[i % len(notes)],
    })
write(os.path.join(DATA, "table.json"), json.dumps({"title": "Q4 Report", "rows": rows}, indent=1))

# ---------------------------------------------------------------- site workload (20 templates)
write(os.path.join(TPL, "site", "base.html"), """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>{% block title %}{{ site.name }}{% endblock %}</title></head>
<body>
{% include "partials/nav.html" %}
<main>
{% block content %}{% endblock %}
</main>
{% include "partials/footer.html" %}
</body>
</html>
""")
write(os.path.join(TPL, "site", "partials", "nav.html"), """<nav><ul>{% for item in site.nav %}<li><a href="{{ item.url }}">{{ item.label }}</a></li>{% endfor %}</ul></nav>
""")
write(os.path.join(TPL, "site", "partials", "footer.html"), """<footer>&copy; {{ site.year }} {{ site.name }} — {{ site.tagline }}</footer>
""")
write(os.path.join(TPL, "site", "layouts", "blog.html"), """{% extends "base.html" %}
{% block content %}
<article class="post">
<h1>{{ page.title }}</h1>
<p class="meta">By {{ page.author }} on {{ page.date }} · {{ page.paragraphs | join(' ') | length }} chars</p>
{% for para in page.paragraphs %}<p>{{ para }}</p>
{% endfor %}</article>
{% endblock %}
""")
write(os.path.join(TPL, "site", "layouts", "docs.html"), """{% extends "base.html" %}
{% block title %}{{ page.title }} — {{ site.name }}{% endblock %}
{% block content %}
<article class="doc">
<h1>{{ page.title }}</h1>
<nav class="toc"><ol>{% for s in page.sections %}<li><a href="#{{ s.id }}">{{ s.title }}</a></li>{% endfor %}</ol></nav>
{% for s in page.sections %}<section id="{{ s.id }}"><h2>{{ s.title }}</h2><p>{{ s.text }}</p></section>
{% endfor %}</article>
{% endblock %}
""")

words = ["template", "engine", "native", "speed", "render", "context", "block", "layout", "filter", "loop", "value", "string", "escape", "output", "cache", "parse", "token", "stream", "memory", "zero"]
pages = []
for i in range(8):
    paras = [" ".join(rng.choice(words) for _ in range(rng.randint(25, 45))) + "." for _ in range(4)]
    pages.append({
        "template": f"pages/blog-{i + 1:02d}.html",
        "title": f"Blog post {i + 1}: {rng.choice(words)} & {rng.choice(words)}",
        "author": f"{first[i]} {last[i]}",
        "date": f"2026-12-{i + 1:02d}",
        "paragraphs": paras,
    })
    write(os.path.join(TPL, "site", "pages", f"blog-{i + 1:02d}.html"), '{% extends "layouts/blog.html" %}\n')
for i in range(7):
    sections = [{
        "id": f"sec-{j + 1}",
        "title": f"{rng.choice(words).title()} {rng.choice(words)}",
        "text": " ".join(rng.choice(words) for _ in range(rng.randint(30, 50))) + ".",
    } for j in range(4)]
    pages.append({
        "template": f"pages/docs-{i + 1:02d}.html",
        "title": f"Docs {i + 1}: {rng.choice(words)}",
        "sections": sections,
    })
    write(os.path.join(TPL, "site", "pages", f"docs-{i + 1:02d}.html"), '{% extends "layouts/docs.html" %}\n')

site = {
    "site": {
        "name": "Blood Weekly",
        "year": 2026,
        "tagline": "Templates at native speed",
        "nav": [{"url": "/", "label": "Home"}, {"url": "/blog", "label": "Blog"}, {"url": "/docs", "label": "Docs"}, {"url": "/about", "label": "About"}],
    },
    "pages": pages,
}
write(os.path.join(DATA, "site.json"), json.dumps(site, indent=1))
print("generated table + site templates and data")
