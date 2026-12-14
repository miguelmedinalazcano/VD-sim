"""
vd7dof.py — transient 7DOF vehicle model (Python port of stages/02_physics/matlab).

Line-for-line mirror of vehicle_7dof.m so MATLAB and Python stay in parity.
ISO 8855 axes (x fwd, y left, z up), SI units, angles in radians.

State x (12):
    0 vx  1 vy  2 r  3 phi_dot  4 theta_dot  5 z_dot
    6 phi 7 theta 8 z  9 X  10 Y  11 psi

Usage:
    python vd7dof.py f1          # step-steer for a preset, prints metrics
"""

from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[3]
CARS = ROOT / "_config" / "cars"
OUTPUT = ROOT / "stages" / "02_physics" / "output"

G = 9.81  # [m/s²]


# ═════════════════════════════════════════════════════════════════════
# PARAMETERS
# ═════════════════════════════════════════════════════════════════════

def load_car(name: str) -> dict:
    """Load `_config/cars/<name>.json` and add derived quantities (mirrors car_params.m)."""
    raw = json.loads((CARS / f"{name}.json").read_text())
    p = {k: v for k, v in raw.items() if k != "_meta"}
    p["name"] = raw["_meta"]["name"]
    p["g"] = G
    p["a"] = p["L"] * (1 - p["wf"])                         # CoG → front axle [m]
    p["b"] = p["L"] * p["wf"]                               # CoG → rear axle  [m]
    p["msp"] = 0.90 * p["m"]                                # sprung mass [kg]
    p["Fzf_static"] = p["m"] * G * p["wf"] / 2              # [N] per front wheel
    p["Fzr_static"] = p["m"] * G * (1 - p["wf"]) / 2        # [N] per rear wheel
    p["hRC_avg"] = p["wf"] * p["hRC_f"] + (1 - p["wf"]) * p["hRC_r"]
    p["h_roll_arm"] = p["h_sprung"] - p["hRC_avg"]          # [m]
    return p


@dataclass(frozen=True)
class Driver:
    """Driver inputs as functions of (t [s], state)."""
    steer: Callable[[float, np.ndarray], float]      # [rad]
    throttle: Callable[[float, np.ndarray], float]   # [0, 1]
    brake: Callable[[float, np.ndarray], float]      # [0, 1]


# ═════════════════════════════════════════════════════════════════════
# MODEL
# ═════════════════════════════════════════════════════════════════════

def pacejka_lateral(alpha: float, Fz: float, p: dict) -> float:
    """Magic Formula lateral force [N]. alpha [rad], SAE sign (alpha > 0 → Fy < 0)."""
    Ba = p["B"] * alpha
    return -p["D"] * Fz * math.sin(p["C"] * math.atan(Ba - p["E"] * (Ba - math.atan(Ba))))


def tire_loads(p: dict, ax: float, ay: float, phi: float, theta: float, z: float,
               DF_f: float, DF_r: float) -> tuple[float, float, float, float]:
    """Per-wheel vertical loads [N] (FL, FR, RL, RR). ay > 0 → right wheels gain."""
    dFz_long = p["m"] * ax * p["h_cg"] / p["L"]
    dFz_lat_f = p["m"] * p["wf"] * ay * p["hRC_f"] / p["tf"] + p["Kphi_f"] * phi / p["tf"]
    dFz_lat_r = p["m"] * (1 - p["wf"]) * ay * p["hRC_r"] / p["tr"] + p["Kphi_r"] * phi / p["tr"]
    dFz_heave = -p["Kheave"] * z / 4
    dFz_pitch_f = -p["Ktheta"] * theta / (2 * p["L"])
    dFz_pitch_r = p["Ktheta"] * theta / (2 * p["L"])
    base_f = p["Fzf_static"] - dFz_long / 2 + DF_f / 2 + dFz_heave + dFz_pitch_f
    base_r = p["Fzr_static"] + dFz_long / 2 + DF_r / 2 + dFz_heave + dFz_pitch_r
    return (max(0.0, base_f - dFz_lat_f), max(0.0, base_f + dFz_lat_f),
            max(0.0, base_r - dFz_lat_r), max(0.0, base_r + dFz_lat_r))


def eom(t: float, x: np.ndarray, p: dict, driver: Driver) -> np.ndarray:
    """State derivative of the 7DOF model (mirror of vehicle_7dof.m)."""
    vx, vy, r, phid, thetad, zd, phi, theta, z, _, _, psi = x
    vx = max(vx, 1.0)

    delta = driver.steer(t, x)
    thr = driver.throttle(t, x)
    brk = driver.brake(t, x)

    # Aerodynamics
    q = 0.5 * p["rho"] * vx**2
    Fdrag = q * p["CdA"]
    DF = q * p["ClA"]
    DF_f, DF_r = p["aerobal"] * DF, (1 - p["aerobal"]) * DF

    # Longitudinal force (lumped) and ax estimate for load transfer
    Fx_cap = min(p["Pmax"] / vx, p["mu_long"] * (2 * p["Fzr_static"] + DF_r))
    Fx_drive = thr * Fx_cap
    Fx_brake = brk * p["mu_long"] * (p["m"] * G + DF)
    ax_est = (Fx_drive - Fx_brake - Fdrag) / p["m"]
    ay_est = vx * r

    FL, FR, RL, RR = tire_loads(p, ax_est, ay_est, phi, theta, z, DF_f, DF_r)

    # Slip angles and lateral tyre forces
    af = math.atan((vy + p["a"] * r) / vx) - delta
    ar = math.atan((vy - p["b"] * r) / vx)
    Fyf = pacejka_lateral(af, FL, p) + pacejka_lateral(af, FR, p)
    Fyr = pacejka_lateral(ar, RL, p) + pacejka_lateral(ar, RR, p)

    # Body-frame sums and rigid-body dynamics
    Fx = Fx_drive - Fx_brake - Fdrag - Fyf * math.sin(delta)
    Fy = Fyf * math.cos(delta) + Fyr
    vxd = Fx / p["m"] + vy * r
    vyd = Fy / p["m"] - vx * r
    ay = vyd + vx * r

    rd = (p["a"] * Fyf * math.cos(delta) - p["b"] * Fyr) / p["Iz"]
    phidd = (p["msp"] * ay * p["h_roll_arm"]
             - (p["Kphi_f"] + p["Kphi_r"]) * phi - p["Cphi"] * phid) / p["Ix"]
    thetadd = (p["msp"] * ax_est * p["h_cg"] - p["Ktheta"] * theta - p["Ctheta"] * thetad) / p["Iy"]
    zdd = (-DF - p["Kheave"] * z - p["Cheave"] * zd) / p["msp"]

    Xd = vx * math.cos(psi) - vy * math.sin(psi)
    Yd = vx * math.sin(psi) + vy * math.cos(psi)
    return np.array([vxd, vyd, rd, phidd, thetadd, zdd, phid, thetad, zd, Xd, Yd, r])


# ═════════════════════════════════════════════════════════════════════
# STEP-STEER MANEUVER (ISO 7401)
# ═════════════════════════════════════════════════════════════════════

def drag_feedforward(p: dict, v: float) -> float:
    """Throttle fraction that cancels aero drag at speed v [m/s]."""
    q = 0.5 * p["rho"] * v**2
    Fx_cap = min(p["Pmax"] / v, p["mu_long"] * (2 * p["Fzr_static"] + (1 - p["aerobal"]) * q * p["ClA"]))
    return q * p["CdA"] / Fx_cap


def step_steer(p: dict, v0: float | None = None, steer: float | None = None,
               throttle: str | float = "hold", tstep: float = 0.5, tend: float = 4.0) -> dict:
    """Run a step-steer and return metrics.

    throttle: "hold" (feed-forward + P speed-hold, the default) or a constant
              fraction (e.g. 0.15 to reproduce the October 2026 MATLAB run).
    """
    v0 = p["maneuver"]["v0"] if v0 is None else v0
    steer = p["maneuver"]["steer"] if steer is None else steer
    if throttle == "hold":
        ff = drag_feedforward(p, v0)
        thr_fn = lambda t, x: min(1.0, max(0.0, ff + 5 * (v0 - x[0]) / v0))
    else:
        thr_fn = lambda t, x, c=float(throttle): c
    driver = Driver(steer=lambda t, x: steer * (t >= tstep), throttle=thr_fn, brake=lambda t, x: 0.0)

    x0 = np.zeros(12)
    x0[0] = v0
    sol = solve_ivp(eom, (0.0, tend), x0, args=(p, driver), method="RK45",
                    rtol=1e-6, atol=1e-8, max_step=0.01)
    return step_metrics(sol.t, sol.y, p, tstep) | {"car": p["name"]}


def step_metrics(T: np.ndarray, Y: np.ndarray, p: dict, tstep: float) -> dict:
    """Steady-state (last 0.5 s) and transient metrics (mirror of step_metrics in MATLAB)."""
    vx, vy, r, phi = Y[0], Y[1], Y[2], Y[6]
    ay = np.gradient(vy, T) + vx * r
    ss = T > (T[-1] - 0.5)
    ay_g = float(np.mean(ay[ss]) / G)
    roll = math.degrees(float(np.mean(phi[ss])))
    post = np.where(T >= tstep)[0]
    rbase = r[post[0]]
    target = rbase + 0.9 * (np.mean(r[ss]) - rbase)
    hit = post[np.argmax(r[post] >= target)]
    return {
        "ay_ss_g": ay_g,
        "r_ss_degs": math.degrees(float(np.mean(r[ss]))),
        "beta_ss_deg": math.degrees(float(np.mean(np.arctan2(vy[ss], vx[ss])))),
        "roll_ss_deg": roll,
        "roll_grad_degpg": roll / ay_g,
        "t_yaw90": float(T[hit] - tstep),
        "v_end_kmh": float(vx[-1] * 3.6),
    }


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "f1"
    m = step_steer(load_car(name))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / f"step_steer_{name}_python.json").write_text(json.dumps(m, indent=2))
    for k, v in m.items():
        print(f"{k:>16}: {v:.4f}" if isinstance(v, float) else f"{k:>16}: {v}")
