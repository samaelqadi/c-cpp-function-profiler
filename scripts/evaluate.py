import argparse
import csv
import statistics
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--cc", default="gcc")
parser.add_argument("--runs", type=int, default=7)
args = parser.parse_args()
if args.runs < 1:
    parser.error("--runs must be positive")
build = ROOT / "build"
build.mkdir(exist_ok=True)
results = ROOT / "results"
results.mkdir(exist_ok=True)
cases = [
    ("arithmetic", "arithmetic_small", 3),
    ("arithmetic", "arithmetic_medium", 30),
    ("arithmetic", "arithmetic_large", 100),
    ("branching", "branching", 5),
]

def compile_example(name, profile):
    output = build / (name + ("_profile" if profile else "_base") + ".exe")
    command = [args.cc, "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
               "-I", str(ROOT / "src"), str(ROOT / "examples" / (name + ".c"))]
    if profile:
        command += ["-DPROFILE", str(ROOT / "src" / "profiler.c")]
    subprocess.run(command + ["-o", str(output)], check=True)
    return output

def run(exe, input_data, folder):
    start = time.perf_counter()
    proc = subprocess.run([str(exe)], input=input_data, capture_output=True,
                          cwd=folder, check=True)
    return (time.perf_counter() - start) * 1000, proc.stdout

def read_table(path):
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))

def verify(folder, expected):
    profiles = read_table(folder / "path_profile.txt")
    events = read_table(folder / "event_log.txt")
    assert {row["path"]: int(row["calls"]) for row in profiles} == expected
    stack = []
    observed = {}
    for number, row in enumerate(events, 1):
        assert int(row["seq"]) == number
        if row["event"] == "ENTER":
            assert int(row["depth"]) == len(stack)
            assert row["caller"] == (stack[-1] if stack else "ROOT")
            stack.append(row["callee"])
            path = " -> ".join(stack)
            observed[path] = observed.get(path, 0) + 1
        else:
            assert row["event"] == "EXIT" and stack.pop() == row["callee"]
            assert int(row["depth"]) == len(stack)
            assert row["caller"] == (stack[-1] if stack else "ROOT")
    assert not stack and observed == expected
    assert len(events) == 2 * sum(expected.values())
    for row in profiles:
        assert 0 <= float(row["self_us"]) <= float(row["inclusive_us"])
    return len(events)

summary = []
samples = []
for name in sorted({case[0] for case in cases}):
    base = compile_example(name, False)
    prof = compile_example(name, True)
    for example, case, n in cases:
        if example != name:
            continue
        folder = results / case
        folder.mkdir(exist_ok=True)
        data = (ROOT / "inputs" / (case + ".txt")).read_bytes()
        base_times, prof_times = [], []
        for trial in range(args.runs):
            # Alternate order to reduce systematic warm-up effects.
            if trial % 2:
                p, p_out = run(prof, data, folder)
                b, b_out = run(base, data, folder)
            else:
                b, b_out = run(base, data, folder)
                p, p_out = run(prof, data, folder)
            assert b_out == p_out
            base_times.append(b)
            prof_times.append(p)
            samples.append([case, trial + 1, f"{b:.6f}", f"{p:.6f}"])
        (folder / "program_output.txt").write_bytes(p_out)
        if name == "arithmetic":
            expected = {"main": 1, "main -> first": n, "main -> first -> work": 2*n,
                        "main -> second": n, "main -> second -> work": n}
        else:
            expected = {"main": 1, "main -> choose": n,
                        "main -> choose -> square": n + (n + 1)//2}
        count = verify(folder, expected)
        b, p = statistics.median(base_times), statistics.median(prof_times)
        summary.append([case, args.runs, count, f"{b:.3f}", f"{p:.3f}", f"{(p/b-1)*100:.1f}"])
        print(case, "PASS", p_out.decode().strip(), "events=", count)
for filename, header, rows in [
    ("benchmark.csv", ["case", "runs", "events", "base_ms", "profile_ms", "overhead_percent"], summary),
    ("raw_timings.csv", ["case", "trial", "base_ms", "profile_ms"], samples),
]:
    with (results / filename).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)
