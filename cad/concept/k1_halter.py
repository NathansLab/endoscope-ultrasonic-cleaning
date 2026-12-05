"""K1: Halter hinter dem Piezo-Ring, Fenster mit Lötkerbe, Kontaktierung, Passungsprobe.

Koordinaten wie params.py: z = 0 Optikspitze = Ringvorderseite, +z proximal.
Fenster z = -t … 0, Ring z = 0 … PIEZO_H, Halter ab z0 = PIEZO_H + K1_GLUE_GAP.
Kontaktierung: Vorderelektrode -> Lötpunkt in der Fensterkerbe (90°) -> Kupferfolienband um die
Ringkante -> Tasche/Nut 90°. Rückelektrode -> Lötpunkt in der Tasche 270° -> Nut 270°.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cadquery as cq  # noqa: E402

import params as P  # noqa: E402

KERBE_WINKEL = 90.0


def bohrung_d():
    return P.OPT5_OD + P.K1_SLEEVE_CLEARANCE


def z0():
    return P.PIEZO_H + P.K1_GLUE_GAP


def _rot(wp, winkel):
    return wp.rotate((0, 0, 0), (0, 0, 1), winkel)


def _box(x0, x1, y0, y1, z0_, z1):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0_)
            .translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0_ + z1) / 2)))


def halter():
    ri, ra, L, zs = bohrung_d() / 2, P.K1_HOLDER_OD / 2, P.K1_HOLDER_LEN, z0()
    k = cq.Workplane("XY").workplane(offset=zs).circle(ra).circle(ri).extrude(L)
    # Noppen (Klebespalt) bei 0°, 120°, 240° auf mittlerem Ringradius
    r_pad = (P.PIEZO_ID + P.PIEZO_OD) / 4
    pk = [(r_pad * math.cos(2 * math.pi * i / P.K1_PAD_N), r_pad * math.sin(2 * math.pi * i / P.K1_PAD_N))
          for i in range(P.K1_PAD_N)]
    k = k.union(cq.Workplane("XY").workplane(offset=P.PIEZO_H).pushPoints(pk)
                .circle(P.K1_PAD_D / 2).extrude(P.K1_GLUE_GAP + 0.01))
    for w in (90, 270):
        nut = _box(ra - P.K1_GROOVE_D, ra + 1, -P.K1_GROOVE_W / 2, P.K1_GROOVE_W / 2, zs - 0.1, zs + L + 0.1)
        tasche = _box(P.K1_POCKET_R0, ra + 1, -P.K1_POCKET_W / 2, P.K1_POCKET_W / 2,
                      zs - 0.1, zs + P.K1_POCKET_DEPTH)
        k = k.cut(_rot(nut, w)).cut(_rot(tasche, w))
    # Fasen: Bohrung hinten (Optik einfädeln), Außenkante hinten
    c = P.K1_CHAMFER
    zb = zs + L
    fase = (cq.Workplane("XZ").polyline([(ri - 0.01, zb - c), (ri + c, zb + 0.01), (ri - 0.01, zb + 0.01)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    fase_a = (cq.Workplane("XZ").polyline([(ra + 0.01, zb - c), (ra - c, zb + 0.01), (ra + 0.01, zb + 0.01)])
              .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    return k.cut(fase).cut(fase_a)


def fenster_2d():
    """Fensterkontur (Kreis mit Lötkerbe) als Fläche in z = 0."""
    r = P.K1_WINDOW_D / 2
    w = P.K1_NOTCH_W
    lang = (r + 1.0 - P.K1_NOTCH_R0) * 2 - w  # Langloch: runder Grund innen bei NOTCH_R0
    kerbe = (cq.Workplane("XY").center(P.K1_NOTCH_R0 + w / 2 + lang / 2, 0)
             .slot2D(lang + w, w).extrude(1))
    kerbe = _rot(kerbe, KERBE_WINKEL)
    return cq.Workplane("XY").circle(r).extrude(1).cut(kerbe)


def fenster():
    t = P.K1_WINDOW_T
    s = fenster_2d().faces("<Z").wires().toPending().extrude(t)
    return s.translate((0, 0, -t))


def fenster_dxf(pfad, n_x=1, n_y=1, abstand=3.0):
    """DXF für den Laserschnitt; mit n_x × n_y Fenstern als Bogen."""
    teiler = P.K1_WINDOW_D + abstand
    flaechen = []
    for i in range(n_x):
        for j in range(n_y):
            flaechen.append(fenster_2d().faces("<Z").val().translate(cq.Vector(i * teiler, j * teiler, 0)))
    wp = cq.Workplane("XY").newObject(flaechen)
    cq.exporters.export(wp, pfad, exportType="DXF")


def _draht(pkte, d):
    teile = None
    for a, b in zip(pkte[:-1], pkte[1:]):
        va, vb = cq.Vector(*a), cq.Vector(*b)
        seg = cq.Solid.makeCylinder(d / 2, (vb - va).Length, va, (vb - va).normalized())
        teile = seg if teile is None else teile.fuse(seg)
        teile = teile.fuse(cq.Solid.makeSphere(d / 2, vb, angleDegrees1=-90))
    return cq.Workplane("XY").newObject([teile.clean()])


def kontaktierung(laenge_hinten=12.0):
    """Lötpunkte, Kupferfolie und Drähte (nur für Darstellung und Platzprüfung).
    Rückgabe: dict name -> Workplane (Lötzinn, Folie, Draht)."""
    rs, ra = P.K1_SOLDER_R, P.PIEZO_OD / 2
    zs, zb = z0(), z0() + P.K1_HOLDER_LEN + laenge_hinten
    r_nut = P.K1_HOLDER_OD / 2 - P.K1_GROOVE_D + P.K1_WIRE_D / 2 + 0.05
    # Lötpunkte als flache Kuppen (Ø1,4, 0,5 hoch)
    vorn = (cq.Workplane("XY").sphere(0.7).intersect(_box(-1, 1, -1, 1, -1, 0))
            .translate((rs, 0, 0.2)))
    vorn = vorn.translate((0, 0, -0.2))
    hinten = (cq.Workplane("XY").sphere(0.7).intersect(_box(-1, 1, -1, 1, 0, 1))
              .translate((rs, 0, P.PIEZO_H)))
    # Kupferfolie: auf der Vorderseite ab Lötpunkt, um die Kante, außen am Ring bis in die Tasche
    t, w = P.K1_FOIL_T, P.K1_FOIL_W
    folie = (_box(rs - 0.3, ra + t, -w / 2, w / 2, -t, 0)
             .union(_box(ra, ra + t, -w / 2, w / 2, -t, zs + 0.6)))
    # Drähte: vorne ab Folienende in der Tasche 90°, hinten ab Lötpunkt 270°, jeweils in die Nut
    d = P.K1_WIRE_D
    draht_v = _draht([(ra - d / 2, 0, zs + 0.4), (r_nut, 0, zs + 1.4), (r_nut, 0, zb)], d)
    draht_h = _draht([(rs, 0, P.PIEZO_H + 0.3), (r_nut, 0, zs + 0.6), (r_nut, 0, zb)], d)
    return {"loetzinn": _rot(vorn, 90).union(_rot(hinten, 270)),
            "folie": _rot(folie, 90),
            "draht": _rot(draht_v, 90).union(_rot(draht_h, 270))}


def passungsprobe(ids=(5.1, 5.2, 5.3, 5.4), od=7.0, h=4.0):
    """Probe-Ringe für die Passung auf dem Optikschaft; Kerben am Rand = Nummer (1 Kerbe = erster Ø)."""
    teile = []
    for i, d in enumerate(ids):
        r = (cq.Workplane("XY").circle(od / 2).circle(d / 2).extrude(h))
        for k in range(i + 1):
            a = math.radians(-30 + 20 * k)
            kerbe = (cq.Workplane("XY").box(0.8, 0.8, h + 1)
                     .translate((od / 2 * math.cos(a), od / 2 * math.sin(a), h / 2)))
            r = r.cut(kerbe)
        teile.append(r.translate((i * (od + 3), 0, 0)).val())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(teile)])


def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0


def r_max(wp):
    return max(math.hypot(v.X, v.Y) for v in wp.vertices().vals())


if __name__ == "__main__":
    import referenzteile
    import optik
    h, f, ring = halter(), fenster(), referenzteile.piezo_ring()
    metal = optik.optik5_0grad()[0]
    kt = kontaktierung()
    print(f"Halter K1 {h.val().Volume():.1f} mm³, Fenster {f.val().Volume():.1f} mm³")
    for lab, a, b in (("Halter∩Ring", h, ring), ("Halter∩Optik", h, metal), ("Fenster∩Ring", f, ring),
                      ("Lötzinn∩Fenster", kt["loetzinn"], f), ("Lötzinn∩Halter", kt["loetzinn"], h),
                      ("Draht∩Halter", kt["draht"], h), ("Folie∩Halter", kt["folie"], h)):
        print(f"  {lab}: {vol(a, b):.4f} mm³")
    alles = h.union(f).union(ring).union(kt["folie"]).union(kt["draht"])
    print(f"  max. Ø mit Folie und Draht: {2 * r_max(alles):.2f} mm (Trokar-ID {P.TROCAR_ID})")
