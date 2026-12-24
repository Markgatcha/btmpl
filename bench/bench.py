#!/usr/bin/env python3
"""Python Jinja2 benchmark for the same workloads as bench/bench.blood.

Usage: python bench/bench.py [table_iters] [site_iters]
"""
import json
import os
import sys
import time

import jinja2

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, "templates")
DATA = os.path.join(HERE, "data")


def bench_table(iters):
    src = open(os.path.join(TPL, "table.html"), encoding="utf-8").read()
    data = json.load(open(os.path.join(DATA, "table.json"), encoding="utf-8"))
    env = jinja2.Environment(autoescape=True, keep_trailing_newline=True)
    tpl = env.from_string(src)
    for _ in range(100):
        tpl.render(**data)
    total_bytes = 0
    t0 = time.perf_counter_ns()
    for _ in range(iters):
        total_bytes += len(tpl.render(**data))
    ns = time.perf_counter_ns() - t0
    per = ns // iters
    per_bytes = total_bytes // iters
    mbps = (total_bytes / 1e6) / (ns / 1e9)
    print(f"jinja2 table iters={iters} total_ms={ns // 1000000} ns_per_render={per} bytes_per_render={per_bytes} mb_per_s={mbps:.1f}")


def bench_site(iters):
    data = json.load(open(os.path.join(DATA, "site.json"), encoding="utf-8"))
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(os.path.join(TPL, "site")), autoescape=True, keep_trailing_newline=True)
    pages = data["pages"]
    templates = [env.get_template(p["template"]) for p in pages]
    n = len(templates)
    for _ in range(20):
        for p, t in zip(pages, templates):
            t.render(site=data["site"], page=p)
    total_bytes = 0
    t0 = time.perf_counter_ns()
    for _ in range(iters):
        for p, t in zip(pages, templates):
            total_bytes += len(t.render(site=data["site"], page=p))
    ns = time.perf_counter_ns() - t0
    per = ns // iters
    per_page = ns // (iters * n)
    per_bytes = total_bytes // iters
    mbps = (total_bytes / 1e6) / (ns / 1e9)
    print(f"jinja2 site iters={iters} pages={n} total_ms={ns // 1000000} ns_per_render={per} ns_per_page={per_page} bytes_per_render={per_bytes} mb_per_s={mbps:.1f}")


if __name__ == "__main__":
    table_iters = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    site_iters = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    bench_table(table_iters)
    bench_site(site_iters)
