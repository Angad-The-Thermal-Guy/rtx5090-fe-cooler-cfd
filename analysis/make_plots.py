"""Charts for the README (light + dark versions of each, for GitHub's <picture> switch)."""
import pathlib, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import cooler_calcs as c

OUT = pathlib.Path(__file__).resolve().parents[1] / "renders" / "charts"
THEMES = {
    "light": dict(bg="#ffffff", fg="#191919", fg2="#666666", grid="#e6e6e6",
                  s=["#257de0", "#f47230", "#00b894", "#f2a600"]),
    "dark": dict(bg="#191919", fg="#efefef", fg2="#9c9c9c", grid="#333333",
                 s=["#338ced", "#e76624", "#00a888", "#d28e05"]),
}


def style(ax, T, xlabel="", ylabel="", title=""):
    ax.set_facecolor(T["bg"])
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color(T["fg2"])
    ax.tick_params(colors=T["fg2"], labelsize=10)
    ax.grid(True, color=T["grid"], lw=0.8); ax.set_axisbelow(True)
    ax.set_xlabel(xlabel, color=T["fg2"], fontsize=10.5); ax.set_ylabel(ylabel, color=T["fg2"], fontsize=10.5)
    ax.set_title(title, color=T["fg"], fontsize=12.5, loc="left", pad=12)


def fig(T, w=8, h=4.4):
    f, ax = plt.subplots(figsize=(w, h), dpi=150); f.patch.set_facecolor(T["bg"]); return f, ax


def operating_point(T, mode):
    r = c.run_core(); op = r["operating_point"]; g = c.stack_geometry()
    Q = np.linspace(0.0005, c.A["fan"]["Q_max_m3s"], 200)
    sysdp = [c.channel_dp(q / g["A_flow"], g)["dp"] for q in Q]
    f, ax = fig(T)
    cfm = Q / 4.719474e-4
    ax.plot(cfm, c.fan_dp(Q), color=T["s"][0], lw=2, label="Fan curve (assumed)")
    ax.plot(cfm, sysdp, color=T["s"][1], lw=2, label="Fin-stack system curve")
    ax.plot([op["Q_cfm"]], [op["dp"]], "o", ms=9, color=T["fg"], mec=T["bg"], mew=2, zorder=5)
    ax.annotate(f'Operating point\n{op["Q_cfm"]:.1f} CFM, {op["dp"]:.1f} Pa\nV = {op["V_ch"]:.2f} m/s, Re = {op["Re"]:.0f}',
                (op["Q_cfm"], op["dp"]), xytext=(12, 30), textcoords="offset points", color=T["fg"], fontsize=10)
    style(ax, T, "Airflow per fan (CFM)", "Static pressure (Pa)", "One fan pushing through one outer fin stack")
    ax.set_ylim(0, 50); ax.legend(frameon=False, labelcolor=T["fg"], loc="upper right")
    f.tight_layout(); f.savefig(OUT / f"operating_point_{mode}.png", facecolor=T["bg"]); plt.close(f)


def resistance(T, mode):
    net = c.run_core()["network"]; P = c.A["heat"]["power_W"]
    labels = {"R_TIM_liquid_metal": "Liquid metal TIM", "R_vapour_chamber": "Vapour chamber (through)",
              "R_heat_pipes": "Heat pipes (axial)", "R_fins_to_air": "Fins to air (eps-NTU)"}
    names = list(labels.values()); dT = [net["parts"][k] * P for k in labels]
    f, ax = fig(T, h=3.6)
    y = np.arange(len(names))[::-1]
    ax.barh(y, dT, height=0.55, color=T["s"][0])
    for yi, v, k in zip(y, dT, labels):
        ax.text(v + 0.4, yi, f"{v:.1f} K  ({net['parts'][k]*1000:.1f} mK/W)", va="center", color=T["fg"], fontsize=10)
    ax.set_yticks(y, names); style(ax, T, f"Temperature rise at {P} W (K)", "",
                                    f"Predicted die temperature {net['T_die_pred_C']:.1f} C  (inlet {c.A['ambient']['T_in_C']:.0f} C)")
    ax.set_xlim(0, max(dT) * 1.45); ax.tick_params(axis="y", colors=T["fg"])
    f.tight_layout(); f.savefig(OUT / f"resistance_network_{mode}.png", facecolor=T["bg"]); plt.close(f)


def tornado(T, mode):
    s = c.sensitivity(); rows = s["rows"]
    f, ax = fig(T, h=3.8)
    y = np.arange(len(rows))[::-1]
    for yi, r in zip(y, rows):
        lo, hi = sorted([r["low"], r["high"]])
        ax.plot([lo, hi], [yi, yi], color=T["s"][0], lw=6, solid_capstyle="round")
        ax.text(hi + 0.6, yi, f"{lo:.1f} to {hi:.1f} C", va="center", color=T["fg"], fontsize=10)
    ax.axvline(s["baseline"], color=T["fg2"], lw=1.2, ls="--")
    ax.text(s["baseline"] + 0.3, -0.75, f"baseline {s['baseline']:.1f} C", color=T["fg2"], fontsize=9.5)
    ax.set_ylim(-1.1, len(rows) - 0.4)
    ax.set_yticks(y, [r["label"] for r in rows]); ax.tick_params(axis="y", colors=T["fg"])
    style(ax, T, "Predicted die temperature (C)", "", "Which assumption matters most?  (each input varied by +/-50 %)")
    ax.set_xlim(55, 100)
    f.tight_layout(); f.savefig(OUT / f"sensitivity_{mode}.png", facecolor=T["bg"]); plt.close(f)


def mesh_budget(T, mode):
    mb = c.mesh_budget(); levels = ["coarse", "medium", "fine"]
    parts = [("channels_R", "Right-stack channels"), ("channels_C", "Centre-stack channels"),
             ("fin_plates", "Fin plates"), ("rest_estimate", "Outer air, copper, fan zone")]
    f, ax = fig(T, h=4.2)
    x = np.arange(3); bottom = np.zeros(3)
    for i, (k, lab) in enumerate(parts):
        v = np.array([mb[l][k] for l in levels]) / 1e6
        ax.bar(x, v, 0.5, bottom=bottom, color=T["s"][i], label=lab, edgecolor=T["bg"], linewidth=2)
        bottom += v
    for xi, tot in zip(x, bottom):
        ax.text(xi, tot + 0.08, f"{tot:.2f} M", ha="center", color=T["fg"], fontsize=10.5)
    for lim, lab in ((0.512, "512k (older Student cap)"), (1.048576, "~1.05M (newer Student cap)")):
        ax.axhline(lim, color=T["fg2"], lw=1, ls=":"); ax.text(2.33, lim + 0.04, lab, color=T["fg2"], fontsize=9, ha="left")
    ax.set_xlim(-0.5, 3.45)
    ax.set_xticks(x, [f"{l}\n{mb[l]['face_size_mm']} mm, N = {mb[l]['divisions']}" for l in levels])
    ax.tick_params(axis="x", colors=T["fg"])
    style(ax, T, "", "Cells (millions)", "Quarter-model mesh budget by level")
    ax.legend(frameon=False, labelcolor=T["fg"], fontsize=9.5, loc="upper left")
    f.tight_layout(); f.savefig(OUT / f"mesh_budget_{mode}.png", facecolor=T["bg"]); plt.close(f)


def stage_cells(T, mode):
    rows = c.stage_cell_estimates()
    f, ax = fig(T, h=3.6)
    y = np.arange(len(rows))[::-1]
    v = [r["cells"] / 1e6 for r in rows]
    ax.barh(y, v, height=0.55, color=T["s"][0])
    ax.set_xscale("log")
    for yi, val in zip(y, v):
        ax.text(val * 1.08, yi, f"{val:.2f} M" if val < 10 else f"{val:.0f} M", va="center", color=T["fg"], fontsize=10)
    ax.set_yticks(y, [r["stage"] for r in rows]); ax.tick_params(axis="y", colors=T["fg"])
    style(ax, T, "Estimated cells, millions (log scale). Tet rows count the fin channels only", "",
          "How each geometry decision shrank the mesh")
    ax.set_xlim(0.3, 200)
    f.tight_layout(); f.savefig(OUT / f"cells_by_stage_{mode}.png", facecolor=T["bg"]); plt.close(f)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for mode, T in THEMES.items():
        for fn in (operating_point, resistance, tornado, mesh_budget, stage_cells):
            fn(T, mode)
    print(sorted(p.name for p in OUT.iterdir()))
