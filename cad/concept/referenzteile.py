"""Referenzteile K1: Piezo-Ring und runde Deckgläser. z = 0 an der Unterseite."""
import cadquery as cq

import params as P


def piezo_ring():
    return (cq.Workplane("XY").circle(P.PIEZO_OD / 2).circle(P.PIEZO_ID / 2)
            .extrude(P.PIEZO_H))


def deckglas(t):
    return cq.Workplane("XY").circle(P.GLASS_D / 2).extrude(t)
