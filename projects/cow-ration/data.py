"""
Reference tables transcribed from "Nutrition des ruminants" (Prof. Chadi Hosri,
Universite Libanaise, Faculte d'Agronomie). Page numbers refer to the course PDF.

Single source of truth: build.py turns this into the HTML calculator and the Excel
workbook, so both tools always use identical numbers.
"""

# ---------------------------------------------------------------------------
# INRA 2007, tableau 2.2 (course p.18): ingestion capacity of a dairy cow
# CI = (Format + Potentiel lait + Reserves) x Lactation x Gestation x Maturite
# ---------------------------------------------------------------------------
INRA_FORMAT = [(450, 11.7), (500, 12.4), (550, 13.2), (600, 13.9), (650, 14.7),
               (700, 15.4), (750, 16.2), (800, 16.9)]
INRA_MILK = [(0, 0.0), (5, 0.75), (10, 1.5), (15, 2.25), (20, 3.0), (25, 3.75),
             (30, 4.5), (35, 5.25), (40, 6.0), (45, 6.75), (50, 7.5), (55, 8.25),
             (60, 9.0)]
INRA_BCS = [(0.5, 3.75), (1, 3.0), (1.5, 2.25), (2, 1.5), (2.5, 0.75), (3, 0.0),
            (3.5, -0.75), (4, -1.5), (4.5, -2.25), (5, -3.0)]
# weeks of lactation -> (primiparous, multiparous). The table prints ">24 : 1 / 0,00";
# 0,00 for multiparous is a typo (it would make intake zero), so 1.00 is used.
INRA_LACT = [(1, 0.7, 0.74), (2, 0.7, 0.78), (3, 0.8, 0.81), (4, 0.8, 0.84),
             (6, 0.9, 0.89), (8, 0.9, 0.92), (10, 0.9, 0.94), (12, 0.9, 0.96),
             (14, 1.0, 0.97), (16, 1.0, 0.98), (20, 1.0, 0.99), (24, 1.0, 0.99),
             (25, 1.0, 1.00)]
# weeks of gestation: "<30" = 1.00, ">40" = 0.80
INRA_GEST = [(29, 1.00), (30, 0.98), (31, 0.98), (32, 0.97), (33, 0.97), (34, 0.96),
             (35, 0.94), (36, 0.93), (37, 0.91), (38, 0.88), (39, 0.84), (40, 0.80)]
# age in months: ">60" = 1.00
INRA_MAT = [(20, 0.78), (24, 0.84), (28, 0.88), (32, 0.91), (36, 0.94), (40, 0.96),
            (44, 0.97), (48, 0.98), (52, 0.98), (56, 0.99), (60, 1.00)]

# ---------------------------------------------------------------------------
# ICAR (2013), course p.19: requirements per day
# columns: DM kg, TDN kg, ME Mcal, MP g, RDP g, UDP g, CP g
# ---------------------------------------------------------------------------
ICAR_COLS = ["DM", "TDN", "ME", "MP", "RDP", "UDP", "CP"]
ICAR_MAINT = [  # body weight kg
    (200, 4.32, 1.92, 6.94, 141, 220, 39, 259),
    (250, 5.40, 2.28, 8.24, 167, 260, 46, 306),
    (300, 6.48, 2.62, 9.47, 191, 298, 53, 351),
    (350, 7.56, 2.95, 10.67, 214, 335, 59, 394),
    (400, 8.64, 3.27, 11.82, 237, 370, 66, 436),
    (450, 9.72, 3.58, 12.94, 259, 405, 71, 476),
    (500, 10.80, 3.88, 14.04, 280, 438, 77, 515),
    (550, 11.88, 4.18, 15.10, 301, 470, 83, 553),
    (600, 12.96, 4.47, 16.15, 321, 502, 89, 591),
    (650, 14.04, 4.75, 17.18, 341, 533, 94, 627),
    (700, 15.12, 5.03, 18.19, 361, 563, 100, 663),
    (750, 16.20, 5.31, 19.19, 380, 593, 105, 698),
    (800, 17.28, 5.58, 20.17, 399, 623, 110, 733),
]
ICAR_PREG = [  # month of gestation band
    ("6-7", 0.85, 0.64, 2.30, 109, 96, 56, 169),
    ("7-8", 0.99, 0.74, 2.67, 143, 112, 85, 216),
    ("8-9", 1.13, 0.84, 3.05, 178, 128, 113, 263),
]
ICAR_MILK = [  # per kg milk, by milk fat %
    (3, 0.450, 0.290, 1.05, 51, 44, 44, 96),
    (4, 0.510, 0.330, 1.20, 51, 50, 37, 96),
    (5, 0.570, 0.370, 1.34, 51, 56, 30, 96),
    (6, 0.640, 0.410, 1.50, 51, 62, 23, 96),
    (7, 0.700, 0.460, 1.64, 51, 69, 15, 96),
]

# ---------------------------------------------------------------------------
# Table A-6 (course p.20): daily recommendations for lactating dairy cows (lb units)
# columns: CP lb, NEL Mcal, TDN lb, Ca g, P g, VitA 1000IU, VitD 1000IU
# ---------------------------------------------------------------------------
A6_MAINT = [  # body weight lb
    (700, 0.62, 6.0, 5.8, 13, 10, 24, 10),
    (800, 0.67, 6.7, 6.4, 15, 11, 28, 11),
    (900, 0.71, 7.3, 7.0, 17, 12, 31, 12),
    (1000, 0.76, 7.9, 7.6, 19, 14, 34, 14),
    (1100, 0.80, 8.5, 8.2, 21, 15, 38, 15),
    (1200, 0.85, 9.0, 8.7, 23, 16, 41, 16),
    (1300, 0.89, 9.6, 9.2, 25, 17, 45, 18),
    (1400, 0.93, 10.1, 9.8, 26, 20, 48, 19),
    (1500, 0.97, 10.7, 10.3, 28, 21, 52, 20),
    (1600, 1.01, 11.2, 10.8, 30, 23, 55, 22),
    (1700, 1.05, 11.7, 11.3, 34, 24, 59, 23),
]
A6_GEST = [  # add for gestation of mature dry cows (last 2 months), by BW lb
    (700, 1.04, 1.8, 1.8, 9, 4), (800, 1.17, 2.0, 1.9, 10, 5),
    (900, 1.29, 2.2, 2.1, 11, 5), (1000, 1.45, 2.4, 2.4, 12, 5),
    (1100, 1.52, 2.5, 2.6, 13, 6), (1200, 1.63, 2.7, 2.7, 14, 7),
    (1300, 1.73, 2.9, 2.9, 15, 7), (1400, 1.84, 3.0, 3.1, 16, 8),
    (1500, 1.95, 3.2, 3.2, 17, 9), (1600, 2.06, 3.4, 3.4, 19, 9),
    (1700, 2.16, 3.5, 3.6, 20, 9),
]
A6_MILK = [  # per lb milk, by fat %: CP lb, NEL Mcal, TDN lb, Ca g, P g
    (3.0, 0.078, 0.29, 0.28, 1.2, 0.8), (3.5, 0.084, 0.31, 0.30, 1.4, 0.8),
    (4.0, 0.090, 0.33, 0.32, 1.5, 0.9), (4.5, 0.096, 0.36, 0.34, 1.6, 1.0),
    (5.0, 0.101, 0.38, 0.36, 1.7, 1.0), (5.5, 0.107, 0.40, 0.39, 1.8, 1.1),
]
# per lb of body weight change: CP lb, NEL Mcal, TDN lb
A6_BW_LOSS = (-0.32, -2.23, -2.17)
A6_BW_GAIN = (0.32, 2.32, 2.26)

# Table A-3 (course p.19): heart girth (inches) -> weight (lb)
HEART_GIRTH = [(26, 80), (27, 84), (28, 89), (29, 95), (30, 101), (31, 108), (32, 118),
               (33, 128), (34, 138), (35, 148), (36, 158), (37, 168), (38, 180), (39, 192),
               (40, 208), (41, 224), (42, 240), (43, 258), (44, 276), (45, 294), (46, 314),
               (47, 334), (48, 354), (49, 374), (50, 394), (51, 414), (52, 434), (53, 456),
               (54, 478), (55, 501), (56, 526), (57, 552), (58, 579), (59, 607), (60, 637),
               (61, 668), (62, 700), (63, 732), (64, 766), (65, 800), (66, 835), (67, 871),
               (68, 908), (69, 947), (70, 987), (71, 1027), (72, 1069), (73, 1111),
               (74, 1153), (75, 1197), (76, 1241), (77, 1285), (78, 1331), (79, 1377),
               (80, 1423), (81, 1469), (82, 1515), (83, 1561), (84, 1607), (85, 1659),
               (86, 1712), (87, 1764), (88, 1816), (90, 1868), (91, 1921), (92, 1975)]

# ---------------------------------------------------------------------------
# Feed values: Tables A-9 (forages), A-10 (energy concentrates), A-11 (protein
# concentrates), course p.22-23.
# Fields: name, group, DM%, CP, UIP%CP, DIP%CP, SIP%CP, ADF, NDF, NFC, TDN,
#         NEL Mcal/lb DM, NEG Mcal/lb DM, Fat, Ash, Ca, P, Max %DMI, starch
# A-10/A-11 print no DM%: concentrates use an assumed DM% (flagged dm_assumed).
# starch: "F" fast-degraded starch/sugar, "S" slowly degraded starch, "" none.
# ---------------------------------------------------------------------------
F, E, P = "forage", "energy", "protein"
FEEDS_RAW = [
    # ---- A-9 forages
    ("Alfalfa hay, early vegetative", F, 90, 23.0, 25, 75, 30, 28, 38, 24.8, 66, .68, .42, 4.0, 10.2, 1.80, .35, None, ""),
    ("Alfalfa hay, early bloom", F, 90, 18.0, 30, 70, 29, 31, 42, 27.4, 60, .61, .34, 3.0, 9.6, 1.41, .22, None, ""),
    ("Alfalfa hay, mid-bloom", F, 90, 17.0, 33, 67, 28, 35, 46, 25.3, 58, .59, .31, 2.6, 9.1, 1.41, .24, None, ""),
    ("Alfalfa hay, full bloom", F, 90, 15.0, 40, 60, 26, 37, 50, 24.1, 55, .56, .26, 2.0, 8.9, 1.25, .22, None, ""),
    ("Alfalfa haylage, early bloom (65% DM)", F, 65, 18.0, 24, 76, 35, 31, 42, 27.4, 60, .61, .34, 3.0, 9.6, 1.41, .22, None, ""),
    ("Alfalfa haylage, early bloom (50% DM)", F, 50, 18.0, 22, 78, 40, 31, 42, 27.4, 60, .61, .34, 3.0, 9.6, 1.41, .22, None, ""),
    ("Alfalfa haylage, early bloom (30% DM)", F, 30, 18.0, 16, 84, 55, 31, 42, 27.4, 60, .61, .34, 3.0, 9.6, 1.41, .22, None, ""),
    ("Alfalfa-grass (1/2-1/2), early", F, 50, 17.0, 29, 71, 28, 33, 49, 21.9, 64, .64, .39, 2.8, 9.9, .86, .30, None, ""),
    ("Alfalfa-grass (1/2-1/2), late", F, 50, 13.0, 35, 65, 25, 40, 60, 15.5, 53, .54, .25, 2.2, 8.4, .78, .22, None, ""),
    ("Barlage, average", F, 45, 9.0, 25, 75, 25, 33, 60, 21.4, 63, .64, .26, 2.1, 7.6, .21, .30, None, ""),
    ("Birdsfoot trefoil, early bloom", F, 90, 18.0, 30, 70, 29, 33, 43, 29.5, 63, .64, .32, 2.1, 7.4, 1.75, .22, None, ""),
    ("Bromegrass, pasture spring", F, 25, 24.0, 20, 80, 45, 30, 55, 9.0, 72, .74, .47, 2.6, 9.4, .40, .37, None, ""),
    ("Bromegrass, late bloom", F, 90, 10.0, 40, 60, 20, 43, 68, 11.3, 59, .60, .32, 2.3, 8.4, .30, .35, None, ""),
    ("Clover, alsike, average", F, 90, 14.9, 40, 60, 26, 35, 46, 27.4, 58, .59, .31, 3.0, 8.7, 1.29, .26, None, ""),
    ("Clover, ladino, pasture", F, 20, 22.0, 15, 85, 35, 32, 36, 29.2, 65, .67, .44, 2.7, 10.1, 1.35, .31, None, ""),
    ("Clover, red, average", F, 50, 16.0, 25, 75, 40, 36, 46, 26.7, 55, .56, .26, 2.8, 8.5, 1.53, .25, None, ""),
    ("Corn silage, high in grain", F, 35, 8.1, 35, 65, 45, 22, 42, 42.3, 72, .73, .47, 3.1, 4.5, .20, .22, None, ""),
    ("Corn silage, average in grain", F, 35, 8.5, 30, 70, 50, 26, 48, 39.5, 70, .70, .43, 3.0, 5.0, .20, .22, None, ""),
    ("Corn silage, low in grain", F, 35, 9.0, 30, 70, 55, 30, 52, 33.4, 62, .64, .36, 3.0, 7.2, .34, .19, None, ""),
    ("Corn silage, avg grain + 10 lb urea/T", F, 35, 12.0, 25, 75, 65, 23, 44, 39.5, 70, .70, .43, 3.0, 5.0, .23, .22, None, ""),
    ("Cornstover", F, 90, 5.9, 35, 65, 55, 39, 67, 18.6, 50, .50, .19, 1.3, 7.2, .57, .10, None, ""),
    ("Oatlage, boot", F, 45, 14.0, 25, 75, 50, 35, 58, 15.5, 61, .59, .34, 4.1, 8.4, .34, .24, None, ""),
    ("Oatlage, dough", F, 45, 9.0, 30, 70, 45, 44, 74, 5.9, 53, .54, .24, 4.2, 6.9, .37, .17, None, ""),
    ("Orchardgrass, boot", F, 90, 15.0, 25, 75, 45, 34, 61, 12.5, 65, .67, .40, 2.8, 8.7, .27, .34, None, ""),
    ("Orchardgrass, headed", F, 90, 8.4, 30, 70, 40, 45, 72, 6.1, 54, .55, .25, 3.4, 10.1, .26, .30, None, ""),
    ("Peas and oats", F, 50, 18.0, 28, 72, 50, 30, 46, 23.5, 58, .57, .29, 4.0, 8.5, .34, .28, None, ""),
    ("Quackgrass", F, 90, 11.0, 40, 60, 45, 48, 79, 0.0, 52, .48, .20, 1.8, 8.0, .34, .28, None, ""),
    ("Reed canary grass", F, 90, 11.0, 35, 65, 40, 39, 68, 11.0, 54, .55, .28, 2.7, 7.3, .37, .21, None, ""),
    ("Sorghum silage", F, 30, 7.5, 30, 70, 45, 38, 63, 17.8, 60, .61, .34, 3.0, 8.7, .35, .21, None, ""),
    ("Sorghum-sudan grass silage", F, 30, 10.8, 30, 70, 45, 42, 68, 8.6, 56, .56, .26, 2.8, 9.8, .46, .21, None, ""),
    ("Soybean silage", F, 40, 18.2, 24, 76, 35, 34, 46, 23.3, 53, .54, .25, 2.6, 9.9, 1.32, .44, None, ""),
    ("Straw, oats", F, 90, 4.4, 30, 70, 25, 47, 70, 15.6, 50, .50, .19, 2.2, 7.8, .24, .06, None, ""),
    ("Straw, wheat", F, 90, 3.6, 30, 70, 25, 54, 85, 1.8, 44, .44, .10, 1.8, 7.8, .18, .05, None, ""),
    ("Straw, barley", F, 90, 4.3, 30, 70, 25, 59, 80, 6.7, 49, .49, .24, 1.9, 7.1, .30, .07, None, ""),
    ("Sweet corn silage, process residue", F, 30, 7.7, 30, 70, 50, 34, 61, 21.2, 67, .69, .43, 5.2, 4.9, .30, .90, None, ""),
    ("Triticale silage, boot", F, 40, 17.5, 28, 72, 45, 31, 55, 17.0, 60, .61, .34, 2.5, 8.0, .56, .56, None, ""),
    ("Wheat silage", F, 40, 11.9, 25, 75, 45, 41, 68, 10.1, 55, .55, .25, 2.5, 7.5, .27, .27, None, ""),
    # ---- A-10 energy concentrates (DM% assumed)
    ("Barley", E, 89, 14, 25, 75, 20, 7, 26, 56, 84, .88, .64, 2.1, 2.6, .05, .37, 55, "F"),
    ("Beet pulp, plain", E, 91, 10, 45, 55, 30, 33, 54, 31, 78, .81, .57, 0.5, 4.4, .69, .08, 30, ""),
    ("Corn, ear", E, 87, 9, 50, 50, 16, 11, 28, 58, 80, .83, .56, 3.7, 1.9, .05, .26, 60, "S"),
    ("Corn, high-moisture ear", E, 70, 9, 40, 60, 30, 11, 28, 58, 80, .83, .56, 3.7, 1.9, .05, .26, 60, "F"),
    ("Corn, shelled, ground", E, 88, 10, 50, 50, 12, 3, 9, 75, 88, .92, .64, 4.3, 1.6, .02, .31, 55, "S"),
    ("Corn, high-moisture shelled", E, 72, 10, 40, 60, 45, 3, 9, 75, 88, .92, .64, 4.3, 1.6, .02, .31, 55, "F"),
    ("Corn, cobs", E, 90, 3, 65, 35, 18, 35, 89, 6, 47, .46, .11, 0.7, 1.7, .12, .04, 10, ""),
    ("Corn gluten feed", E, 90, 26, 30, 70, 50, 10, 45, 19, 82, .85, .58, 2.4, 7.5, .10, .82, 25, ""),
    ("Cottonseed, fuzzy (whole)", E, 92, 24, 35, 65, 35, 26, 37, 11, 96, 1.02, .74, 23.9, 4.5, .15, .73, 15, ""),
    ("Fat (bypass/added fat)", E, 99, 0, 0, 0, 0, 0, 0, 0, 177, 2.65, 2.65, 100.0, 0, 0, 0, 3, ""),
    ("Hominy", E, 90, 12, 50, 50, 19, 13, 25, 55, 92, .96, .68, 7.7, 3.1, .06, .58, 60, "S"),
    ("Molasses, cane", E, 75, 4, 0, 100, 100, 0, 0, 82, 72, .74, .54, 0.9, 13.3, 1.19, .11, 10, "F"),
    ("Oats", E, 89, 13, 20, 80, 53, 15, 32, 46, 76, .79, .52, 5.4, 3.4, .07, .39, 25, "F"),
    ("Rye", E, 88, 14, 19, 81, 50, 4, 9, 73, 80, .83, .56, 1.7, 1.9, .07, .36, 25, "F"),
    ("Sorghum (milo)", E, 89, 12, 53, 47, 12, 3, 9, 74, 83, .85, .59, 3.3, 2.1, .05, .35, 55, "S"),
    ("Soybean hulls", E, 90, 12, 30, 70, 20, 50, 67, 14, 77, .85, .55, 2.1, 5.1, .49, .21, 10, ""),
    ("Wheat", E, 89, 14, 20, 80, 73, 8, 13, 69, 88, .92, .64, 2.0, 1.9, .06, .41, 25, "F"),
    ("Wheat bran", E, 89, 17, 29, 71, 30, 15, 51, 21, 70, .77, .44, 4.4, 6.9, .12, 1.32, 15, ""),
    ("Wheat middlings", E, 89, 19, 25, 75, 40, 10, 37, 34, 83, .87, .55, 4.9, 5.2, .12, 1.00, 15, ""),
    ("Whey (dried)", E, 93, 14, 10, 90, 95, 0, 0, 76, 81, .90, .60, 0.7, 9.8, .98, .81, 5, "F"),
    # ---- A-11 protein concentrates (DM% assumed; "*" max = no limit, balance to need)
    ("Bloodmeal", P, 92, 87, 70, 30, 5, 0, 0, 6, 66, .69, .42, 1.4, 5.8, .32, .26, 2, ""),
    ("Brewers grains, dry", P, 92, 25, 53, 47, 3, 24, 46, 18, 66, .69, .42, 6.5, 4.8, .33, .55, 25, ""),
    ("Brewers grains, wet", P, 22, 26, 45, 55, 8, 23, 42, 21.3, 78, .81, .55, 6.5, 10.0, .33, .55, 25, ""),
    ("Canola meal", P, 90, 41, 23, 77, 28, 16, 27, 23, 69, .73, .45, 1.8, 7.5, .67, 1.04, None, ""),
    ("Corn gluten meal", P, 90, 67, 55, 45, 4, 5, 14, 13, 89, 1.00, .69, 2.4, 3.4, .08, .54, 5, ""),
    ("Cottonseed meal (41)", P, 90, 46, 22, 59, 20, 19, 26, 20, 76, .83, .55, 1.3, 7.0, .22, 1.21, None, ""),
    ("Distillers grain, corn", P, 92, 25, 60, 40, 15, 18, 44, 16, 88, .99, .68, 10.3, 4.8, .15, .71, 25, ""),
    ("Feathermeal", P, 93, 85, 70, 30, 9, 10, 10, 0, 68, .69, .41, 3.2, 4.0, .49, .33, 2, ""),
    ("Fishmeal", P, 92, 67, 80, 20, 12, 0, 0, 2, 73, .79, .50, 10.5, 20.8, 5.65, 3.16, 4, ""),
    ("Linseed meal", P, 90, 38, 35, 65, 20, 19, 25, 29, 78, .85, .56, 1.5, 6.5, .43, .89, None, ""),
    ("Malt sprouts", P, 92, 28, 53, 47, 48, 18, 46, 20, 70, .72, .45, 1.5, 4.8, .26, .74, 5, ""),
    ("Meat and bone meal", P, 94, 50, 60, 40, 15, 0, 0, 6, 68, .71, .44, 13.7, 30.4, 12.01, 5.82, 5, ""),
    ("Soybeans, raw", P, 90, 43, 20, 80, 40, 10, 13, 20, 91, 1.03, .71, 18.8, 5.5, .27, .65, 10, ""),
    ("Soybeans, heated", P, 90, 43, 48, 52, 10, 10, 13, 20, 91, 1.03, .71, 18.8, 5.5, .27, .65, 15, ""),
    ("Soybean meal (44)", P, 89, 50, 28, 72, 20, 10, 12, 29, 84, .84, .64, 1.5, 7.3, .30, .68, None, ""),
    ("Soybean meal (48)", P, 89, 55, 28, 72, 20, 6, 9, 26, 87, .86, .65, 1.7, 8.0, .33, .73, None, ""),
    ("Sunflower meal (28)", P, 90, 31, 24, 76, 30, 33, 40, 20, 58, .60, .36, 1.2, 8.1, .23, 1.03, 10, ""),
    ("Urea", P, 99, 287, 0, 100, 100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, ""),
]
FEED_KEYS = ["name", "group", "dm", "cp", "uip", "dip", "sip", "adf", "ndf", "nfc", "tdn",
             "nel", "neg", "fat", "ash", "ca", "p", "max", "starch"]


def feeds():
    out = []
    for row in FEEDS_RAW:
        d = dict(zip(FEED_KEYS, row))
        d["dm_assumed"] = d["group"] != F
        out.append(d)
    return out


# Mineral supplements used to close Ca / P gaps. Standard composition values,
# NOT from the course tables (flagged in both tools).
MINERALS = {
    "dcp": {"name": "Dicalcium phosphate", "ca": 23.0, "p": 18.0, "dm": 97},
    "lime": {"name": "Limestone (CaCO3)", "ca": 38.0, "p": 0.0, "dm": 98},
    "salt": {"name": "Salt (NaCl)", "ca": 0.0, "p": 0.0, "dm": 99},
}

# Default scenario = the course worked example (p.19-20) with the teacher's
# example ingredients (handwritten notes p.21).
DEFAULTS = {
    "bw": 575, "milk": 33, "fat": 4.0, "bcs": 2.5, "lactWeek": 16, "lactNo": 3,
    "gestWeek": 9, "age": 40, "bwChange": 0.0,
    "mode": "auto", "forageFixed": 60, "forageMin": 50, "forageMax": 70,
    "dmiOverride": None, "neSource": "table", "saltPct": 0.5, "herd": 1,
    # % of each group (DM basis). Same proportions as the class ration below.
    "forages": [["Alfalfa hay, early bloom", 50], ["Corn silage, average in grain", 37.5],
                ["Straw, wheat", 12.5]],
    "energy": [["Corn, shelled, ground", 28.6], ["Barley", 28.6], ["Wheat bran", 28.6],
               ["Cottonseed, fuzzy (whole)", 14.2]],
    "protein": [["Soybean meal (48)", 100]],
}

# Handwritten class ration (notes p.21): kg DM for a 16 kg DMI, 8 forage + 8 concentrate.
CLASS_KG = {
    "forages": [["Alfalfa hay, early bloom", 4], ["Corn silage, average in grain", 3], ["Straw, wheat", 1]],
    "energy": [["Corn, shelled, ground", 2], ["Barley", 2], ["Wheat bran", 2], ["Cottonseed, fuzzy (whole)", 1]],
    "protein": [["Soybean meal (48)", 1]],
}

# Three rations computed for every cow from the course feed tables, independent of the feeds
# the user selected. base = the forage given in the largest amount (straw aside, it only fills up
# cows with low needs). min = smallest % of the ration DM for that feed (keeps the base feed in).
_CONC = ["Corn, shelled, ground", "Barley", "Wheat", "Wheat bran", "Cottonseed, fuzzy (whole)", "Fat (bypass/added fat)",
         "Soybean meal (48)", "Soybeans, heated", "Corn gluten meal", "Distillers grain, corn"]
SCENARIOS = [
    {"id": "A", "title": "Corn silage based", "forageMin": 50,
     "base": "Corn silage, high in grain",
     "why": "Corn silage first, then alfalfa hay. At least 50% forage.",
     "min": {"Corn silage, high in grain": 25, "Alfalfa hay, early vegetative": 8},
     "feeds": ["Corn silage, high in grain", "Alfalfa hay, early vegetative", "Straw, wheat"] + _CONC},
    {"id": "B", "title": "Alfalfa hay based", "forageMin": 50,
     "base": "Alfalfa hay, early vegetative",
     "why": "Alfalfa hay first, then corn silage. At least 50% forage.",
     "min": {"Alfalfa hay, early vegetative": 28},
     "feeds": ["Alfalfa hay, early vegetative", "Corn silage, high in grain", "Straw, barley"] + _CONC},
    {"id": "C", "title": "Spring pasture based", "forageMin": 60,
     "base": "Bromegrass, pasture spring",
     "why": "Fresh spring grass first. At least 60% forage, the better ratio.",
     "min": {"Bromegrass, pasture spring": 30, "Alfalfa hay, early vegetative": 5},
     "feeds": ["Bromegrass, pasture spring", "Alfalfa hay, early vegetative", "Corn silage, high in grain", "Straw, wheat"] + _CONC},
]
