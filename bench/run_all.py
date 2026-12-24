#!/usr/bin/env python3
"""Run the btmpl, Python Jinja2 and Rust minijinja benchmarks and report medians.

Usage: python bench/run_all.py [--runs N] [--table-iters N] [--site-iters N] [--json-out PATH]

Prerequisites (run from the repo root):
  blood build btmpl_bench.main --release --lto full -o bench/btmpl_bench.exe
  cargo build --release --manifest-path bench/minijinja_bench/Cargo.toml
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LINE_RE = re.compile(r"^(\S+) (table|site) (.*)$")


def parse_line(line):
    m = LINE_RE.match(line.strip())
    if not m:
        return None
    engine, workload, rest = m.groups()
    fields = {}
    for part in rest.split():
        if "=" in part:
            k, v = part.split("=", 1)
            try:
                fields[k] = float(v)
            except ValueError:
                fields[k] = v
    return engine, workload, fields


def run_engine(name, cmd, env, runs):
    samples = {}
    for _ in range(runs):
        proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"{name} failed: {proc.stderr[-500:]}", file=sys.stderr)
            sys.exit(1)
        for line in proc.stdout.splitlines():
            parsed = parse_line(line)
            if parsed:
                engine, workload, fields = parsed
                samples.setdefault((engine, workload), []).append(fields)
    return samples


def summarize(samples):
    rows = []
    for (engine, workload), runs in sorted(samples.items()):
        row = {"engine": engine, "workload": workload, "runs": len(runs)}
        for key in ("ns_per_render", "ns_per_page", "mb_per_s", "bytes_per_render"):
            vals = [r[key] for r in runs if key in r]
            if vals:
                row[key] = statistics.median(vals)
                row[key + "_min"] = min(vals)
                row[key + "_max"] = max(vals)
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--table-iters", type=int, default=10000)
    ap.add_argument("--site-iters", type=int, default=1000)
    ap.add_argument("--json-out", default=None)
    ap.add_argument("--skip-jinja2", action="store_true")
    args = ap.parse_args()

    env = dict(os.environ)
    env["BTMPL_BENCH_TABLE_ITERS"] = str(args.table_iters)
    env["BTMPL_BENCH_SITE_ITERS"] = str(args.site_iters)

    btmpl_bin = os.path.join(HERE, "btmpl_bench.exe" if os.name == "nt" else "btmpl_bench")
    mini_bin = os.path.join(HERE, "minijinja_bench", "target", "release", "minijinja-bench" + (".exe" if os.name == "nt" else ""))
    if not os.path.exists(btmpl_bin):
        print(f"missing {btmpl_bin}; build it with: blood build btmpl_bench.main --release --lto full -o bench/btmpl_bench.exe", file=sys.stderr)
        sys.exit(1)
    if not os.path.exists(mini_bin):
        print(f"missing {mini_bin}; build it with: cargo build --release --manifest-path bench/minijinja_bench/Cargo.toml", file=sys.stderr)
        sys.exit(1)

    samples = {}
    samples.update(run_engine("btmpl", [btmpl_bin], env, args.runs))
    samples.update(run_engine("minijinja", [mini_bin, str(args.table_iters), str(args.site_iters)], env, args.runs))
    if not args.skip_jinja2:
        samples.update(run_engine("jinja2", [sys.executable, os.path.join(HERE, "bench.py"), str(args.table_iters), str(args.site_iters)], env, args.runs))

    rows = summarize(samples)
    print(f"\nmedian of {args.runs} runs (table iters={args.table_iters}, site iters={args.site_iters})")
    print(f"{'engine':<10} {'workload':<6} {'ns/render':>12} {'ns/page':>10} {'MB/s':>8} {'bytes/render':>13}")
    for r in rows:
        ns = f"{r['ns_per_render']:.0f}"
        nsp = f"{r.get('ns_per_page', 0):.0f}" if "ns_per_page" in r else "-"
        print(f"{r['engine']:<10} {r['workload']:<6} {ns:>12} {nsp:>10} {r['mb_per_s']:>8.1f} {r['bytes_per_render']:>13.0f}")
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=1)


if __name__ == "__main__":
    main()
