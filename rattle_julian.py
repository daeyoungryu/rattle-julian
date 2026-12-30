"""Convert Gregorian dates to Julian dates at midnight."""

from __future__ import annotations

import os
import struct
import subprocess
from pathlib import Path

_MAX_BYTES = 16 * 1024 * 1024


class InvalidInput(RuntimeError):
    """An input record failed validation in the worker."""


def _engine() -> Path:
    path = os.getenv("RATTLE_JULIAN_BIN")

    if path:
        return Path(path).resolve()
    name = "_rattle_julian_data"
    binary = Path(__file__).with_name(name) / "worker"
    if not binary.is_file():
        from importlib.metadata import distribution

        binary = Path(distribution("rattle-julian").locate_file(name)) / "worker"
    return binary


def _send(request: bytearray) -> bytes:
    if not request:
        return b""
    binary = _engine()
    if not binary.is_file():
        raise FileNotFoundError("Install the wheel or set RATTLE_JULIAN_BIN")
    run = subprocess.run(
        [str(binary)], check=False, input=request, capture_output=True, timeout=120
    )
    if run.returncode == 2:
        raise InvalidInput("Rattle worker failed with exit code 2")
    if run.returncode:
        raise RuntimeError(f"Rattle worker failed with exit code {run.returncode}")
    return run.stdout


_DATE = struct.Struct("<HBB")


def julian_days(dates: list[tuple[int, int, int]]) -> list[float]:
    """Return Julian dates at midnight for (year, month, day) triples.

    Accepts up to 1,000,000 valid Gregorian dates in years 1 through 9999.
    Invalid dates reject the whole call.
    """
    n = len(dates)
    if n > 1_000_000 or 12 + n * _DATE.size > _MAX_BYTES:
        raise ValueError("At most 1000000 dates")
    if not n:
        return []
    request = bytearray(struct.pack("<III", 22, n, 0))
    pack = _DATE.pack
    extend = request.extend
    try:
        for year, month, day in dates:
            if type(year) is not int or type(month) is not int or type(day) is not int:
                raise TypeError("Expected integer year, month and day")
            extend(pack(year, month, day))
    except (struct.error, OverflowError) as exc:
        raise ValueError("Gregorian date component out of range") from exc
    try:
        raw = _send(request)
    except InvalidInput as exc:
        raise ValueError("Invalid Gregorian date") from exc
    if len(raw) != n * 8:
        raise RuntimeError("Unexpected Julian date count")
    return list(struct.unpack(f"<{n}d", raw))


__all__ = ["julian_days"]
