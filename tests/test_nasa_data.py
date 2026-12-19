"""Tests the loader on a small synthetic file shaped like the NASA data.

Run: pytest -q   (from the repo root)
"""
import numpy as np
from scipy.io import savemat

from packtwin.nasa_data import load_cell, discharge_cycles, impedance_table, cycle_frame


def _fake_file(path):
    t = np.linspace(0, 3000, 50)

    def dis(cap):
        return {"Voltage_measured": 4.2 - t / 3000, "Current_measured": -2.0 * np.ones_like(t),
                "Temperature_measured": 24 + 10 * t / 3000, "Current_load": 2.0 * np.ones_like(t),
                "Voltage_load": 3.0 * np.ones_like(t), "Time": t, "Capacity": cap}

    chg = {k: v for k, v in dis(0).items() if k != "Capacity"}
    imp = {"Sense_current": np.ones(3), "Battery_current": np.ones(3), "Current_ratio": np.ones(3),
           "Battery_impedance": np.ones(3), "Rectified_Impedance": np.ones(3),
           "Re": 0.045, "Rct": 0.070}
    rows = [("charge", chg), ("discharge", dis(1.86)), ("impedance", imp),
            ("charge", chg), ("discharge", dis(1.80))]
    cyc = np.zeros((1, len(rows)), dtype=[("type", "O"), ("ambient_temperature", "O"),
                                          ("time", "O"), ("data", "O")])
    for i, (typ, data) in enumerate(rows):
        cyc[0, i] = (typ, 24.0, np.array([2008, 4, 2, 13, 8, 17.9 + i]), data)
    savemat(path, {"B0005": {"cycle": cyc}})


def test_loader(tmp_path):
    f = tmp_path / "B0005.mat"
    _fake_file(f)
    cycles = load_cell(f)
    assert [c.type for c in cycles] == ["charge", "discharge", "impedance", "charge", "discharge"]
    assert cycles[0].start.year == 2008

    dis = discharge_cycles(cycles)
    assert [d["n"] for d in dis] == [1, 2]
    assert abs(dis[0]["capacity_Ah"] - 1.86) < 1e-12
    frame = dis[1]["frame"]
    assert list(frame.columns) == ["voltage_V", "current_A", "temperature_C",
                                   "current_load_A", "voltage_load_V", "time_s"]
    assert len(frame) == 50

    imp = impedance_table(cycles)
    assert len(imp) == 1 and abs(imp.Re_ohm[0] - 0.045) < 1e-12 and abs(imp.Rct_ohm[0] - 0.070) < 1e-12

    assert len(cycle_frame(cycles[0])) == 50
