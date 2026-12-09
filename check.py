"""Self-test: run main.py on the public examples and compare with the references.

    py -3 check.py

Each example is copied to <root>/input/<id>.in inside a temporary directory,
with <root>/output/<id>.out created first as the grader does; then main.py is
run as `main.py --root <root>` and <root>/output/<id>.out is compared with
examples/reference/<id>.out line by line.  Exits non-zero on any failure.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(
    os.path.dirname(REPO),
    "u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-kit",
    "examples",
)


def read_lines(path):
    """The file's lines as bytes, without their line terminators."""
    with open(path, "rb") as handle:
        return handle.read().split(b"\n")


def compare(expected, actual):
    """None when the answers match, else a message naming the first bad line."""
    def answers(lines):
        lines = [line.rstrip(b"\r") for line in lines]
        while lines and not lines[-1].strip():
            lines.pop()  # empty lines after the last answer are ignored
        return lines

    expected, actual = answers(expected), answers(actual)
    if expected == actual:
        return None
    for number, (want, got) in enumerate(zip(expected, actual), 1):
        if want != got:
            return "line %d: expected %r, got %r" % (number, want.decode(), got.decode())
    return "expected %d answer line(s), got %d" % (len(expected), len(actual))


def time_caps():
    """{case id: time cap in ms} from the reference manifest, when present."""
    path = os.path.join(EXAMPLES, "reference", "manifest.json")
    if not os.path.exists(path):
        return {}
    with open(path) as handle:
        return {case["id"]: case.get("time_cap_ms") for case in json.load(handle)["cases"]}


def main():
    if not os.path.isdir(EXAMPLES):
        print("error: examples not found at %s" % EXAMPLES, file=sys.stderr)
        print("       run check.py from the repository root, next to the kit directory.", file=sys.stderr)
        return 1
    caps = time_caps()
    case_ids = sorted(
        name[:-3] for name in os.listdir(os.path.join(EXAMPLES, "input")) if name.endswith(".in")
    )
    failures = 0
    for case_id in case_ids:
        input_path = os.path.join(EXAMPLES, "input", case_id + ".in")
        reference_path = os.path.join(EXAMPLES, "reference", case_id + ".out")
        if not os.path.exists(reference_path):
            print("%s FAIL (no reference output)" % case_id)
            failures += 1
            continue
        root = tempfile.mkdtemp(prefix="maze-check-")
        try:
            os.makedirs(os.path.join(root, "input"))
            os.makedirs(os.path.join(root, "output"))
            shutil.copyfile(input_path, os.path.join(root, "input", case_id + ".in"))
            output_path = os.path.join(root, "output", case_id + ".out")
            open(output_path, "wb").close()
            started = time.perf_counter()
            run = subprocess.run(
                [sys.executable, os.path.join(REPO, "main.py"), "--root", root],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            elapsed = time.perf_counter() - started
            if run.returncode != 0:
                problem = "main.py exited %d:\n      %s" % (
                    run.returncode,
                    run.stderr.decode(errors="replace").strip().replace("\n", "\n      "),
                )
            else:
                problem = compare(read_lines(reference_path), read_lines(output_path))
        finally:
            shutil.rmtree(root, ignore_errors=True)
        cap = caps.get(case_id)
        budget = " (cap %d ms)" % cap if cap else ""
        if problem is None:
            print("%s PASS  %7.1f ms wall%s" % (case_id, elapsed * 1000, budget))
        else:
            print("%s FAIL  %7.1f ms wall%s\n      %s" % (case_id, elapsed * 1000, budget, problem))
            failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())