"""Hand calculations that predict what the Fluent model should show.

Everything is first-principles + standard correlations so it can be checked by hand:

  1. Channel geometry        -> flow area, hydraulic diameter, wetted area
  2. System curve            -> Shah & London apparent friction (developing laminar flow) + minor losses
  3. Fan operating point     -> intersection with the (assumed) fan curve
  4. Heat transfer           -> Stephan's developing-flow Nusselt correlation, fin efficiency, epsilon-NTU
  5. Thermal resistance path -> die -> liquid metal -> vapour chamber -> heat pipes -> fins -> air
  6. Dimensionless checks    -> Re, Ri, Bi, y+, entry lengths
  7. Mesh budget             -> cell counts for the three planned mesh levels

Run:  python analysis/cooler_calcs.py   (prints a report and writes analysis/hand_calcs.json)
"""
from __future__ import annotations
import json, math, pathlib
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
G = yaml.safe_load((ROOT / "params" / "cooler.yaml").read_text())
A = yaml.safe_load((ROOT / "analysis" / "assumptions.yaml").read_text())
mm = 1e-3


# ------------------------------------------------------------------ 1. geometry
def stack_geometry():
    o, f = G["fin_stacks"]["outer"], G["fins"]
    n_ch = 46                                   # whole slots that fit (see cad/build_cooler.py)
    gap, L_y, H = f["slot_width"] * mm, f["slot_length_y"] * mm, o["height_z"] * mm
    t_fin = (f["pitch"] - f["slot_width"]) * mm
    A_ch = gap * L_y
    Dh = 4 * A_ch / (2 * (gap + L_y))
    hp = G["heat_pipes"]; d_hp = hp["diameter"] * mm
    holes = hp["count"] * math.pi * d_hp ** 2 / 4
    A_wet = n_ch * (2 * (L_y * H - holes) + hp["count"] * math.pi * d_hp * gap)
    return dict(n_ch=n_ch, gap=gap, L_y=L_y, H=H, t_fin=t_fin, A_ch=A_ch, A_flow=n_ch * A_ch, Dh=Dh,
                Dh_plates=2 * gap, A_wet=A_wet, sigma=gap / (f["pitch"] * mm),
                blockage=hp["count"] * d_hp / L_y)


# ------------------------------------------------------------------ 2. friction + system curve
def fapp_Re_parallel_plates(x_plus: float) -> float:
    """Shah & London (1978) apparent Fanning friction x Re for developing flow between parallel plates.
    Limits: x+ -> inf gives 24 (fully developed); x+ -> 0 gives 3.44/sqrt(x+)."""
    a = 3.44 / math.sqrt(x_plus)
    return a + (24.0 + 0.674 / (4 * x_plus) - a) / (1 + 0.000029 * x_plus ** -2)


def channel_dp(V, g=None, air=None):
    g = g or stack_geometry(); air = air or A["air"]
    Re = air["rho"] * V * g["Dh_plates"] / air["mu"]
    x_plus = g["H"] / (g["Dh_plates"] * Re)
    f_app = fapp_Re_parallel_plates(x_plus) / Re
    q = 0.5 * air["rho"] * V ** 2
    K = A["losses"]["K_entry"] + A["losses"]["K_exit"] + A["losses"]["K_heat_pipe_row"]
    dp_fric = 4 * f_app * g["H"] / g["Dh_plates"] * q
    return dict(Re=Re, x_plus=x_plus, f_app=f_app, dp_fric=dp_fric, dp_minor=K * q, dp=dp_fric + K * q)


def fan_dp(Q):
    f = A["fan"]
    return f["p_max_Pa"] * (1 - (Q / f["Q_max_m3s"]) ** 2)


def operating_point():
    g = stack_geometry()
    lo, hi = 1e-6, A["fan"]["Q_max_m3s"]
    for _ in range(200):                       # bisection on fan(Q) - system(Q) = 0
        Q = 0.5 * (lo + hi)
        if fan_dp(Q) - channel_dp(Q / g["A_flow"], g)["dp"] > 0:
            lo = Q
        else:
            hi = Q
    V = Q / g["A_flow"]
    return dict(Q_m3s=Q, Q_cfm=Q / 4.719474e-4, V_ch=V, **channel_dp(V, g))


# ------------------------------------------------------------------ 4. heat transfer
def nusselt_stephan(x_star, Pr):
    """Mean Nu for simultaneously developing flow between isothermal parallel plates (Stephan, in Shah & London).
    x* = L / (Dh Re Pr). Fully developed limit 7.54-7.55."""
    return 7.55 + 0.024 * x_star ** -1.14 / (1 + 0.0358 * Pr ** 0.17 * x_star ** -0.64)


def fin_efficiency(h, t, k, L):
    m = math.sqrt(2 * h / (k * t))
    return math.tanh(m * L) / (m * L), m


def heat_transfer(op):
    g, air, mat = stack_geometry(), A["air"], A["materials"]
    x_star = g["H"] / (g["Dh_plates"] * op["Re"] * air["Pr"])
    Nu = nusselt_stephan(x_star, air["Pr"])
    h = Nu * air["k"] / g["Dh_plates"]
    # fins are fed by the pipe row at z = -11: 29 mm above it, 7 mm below it
    z_top, z_bot = (18 - (-11)) * mm, (-11 - (-18)) * mm
    eta_top, m = fin_efficiency(h, g["t_fin"], mat["aluminium_fin_k"], z_top)
    eta_bot, _ = fin_efficiency(h, g["t_fin"], mat["aluminium_fin_k"], z_bot)
    eta = (eta_top * z_top + eta_bot * z_bot) / (z_top + z_bot)
    mdot = air["rho"] * op["Q_m3s"]
    NTU = h * eta * g["A_wet"] / (mdot * air["cp"])
    eps = 1 - math.exp(-NTU)
    R_sink_stack = 1 / (mdot * air["cp"] * eps)          # base-to-inlet resistance of one stack
    return dict(x_star=x_star, Nu=Nu, h=h, m=m, eta_top=eta_top, eta_bot=eta_bot, eta=eta,
                mdot=mdot, NTU=NTU, eps=eps, R_sink_stack=R_sink_stack, R_sink=R_sink_stack / 2)


# ------------------------------------------------------------------ 5. resistance network
def resistance_network(ht):
    mat, P = A["materials"], A["heat"]["power_W"]
    pd = G["pedestal"]; A_src = pd["length_x"] * pd["width_y"] * mm ** 2
    R_tim = mat["liquid_metal_blt_um"] * 1e-6 / (mat["liquid_metal_k"] * A_src)
    t_vc = (G["vapour_chamber"]["thickness"] + pd["thickness"]) * mm
    R_vc = t_vc / (mat["vc_k_through"] * A_src)
    hp = G["heat_pipes"]; A_hp = math.pi * (hp["diameter"] * mm) ** 2 / 4
    L_transport = (G["fin_stacks"]["outer"]["centre_x"] - G["vapour_chamber"]["length_x"] / 4) * mm  # VC quarter-point -> stack centre
    R_hp_one = L_transport / (mat["heat_pipe_k_axial"] * A_hp)
    R_hp = R_hp_one / (hp["count"] * 2)        # 5 pipes, each carrying heat both ways (L and R)
    parts = {"R_TIM_liquid_metal": R_tim, "R_vapour_chamber": R_vc, "R_heat_pipes": R_hp, "R_fins_to_air": ht["R_sink"]}
    R_total = sum(parts.values())
    T_in = A["ambient"]["T_in_C"]
    return dict(parts=parts, R_total=R_total, T_die_pred_C=T_in + P * R_total,
                dT_air_C=P / (2 * ht["mdot"] * A["air"]["cp"]), A_source_m2=A_src)


# ------------------------------------------------------------------ 6. dimensionless checks
def checks(op, ht, net):
    g, air, mat = stack_geometry(), A["air"], A["materials"]
    tau = 6 * air["mu"] * op["V_ch"] / g["gap"]               # laminar plates, fully developed
    u_tau = math.sqrt(tau / air["rho"]); nu = air["mu"] / air["rho"]
    beta = 1 / (A["ambient"]["T_in_C"] + 273.15 + 10)
    Ri = 9.81 * beta * 40 * g["H"] / op["V_ch"] ** 2
    Bi = ht["h"] * (g["t_fin"] / 2) / mat["aluminium_fin_k"]
    return dict(Re_channel=op["Re"], L_hydro_mm=0.05 * op["Re"] * g["Dh_plates"] / mm,
                L_thermal_mm=0.05 * op["Re"] * air["Pr"] * g["Dh_plates"] / mm, fin_height_mm=g["H"] / mm,
                tau_wall_Pa=tau, u_tau=u_tau, y_for_yplus1_mm=nu / u_tau / mm, Richardson=Ri, Biot_fin=Bi)


# ------------------------------------------------------------------ 7. mesh budget (quarter model)
def mesh_budget():
    sec_R = 59.5 * 32 - (2 * math.pi * 16 + math.pi * 16 / 2)          # mm2 channel YZ section, right stack (below z = 14)
    seg = 16 * math.acos(0.25) - math.sqrt(15)
    sec_C = 59.5 * 30 - 2.5 * (math.pi * 16 - seg)
    levels = {"coarse": (1.5, 6, 0.30), "medium": (1.0, 8, 0.40), "fine": (0.7, 12, 0.80)}
    out = {}
    for name, (s, n, rest_M) in levels.items():
        chR = sec_R / s ** 2 * n * 46; chC = sec_C / s ** 2 * n * 25
        fins = sec_R / s ** 2 * 2 * 47 + sec_C / s ** 2 * 2 * 26
        tot = chR + chC + fins + rest_M * 1e6
        out[name] = dict(face_size_mm=s, divisions=n, channels_R=chR, channels_C=chC, fin_plates=fins,
                         rest_estimate=rest_M * 1e6, total=tot)
    a = 0.75 / sum(3 ** (i / 4) for i in range(5))
    out["first_cell_mm_bias3_N10"] = a
    names = ["coarse", "medium", "fine"]
    out["refinement_ratios"] = [(out[names[i + 1]]["total"] / out[names[i]]["total"]) ** (1 / 3) for i in range(2)]
    tet = 0.3 ** 3 / (6 * math.sqrt(2))
    out["tet_cells_if_unswept_channels"] = (46 * 1.5 * 59.5 * 36 + 25 * 1.5 * 59.5 * 30) / tet
    return out


def run():
    g = stack_geometry(); op = operating_point(); ht = heat_transfer(op); net = resistance_network(ht)
    return dict(geometry=g, operating_point=op, heat_transfer=ht, network=net, checks=checks(op, ht, net),
                mesh_budget=mesh_budget(), assumptions=A)


def _fmt(x):
    return f"{x:.4g}" if isinstance(x, float) else str(x)


# ------------------------------------------------------------------ 8. sensitivity + stage estimates
def sensitivity(factor=0.5):
    """T_die for each uncertain input at (1 - factor) and (1 + factor) of its baseline."""
    import copy
    global A
    base_A = copy.deepcopy(A)
    keys = [("materials", "vc_k_through", "VC through-plane k"),
            ("materials", "heat_pipe_k_axial", "Heat-pipe axial k"),
            ("fan", "p_max_Pa", "Fan shut-off pressure"),
            ("fan", "Q_max_m3s", "Fan free delivery"),
            ("losses", "K_heat_pipe_row", "Pipe-row loss K"),
            ("materials", "liquid_metal_k", "Liquid-metal k")]
    base = run()["network"]["T_die_pred_C"]
    rows = []
    for sec, key, label in keys:
        vals = []
        for s in (1 - factor, 1 + factor):
            A = copy.deepcopy(base_A); A[sec][key] = base_A[sec][key] * s
            vals.append(run_core()["network"]["T_die_pred_C"])
        rows.append(dict(label=label, low=vals[0], high=vals[1], swing=abs(vals[1] - vals[0])))
    A = base_A
    return dict(baseline=base, factor=factor, rows=sorted(rows, key=lambda r: -r["swing"]))


def run_core():
    g = stack_geometry(); op = operating_point(); ht = heat_transfer(op); net = resistance_network(ht)
    return dict(operating_point=op, heat_transfer=ht, network=net)


def stage_cell_estimates():
    tet05 = 0.5 ** 3 / (6 * math.sqrt(2))
    full_ch = 2 * 46 * 1.5 * 119 * 36 + 50 * 1.5 * 119 * 30
    quarter_ch = full_ch / 4
    mb = mesh_budget()
    return [dict(stage="S2 full model, tets", cells=full_ch / tet05),
            dict(stage="S3 quarter, tets", cells=quarter_ch / tet05),
            dict(stage="S4 quarter, swept (fine)", cells=mb["fine"]["total"]),
            dict(stage="S4 quarter, swept (medium)", cells=mb["medium"]["total"]),
            dict(stage="S4 quarter, swept (coarse)", cells=mb["coarse"]["total"])]


def optimal_plate_spacing(dp=None):
    """Bejan & Sciubba (1992): optimal spacing of parallel plates cooled by forced flow at fixed pressure drop,
    S_opt / L = 2.7 * Be^(-1/4), Be = dp L^2 / (mu alpha).  Uses the predicted stack pressure drop."""
    air, g = A["air"], stack_geometry()
    dp = dp if dp is not None else operating_point()["dp"]
    alpha = air["k"] / (air["rho"] * air["cp"])
    Be = dp * g["H"] ** 2 / (air["mu"] * alpha)
    S = 2.7 * g["H"] * Be ** -0.25
    return dict(Be=Be, S_opt_mm=S / mm, actual_gap_mm=g["gap"] / mm, ratio=g["gap"] / S)


if __name__ == "__main__":
    r = run()
    for sec in ("geometry", "operating_point", "heat_transfer", "checks"):
        print(f"\n[{sec}]")
        for k, v in r[sec].items():
            print(f"  {k:24s} {_fmt(v)}")
    print("\n[network]")
    for k, v in r["network"]["parts"].items():
        print(f"  {k:24s} {v:.4f} K/W  ({v*A['heat']['power_W']:.1f} K at {A['heat']['power_W']} W)")
    print(f"  {'R_total':24s} {r['network']['R_total']:.4f} K/W")
    print(f"  {'T_die_pred_C':24s} {r['network']['T_die_pred_C']:.1f}")
    print(f"  {'dT_air_C':24s} {r['network']['dT_air_C']:.2f}")
    print("\n[mesh_budget]")
    for k, v in r["mesh_budget"].items():
        print(f"  {k:24s} {v if not isinstance(v, dict) else {kk: round(vv) if isinstance(vv, float) and vv > 100 else vv for kk, vv in v.items()}}")
    r["optimal_spacing"] = optimal_plate_spacing(); r["sensitivity"] = sensitivity(); r["stage_cells"] = stage_cell_estimates()
    print("\n[optimal_spacing]", {k: round(v, 3) for k, v in r["optimal_spacing"].items()})
    (ROOT / "analysis" / "hand_calcs.json").write_text(json.dumps(r, indent=1, default=float))

