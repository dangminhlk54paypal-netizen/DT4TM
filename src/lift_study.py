"""lift_study.py: what decides how high the disc floats? (about 10 s)

    python src/lift_study.py

1. Recomputes the TEAM 28 benchmark WITHOUT finite elements, to check em_solver.py.
2. Varies the undocumented properties of the lab device: disc alloy, number of turns, iron.

A study, not a calibration: nothing here writes to params.yaml.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.special import ellipe, ellipk

from config import Geometry, load_config
from em_solver import compute_lift_force, solve_em

MU0 = 4e-7 * np.pi
G = 9.81
HEIGHTS_MM = (3, 5, 7, 9, 12, 15)          # disc underside above the coils


# --- 1. Benchmark by coupled rings -------------------------------------------------
def mutual(a, b, d):
    """Mutual inductance of two coaxial rings, radii a and b, distance d (Maxwell)."""
    k2 = 4 * a * b / ((a + b) ** 2 + d * d)
    k = np.sqrt(k2)
    return MU0 * np.sqrt(a * b) * ((2 / k - k) * ellipk(k2) - 2 / k * ellipe(k2))


def _coil_rings(r1, r2, height, turns, nr=6, nz=30):
    r = r1 + (np.arange(nr) + 0.5) * (r2 - r1) / nr
    z = -height + (np.arange(nz) + 0.5) * height / nz
    R, Z = np.meshgrid(r, z)
    return R.ravel(), Z.ravel(), np.full(R.size, turns / R.size)


def ring_force(cfg, z0, amplitude, nr=130, nz=4):
    """Lift on the benchmark disc at height z0 [m], disc cut into nr x nz rings."""
    bm = cfg.raw["benchmark_team28_original"]
    p = cfg.plate
    h = cfg.coils["height_mm"] * 1e-3
    Rp, t = bm["plate_radius_mm"] * 1e-3, p["thickness_mm"] * 1e-3
    dr, dz = Rp / nr, t / nz
    R, Z = (x.ravel() for x in np.meshgrid((np.arange(nr) + 0.5) * dr,
                                           z0 + (np.arange(nz) + 0.5) * dz))
    L = mutual(R[:, None], R[None], np.where(np.eye(R.size), 1e-9, np.abs(Z[:, None] - Z[None])))
    g = 0.2235 * (dr + dz)                  # mean distance inside one rectangular ring
    np.fill_diagonal(L, MU0 * R * (np.log(8 * np.maximum(R, g) / g) - 2))
    res = 2 * np.pi * R / (p["sigma_S_per_m"] * dr * dz)

    inner = _coil_rings(bm["inner_r_inner_mm"] * 1e-3, bm["inner_r_outer_mm"] * 1e-3, h, bm["inner_turns"])
    outer = _coil_rings(bm["outer_r_inner_mm"] * 1e-3, bm["outer_r_outer_mm"] * 1e-3, h, -bm["outer_turns"])
    rc, zc, n = (np.concatenate(x) for x in zip(inner, outer))

    def coupling(dz_):
        return (mutual(R[:, None], rc[None], Z[:, None] + dz_ - zc[None]) * n).sum(1)

    i = np.linalg.solve(np.diag(res) + 1j * cfg.omega * L, -1j * cfg.omega * coupling(0.0) * amplitude)
    dM = (coupling(1e-5) - coupling(-1e-5)) / 2e-5
    return 0.5 * np.real(i * amplitude) @ dM


def benchmark():
    cfg = load_config()
    bm = cfg.raw["benchmark_team28_original"]
    p = cfg.plate
    weight = p["rho_kg_per_m3"] * np.pi * (bm["plate_radius_mm"] * 1e-3) ** 2 * p["thickness_mm"] * 1e-3 * G
    z = np.array([4, 6, 8, 10, 12, 14, 16, 18.0])
    print("TEAM 28 benchmark, coupled rings instead of finite elements")
    for label, amp in (("20 A as amplitude", bm["current_A"]), ("20 A as RMS", bm["current_A"] * np.sqrt(2))):
        ratio = np.array([ring_force(cfg, h * 1e-3, amp) for h in z]) / weight
        print(f"  {label:18s} floats at {np.interp(1, ratio[::-1], z[::-1]):4.1f} mm"
              f"   (published measurement: {bm['expected_levitation_height_mm']} mm)")


# --- 2. The lab device ---------------------------------------------------------------
def _sweep(case):
    """Lift/weight, impedance without wire resistance, at every height, for one set of materials."""
    sigma_disc, mu_iron = case
    ratio, x = [], []
    for z in HEIGHTS_MM:
        cfg = load_config()
        cfg.raw["plate_material"].update(sigma_S_per_m=sigma_disc, z_bottom_mm=float(z))
        for part in ("iron_core", "outer_iron_ring"):
            cfg.raw[part]["mu_r"] = mu_iron
        g = cfg.geometry
        cfg.geometry = Geometry(plate_radius_m=g.plate_radius_m, plate_thickness_m=g.plate_thickness_m,
                                plate_z_bottom_m=z * 1e-3)
        res = solve_em(cfg, I_amplitude=cfg.I_peak)
        weight = cfg.plate["rho_kg_per_m3"] * np.pi * g.plate_radius_m ** 2 * g.plate_thickness_m * G
        ratio.append(compute_lift_force(cfg, res=res) / weight)
        flux = 0.0
        for e, tri in enumerate(res["tris"]):
            rc, area, _, js = res["ridge"][e]
            if js:
                c = cfg.coils["inner" if js > 0 else "outer"]
                section = (c["r_outer_mm"] - c["r_inner_mm"]) * cfg.coils["height_mm"] * 1e-6
                flux += np.sign(js) * c["turns"] / section * 2 * np.pi * rc * sum(res["A"][k] for k in tri) / 3 * area
        x.append(1j * cfg.omega * flux / cfg.I_peak)
    return case, np.array(ratio), np.array(x)


def device(coil_ohm=7.0):
    z = np.array(HEIGHTS_MM, float)
    t = load_config().plate["thickness_mm"]
    cases = [(3.4e7, 1000.0), (3.4e7, 100.0), (3.4e7, 3000.0), (2.9e7, 1000.0), (2.4e7, 1000.0)]
    print("\nLab device at 5 A. Measured: visible gap 7 to 8 mm, impedance 38.0 to 38.5 ohm")
    print("  disc MS/m   iron mu_r   turns   visible gap   impedance")
    with ProcessPoolExecutor(max_workers=3) as pool:
        for (sigma, mu), ratio, x in pool.map(_sweep, cases):
            for turns in (1.0, 0.93):       # force and inductance both grow with turns squared
                height = np.interp(0, np.log(ratio * turns ** 2)[::-1], z[::-1], left=np.nan, right=np.nan)
                imp = abs(coil_ohm + turns ** 2 * np.interp(5, z, x.real) + 1j * turns ** 2 * np.interp(5, z, x.imag))
                print(f"  {sigma / 1e6:8.0f} {mu:11.0f} {turns:7.0%} {height + t:10.1f} mm {imp:9.1f} ohm")


if __name__ == "__main__":
    benchmark()
    device()
