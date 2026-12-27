#!/usr/bin/env python3
"""Would the tests notice? Plant an error at the start of each function that the recorded run reached, run the test
files that reached it, and list the functions whose tests still pass.

    python tools/planted.py PROJECT SRC RUN.json GRAPH.json OUT.json [--workers N] [--seconds S] [--only PREFIX]
                            [--pytest-arg ARG ...]

PROJECT is the library's folder, SRC its source folder inside it, RUN.json Testoor's record of the suite
(`testoor run tours.json --graph GRAPH.json --json`), GRAPH.json the program's graph. Each worker has its own copy of
the project, so the project itself is never changed. PYTHON names the Python that runs pytest (default: this one). `--pytest-arg` gives
pytest one more argument, such as `--doctest-modules`. When OUT.json holds an earlier run, the functions it tried are
kept and the run continues with the others.
"""
import argparse, ast, json, os, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
for a in ("project", "src", "run", "graph", "out"): ap.add_argument(a)
ap.add_argument("--workers", type=int, default=2); ap.add_argument("--seconds", type=float, default=240); ap.add_argument("--only", default=""); ap.add_argument("--pytest-arg", action="append", default=[])
A = ap.parse_args(); PY = os.environ.get("PYTHON", sys.executable); t0 = time.time()
run = json.load(open(A.run, encoding="utf-8")); graph = json.load(open(A.graph, encoding="utf-8"))
ran_by = {}
for t in run["tours"]:
    for n in t.get("nodes", []):
        ran_by.setdefault(n["id"] if isinstance(n, dict) else n, []).append(t["file"])
todo = sorted((n for n in graph["nodes"] if n["kind"] != "top" and n["id"] in ran_by and n["id"].startswith(A.only)), key=lambda n: (len(ran_by[n["id"]]), n["id"]))
base = tempfile.mkdtemp(prefix="planted")

def copy(i):
    r = os.path.join(base, f"w{i}")
    shutil.copytree(A.project, r, ignore=shutil.ignore_patterns(".git", "docs", "__pycache__", ".pytest_cache"))
    return r

def plant(path, line):
    """The file's text with `raise` as the first statement of the function that starts at `line`; None when not found."""
    s = open(path, encoding="utf-8").read(); L = s.split("\n")
    for n in ast.walk(ast.parse(s)):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.lineno == line:
            b = n.body[0]
            if isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant) and isinstance(b.value.value, str) and len(n.body) > 1:
                b = n.body[1]                                   # after the docstring
            if b.lineno == n.lineno:
                return None                                     # a one-line function: left alone
            return s, "\n".join(L[:b.lineno - 1] + [" " * b.col_offset + "raise RuntimeError('planted by the campaign')"] + L[b.lineno - 1:])
    return None

rows = json.load(open(A.out, encoding="utf-8"))["rows"] if os.path.exists(A.out) else []
done = {x["id"] for x in rows}; before = len(rows)
it = iter(n for n in todo if n["id"] not in done); lock = threading.Lock()
def work(root):
    env = dict(os.environ, PYTHONPATH=os.path.join(root, A.src), PYTHONDONTWRITEBYTECODE="1")
    while time.time() - t0 < A.seconds:
        with lock: n = next(it, None)
        if n is None: return
        p = os.path.join(root, n["file"]); got = plant(p, n["line"])
        if got is None:
            with lock: rows.append({"id": n["id"], "result": "not planted"}); continue
        old, new = got; open(p, "w", encoding="utf-8", newline="\n").write(new)
        try:
            d = subprocess.run([PY, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", *A.pytest_arg, *ran_by[n["id"]]], cwd=root, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
            res = "unnoticed" if d.returncode == 0 else "noticed"; tail = d.stdout.strip().splitlines()[-1][:160] if d.stdout.strip() else ""
        except subprocess.TimeoutExpired:
            res, tail = "noticed", "the tests did not end in 180 s"
        open(p, "w", encoding="utf-8", newline="\n").write(old)
        with lock: rows.append({"id": n["id"], "file": n["file"], "line": n["line"], "test_files": len(ran_by[n["id"]]), "result": res, "last_line": tail})

roots = [copy(i) for i in range(A.workers)]
with ThreadPoolExecutor(A.workers) as ex: list(ex.map(work, roots))
shutil.rmtree(base, ignore_errors=True)
count = lambda r: sum(x["result"] == r for x in rows)
json.dump({"functions_reached": len(todo), "tried": len(rows), "noticed": count("noticed"), "unnoticed": count("unnoticed"), "not_planted": count("not planted"),
           "seconds": round(time.time() - t0), "rows": sorted(rows, key=lambda x: (x["result"] != "unnoticed", x["id"]))}, open(A.out, "w", encoding="utf-8"), indent=1)
print(f"planted: {len(rows)} of {len(todo)} functions tried ({before} in earlier runs), this run {time.time() - t0:.0f} s: {count('noticed')} noticed, {count('unnoticed')} unnoticed, {count('not planted')} not planted")
for x in rows:
    if x["result"] == "unnoticed": print("  unnoticed", x["id"], f"({x['file']}:{x['line']}, {x['test_files']} test file(s))")
