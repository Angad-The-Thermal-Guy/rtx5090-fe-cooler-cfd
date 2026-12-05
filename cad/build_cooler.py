"""Parametric rebuild of the RTX 5090 FE-style cooler and its CFD-prepared quarter model.

Reads params/cooler.yaml and builds every stage of the geometry evolution:

    S0  original CAD           (fins, vapour chamber + pedestal, 5 heat pipes, fan scoops, M3 holes)  -> stages["v0"]
    S1  defeatured solids      (M3 mount holes removed)                                              -> stages["v1"]
    S2  flow domain            (fan zones + enclosure, fluid = box - solids)
    S3  quarter model          (symmetry planes x = 0 and y = 0)
    S4  sweep decomposition    (71 channel slabs, 73 fin plates, rims, fin tips) = Geometry V1      -> stages["v4_quarter_split"]
    Geometry V2 (work in progress): v2_scoop_capped() - channels capped by the scoop sphere

Run:  python cad/build_cooler.py            -> builds, verifies volumes, exports STEP/STL
"""
from __future__ import annotations
import json, math, pathlib, sys, time
import yaml
import cadquery as cq

ROOT = pathlib.Path(__file__).resolve().parents[1]
P = yaml.safe_load((ROOT / "params" / "cooler.yaml").read_text())
V = cq.Vector


def box(x0, x1, y0, y1, z0, z1) -> cq.Solid:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cbox(cx, cy, cz, lx, ly, lz) -> cq.Solid:
    return box(cx - lx / 2, cx + lx / 2, cy - ly / 2, cy + ly / 2, cz - lz / 2, cz + lz / 2)


def cyl_x(y, z, r, x0, x1) -> cq.Solid:
    return cq.Solid.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def sphere(c, r) -> cq.Solid:
    return cq.Solid.makeSphere(r, V(*c), angleDegrees1=-90, angleDegrees2=90)


def compound(solids):
    return cq.Compound.makeCompound(list(solids))


def volume(shape, eps=1e-7) -> float:
    """Volume with a tight integration tolerance (OCC's default is too loose on the
    small spherical patches the fan scoop leaves on each fin)."""
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(shape.wrapped, p, eps, False)
    return p.Mass()


# ---------------------------------------------------------------- derived numbers
fs, fin = P["fin_stacks"], P["fins"]
O, C = fs["outer"], fs["centre"]
half_slot = fin["slot_width"] / 2


def slot_centres(x_lo, x_hi):
    """Odd-integer lattice (pitch 2, anchor 1) - only whole slots that fit inside the field."""
    p, a = fin["pitch"], fin["anchor_x"]
    lo, hi = x_lo + fin["field_inset_x"] + half_slot, x_hi - fin["field_inset_x"] - half_slot
    k0, k1 = math.ceil((lo - a) / p), math.floor((hi - a) / p)
    return [a + k * p for k in range(k0, k1 + 1)]


STACKS = {
    "L": (-O["centre_x"] - O["length_x"] / 2, -O["centre_x"] + O["length_x"] / 2, O["centre_z"], O["height_z"]),
    "R": (O["centre_x"] - O["length_x"] / 2, O["centre_x"] + O["length_x"] / 2, O["centre_z"], O["height_z"]),
    "C": (-C["length_x"] / 2, C["length_x"] / 2, C["centre_z"], C["height_z"]),
}
HP = P["heat_pipes"]
PIPE_Y = [(i - (HP["count"] - 1) / 2) * HP["pitch_y"] for i in range(HP["count"])]
RP = HP["diameter"] / 2
SC = P["fan_scoop"]


def fin_stack(key, mount_holes=True):
    x0, x1, zc, h = STACKS[key]
    s = box(x0, x1, -fs["outer"]["width_y"] / 2, fs["outer"]["width_y"] / 2, zc - h / 2, zc + h / 2)
    ly = fin["slot_length_y"] / 2
    slots = [box(c - half_slot, c + half_slot, -ly, ly, zc - h / 2 - 1, zc + h / 2 + 1) for c in slot_centres(x0, x1)]
    s = s.cut(compound(slots))
    bores = [cyl_x(y, HP["z"], RP, -200, 200) for y in PIPE_Y]
    s = s.cut(compound(bores))
    if key in "LR":
        sx = -O["centre_x"] if key == "L" else O["centre_x"]
        s = s.cut(sphere((sx, 0, SC["centre_z"]), SC["sphere_radius"]))
    return s


def vapour_chamber(mount_holes=True):
    vc, pd = P["vapour_chamber"], P["pedestal"]
    s = cbox(0, 0, vc["centre_z"], vc["length_x"], vc["width_y"], vc["thickness"])
    s = s.fuse(cbox(0, 0, pd["centre_z"], pd["length_x"], pd["width_y"], pd["thickness"])).clean()
    s = s.cut(compound([cyl_x(y, HP["z"], RP, -200, 200) for y in PIPE_Y]))
    if mount_holes:
        mh = P["mount_holes"]; d = mh["spacing"] / 2
        holes = [cq.Solid.makeCylinder(mh["diameter"] / 2, 7, V(sx * d, sy * d, -18.5)) for sx in (-1, 1) for sy in (-1, 1)]
        s = s.cut(compound(holes))
    return s


def heat_pipes():
    return [cyl_x(y, HP["z"], RP, -HP["length"] / 2, HP["length"] / 2) for y in PIPE_Y]


def solids(mount_holes):
    b = {f"Fins_{k}": fin_stack(k) for k in "LCR"}
    b["VaporChamber"] = vapour_chamber(mount_holes)
    for i, p in enumerate(heat_pipes(), 1):
        b[f"HeatPipe_{i}"] = p
    return b


def fan_zones():
    c = P["cfd"]; z0 = O["centre_z"] + O["height_z"] / 2 + c["fan_zone_gap"]
    return {f"FanZone_{k}": cq.Solid.makeCylinder(c["fan_zone_diameter"] / 2, c["fan_zone_thickness"], V(sx, 0, z0))
            for k, sx in (("L", -O["centre_x"]), ("R", O["centre_x"]))}


def domain_bounds():
    c = P["cfd"]; xh = HP["length"] / 2 + c["domain_margin_xy"]; yh = O["width_y"] / 2 + c["domain_margin_xy"]
    zlo = P["pedestal"]["centre_z"] - P["pedestal"]["thickness"] / 2 - c["domain_margin_z"]
    zhi = O["centre_z"] + O["height_z"] / 2 + c["domain_margin_z"]
    return -xh, xh, -yh, yh, zlo, zhi


def quarter(shape):
    x0, x1, y0, y1, z0, z1 = domain_bounds()
    return shape.intersect(box(0, x1 + 1, 0, y1 + 1, z0 - 1, z1 + 1))


def build(verbose=True):
    t = time.time(); log = (lambda *a: print(*a, flush=True)) if verbose else (lambda *a: None)
    v0 = solids(mount_holes=True); log(f"v0 built {time.time()-t:.1f}s")
    v1 = dict(v0); v1["VaporChamber"] = vapour_chamber(mount_holes=False)
    fz = fan_zones()
    # quarter model (v3) - fluid built directly in the quarter to save time
    q = {}
    for n, s in {**v1, **fz}.items():
        r = quarter(s)
        if r.Volume() > 1e-6:
            q[n] = r
    x0, x1, y0, y1, z0, z1 = domain_bounds()
    enc = box(0, x1, 0, y1, z0, z1)
    q["Fluid_OuterAir"] = enc.cut(*list(q.values()))  # separate tools: they touch (pipes in bores)
    log(f"v3 quarter + fluid {time.time()-t:.1f}s")
    # v4 decomposition
    sp = P["cfd"]["split"]
    xa0, xa1 = STACKS["R"][0] + 0.25, STACKS["R"][1] - 0.25
    boxA = box(xa0, xa1, -1, sp["rim_y"] + 0.25, STACKS["R"][2] - STACKS["R"][3] / 2, sp["box_A_top_z"])
    xb1 = STACKS["C"][1] - 0.25
    boxB = box(-1, xb1, -1, sp["rim_y"] + 0.25, STACKS["C"][2] - STACKS["C"][3] / 2, STACKS["C"][2] + STACKS["C"][3] / 2)
    air = q.pop("Fluid_OuterAir")
    chA = air.intersect(boxA).Solids(); chB = air.intersect(boxB).Solids()
    air = air.cut(boxA).cut(boxB)
    d = {}
    for i, s in enumerate(sorted(chA, key=lambda s: s.Center().x)): d[f"Air_ChanA_{i+1:02d}"] = s
    for i, s in enumerate(sorted(chB, key=lambda s: s.Center().x)): d[f"Air_ChanB_{i+1:02d}"] = s
    finR = q.pop("Fins_R"); finC = q.pop("Fins_C")
    big = 1000
    lowR = finR.intersect(box(-big, big, -big, big, -big, sp["box_A_top_z"]))
    d["Fins_R_tips"] = finR.intersect(box(-big, big, -big, big, sp["box_A_top_z"], big))
    for name, comb in (("R", lowR), ("C", finC)):
        plates = comb.intersect(box(-big, big, -big, sp["rim_y"], -big, big)).Solids()
        for i, s in enumerate(sorted(plates, key=lambda s: s.Center().x)): d[f"Fin_{name}_{i+1:02d}"] = s
        d[f"Fins_{name}_rim"] = comb.intersect(box(-big, big, sp["rim_y"], big, -big, big))
    for n in list(q):
        d[n] = q[n]
    d["Fluid_OuterAir"] = air
    log(f"v4 decomposition {time.time()-t:.1f}s  bodies={len(d)}")
    return {"v0": v0, "v1": v1, "fan_zones": fz, "v4_quarter_split": d}


# SolidCraft measurements recorded during the build session (mm^3)
SOLIDCRAFT = {
    "v1": {"Fins_L": 94908.4661848374, "Fins_C": 89836.30239620613, "Fins_R": 94908.46618483764,
           "VaporChamber": 63575.563099881154, "HeatPipe_1": 14878.582807401253},
    "fan_zones": {"FanZone_R": 63617.25123519332},
    "v4_quarter_split": {"Air_ChanA_21": 2667.5044407846144, "Air_ChanB_10": 2553.567717535504,
                         "Fin_R_28": 889.168146928206, "Fin_C_10": 851.1892391785015,
                         "Fins_R_rim": 1480.0, "Fins_C_rim": 753.75, "Fins_R_tips": 4183.330186793399,
                         "VaporChamber": 15893.890774970292, "HeatPipe_3": 3719.645701850315,
                         "HeatPipe_4": 7439.2914037006285, "FanZone_R": 31808.625617596663,
                         "Fluid_OuterAir": 4860881.54919223},
    "totals": {"quarter_all_bodies": 5183640.0, "quarter_body_count": 153},
}


def verify(stages):
    rows = []
    for stage, ref in SOLIDCRAFT.items():
        if stage == "totals":
            continue
        for name, v_sc in ref.items():
            v_cq = volume(stages[stage][name])
            rows.append({"stage": stage, "body": name, "solidcraft_mm3": v_sc, "cadquery_mm3": v_cq,
                         "rel_diff": (v_cq - v_sc) / v_sc})
    q = stages["v4_quarter_split"]
    tot = sum(volume(s) for s in q.values())
    rows.append({"stage": "v4_quarter_split", "body": "ALL (sum)", "solidcraft_mm3": 5183640.0,
                 "cadquery_mm3": tot, "rel_diff": (tot - 5183640.0) / 5183640.0})
    rows.append({"stage": "v4_quarter_split", "body": "body count", "solidcraft_mm3": 153,
                 "cadquery_mm3": len(q), "rel_diff": (len(q) - 153) / 153})
    return rows


def export(stages):
    out = ROOT / "cad"
    q = stages["v4_quarter_split"]
    asm = cq.Assembly(name="rtx5090_quarter_cfd")
    for n, s in q.items():
        asm.add(s, name=n)
    asm.save(str(out / "step" / "quarter_model_split_v1.step"))
    full = cq.Assembly(name="rtx5090_cooler_v1")
    for n, s in stages["v1"].items():
        full.add(s, name=n)
    for n, s in stages["fan_zones"].items():
        full.add(s, name=n)
    full.save(str(out / "step" / "cooler_full_v1.step"))
    for n, s in stages["v0"].items():
        if n in ("HeatPipe_2", "HeatPipe_3", "HeatPipe_4", "HeatPipe_5"):
            continue
        cq.exporters.export(s, str(out / "stl" / f"{n}.stl"), tolerance=0.05, angularTolerance=0.2)


if __name__ == "__main__":
    st = build()
    rows = verify(st)
    w = max(len(r["body"]) for r in rows)
    ok = True
    for r in rows:
        flag = abs(r["rel_diff"]) < 1e-4
        ok &= flag
        print(f'{r["stage"]:17s} {r["body"]:<{w}s} SC {r["solidcraft_mm3"]:>14.4f}  CQ {r["cadquery_mm3"]:>14.4f}  diff {r["rel_diff"]:+.2e} {"OK" if flag else "CHECK"}')
    (ROOT / "cad" / "verification.json").write_text(json.dumps(rows, indent=1))
    if "--no-export" not in sys.argv:
        export(st)
    print("ALL MATCH" if ok else "MISMATCH")


def v2_scoop_capped(stages):
    """WORK IN PROGRESS (geometry V2): cap each right-stack channel with the scoop sphere instead of the
    z = 14 plane, so the 1.5 mm slots between the fin tips leave the outer-air body (see docs/02)."""
    q = stages["v4_quarter_split"]
    sp = P["cfd"]["split"]; big = 1000
    xa0, xa1 = STACKS["R"][0] + 0.25, STACKS["R"][1] - 0.25
    zt = O["centre_z"] + O["height_z"] / 2
    upper = box(xa0, xa1, -1, sp["rim_y"] + 0.25, sp["box_A_top_z"], zt)
    upper = upper.cut(sphere((O["centre_x"], 0, SC["centre_z"]), SC["sphere_radius"]))
    slots_air = q["Fluid_OuterAir"].intersect(upper)
    return dict(slot_air=slots_air, slot_air_volume=volume(slots_air), n_slot_pieces=len(slots_air.Solids()),
                tips=q["Fins_R_tips"])
