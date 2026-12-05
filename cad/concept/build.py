"""Erzeugt alle Exporte (STEP, STL, PNG-Vorschau) in cad/export/.

Aufruf (aus dem Repo-Wurzelverzeichnis):  python cad/build.py
Optionen:  --no-png  (keine Vorschaubilder)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cadquery as cq  # noqa: E402

import params as P  # noqa: E402
import baugruppe  # noqa: E402
import optik  # noqa: E402
import referenzteile  # noqa: E402
import trokar  # noqa: E402

OUT = os.path.join(HERE, "export")


def stl(shape, name):
    cq.exporters.export(shape, os.path.join(OUT, name + ".stl"),
                        tolerance=P.STL_TOL, angularTolerance=P.STL_ANG_TOL)


def step_asm(asm, name):
    asm.export(os.path.join(OUT, name + ".step"))


def step(shape, name):
    cq.exporters.export(shape, os.path.join(OUT, name + ".step"))


def compound(*wps):
    return cq.Compound.makeCompound([w.val() for w in wps])


def main(png=True):
    os.makedirs(OUT, exist_ok=True)

    print("Trokar ...")
    body, cap = trokar.trokar()
    step_asm(trokar.assembly(), "trokar_10mm")
    stl(compound(body, cap), "trokar_10mm")

    print("Optik 5 mm 30° ...")
    o5 = optik.optik5()
    step_asm(optik.assembly(o5, "hopkins_5mm_30grad"), "hopkins_5mm_30grad")
    stl(compound(*o5), "hopkins_5mm_30grad")

    print("Optik 5 mm 0° ...")
    o50 = optik.optik5_0grad()
    step_asm(optik.assembly(o50, "hopkins_5mm_0grad"), "hopkins_5mm_0grad")
    stl(compound(*o50), "hopkins_5mm_0grad")

    print("Optik 10 mm 0° ...")
    o10 = optik.optik10()
    step_asm(optik.assembly(o10, "hopkins_10mm_0grad"), "hopkins_10mm_0grad")
    stl(compound(*o10), "hopkins_10mm_0grad")

    print("Referenzteile ...")
    ring = referenzteile.piezo_ring()
    step(ring, "piezo_ring_10x5x2")
    stl(ring, "piezo_ring_10x5x2")
    for t, tag in ((P.GLASS_T_THIN, "0p15"), (P.GLASS_T_THICK, "0p5")):
        g = referenzteile.deckglas(t)
        step(g, f"deckglas_d10x{tag}")
        stl(g, f"deckglas_d10x{tag}")

    print("Baugruppe ...")
    asm, teile = baugruppe.baugruppe()
    step_asm(asm, "baugruppe_trokar_optik5_k1")
    print("\nSpaltmaße (aus cad/params.py):")
    print(baugruppe.spaltmasse(teile))

    if png:
        import vorschau
        vorschau.render_all(OUT, body, cap, o5, o10, teile)
    print("\nFertig ->", OUT)


if __name__ == "__main__":
    main(png="--no-png" not in sys.argv)
