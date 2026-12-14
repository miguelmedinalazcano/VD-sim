"""
Physics checks for the 7DOF model: MATLAB parity, per-class sanity bands, and
physical ordering between car classes. Run: pytest stages/02_physics/python
"""

import json
from pathlib import Path

import pytest

from vd7dof import ROOT, load_car, step_steer

REF = ROOT / "stages" / "03_validation" / "references" / "matlab_f1_step_steer_2026-10.json"


# ── 1. MATLAB ↔ Python parity ────────────────────────────────────────
def test_parity_with_matlab_reference():
    """Python reproduces the recorded MATLAB run (same maneuver, open-loop throttle)."""
    ref = json.loads(REF.read_text())
    m = step_steer(load_car("f1"), throttle=0.15)
    for key in ("ay_ss_g", "r_ss_degs", "beta_ss_deg", "roll_grad_degpg", "v_end_kmh"):
        assert m[key] == pytest.approx(ref[key], rel=0.01), key       # within 1 %
    assert m["t_yaw90"] == pytest.approx(ref["t_yaw90"], rel=0.05)     # timing: 5 %


# ── 2. Per-class sanity bands (speed-hold maneuver from each preset) ─
BANDS = {
    #        ay [g]        roll grad [deg/g]   yaw 90 % [s]
    "f1":  ((2.0, 3.0),   (0.2, 0.6),         (0.03, 0.15)),
    "fs":  ((0.7, 1.5),   (0.6, 2.0),         (0.03, 0.20)),
    "gt3": ((0.9, 1.7),   (0.8, 2.5),         (0.08, 0.40)),
}


@pytest.fixture(scope="module")
def results():
    return {c: step_steer(load_car(c)) for c in BANDS}


@pytest.mark.parametrize("car", BANDS)
def test_class_bands(results, car):
    m = results[car]
    (ay_lo, ay_hi), (rg_lo, rg_hi), (ty_lo, ty_hi) = BANDS[car]
    assert ay_lo < m["ay_ss_g"] < ay_hi
    assert rg_lo < m["roll_grad_degpg"] < rg_hi
    assert ty_lo < m["t_yaw90"] < ty_hi


@pytest.mark.parametrize("car", BANDS)
def test_speed_hold(results, car):
    """The speed-hold keeps the exit speed within 3 % of the entry speed."""
    v0_kmh = load_car(car)["maneuver"]["v0"] * 3.6
    assert results[car]["v_end_kmh"] == pytest.approx(v0_kmh, rel=0.03)


# ── 3. Physical ordering between classes ─────────────────────────────
def test_ordering(results):
    """Stiffer, lighter cars roll less and respond faster in yaw."""
    rg = {c: results[c]["roll_grad_degpg"] for c in results}
    ty = {c: results[c]["t_yaw90"] for c in results}
    assert rg["f1"] < rg["fs"] < rg["gt3"]
    assert ty["f1"] < ty["gt3"]
