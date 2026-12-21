"""Measure mod logic in Lua 5.4. No TF3 renderer or real engine calls."""

from pathlib import Path
from statistics import median
from time import perf_counter_ns

from stand.runtime import runtime


def api_limits(size, mixed):
    towns = size // 50
    classify = 3022 if mixed else 4 * size + towns + 2
    names = 3649 if mixed else 5 * size + 13 * towns + 6
    return {
        'Classify': classify,
        'Generate names': names,
        'Names (unchanged)': names,
        'Names (one route)': names,
        'Groups (cold)': classify + size + 1,
        'Groups (cached)': 0,
        'Expand all': size,
        'Expanded (cached)': size,
        'Filter 50%': size,
        'Palette (rebuild)': towns + 1,
        'Palette (cached)': 1,
        'Colors (idle)': size + 2,
        'Colors (one)': names + 7,
        'Colors (all)': names + 4 * size + 3,
    }


def benchmark(size, *, mixed=False):
    limits = api_limits(size, mixed)
    lua = runtime(teal=True)
    lua.globals().mixed = mixed
    lua.globals().line_count = size
    lua.globals().line_colors = 2
    cases, count_calls = lua.execute(Path(__file__).with_suffix('.lua').read_text(encoding='utf-8'))
    collect = lua.eval('collectgarbage')
    timings = {}
    for case in cases.values():
        samples = []
        for _ in range(6):
            case.prepare()
            collect('collect')
            start = perf_counter_ns()
            result = case.run()
            samples.append((perf_counter_ns() - start) / 1e6)
            case.check(result)
            del result
        timings[case.label] = median(samples[1:])

    calls = count_calls()
    for case in cases.values():
        case.prepare()
        collect('collect')
        collect('stop')
        before = collect('count')
        calls.total = 0
        result = case.run()
        total = calls.total
        kib = collect('count') - before
        collect('restart')
        case.check(result)
        print(f'{size:5}  {case.label:20} {timings[case.label]:9.3f} {total:10} {kib:11.1f}')
        limit = limits[case.label]
        if total > limit:
            raise SystemExit(f'{case.label} ({size} lines): {total} API calls exceed limit {limit}')
        del result


if __name__ == '__main__':
    print('Lua 5.4, mock TF3 API, median of 5 runs. Heap delta measured separately with GC paused.')
    print('Lines  Operation                   ms  API calls    Heap KiB')
    for size in (100, 500, 1000, 5000):
        benchmark(size)
    print('Long routes: 9 stops, 3 vehicles per line, every fifth line serves a mine.')
    benchmark(500, mixed=True)
