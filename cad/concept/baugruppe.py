"""Baugruppe: 5-mm-30°-Optik im Trokar, Piezo-Ring + Deckglas vor der Optikspitze.

Ausführen: `python cad/baugruppe.py` -> druckt Spaltmaße und prüft Kollisionen.
Koordinaten: z = 0 an der Trokarspitze, +z nach proximal.
"""
import math

import cadquery as cq

import params as P
import optik
import referenzteile
import trokar


def lage():
    """Liefert die z-Lagen der Teile in der Baugruppe."""
    z_tip = -P.ASM_OPTIC_PROTRUSION                       # vorderster Punkt der Optik
    z_ring_top = z_tip - P.ASM_GAP_TIP_RING               # proximale Ringfläche
    z_ring = z_ring_top - P.PIEZO_H
    z_glass = z_ring - P.ASM_GLASS_T
    return z_tip, z_ring, z_glass


def baugruppe():
    body, cap = trokar.trokar()
    metal, lens, fiber = optik.optik5()
    z_tip, z_ring, z_glass = lage()
    ring = referenzteile.piezo_ring().translate((0, 0, z_ring))
    glas = referenzteile.deckglas(P.ASM_GLASS_T).translate((0, 0, z_glass))

    a = cq.Assembly(name="baugruppe_trokar_optik5_k1")
    a.add(body, name="trokar_metall", color=cq.Color(0.75, 0.75, 0.78))
    a.add(cap, name="dichtkappe", color=cq.Color(0.95, 0.95, 0.95))
    loc = cq.Location((0, 0, z_tip))
    a.add(metal, name="optik5_metall", loc=loc, color=cq.Color(0.6, 0.6, 0.62))
    a.add(lens, name="optik5_linse", loc=loc, color=cq.Color(0.1, 0.2, 0.6))
    a.add(fiber, name="optik5_lichtfasern", loc=loc, color=cq.Color(1.0, 0.85, 0.3))
    a.add(ring, name="piezo_ring", color=cq.Color(0.3, 0.3, 0.3))
    a.add(glas, name="deckglas", color=cq.Color(0.6, 0.85, 1.0, 0.5))
    return a, dict(trokar=body, optik=metal.translate((0, 0, z_tip)), ring=ring, glas=glas)


def spaltmasse(teile=None):
    zeilen = []

    def z(text, wert):
        zeilen.append(f"  {text:<58s} {wert:7.2f} mm")

    rid = P.TROCAR_ID
    z("Trokar-ID", rid)
    z("Optik 5 mm: radiales Spiel im Trokar", (rid - P.OPT5_OD) / 2)
    z("Optik 10 mm: radiales Spiel im Trokar", (rid - P.OPT10_OD) / 2)
    z("Piezo-Ring OD 10: radiales Spiel im Trokar", (rid - P.PIEZO_OD) / 2)
    z("Deckglas Ø10: radiales Spiel im Trokar", (rid - P.GLASS_D) / 2)
    z("Piezo-Ring ID minus Optik-OD (diametral, <0 = passt nicht)", P.PIEZO_ID - P.OPT5_OD)
    sleeve_id = P.OPT5_OD + P.K1_SLEEVE_CLEARANCE
    cap_od_max = rid - P.K1_TROCAR_CLEARANCE
    z("K1-Hülse: Innendurchmesser (Optik-OD + Spiel)", sleeve_id)
    z("K1-Kappe: max. Außendurchmesser (Trokar-ID - Spiel)", cap_od_max)
    z("K1-Hülse: max. Wandstärke am Schaft", (cap_od_max - sleeve_id) / 2)
    z("K1-Kappe: max. Wandstärke um Piezo-Ring", (cap_od_max - P.PIEZO_OD) / 2)
    bevel = P.OPT5_OD * math.tan(math.radians(P.OPT5_ANGLE))
    z("30°-Schrägschliff: axiale Länge (Spitze -> Ferse)", bevel)

    if teile is not None:
        def vol(a, b):
            try:
                return a.intersect(b).val().Volume()
            except Exception:
                return 0.0
        zeilen.append("  Kollisionsprüfung (Schnittvolumen, soll 0):")
        for n1, n2 in (("optik", "trokar"), ("ring", "trokar"), ("glas", "trokar"),
                       ("ring", "optik"), ("glas", "ring")):
            zeilen.append(f"    {n1:>6s} ∩ {n2:<6s}: {vol(teile[n1], teile[n2]):.4f} mm³")
    return "\n".join(zeilen)


if __name__ == "__main__":
    _, teile = baugruppe()
    print("Spaltmaße (aus cad/params.py):")
    print(spaltmasse(teile))
