"""HOPKINS-Optiken (5 mm 30°, 10 mm 0°), vereinfacht.

z = 0 am vordersten Punkt der Spitze, Schaft entlang +z.
Bei der 30°-Optik ist die Spitzenfläche um den Blickwinkel geneigt; die Blickrichtung
zeigt nach +x (und distal), der Lichtleiterstutzen nach -x (gegenüber der Blickrichtung,
wie bei Storz üblich - bitte am Gerät prüfen).

Linse und Faserbereich sind eigene, bündig eingelassene Körper (Dicke 0,05 mm), damit
man sie in SolidWorks/Fusion als Flächen auswählen und z. B. abdecken kann.
"""
import math

import cadquery as cq

import params as P

T_FACE = 0.05  # Dicke der Linsen-/Faser-Körper


def _proximal(z0, body_od, body_len, eye_od, eye_len, post_z, post_od, post_len):
    body = cq.Workplane("XY").workplane(offset=z0).circle(body_od / 2).extrude(body_len)
    ze = z0 + body_len
    eye = (cq.Workplane("XZ")
           .polyline([(0, ze), (body_od / 2, ze), (eye_od / 2, ze + eye_len * 0.7),
                      (eye_od / 2, ze + eye_len), (0, ze + eye_len)]).close()
           .revolve(360, (0, 0, 0), (0, 1, 0)))
    post = (cq.Workplane("YZ").workplane(offset=-post_len).center(0, z0 + post_z)
            .circle(post_od / 2).extrude(post_len))
    return body.union(eye).union(post)


def optik(od, length, angle, lens_d, lens_offset, wall, fiber_gap,
          body_od, body_len, eye_od, eye_len, post_z, post_od, post_len):
    R = od / 2
    a = math.radians(angle)
    zc = R * math.tan(a)  # Achsenpunkt der Spitzenfläche
    shaft = cq.Workplane("XY").circle(R).extrude(length + zc)
    n = (math.sin(a), 0, -math.cos(a))          # Flächennormale = Blickrichtung
    xdir = (math.cos(a), 0, math.sin(a))
    face_pl = cq.Plane(origin=(0, 0, zc), xDir=xdir, normal=n)
    if angle > 0:
        cutter = cq.Workplane(face_pl).rect(4 * od, 4 * od).extrude(4 * od)
        shaft = shaft.cut(cutter)

    ca = math.cos(a)
    # Linse (Kreis auf der Schrägfläche) und Faser-Sichel (Ellipse ohne Linsenbereich)
    lens = (cq.Workplane(face_pl).center(lens_offset, 0).circle(lens_d / 2)
            .extrude(-T_FACE))
    fiber = (cq.Workplane(face_pl).ellipse((R - wall) / ca, R - wall).extrude(-T_FACE))
    keep_out = (cq.Workplane(face_pl).center(lens_offset, 0)
                .circle(lens_d / 2 + fiber_gap).extrude(-T_FACE * 2))
    fiber = fiber.cut(keep_out)
    shaft = shaft.cut(lens).cut(fiber)

    prox = _proximal(length + zc, body_od, body_len, eye_od, eye_len, post_z, post_od, post_len)
    metal = shaft.union(prox)
    return metal, lens, fiber


def optik5():
    return optik(P.OPT5_OD, P.OPT5_LEN, P.OPT5_ANGLE, P.OPT5_LENS_D, P.OPT5_LENS_OFFSET,
                 P.OPT5_WALL, P.OPT5_FIBER_GAP, P.OPT5_BODY_OD, P.OPT5_BODY_LEN,
                 P.OPT5_EYEPIECE_OD, P.OPT5_EYEPIECE_LEN, P.OPT5_POST_Z, P.OPT5_POST_OD,
                 P.OPT5_POST_LEN)


def optik5_0grad():
    """5-mm-Optik mit 0° (gerade Spitze, Linse mittig) – laut Team ebenfalls vorhanden,
    bevorzugt für K1, weil ein Ring vor der Spitze das Sichtfeld nicht seitlich beschneidet."""
    return optik(P.OPT5_OD, P.OPT5_LEN, 0.0, P.OPT5_LENS_D, 0.0,
                 P.OPT5_WALL, P.OPT5_FIBER_GAP, P.OPT5_BODY_OD, P.OPT5_BODY_LEN,
                 P.OPT5_EYEPIECE_OD, P.OPT5_EYEPIECE_LEN, P.OPT5_POST_Z, P.OPT5_POST_OD,
                 P.OPT5_POST_LEN)


def optik10():
    return optik(P.OPT10_OD, P.OPT10_LEN, 0.0, P.OPT10_LENS_D, 0.0,
                 P.OPT10_WALL, P.OPT10_FIBER_GAP, P.OPT10_BODY_OD, P.OPT10_BODY_LEN,
                 P.OPT10_EYEPIECE_OD, P.OPT10_EYEPIECE_LEN, P.OPT10_POST_Z, P.OPT10_POST_OD,
                 P.OPT10_POST_LEN)


def assembly(parts, name):
    metal, lens, fiber = parts
    a = cq.Assembly(name=name)
    a.add(metal, name="optik_metall", color=cq.Color(0.7, 0.7, 0.72))
    a.add(lens, name="linse", color=cq.Color(0.1, 0.2, 0.6))
    a.add(fiber, name="lichtfasern", color=cq.Color(1.0, 0.85, 0.3))
    return a
