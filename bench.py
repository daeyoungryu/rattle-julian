"""Midnight Julian dates using convertdate, jdcal and datetime controls."""

from datetime import date
from random import Random

from convertdate.gregorian import to_jd
from jdcal import gcal2jd


def inputs(small: bool):
    """128 or 100,000 valid dates spanning Gregorian years 1 to 9999."""
    rng = Random(2247)
    last = date.max.toordinal()
    dates = (
        date.fromordinal(rng.randint(1, last)) for _ in range(128 if small else 100_000)
    )
    return [(d.year, d.month, d.day) for d in dates]


def reference(data):
    return [to_jd(*item) for item in data]


def other(data):
    return [sum(gcal2jd(*item)) for item in data]


def baseline(data):
    return [date(*item).toordinal() + 1721424.5 for item in data]


if __name__ == "__main__":
    from statistics import median
    from time import perf_counter_ns

    import pytest
    from rattle_julian import julian_days

    for small in (True, False):
        data = inputs(small)
        expected = reference(data)
        funcs = [reference, julian_days] + [
            globals()[key] for key in ["other", "baseline"] if key in globals()
        ]
        times = {f.__name__: [] for f in funcs}
        for i in range(13):
            for f in funcs if i % 2 else reversed(funcs):
                t = perf_counter_ns()
                answer = f(data)
                ms = (perf_counter_ns() - t) / 1e6
                if answer != expected:
                    assert answer == pytest.approx(expected, abs=1e-12, rel=1e-12)
                if i:
                    times[f.__name__].append(ms)
        print(
            "small" if small else "large",
            "median ms",
            {key: median(vals) for key, vals in times.items()},
        )
