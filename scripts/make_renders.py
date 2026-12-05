"""All 3D renders, GIFs and GLB files for the README and the GitHub Pages viewer.
Geometry comes from cad/build_cooler.py (verified against SolidCraft), so every picture is of the real model."""
import pathlib, sys, math
import numpy as np, pyvista as pv, trimesh, imageio.v2 as imageio
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))
import build_cooler as B
pv.OFF_SCREEN = True
R = ROOT / "renders"; GIF = ROOT / "gifs"; SITE = ROOT / "site"
AL, CU, CH, RIM, FAN, AIR, SYM, HOT = "#C9CCD1", "#B87333", "#1D9E75", "#6E6E73", "#7F77DD", "#378ADD", "#D4537E", "#E24B4A"

_cache = {}
def poly(shape, tol=0.03):
    k = id(shape)
    if k not in _cache:
        v, t = shape.tessellate(tol, 0.2)
        pts = np.array([[p.x, p.y, p.z] for p in v]); faces = np.hstack([[3, *tri] for tri in t])
        _cache[k] = pv.PolyData(pts, faces).clean()
    return _cache[k]

def add(pl, shape, color, opacity=1.0, edges=True, shift=(0, 0, 0)):
    m = poly(shape).translate(shift, inplace=False)
    pl.add_mesh(m, color=color, opacity=opacity, smooth_shading=False, specular=0.25, ambient=0.22, diffuse=0.85)
    if edges and opacity > 0.5:
        fe = m.extract_feature_edges(feature_angle=35, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
        if fe.n_points: pl.add_mesh(fe, color="#2c2c2a", line_width=1.0)

def plotter(w=1600, h=1100):
    pl = pv.Plotter(off_screen=True, window_size=(w, h)); pl.set_background("white"); pl.enable_anti_aliasing("ssaa"); return pl

def color_of(name):
    if name.startswith("Air_Chan"): return CH
    if name.startswith("Fin_"): return AL
    if name.endswith("_rim") or name.endswith("_tips"): return RIM
    if name.startswith(("HeatPipe", "Vapor")): return CU
    if name.startswith("FanZone"): return FAN
    if name.startswith("Fins_"): return AL
    return "#999999"

def solid_set(d, pl, skip=(), **kw):
    for n, s in d.items():
        if n in skip: continue
        op = 0.35 if n.startswith("FanZone") else 1.0
        add(pl, s, color_of(n), op, **kw)

def shot(pl, cam, path, zoom=1.0):
    pl.camera_position = cam; pl.camera.zoom(zoom); pl.screenshot(str(path)); pl.close()

def cut_keep(d, x0=-1e3, x1=1e3, y0=-1e3, y1=1e3, z0=-1e3, z1=1e3):
    out = {}
    for n, s in d.items():
        r = s.intersect(B.box(x0, x1, y0, y1, z0, z1))
        if r.Volume() > 1e-6: out[n] = r
    return out

ISO = [(420, -330, 260), (0, 0, -4), (0, 0, 1)]

def main():
    st = B.build(verbose=False); v0, v1, fz, q = st["v0"], st["v1"], st["fan_zones"], st["v4_quarter_split"]
    v2 = B.v2_scoop_capped(st)
    x0, x1, y0, y1, z0, z1 = B.domain_bounds()
    # ---------------- hero
    pl = plotter(); solid_set(v1, pl); solid_set(fz, pl); shot(pl, ISO, R / "hero_cooler.png", 1.25)
    half = cut_keep({**v1, **fz}, y0=0)
    pl = plotter(); solid_set(half, pl)
    shot(pl, [(250, -330, 170), (10, 25, -6), (0, 0, 1)], R / "hero_cutaway.png", 1.05)
    # ---------------- stages
    pl = plotter(1400, 950); solid_set(v0, pl); shot(pl, ISO, R / "stages" / "s0_original.png", 1.25)
    for name, d in (("s0_underside", v0), ("s1_underside", v1)):
        pl = plotter(1100, 800)
        solid_set({k: v for k, v in d.items() if k in ("VaporChamber", "Fins_C", "HeatPipe_2", "HeatPipe_3", "HeatPipe_4")}, pl)
        shot(pl, [(110, -150, -190), (0, 0, -12), (0, 0, 1)], R / "stages" / f"{name}.png", 1.0)
    pl = plotter(1400, 950); solid_set(v1, pl); solid_set(fz, pl)
    pl.add_mesh(pv.Box(bounds=(x0, x1, y0, y1, z0, z1)), style="wireframe", color=AIR, line_width=2)
    pl.add_mesh(pv.Box(bounds=(x0, x1, y0, y1, z0, z1)), color=AIR, opacity=0.06)
    shot(pl, [(900, -700, 520), (0, 0, 0), (0, 0, 1)], R / "stages" / "s2_flow_domain.png", 1.0)
    pl = plotter(1400, 950); solid_set(q, pl, skip=[k for k in q if k.startswith(("Air_", "Fluid"))], edges=True)
    for n in q:
        if n.startswith("Air_"): add(pl, q[n], AL, 1.0, edges=False)
    pl.add_mesh(pv.Plane(center=(0, y1 / 2, (z0 + z1) / 2), direction=(1, 0, 0), i_size=z1 - z0, j_size=y1), color=SYM, opacity=0.13)
    pl.add_mesh(pv.Plane(center=(x1 / 2, 0, (z0 + z1) / 2), direction=(0, 1, 0), i_size=z1 - z0, j_size=x1), color=SYM, opacity=0.13)
    pl.add_mesh(pv.Box(bounds=(0, x1, 0, y1, z0, z1)), style="wireframe", color=AIR, line_width=2)
    shot(pl, [(560, -420, 330), (95, 40, -2), (0, 0, 1)], R / "stages" / "s3_quarter.png", 1.0)
    pl = plotter(1400, 950); solid_set(q, pl, skip=["Fluid_OuterAir"])
    shot(pl, [(260, -170, 130), (75, 28, -2), (0, 0, 1)], R / "stages" / "s4_sweep_split_geometry_v1.png", 1.0)
    # v5 WIP: slot air highlighted
    pl = plotter(1400, 950)
    for n, s in q.items():
        if n.startswith(("Fin_R", "Fins_R", "Air_ChanA", "HeatPipe")): add(pl, s, color_of(n), 1.0)
    add(pl, v2["slot_air"], HOT, 1.0)
    shot(pl, [(150, -95, 75), (100, 25, 8), (0, 0, 1)], R / "stages" / "geometry_v2_wip_scoop_slots.png", 1.0)
    # ---------------- close-ups
    pl = plotter(); solid_set({k: v for k, v in v1.items() if k in ("Fins_R", "HeatPipe_1", "HeatPipe_2")}, pl)
    shot(pl, [(178, -95, 52), (140, -52, 8), (0, 0, 1)], R / "closeups" / "fin_pitch_corner.png", 1.0)
    sec = cut_keep(v1, x0=100.0)
    pl = plotter(1600, 700); solid_set(sec, pl); pl.enable_parallel_projection()
    pl.camera_position = [(-300, 0, -1), (100, 0, -1), (0, 0, 1)]; pl.camera.parallel_scale = 30
    pl.screenshot(str(R / "closeups" / "heatpipe_in_bore_section.png")); pl.close()
    pl = plotter(); solid_set({k: v for k, v in v1.items() if k in ("VaporChamber", "Fins_C")}, pl)
    for i in (2, 3, 4): add(pl, v1[f"HeatPipe_{i}"], CU)
    shot(pl, [(95, -120, -150), (0, 0, -15), (0, 0, 1)], R / "closeups" / "vapour_chamber_pedestal.png", 1.0)
    pl = plotter(); solid_set({k: v for k, v in v1.items() if k == "Fins_R"}, pl); add(pl, fz["FanZone_R"], FAN, 0.35)
    shot(pl, [(150, -170, 150), (100, 0, 10), (0, 0, 1)], R / "closeups" / "fan_scoop_and_zone.png", 1.0)
    sec = cut_keep(v1, y0=30)
    pl = plotter(); solid_set(sec, pl)
    shot(pl, [(0, -190, 20), (0, 30, -2), (0, 0, 1)], R / "closeups" / "centre_stack_blind_channels.png", 1.6)
    pl = plotter(); solid_set(q, pl, skip=["Fluid_OuterAir"]); add(pl, q["Fluid_OuterAir"], AIR, 0.12, edges=False)
    pl.add_mesh(pv.Plane(center=(0, y1 / 2, (z0 + z1) / 2), direction=(1, 0, 0), i_size=z1 - z0, j_size=y1), color=SYM, opacity=0.12)
    pl.add_mesh(pv.Plane(center=(x1 / 2, 0, (z0 + z1) / 2), direction=(0, 1, 0), i_size=z1 - z0, j_size=x1), color=SYM, opacity=0.12)
    shot(pl, [(560, -420, 330), (95, 40, -2), (0, 0, 1)], R / "closeups" / "fluid_domain_quarter.png", 1.0)
    # exploded slice
    sel = {n: s for n, s in q.items() if n.startswith(("Fin_R", "Air_ChanA")) and 93.5 < s.Center().x < 106.5}
    def exploded(k, path, w=1600, h=1000):
        pl = plotter(w, h)
        for n, s in sel.items(): add(pl, s, color_of(n), shift=((s.Center().x - 100) * k, 0, 0))
        rim = B.box(93.5, 106.5, 59.5, 60, -18, 14); add(pl, rim, RIM, shift=(0, 4 * k, 0))
        tips = q["Fins_R_tips"].intersect(B.box(93.5, 106.5, -1, 61, 13, 19)); add(pl, tips, RIM, shift=(0, 0, 3.5 * k))
        pl.camera_position = [(250, -95, 70), (100, 28, -2), (0, 0, 1)]
        if path: pl.screenshot(str(path)); pl.close(); return None
        img = pl.screenshot(return_img=True); pl.close(); return img
    exploded(4.0, R / "closeups" / "exploded_slice.png")
    frames = [exploded(k, None, 720, 460) for k in list(np.linspace(0, 4, 14)) + [4.0] * 6]
    frames += frames[::-1][6:]
    imageio.mimsave(GIF / "exploded_slice.gif", frames, duration=0.09, loop=0)
    # turntable
    pl = plotter(720, 460); solid_set(v1, pl); solid_set(fz, pl)
    pl.show(auto_close=False, interactive=False)
    frames = []
    for a in np.linspace(0, 2 * math.pi, 37)[:-1]:
        r = 470; pl.camera_position = [(r * math.cos(a - 0.66), r * math.sin(a - 0.66), 290), (0, 0, -4), (0, 0, 1)]
        pl.render(); frames.append(pl.screenshot(return_img=True))
    pl.close(); imageio.mimsave(GIF / "turntable.gif", frames, duration=0.08, loop=0)
    # ---------------- GLB for the Pages viewer
    def tm(shape, color, alpha=255):
        p = poly(shape); f = p.faces.reshape(-1, 4)[:, 1:]
        m = trimesh.Trimesh(p.points.copy(), f.copy(), process=False)
        rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
        m.visual.face_colors = np.tile(rgb + [alpha], (len(f), 1)); return m
    sc = trimesh.Scene()
    for n, s in {**v1, **fz}.items(): sc.add_geometry(tm(s, color_of(n), 90 if n.startswith("FanZone") else 255), node_name=n, geom_name=n)
    sc.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]))   # z-up -> y-up for glTF
    sc.apply_scale(0.001); sc.export(SITE / "cooler_v1.glb")
    sq = trimesh.Scene()
    for n, s in q.items():
        if n == "Fluid_OuterAir": continue
        sq.add_geometry(tm(s, color_of(n), 90 if n.startswith("FanZone") else 255), node_name=n, geom_name=n)
    sq.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0])); sq.apply_scale(0.001)
    sq.export(SITE / "quarter_split_v1.glb")
    print("renders done")

if __name__ == "__main__":
    main()
