import calendar
from datetime import date
from random import Random

import pytest
from convertdate.gregorian import to_jd
from jdcal import gcal2jd
from rattle_julian import julian_days


def test_anchors():
    assert julian_days([]) == []
    assert julian_days([(1, 1, 1), (2000, 1, 1), (9999, 12, 31)]) == [
        1721425.5,
        2451544.5,
        5373483.5,
    ]


def test_one_complete_400_year_cycle():
    start = date(1600, 1, 1).toordinal()
    end = date(2000, 1, 1).toordinal()
    values = (date.fromordinal(i) for i in range(start, end))
    dates = [(d.year, d.month, d.day) for d in values]
    assert julian_days(dates) == [i + 1721424.5 for i in range(start, end)]


def test_reference_agreement():
    rng = Random(2464)
    cases = [(1582, 10, d) for d in range(1, 32)]
    for _ in range(2048):
        y, m = (rng.randint(1, 9999), rng.randint(1, 12))
        cases.append((y, m, rng.randint(1, calendar.monthrange(y, m)[1])))
    actual = julian_days(cases)
    assert actual == [to_jd(*item) for item in cases]
    assert actual == [sum(gcal2jd(*item)) for item in cases]


@pytest.mark.parametrize(
    "bad",
    [
        (0, 1, 1),
        (10000, 1, 1),
        (65536, 1, 1),
        (2026, 0, 1),
        (2026, 13, 1),
        (1900, 2, 29),
        (2100, 2, 29),
        (2000, 2, 30),
        (2010, 4, 31),
        (2010, 4, 0),
        (2010, 4, -1),
        (2010, 4, 257),
        (2020, 2),
        (2**64, 1, 1),
    ],
)
def test_invalid_date_rejects_entire_batch(bad):
    with pytest.raises(ValueError):
        julian_days([(2024, 2, 29), bad, (1999, 12, 31)])


@pytest.mark.parametrize("bad", [(True, 1, 1), (2026, 1.0, 1), (2026, 1, "1")])
def test_non_integer(bad):
    with pytest.raises(TypeError):
        julian_days([bad])


def test_limit():
    with pytest.raises(ValueError, match="1000000"):
        julian_days([(1, 1, 1)] * 1000001)


def test_reject_foreign_operation():
    import struct

    import pytest
    import rattle_julian as local

    with pytest.raises(local.InvalidInput):
        local._send(bytearray(struct.pack("<III", 9999, 0, 0)))
