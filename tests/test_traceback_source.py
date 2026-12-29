"""Check that installed extensions retain their Cython traceback sources."""

from pathlib import Path

import pytest

import cysignals


def test_traceback_source():
    alarm = pytest.importorskip("cysignals.alarm")  # Not built on Windows.
    with pytest.raises(ValueError, match=r"alarm\(\) time must be positive") as error:
        alarm.alarm(0)

    frame = error.value.__traceback__
    while frame.tb_next is not None:
        frame = frame.tb_next
    filename = Path(frame.tb_frame.f_code.co_filename)
    assert filename == Path("cysignals/alarm.pyx")

    # Resolve the traceback filename against the installed package, rather
    # than the checkout.  Do not depend on the pending CPython linecache fix
    # (python/cpython#164290) to verify that the wheel supplies the source.
    source = Path(cysignals.__file__).parent.parent / filename
    line = source.read_text(encoding="utf-8").splitlines()[frame.tb_lineno - 1]
    assert 'raise ValueError("alarm() time must be positive")' in line
