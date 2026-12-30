# rattle-julian

Convert valid Gregorian dates to Julian dates at midnight. Each day starts at a half-integer because Julian dates change their integer part at noon. The proleptic Gregorian calendar applies throughout years 1–9999, including the dates around October 1582.

```python
from rattle_julian import julian_days

assert julian_days([(2000, 1, 1), (2024, 2, 29)]) == [2451544.5, 2460369.5]
```

Pass a list of up to 1,000,000 integer triples in year, month, day order. A single invalid date rejects the whole call. Time zones, fractional times and historical calendar cutovers are outside the API.

The local contract covers February length given three year remainders. The tests span a full 400-year Gregorian cycle and check valid dates against [convertdate](https://convertdate.readthedocs.io/en/latest/modules/gregorian.html), [jdcal](https://pypi.org/project/jdcal/) and Python's `datetime.date`. For callers already using `date` objects, `d.toordinal() + 1721424.5` gives the same midnight value.

## Install

Use Python 3.10 or newer on Linux x86-64 with AVX2. For a source build, install the [pinned rattleup toolchain](https://github.com/mikamika06/rattleup/releases/tag/rattle-3237c1496) and put its `bin` directory on PATH. The expected SHA-256 of `rattle-x86_64-linux.tar.zst` is `71fce15c5c67b74e81a5236d9e5d1a3018adb6ad7244cd82bafa6cd810b3d78f`. Use the compiler and standard library from this same unofficial distribution.

From this directory in a virtual environment, run

```sh
python -m pip install .
```

The wheel contains a dedicated worker and its notices. It requires neither the compiler nor any other Python package at runtime. Use batches of trusted local data. Each call that reaches the worker starts a fresh process. Small inputs can be faster in Python.

## Test

The test extra installs reference implementations. Use CPython 3.12 for these tests. Some reference libraries require a newer version than the runtime minimum.

```sh
python -m pip install '.[test]'
python -I -m pytest --import-mode=importlib -q test_api.py
```

The compiler checks 4 local postconditions in `main.rt`. The contracts apply to the annotated helpers. Tests cover the surrounding algorithm, Python conversion and worker protocol. The build runs `rattle-run --proved --release`. A successful build does not establish end-to-end correctness.

Run `python -I bench.py` after installing the test dependencies to compare the reference and installed worker on both bundled inputs. Each timed call includes the Python adapter and process startup.

This standalone distribution uses the binary protocol of [rattle-seqmetrics](https://github.com/daeyoungryu/rattle-seqmetrics/tree/d42950976fb83b676985e085d0d16c4b4dd2bd37). It has its own source, distribution name and executable. The project source is MIT licensed. Bundled runtime components retain their own notices.

## Runtime attribution

Rattle  
Copyright 2026 Anthropic PBC

This product includes software developed at Anthropic PBC.
