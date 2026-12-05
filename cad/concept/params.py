"""
Zentrale Parameterdatei für alle CAD-Modelle (Einheit: mm, Winkel: Grad).

Jede Maßangabe hat eine Quelle:
  [gemessen (Foto)]  aus den Fotos in docs/fotos/ mit Geodreieck als Maßstab abgeschätzt
  [Katalog]          Herstellerangabe bzw. Nennmaß
  [geschätzt]        plausibler Annahmewert, nicht gemessen -> bitte mit Messschieber prüfen

Nach dem Nachmessen hier den Wert ändern und `python cad/build.py` ausführen.
Koordinaten: z-Achse = Instrumentenachse, z = 0 am distalen Ende (Spitze),
+z zeigt nach proximal (zum Chirurgen).
"""

# ---------------------------------------------------------------------------
# Trokar (Karl Storz, nominal 10 mm; Bestellnummer "30123TS1" unbestätigt)
# ---------------------------------------------------------------------------
TROCAR_ID = 10.6            # Innendurchmesser Kanüle, ±0,3   [gemessen (Foto)] Draufsicht trokar_stirnseite_draufsicht_mit_geodreieck.jpg:
                            # Bohrung 150 px bei 14,3 px/mm = 10,5 mm (Lineal liegt minimal näher an der Kamera -> real ca. 10,5…10,7)
                            # frühere Schrägfotos 1+2 ergaben 11,0 / 11,2 (Perspektive) -> verworfen
TROCAR_OD = 12.3            # Außendurchmesser Kanüle (glatt), ±0,8 [gemessen (Foto)] Fotos 1–3
TROCAR_CANNULA_LEN = 105.0  # Kanülenlänge Spitze -> Gehäuse, ±6 [gemessen (Foto)] Foto 3
TROCAR_TIP_CHAMFER = 0.4    # Außenfase an der Spitze             [geschätzt]
TROCAR_TIP_SMOOTH = 14.0    # glatter Abschnitt Spitze -> 1. Rille, ±2 [gemessen (Foto)]
TROCAR_RIB_COUNT = 15       # Anzahl Haltering-Rillen              [gemessen (Foto)] gezählt
TROCAR_RIB_PITCH = 5.0      # Abstand der Rillen, ±0,5            [gemessen (Foto)]
TROCAR_RIB_OD = 12.8        # Außendurchmesser über den Rillen, ±0,8 [gemessen (Foto)]
TROCAR_RIB_WIDTH = 0.8      # axiale Breite einer Rille            [geschätzt]

TROCAR_HOUSING_OD = 26.7    # Gehäuse-Außendurchmesser, ±2        [gemessen (Foto)]
TROCAR_HOUSING_LEN = 25.0   # Gehäuselänge (ohne Ring), ±2        [gemessen (Foto)]
TROCAR_HOUSING_CONE = 4.0   # Übergangskonus Kanüle -> Gehäuse     [geschätzt]
TROCAR_HOUSING_FLAT = 11.8  # Abstand Griffmulden-Fläche zur Achse [geschätzt] (4 Mulden)
TROCAR_RING_OD = 27.0       # Ring unter Gehäuse (Ventilsitz), ±2 [gemessen (Foto)]
TROCAR_RING_LEN = 8.5       # ±1,5                                 [gemessen (Foto)]
TROCAR_CAP_OD = 21.0        # weiße Dichtkappe, ±2                [gemessen (Foto)]
TROCAR_CAP_LEN = 8.0        # ±1,5                                 [gemessen (Foto)]
TROCAR_CAP_HOLE = 4.0       # Öffnung der Dichtmembran (elastisch) [geschätzt]

TROCAR_PORT_Z = 14.5        # Seitenanschluss: Abstand ab Gehäuse-Oberkante, ±2 [gemessen (Foto)]
TROCAR_PORT_OD = 4.8        # Rohr-Außendurchmesser, ±1           [gemessen (Foto)]
TROCAR_PORT_LEN = 22.4      # Länge ab Gehäusemantel bis Luer-Ende, ±2 [gemessen (Foto)]
TROCAR_PORT_ID = 2.5        # Bohrung                              [geschätzt]
TROCAR_STOPCOCK_SIZE = 8.0  # Hahnkörper (vereinfacht Würfel)      [gemessen (Foto)] ±2
TROCAR_STOPCOCK_POS = 6.0   # Hahnmitte ab Gehäusemantel           [gemessen (Foto)] ±2
TROCAR_LEVER_LEN = 12.0     # Hebellänge                           [gemessen (Foto)] ±2

# ---------------------------------------------------------------------------
# HOPKINS-Optik 5 mm, 30° (Storz-Nummer "2631B" unbestätigt)
# ---------------------------------------------------------------------------
OPT5_OD = 5.0               # Schaftdurchmesser                    [Katalog] Foto: 5,3 ±0,6
OPT5_LEN = 290.0            # Arbeitslänge (Spitze -> Gehäuse), ±10 [geschätzt] typ. 29–30 cm
OPT5_ANGLE = 30.0           # Blickrichtung / Schrägschliff        [Katalog]
OPT5_LENS_D = 2.4           # Objektiv-Fensterdurchmesser          [geschätzt]
OPT5_LENS_OFFSET = 0.7      # Linsenmitte zur Ferse versetzt (auf der Schrägfläche) [geschätzt]
OPT5_WALL = 0.25            # Außenrohr-Wand (Rand ohne Fasern)    [geschätzt]
OPT5_FIBER_GAP = 0.25       # Steg zwischen Linse und Faser-Sichel [geschätzt]
OPT5_BODY_OD = 13.0         # proximales Gehäuse                   [geschätzt]
OPT5_BODY_LEN = 40.0        #                                      [geschätzt]
OPT5_EYEPIECE_OD = 32.0     # Okulartrichter                       [geschätzt]
OPT5_EYEPIECE_LEN = 14.0    #                                      [geschätzt]
OPT5_POST_Z = 12.0          # Lichtleiteranschluss: Abstand ab Gehäusebeginn [geschätzt]
OPT5_POST_OD = 6.5          # Lichtleiterstutzen                   [geschätzt]
OPT5_POST_LEN = 16.0        # Überstand ab Achse                   [geschätzt]

# ---------------------------------------------------------------------------
# HOPKINS-Optik 10 mm, 0° (26003AA)
# ---------------------------------------------------------------------------
OPT10_OD = 10.0             # Schaftdurchmesser                    [Katalog]
OPT10_LEN = 310.0           # Arbeitslänge                         [Katalog] 31 cm
OPT10_LENS_D = 4.5          # Objektiv-Fenster                     [geschätzt]
OPT10_WALL = 0.35           #                                      [geschätzt]
OPT10_FIBER_GAP = 0.4       #                                      [geschätzt]
OPT10_BODY_OD = 16.0        #                                      [geschätzt]
OPT10_BODY_LEN = 45.0       #                                      [geschätzt]
OPT10_EYEPIECE_OD = 32.0    #                                      [geschätzt]
OPT10_EYEPIECE_LEN = 14.0   #                                      [geschätzt]
OPT10_POST_Z = 14.0         #                                      [geschätzt]
OPT10_POST_OD = 6.5         #                                      [geschätzt]
OPT10_POST_LEN = 18.0       #                                      [geschätzt]

# ---------------------------------------------------------------------------
# Referenzteile K1
# ---------------------------------------------------------------------------
PIEZO_OD = 10.0             # PZT-8-Ring                           [Katalog] (Bestellung)
PIEZO_ID = 5.0              #                                      [Katalog]
PIEZO_H = 2.0               #                                      [Katalog]
GLASS_D = 10.0              # Deckglas rund                        [Katalog]
GLASS_T_THIN = 0.15         # Deckgläschen (Nr. 1)                 [Katalog] typ. 0,13–0,17
GLASS_T_THICK = 0.5         # dickere Variante                     [Katalog]

# ---------------------------------------------------------------------------
# Baugruppe / Schnittstellen
# ---------------------------------------------------------------------------
ASM_OPTIC_PROTRUSION = 15.0  # Optikspitze ragt so weit aus der Trokarspitze [Annahme]
ASM_GAP_TIP_RING = 0.2       # Luft zwischen vorderstem Punkt der Optikspitze und Piezo-Ring [Annahme]
ASM_GLASS_T = GLASS_T_THIN   # in der Baugruppe verwendete Glasdicke
K1_SLEEVE_CLEARANCE = 0.2    # Hülsen-ID = Optik-OD + dieser Wert (diametral) [Annahme, Form 4; mit Passungsprobe 5,1–5,4 bestätigen]
K1_TROCAR_CLEARANCE = 0.3    # Kappen-OD max = Trokar-ID - dieser Wert (diametral) [Annahme]

# ---------------------------------------------------------------------------
# K1-Gegenstück (Halter hinter dem Ring, kameraabgewandte Seite, um die Optik)
# Ring bündig mit der Optikspitze: Ring z = 0 … PIEZO_H, Halter dahinter.
# ---------------------------------------------------------------------------
K1_GLUE_GAP = 0.5            # Spalt Ring-Rückseite -> Halter (Heißkleber-/Silikonpunkte) [Annahme]
K1_HOLDER_LEN = 15.0         # Länge des Halters                    [Annahme]
K1_HOLDER_OD = PIEZO_OD      # Außen-Ø vorne = Ring-Ø (passt in Trokar) [Annahme]
K1_WALL_MIN = 0.8            # min. Wandstärke (Kegel hinten)       [Annahme, Form 4]
K1_PAD_N = 3                 # Abstandsnoppen auf der Stirnfläche (bei 0°, 120°, 240°)
K1_PAD_D = 1.0               # Noppen-Ø                             [Annahme]
K1_GROOVE_W = 1.2            # Kabelnut Breite (Litze/Draht bis Ø0,6 mit Isolierung) [Annahme, großzügig]
K1_GROOVE_D = 0.8            # Kabelnut Tiefe                       [Annahme]
K1_POCKET_W = 3.2            # Lötstellentasche in der Halter-Stirnfläche (bei 90° und 270°), Breite [Annahme]
K1_POCKET_R0 = 3.2           # Tasche beginnt bei diesem Radius     [Annahme]
K1_POCKET_DEPTH = 1.0        # Tiefe axial (plus Klebespalt 0,5 = 1,5 mm Platz für Lötpunkt) [Annahme]
K1_CHAMFER = 0.3             # Fase am Bohrungseingang hinten       [Annahme]

# ---------------------------------------------------------------------------
# Fenster (alle Varianten): Ø = Ring-Ø, Kerbe über der vorderen Lötstelle (bei 90°)
# Fenster vor dem Ring: z = -K1_WINDOW_T … 0. Lasergeschnitten (PMMA) oder gedruckt (Clear V5).
# ---------------------------------------------------------------------------
K1_WINDOW_D = 10.0           # Fenster-Ø = Ring-Ø                   [Festlegung 01.12.]
K1_WINDOW_T = 1.0            # Fensterdicke                         [Festlegung 01.12.]
K1_NOTCH_W = 3.0             # Lötkerbe Breite (runder Grund)       [Annahme, Lötpunkt ≈ Ø1,5]
K1_NOTCH_R0 = 3.4            # Lötkerbe reicht innen bis zu diesem Radius (Sichtfeld endet bei ≈ 2) [Annahme]
K1_SOLDER_R = 4.2            # Radius der Lötpunkte auf beiden Elektroden [Annahme]
K1_FOIL_W = 2.0              # Kupferfolienband (Vorderelektrode um die Ringkante nach hinten) [Annahme]
K1_FOIL_T = 0.07             # Dicke inkl. Kleber                   [Katalog, typ. 0,06–0,08]
K1_WIRE_D = 0.5              # Anschlussdraht mit Isolierung (z. B. Kupferlackdraht 26 AWG/Litze) [Annahme]

# ---------------------------------------------------------------------------
# K5c: CO₂-Kanal im Druckteil, Flachdüse über dem Fenster, Schlauchnase hinten
# Kanal bei 0° (+x): flacher Schlitz neben Ring/Fenster, dahinter runder Kanal in der Halterwand.
# ---------------------------------------------------------------------------
K5_GAP = 0.15                # Luft Rippe/Düse zu Ring und Fenster  [Annahme]
K5_WALL_IN = 0.4             # Wand Schlitz -> Ringseite            [Formlabs-Leitfaden: gestützte Wand ≥ 0,4]
K5_SLOT_R = 0.5              # Schlitz radial (flacher Kanal neben dem Ring) [Formlabs-Leitfaden: Bohrung ≥ 0,5]
K5_SLOT_T = 2.6              # Schlitz tangential (Querschnitt 1,3 mm²) [Annahme]
K5_WALL = 0.4                # Außenwand                            [Formlabs-Leitfaden: gestützte Wand ≥ 0,4]
K5_WALL_KNAPP = 0.3          # knappe Variante (Ø12,5) zum Ausprobieren auf dem Form 4 [Annahme]
K5_ROOF = 0.4                # Dach über dem Düsenspalt             [Annahme]
K5_NOZZLE_H = 0.5            # Düsenspalt-Höhe über dem Fenster     [Formlabs-Leitfaden: Bohrung/Gravur ≥ 0,5]
K5_LIP_R = 3.7               # Lippenkante der Düse (außerhalb Sichtfeld) [Annahme]
K5_CH_D = 1.0                # runder Kanal in der Halterwand       [Annahme]
K5_CH_R = 4.2                # Radius Kanal- und Nasenachse          [Annahme]
K5_TRANS_LEN = 3.5           # Länge des schrägen Übergangs Schlitz -> Kanal [Annahme]
K5_NOSE_LEN = 8.0            # Schlauchnase hinten                  [Annahme]
K5_NOSE_OD = 1.7             # Nasenschaft (Silikonschlauch 1,5 × 3 mm) [Annahme]
K5_BARB_OD = 2.1             # Widerhaken                           [Annahme]
K5_NOSE_ID = 0.9             # Bohrung in der Nase (Wand 0,4)       [Formlabs-Leitfaden: Bohrung ≥ 0,5, Wand ≥ 0,4]
K5_HOSE_ID = 1.5             # Silikonschlauch Innen-Ø              [Katalog]
K5_HOSE_OD = 3.0             # Silikonschlauch Außen-Ø              [Katalog]

# Export-Feinheit (STL)
STL_TOL = 0.02               # lineare Toleranz
STL_ANG_TOL = 0.2            # Winkeltoleranz in rad
