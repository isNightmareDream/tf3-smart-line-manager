"""Measure mod logic in Lua 5.4. No TF3 renderer or real engine calls."""

from pathlib import Path
from statistics import median
from time import perf_counter_ns

from stand.runtime import runtime


def benchmark(size):
    lua = runtime(teal=True)
    lua.globals().line_count = size
    lua.globals().line_colors = 2
    cases, count_calls = lua.execute(Path(__file__).with_suffix('.lua').read_text(encoding='utf-8'))
    collect = lua.eval('collectgarbage')
    timings = {}
    for case in cases.values():
        samples = []
        for _ in range(6):  # Discard one warm-up run.
            case.prepare()
            collect('collect')
            start = perf_counter_ns()
            result = case.run()
            samples.append((perf_counter_ns() - start) / 1e6)
            case.check(result)
            del result
        timings[case.label] = median(samples[1:])

    # Instrument the mocks only after timing; measure heap growth before GC.
    calls = count_calls()
    for case in cases.values():
        case.prepare()
        collect('collect')
        collect('stop')
        before = collect('count')
        calls.total = 0
        result = case.run()
        kib = collect('count') - before
        collect('restart')
        case.check(result)
        print(f'{size:5}  {case.label:20} {timings[case.label]:9.3f} {calls.total:10} {kib:11.1f}')
        del result


if __name__ == '__main__':
    print('Lua 5.4, mock TF3 API, median of 5 runs. Heap delta measured separately with GC paused.')
    print('Lines  Operation                   ms  API calls    Heap KiB')
    for size in (100, 500, 1000, 5000):
        benchmark(size)
