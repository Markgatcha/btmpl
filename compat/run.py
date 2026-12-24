#!/usr/bin/env python3
"""Compatibility harness: render every compat/cases/*.j2 with Python Jinja2 and btmpl,
compare byte-for-byte, and report the pass rate.

Usage: python compat/run.py [--btmpl PATH] [--verbose] [--filter SUBSTR]
"""
import argparse
import json
import os
import subprocess
import sys

import jinja2

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = os.path.join(HERE, "cases")
ROOT = os.path.dirname(HERE)


def find_btmpl(explicit):
    if explicit:
        return explicit
    env = os.environ.get("BTMPL")
    if env:
        return env
    for cand in ("btmpl.exe", "btmpl", os.path.join("target", "release", "btmpl.exe")):
        p = os.path.join(ROOT, cand)
        if os.path.exists(p):
            return p
    return "btmpl"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--btmpl", default=None)
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--filter", default=None)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()
    btmpl = find_btmpl(args.btmpl)

    entries = sorted(f for f in os.listdir(CASES) if f.endswith(".j2") and not f.startswith("_"))
    if args.filter:
        entries = [e for e in entries if args.filter in e]
    passed = 0
    failed = []
    results = []
    for entry in entries:
        name = entry[:-3]
        auto = name.endswith(".auto")
        base = name[:-5] if auto else name
        data_path = os.path.join(CASES, base + ".json")
        data = {}
        if os.path.exists(data_path):
            with open(data_path, encoding="utf-8") as f:
                data = json.load(f)
        env = jinja2.Environment(
            loader=jinja2.FileSystemLoader(CASES),
            keep_trailing_newline=True,
            autoescape=auto,
        )
        try:
            expected = env.get_template(entry).render(**data)
            py_err = None
        except Exception as e:  # noqa: BLE001
            expected = None
            py_err = f"{type(e).__name__}: {e}"
        cmd = [btmpl, "render", os.path.join(CASES, entry)]
        if os.path.exists(data_path):
            cmd.append(data_path)
        if auto:
            cmd.append("--autoescape")
        proc = subprocess.run(cmd, capture_output=True)
        got = proc.stdout.decode("utf-8", errors="replace")
        ok = py_err is None and proc.returncode == 0 and got == expected
        if ok:
            passed += 1
        else:
            failed.append((entry, py_err, expected, got, proc.returncode, proc.stderr.decode("utf-8", errors="replace")))
        results.append({"case": entry, "ok": ok})
        if args.verbose:
            print(("PASS " if ok else "FAIL ") + entry)
    total = len(entries)
    for entry, py_err, expected, got, rc, err in failed:
        print(f"FAIL {entry} (exit {rc})")
        if py_err:
            print(f"  jinja2 error: {py_err}")
        if err.strip():
            print(f"  btmpl stderr: {err.strip()}")
        if expected is not None:
            print(f"  jinja2: {expected[:300]!r}")
            print(f"  btmpl : {got[:300]!r}")
    print(f"\ncompat: {passed}/{total} passed ({100.0 * passed / total:.1f}%)")
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump({"passed": passed, "total": total, "results": results}, f, indent=1)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
