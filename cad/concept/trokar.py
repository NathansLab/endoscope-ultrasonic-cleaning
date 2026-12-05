"""Trokar (Storz, nominal 10 mm), vereinfacht. z = 0 an der distalen Kanülenspitze."""
import cadquery as cq

import params as P


def _ring(od, idia, length, z0):
    return (cq.Workplane("XY").workplane(offset=z0)
            .circle(od / 2).circle(idia / 2).extrude(length))


def trokar():
    r_id = P.TROCAR_ID / 2
    L = P.TROCAR_CANNULA_LEN

    # Kanüle mit Außenfase an der Spitze
    cannula = _ring(P.TROCAR_OD, P.TROCAR_ID, L, 0)
    cannula = cannula.faces("<Z").edges(cq.selectors.RadiusNthSelector(1)).chamfer(P.TROCAR_TIP_CHAMFER)

    # umlaufende Rillen (als erhabene Ringe modelliert, wie im Foto)
    for i in range(P.TROCAR_RIB_COUNT):
        z = P.TROCAR_TIP_SMOOTH + i * P.TROCAR_RIB_PITCH
        if z + P.TROCAR_RIB_WIDTH > L - P.TROCAR_HOUSING_CONE:
            break
        cannula = cannula.union(_ring(P.TROCAR_RIB_OD, P.TROCAR_OD - 0.2,
                                      P.TROCAR_RIB_WIDTH, z))

    # Übergangskonus + Gehäuse
    zc = L
    cone = (cq.Workplane("XZ")
            .polyline([(r_id, zc), (P.TROCAR_OD / 2, zc),
                       (P.TROCAR_HOUSING_OD / 2, zc + P.TROCAR_HOUSING_CONE),
                       (r_id, zc + P.TROCAR_HOUSING_CONE)]).close()
            .revolve(360, (0, 0, 0), (0, 1, 0)))
    zh = zc + P.TROCAR_HOUSING_CONE
    hl = P.TROCAR_HOUSING_LEN - P.TROCAR_HOUSING_CONE
    housing = _ring(P.TROCAR_HOUSING_OD, P.TROCAR_ID, hl, zh)
    # vier Griffmulden als Flächen
    for ang in (0, 90, 180, 270):
        cutter = (cq.Workplane("XY")
                  .box(20, 40, hl * 0.7, centered=(False, True, True))
                  .translate((P.TROCAR_HOUSING_FLAT, 0, zh + hl / 2))
                  .rotate((0, 0, 0), (0, 0, 1), ang + 45))
        housing = housing.cut(cutter)

    zr = zc + P.TROCAR_HOUSING_LEN
    ring = _ring(P.TROCAR_RING_OD, P.TROCAR_ID, P.TROCAR_RING_LEN, zr)
    zcap = zr + P.TROCAR_RING_LEN
    cap = _ring(P.TROCAR_CAP_OD, P.TROCAR_CAP_HOLE, P.TROCAR_CAP_LEN, zcap)

    body = cannula.union(cone).union(housing).union(ring)

    # Seitenanschluss mit Absperrhahn (+x-Richtung)
    zp = zc + P.TROCAR_PORT_Z
    r_h = P.TROCAR_HOUSING_OD / 2
    port = (cq.Workplane("YZ").workplane(offset=r_h - 1.0).center(0, zp)
            .circle(P.TROCAR_PORT_OD / 2).extrude(P.TROCAR_PORT_LEN + 1.0))
    s = P.TROCAR_STOPCOCK_SIZE
    cock = cq.Workplane("XY").box(s, s, s).translate((r_h + P.TROCAR_STOPCOCK_POS, 0, zp))
    lever = (cq.Workplane("XY").box(2.0, 3.0, P.TROCAR_LEVER_LEN, centered=(True, True, False))
             .translate((r_h + P.TROCAR_STOPCOCK_POS, -s / 2 - 1.5, zp)))
    port_bore = (cq.Workplane("YZ").workplane(offset=r_id - 0.5).center(0, zp)
                 .circle(P.TROCAR_PORT_ID / 2).extrude(r_h - r_id + P.TROCAR_PORT_LEN + 2))
    body = body.union(port).union(cock).union(lever).cut(port_bore)
    return body, cap


def assembly():
    body, cap = trokar()
    a = cq.Assembly(name="trokar")
    a.add(body, name="trokar_metall", color=cq.Color(0.75, 0.75, 0.78))
    a.add(cap, name="dichtkappe", color=cq.Color(0.95, 0.95, 0.95))
    return a
