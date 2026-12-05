"""Set up, run and post-process the quarter-model case in Ansys Fluent from cfd/case.yaml.

STATUS: written but NOT yet executed. It follows the PyFluent settings API (ansys-fluent-core 0.2x,
Fluent 2025 R2). Object paths can differ slightly between releases - if a line fails, the error names
the object; fix that path and re-run. Every value it sets is in cfd/case.yaml, so the case is fully
documented even before it runs.

Usage:
    python cfd/pyfluent/setup_and_run.py --mesh medium [--iterations 1500] [--gui]
Writes:
    cfd/runs/<level>/quarter_<level>.cas.h5 / .dat.h5 and the report values into results/results.yaml
"""
from __future__ import annotations
import argparse, fnmatch, pathlib, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
CASE = yaml.safe_load((ROOT / "cfd" / "case.yaml").read_text())


def launch(gui: bool):
    import ansys.fluent.core as pyfluent
    f = CASE["fluent"]
    ui = pyfluent.UIMode.GUI if gui else pyfluent.UIMode.NO_GUI
    return pyfluent.launch_fluent(precision=f["precision"], processor_count=f["processes"],
                                  dimension=3, mode="solver", ui_mode=ui)


def zones_matching(names, patterns):
    return [n for n in names if any(fnmatch.fnmatch(n.lower(), p) for p in patterns)]


def setup(solver, mesh_file):
    s = solver.settings if hasattr(solver, "settings") else solver
    s.file.read_mesh(file_name=str(mesh_file))
    s.mesh.check()
    s.setup.general.solver.type = "pressure-based"
    s.setup.general.solver.time = "steady"
    s.setup.models.energy.enabled = True
    s.setup.models.viscous.model = "k-omega"
    s.setup.models.viscous.k_omega_model = "sst"

    # ---- materials
    m = CASE["materials"]
    air = s.setup.materials.fluid["air"]
    air.density.option = "incompressible-ideal-gas"
    for name in ("aluminium_fin", "copper"):
        s.setup.materials.solid.create(name)
        mat = s.setup.materials.solid[name]
        mat.density.value = m[name]["rho"]; mat.specific_heat.value = m[name]["cp"]
        mat.thermal_conductivity.value = m[name]["k"]
    for name in ("heat_pipe_effective", "vapour_chamber_effective"):
        s.setup.materials.solid.create(name)
        mat = s.setup.materials.solid[name]
        mat.density.value = m[name]["rho"]; mat.specific_heat.value = m[name]["cp"]
        kx, ky, kz = m[name]["k_orthotropic"]
        mat.thermal_conductivity.option = "orthotropic"
        mat.thermal_conductivity.orthotropic = {"direction_0": [1, 0, 0], "direction_1": [0, 1, 0],
                                                "conductivity_0": kx, "conductivity_1": ky, "conductivity_2": kz}

    # ---- cell zones
    solids = list(s.setup.cell_zone_conditions.solid.keys())
    for pattern, mat in CASE["cell_zones"]["solid"].items():
        for z in zones_matching(solids, [pattern]):
            s.setup.cell_zone_conditions.solid[z].material = mat

    # ---- boundary conditions
    bc, c = s.setup.boundary_conditions, CASE["boundary_conditions"]
    inl = bc.pressure_inlet["inlet"]
    inl.momentum.gauge_total_pressure.value = c["inlet"]["gauge_total_pressure_Pa"]
    inl.thermal.total_temperature.value = c["inlet"]["T_C"] + 273.15
    for name in ("outlet", "open_x", "open_y"):
        po = bc.pressure_outlet[name]
        po.momentum.gauge_pressure.value = 0
        po.thermal.backflow_total_temperature.value = c[name]["backflow_T_C"] + 273.15
    for name in ("sym_x0", "sym_y0"):
        bc.set_zone_type(zone_list=[name], new_type="symmetry")
    hs = bc.wall["heat_source"]
    hs.thermal.thermal_condition = "Heat Flux"
    hs.thermal.heat_flux.value = c["heat_source"]["heat_flux_W_m2"]
    bc.set_zone_type(zone_list=["fan"], new_type="fan")
    fan = bc.fan["fan"]
    fan.pressure_jump_polynomial = c["fan"]["pressure_jump_polynomial"]   # see docs/04 if this path differs
    fan.limit_polynomial_velocity_range = True
    fan.min_velocity, fan.max_velocity = c["fan"]["velocity_limits_m_s"]

    # ---- methods
    meth = CASE["methods"]
    s.solution.methods.p_v_coupling.flow_scheme = "Coupled"
    s.solution.methods.pseudo_time_method.formulation.coupled_solver = "global-time-step"
    s.solution.methods.spatial_discretization.gradient_scheme = "least-square-cell-based"

    # ---- report definitions (named as in results/results.yaml)
    rd = s.solution.report_definitions
    rd.surface.create("t_die_max"); rd.surface["t_die_max"].report_type = "surface-facetmax"
    rd.surface["t_die_max"].field = "temperature"; rd.surface["t_die_max"].surface_names = ["heat_source"]
    rd.surface.create("t_die_avg"); rd.surface["t_die_avg"].report_type = "surface-areaavg"
    rd.surface["t_die_avg"].field = "temperature"; rd.surface["t_die_avg"].surface_names = ["heat_source"]
    rd.flux.create("fan_mass_flow"); rd.flux["fan_mass_flow"].boundaries = ["fan"]
    rd.flux.create("heat_out"); rd.flux["heat_out"].report_type = "flux-heattransfer"
    rd.flux["heat_out"].boundaries = ["outlet", "open_x", "open_y", "inlet"]
    return s


def run(s, iterations):
    s.solution.initialization.hybrid_initialize()
    s.solution.run_calculation.iterate(iter_count=iterations)


def collect(s, level):
    out = {}
    for name in ("t_die_max", "t_die_avg", "fan_mass_flow", "heat_out"):
        try:
            v = s.solution.report_definitions.compute(report_defs=[name])
            out[name] = float(list(v[0].values())[0][0])
        except Exception as exc:                    # keep going; the YAML shows what is missing
            out[name] = None; print(f"[warn] {name}: {exc}")
    path = ROOT / "results" / "results.yaml"
    data = yaml.safe_load(path.read_text())
    lv = data["mesh_levels"][level]
    if out["t_die_max"] is not None: lv["T_die_max_C"] = out["t_die_max"] - 273.15
    if out["t_die_avg"] is not None: lv["T_die_avg_C"] = out["t_die_avg"] - 273.15
    if out["fan_mass_flow"] is not None: lv["fan_mass_flow_kg_s_quarter"] = out["fan_mass_flow"]
    if out["heat_out"] is not None: lv["heat_out_W_quarter"] = out["heat_out"]
    path.write_text(yaml.safe_dump(data, sort_keys=False))
    print("results.yaml updated:", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", choices=list(CASE["mesh_levels"]), default="coarse")
    ap.add_argument("--iterations", type=int, default=CASE["run"]["iterations"])
    ap.add_argument("--gui", action="store_true")
    a = ap.parse_args()
    mesh = ROOT / "cfd" / CASE["mesh_levels"][a.mesh]["file"]
    if not mesh.exists():
        sys.exit(f"mesh not found: {mesh}  (export it from Ansys Meshing first - docs/03)")
    solver = launch(a.gui)
    s = setup(solver, mesh)
    run(s, a.iterations)
    outdir = ROOT / "cfd" / "runs" / a.mesh; outdir.mkdir(parents=True, exist_ok=True)
    s.file.write(file_type="case-data", file_name=str(outdir / f"quarter_{a.mesh}.cas.h5"))
    collect(s, a.mesh)
    solver.exit()
