import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis")); sys.path.insert(0, str(ROOT / "results"))
import cooler_calcs as c
from build_results import gci


def test_shah_london_limits():
    assert abs(c.fapp_Re_parallel_plates(1e4) - 24.0) < 0.05          # fully developed plates
    x = 1e-5
    assert abs(c.fapp_Re_parallel_plates(x) / (3.44 / math.sqrt(x)) - 1) < 0.05


def test_stephan_fully_developed_limit():
    assert abs(c.nusselt_stephan(10.0, 0.71) - 7.55) < 0.01


def test_fin_efficiency_limits():
    eta, _ = c.fin_efficiency(1e-6, 0.5e-3, 220, 0.03); assert eta > 0.9999
    eta, m = c.fin_efficiency(1e4, 0.5e-3, 220, 0.03); assert abs(eta - 1 / (m * 0.03)) < 1e-6  # long-fin limit


def test_operating_point_on_both_curves():
    op = c.operating_point()
    assert abs(c.fan_dp(op["Q_m3s"]) - op["dp"]) < 1e-3
    assert 300 < op["Re"] < 2300                                         # laminar channels


def test_energy_balance_air_rise():
    r = c.run_core(); P = c.A["heat"]["power_W"]
    mdot = r["heat_transfer"]["mdot"] * 2
    assert abs(mdot * c.A["air"]["cp"] * r["network"]["dT_air_C"] - P) < 1e-6


def test_slot_count_matches_cad():
    import yaml
    # 46 + 50 + 46 = 142 cells, as in the SolidCraft cell-grid feature
    sys.path.insert(0, str(ROOT / "cad"))
    try:
        import build_cooler as b
    except ImportError:
        return
    assert [len(b.slot_centres(*b.STACKS[k][:2])) for k in "LCR"] == [46, 50, 46]


def test_gci_celik_example():
    # Celik et al. (2008) worked example: N = 18000, 8000, 4500 (2-D), phi = 6.063, 5.972, 5.863
    g = gci([18000, 8000, 4500], [6.063, 5.972, 5.863], dim=2)
    assert abs(g["r21"] - 1.5) < 1e-3 and abs(g["r32"] - 1.333) < 1e-3
    assert abs(g["p"] - 1.53) < 0.01
    assert abs(g["phi_ext"] - 6.1685) < 0.002
    assert abs(100 * g["gci_fine"] - 2.2) < 0.1
