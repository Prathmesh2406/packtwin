"""Load the NASA Ames Li-ion ageing data (Saha & Goebel, 2007) into Python.

This module is plumbing: it turns NASA's MATLAB files into plain Python
objects and pandas tables. It does no modelling. The feature table (step 1.3),
the heat calculation (step 1.4) and every plot are yours to write.

File layout, as documented with the data set
--------------------------------------------
Each file (e.g. B0005.mat) holds one variable named after the cell, a struct
with one field, ``cycle``: an array of records, one per test, in time order.

Each cycle record has
    type                 'charge', 'discharge' or 'impedance'
    ambient_temperature  deg C
    time                 start time as a MATLAB date vector [Y M D h m s]
    data                 a struct whose fields depend on the type

    discharge data:  Voltage_measured [V], Current_measured [A],
                     Temperature_measured [deg C], Current_load [A],
                     Voltage_load [V], Time [s], Capacity [Ah]
    charge data:     the same signals, without Capacity
    impedance data:  Sense_current, Battery_current, Current_ratio,
                     Battery_impedance, Rectified_Impedance [Ohm],
                     Re [Ohm], Rct [Ohm]

Typical use
-----------
    from packtwin.nasa_data import load_cell, discharge_cycles, impedance_table
    cycles = load_cell("data/raw/B0005.mat")
    dis = discharge_cycles(cycles)        # list of dicts, one per discharge
    imp = impedance_table(cycles)         # DataFrame: test order, Re, Rct
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

# Signals kept for charge and discharge cycles, renamed to short snake_case.
_SIGNALS = {
    "Voltage_measured": "voltage_V",
    "Current_measured": "current_A",
    "Temperature_measured": "temperature_C",
    "Current_load": "current_load_A",
    "Voltage_load": "voltage_load_V",
    "Time": "time_s",
}


@dataclass
class Cycle:
    """One test from the NASA file, in the order it was run."""

    index: int                      # position in the file's cycle array (0-based)
    type: str                       # 'charge', 'discharge' or 'impedance'
    ambient_C: float                # ambient temperature during the test
    start: datetime | None          # start time, from the MATLAB date vector
    data: dict = field(repr=False)  # the raw data fields, as numpy arrays or floats


def _to_datetime(vec) -> datetime | None:
    """MATLAB date vector [Y M D h m s] -> datetime (None if malformed)."""
    try:
        v = np.atleast_1d(np.asarray(vec, dtype=float))
        sec = float(v[5])
        return datetime(int(v[0]), int(v[1]), int(v[2]), int(v[3]), int(v[4]),
                        int(sec), int(round((sec % 1) * 1e6)) % 1_000_000)
    except (IndexError, ValueError, TypeError):
        return None


def _struct_to_dict(s) -> dict:
    """scipy mat_struct -> dict of numpy arrays / Python floats."""
    out = {}
    for name in s._fieldnames:
        val = getattr(s, name)
        arr = np.asarray(val)
        if arr.dtype.kind in "fiuc":
            out[name] = arr.item() if arr.size == 1 else arr.astype(float).ravel()
        else:
            out[name] = val
    return out


def load_cell(path: str | Path) -> list[Cycle]:
    """Read one NASA cell file (e.g. B0005.mat) into a list of Cycle objects."""
    path = Path(path)
    mat = loadmat(path, squeeze_me=True, struct_as_record=False)
    keys = [k for k in mat if not k.startswith("__")]
    if not keys:
        raise ValueError(f"{path.name}: no data variable found")
    # The variable is normally named after the file (B0005); fall back to the only one.
    var = path.stem if path.stem in mat else keys[0]
    raw_cycles = np.atleast_1d(mat[var].cycle)

    cycles = []
    for i, c in enumerate(raw_cycles):
        cycles.append(Cycle(
            index=i,
            type=str(c.type).strip().lower(),
            ambient_C=float(c.ambient_temperature),
            start=_to_datetime(c.time),
            data=_struct_to_dict(c.data),
        ))
    return cycles


def cycle_frame(cycle: Cycle) -> pd.DataFrame:
    """Time series of one charge or discharge cycle as a DataFrame."""
    if cycle.type not in ("charge", "discharge"):
        raise ValueError(f"cycle {cycle.index} is '{cycle.type}', not charge/discharge")
    cols = {new: np.atleast_1d(cycle.data[old])
            for old, new in _SIGNALS.items() if old in cycle.data}
    return pd.DataFrame(cols)


def discharge_cycles(cycles: list[Cycle]) -> list[dict]:
    """All discharges, numbered 1, 2, 3 ... in test order.

    Each item: {'n': discharge number, 'index': position in file,
                'ambient_C', 'start', 'capacity_Ah', 'frame': DataFrame}
    """
    out = []
    for c in cycles:
        if c.type != "discharge":
            continue
        out.append({
            "n": len(out) + 1,
            "index": c.index,
            "ambient_C": c.ambient_C,
            "start": c.start,
            "capacity_Ah": float(np.atleast_1d(c.data.get("Capacity", np.nan))[0]),
            "frame": cycle_frame(c),
        })
    return out


def impedance_table(cycles: list[Cycle]) -> pd.DataFrame:
    """One row per impedance test: file index, start time, Re and Rct [Ohm].

    Rct can be missing or non-physical (e.g. negative) on some tests: look at
    it before you use it, and decide how to handle it (that choice is yours,
    and it belongs in your report).
    """
    rows = []
    for c in cycles:
        if c.type != "impedance":
            continue
        rows.append({
            "index": c.index,
            "start": c.start,
            "Re_ohm": float(np.real(c.data.get("Re", np.nan))),
            "Rct_ohm": float(np.real(c.data.get("Rct", np.nan))),
        })
    return pd.DataFrame(rows)


def summary(cycles: list[Cycle]) -> str:
    """Short text summary, handy as a first sanity check (step 1.1)."""
    counts = pd.Series([c.type for c in cycles]).value_counts().to_dict()
    dis = [c for c in cycles if c.type == "discharge"]
    caps = [float(np.atleast_1d(c.data.get("Capacity", np.nan))[0]) for c in dis]
    lines = [f"{len(cycles)} tests: {counts}"]
    if caps:
        lines.append(f"capacity: first {caps[0]:.3f} Ah, last {caps[-1]:.3f} Ah")
    amb = sorted({round(c.ambient_C, 1) for c in cycles})
    lines.append(f"ambient temperatures in file: {amb} deg C")
    return "\n".join(lines)


if __name__ == "__main__":  # python -m packtwin.nasa_data data/raw/B0005.mat
    import sys
    for p in sys.argv[1:]:
        print(Path(p).name)
        print(summary(load_cell(p)))
