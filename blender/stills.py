"""Gera specs de teste (um still por tipo de cena). uso: python blender/stills.py DIR"""
import json, os, sys

D = sys.argv[1]
os.makedirs(D, exist_ok=True)
BASE = dict(w=960, h=540, fps_r=12, dur=10, samples=24, seed=3)
STILLS = {
    "planet_a": dict(scene="planet", p=dict(year=[4.4, 4.5], spin=0.2, cam={"mode": "orbit", "dist": 6.6, "el": 0.14, "az": 0.0, "lens": 50})),
    "planet_ring": dict(scene="planet", p=dict(year=[4.6, 4.7], spin=0.2, ring=1.0, cam={"mode": "orbit", "dist": 8.0, "el": 0.22, "az": 0.0, "lens": 50})),
    "micro": dict(scene="micro", p=dict(mode="shallow", n0=14, cap=40, colset="mix")),
    "vent": dict(scene="vent", p={}),
    "seabed": dict(scene="seabed", p=dict(creatures=[dict(kind="casco", n=3, speed=0.4, name="a"), dict(kind="fita", n=8, speed=1.2), dict(kind="leque", n=10), dict(kind="saltador", n=6, speed=0.5)],
                                          cam={"mode": "orbit", "target": [0, 0, 0.6], "dist": 7.5, "el": 0.22, "az": 0.5, "lens": 32})),
    "land": dict(scene="land", p=dict(terrain="grass", trees=14, treekind="agulha", creatures=[dict(kind="seis", n=4, speed=0.4, name="t"), dict(kind="casco", n=2, speed=0.3), dict(kind="colosso", n=1, speed=0.35)],
                                       cam={"mode": "orbit", "target": "t", "dist": 6.5, "el": 0.2, "az": 0.6, "lens": 32})),
    "night": dict(scene="night", p=dict(circle=True, stones=9, glow=True, moon=True, sky_ring=True, fill=0, sync=[1, 1],
                                         creatures=[dict(kind="cantor", n=7, at=[[3.2, 0, 3.14], [2.4, 2.2, 3.9], [-0.6, 3.1, 4.7], [-2.8, 1.4, 5.6], [-2.6, -1.8, 0.5], [0.2, -3.0, 1.5], [2.5, -2.0, 2.3]], arms=1.0, name="c")],
                                         cam={"mode": "orbit", "target": [0, 0, 1.0], "dist": 11, "el": 0.16, "az": 0.4, "lens": 30})),
}
for name, s in STILLS.items():
    spec = dict(BASE)
    spec.update(s)
    spec["out"] = f"{D}/{name}_frames"
    spec["tex_dir"] = f"{D}/{name}_tex"
    spec["only_k"] = [0.5]
    json.dump(spec, open(f"{D}/{name}.json", "w"))
print(list(STILLS))
