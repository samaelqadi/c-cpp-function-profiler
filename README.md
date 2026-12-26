# C/C++ Function Profiler

A small manual instrumentation library that records function calls and measures execution time for each unique call path. It works with single-threaded, non-recursive C programs and can be linked to C++ functions.

## Requirements

- GCC (C11) and Python 3.9 or later.
- On Windows, use MSYS2 UCRT64 GCC and add its bin directory to PATH.
- On Linux, use the system GCC.

## Reproduce the results

From the repository root, run:

```sh
python scripts/generate_inputs.py
python scripts/evaluate.py --cc gcc --runs 7
```

On Windows PowerShell, if GCC is installed in the standard MSYS2 location:

```powershell
$env:Path = "C:\msys64\ucrt64\bin;" + $env:Path
python scripts/generate_inputs.py
python scripts/evaluate.py --cc gcc --runs 7
```

The evaluation compiles both C examples with -O2, with and without profiling.
It runs each input seven times in alternating order, checks the result of each pair
and verifies the complete event log and path counts. It saves the per-run wall
times and median time comparison in results/.
The example executables are placed in build/.

## Instrument a program

Include src/profiler.h in the source. Use PROFILE_START() once before the
first instrumented function entry, ENTER() at the start of each function,
EXIT() before every return and PROFILE_FINISH() after the last exit.

For example:

```c
static int add(int a, int b) {
    ENTER();
    int result = a + b;
    EXIT();
    return result;
}
```

Compile with -DPROFILE and link src/profiler.c to enable instrumentation.
Without -DPROFILE, the macros do nothing and the same source builds without the library.

For a C++ program, compile profiler.c with GCC as a C object and link that
object with the C++ source using G++ and -DPROFILE. The header has C linkage
guards. Use unique function names and explicitly instrument every function
and return path. Recursive calls, exceptions, threads, and object-oriented
method profiling are outside the project scope.

## Files created by a profiled run

- event_log.txt: one tab-separated row per entry or exit, with sequence,
  microseconds elapsed since start, call depth, caller and callee.
- path_profile.txt: full call path, count, total inclusive time, total self
  time and mean inclusive time, all in microseconds.
- program_output.txt: output captured by the evaluation script.
- benchmark.csv and raw_timings.csv: process wall time comparison and individual measurements.

The files are written in the program's current working directory and replaced
on each new run. The evaluation keeps a separate directory per test case.
The profiler has explicit limits of 64 stack frames, 512 unique paths and
1023 characters per path. It stops with an error if a limit or call pairing
rule is violated.

## Timing

A monotonic timer is used (QueryPerformanceCounter on Windows and
clock_gettime on Linux). Inclusive time includes nested instrumented function
execution; self time subtracts their inclusive times. Logging and bookkeeping
add some overhead, so self time includes some instrumentation costs. External
wall times also include process launch and file creation, and vary across systems.

The supplied results were collected on Windows with GCC 16.2.0. The report
describes the observed results and a running example.
