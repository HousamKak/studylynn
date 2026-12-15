"""Build the Excel ration calculator (live formulas) from data.py.
Usage: python build_xlsx.py [out.xlsx]
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L

import data

FONT = "Arial"
f_base = Font(name=FONT, size=10)
f_bold = Font(name=FONT, size=10, bold=True)
f_title = Font(name=FONT, size=16, bold=True, color="1F4E3D")
f_h = Font(name=FONT, size=11, bold=True, color="FFFFFF")
f_input = Font(name=FONT, size=10, color="0000FF", bold=True)
f_link = Font(name=FONT, size=10, color="008000")
f_note = Font(name=FONT, size=9, italic=True, color="666666")
fill_h = PatternFill("solid", fgColor="1F4E3D")
fill_sub = PatternFill("solid", fgColor="DCEBE3")
fill_in = PatternFill("solid", fgColor="FFFF00")
fill_out = PatternFill("solid", fgColor="F3F6F4")
thin = Side(style="thin", color="BBBBBB")
box = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()
ws_c = wb.active
ws_c.title = "Controller"
ws_r = wb.create_sheet("Ration")
ws_calc = wb.create_sheet("Calc")
ws_f = wb.create_sheet("Feeds")
ws_t = wb.create_sheet("Tables")
ws_m = wb.create_sheet("Method")


def put(ws, ref, value, font=f_base, fill=None, fmt=None, align=None, border=None):
    c = ws[ref]
    c.value = value
    c.font = font
    if fill: c.fill = fill
    if fmt: c.number_format = fmt
    if align: c.alignment = align
    if border: c.border = border
    return c


def header_row(ws, row, col0, labels, widths=None):
    for i, lab in enumerate(labels):
        put(ws, f"{L(col0 + i)}{row}", lab, f_h, fill_h, align=Alignment(horizontal="center", vertical="center", wrap_text=True))


# ---------------------------------------------------------------- Tables sheet
T = {}  # name -> dict(X=range, cols={...}, n=)


def write_table(ws, top, left, title, headers, rows, key):
    put(ws, f"{L(left)}{top}", title, f_bold)
    header_row(ws, top + 1, left, headers)
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            put(ws, f"{L(left + j)}{top + 2 + i}", v, f_base, border=box)
    first, last = top + 2, top + 1 + len(rows)
    ref = lambda j: f"Tables!${L(left + j)}${first}:${L(left + j)}${last}"
    T[key] = {"n": len(rows), "col": ref}
    return last + 2


r = 1
put(ws_t, "A1", "Reference tables (transcribed from the course PDF). Do not edit unless the source changes.", f_bold)
r = write_table(ws_t, 3, 1, "INRA 2007 tab. 2.2: Format (BW kg -> value)", ["BW kg", "Value"], data.INRA_FORMAT, "fmt")
r2 = write_table(ws_t, 3, 4, "INRA: Milk potential (kg/d -> value)", ["Milk kg", "Value"], data.INRA_MILK, "milk")
r3 = write_table(ws_t, 3, 7, "INRA: Reserves (BCS -> value)", ["BCS", "Value"], data.INRA_BCS, "bcs")
r4 = write_table(ws_t, 3, 10, "INRA: Lactation factor (week; >24 = row 25)", ["Week", "Primi", "Multi"], data.INRA_LACT, "lact")
r5 = write_table(ws_t, 3, 14, "INRA: Gestation factor (week; <30 = 1)", ["Week", "Factor"], data.INRA_GEST, "gest")
r6 = write_table(ws_t, 3, 17, "INRA: Maturity (age months)", ["Months", "Factor"], data.INRA_MAT, "mat")
put(ws_t, "J18", "Note: the printed table shows 0,00 for multiparous >24 weeks; treated as a typo, 1.00 used.", f_note)
top = max(r, r2, r3, r4, r5, r6) + 1
icar_h = ["", "DM kg", "TDN kg", "ME Mcal", "MP g", "RDP g", "UDP g", "CP g"]
r = write_table(ws_t, top, 1, "ICAR 2013: maintenance / day (BW kg)", ["BW kg"] + icar_h[1:], data.ICAR_MAINT, "icarM")
r = write_table(ws_t, r, 1, "ICAR: additional for pregnancy (month band; index 1,2,3)", ["Months"] + icar_h[1:], data.ICAR_PREG, "icarP")
r = write_table(ws_t, r, 1, "ICAR: per kg milk (by fat %)", ["Fat %"] + icar_h[1:], data.ICAR_MILK, "icarL")
a6h = ["CP lb", "NEL Mcal", "TDN lb", "Ca g", "P g"]
r = write_table(ws_t, top, 11, "Table A-6: maintenance of mature lactating cow (BW lb)", ["BW lb"] + a6h + ["Vit A 1000IU", "Vit D 1000IU"], data.A6_MAINT, "a6M")
r = write_table(ws_t, r, 11, "Table A-6: add for gestation (last 2 months), BW lb", ["BW lb"] + a6h, data.A6_GEST, "a6G")
r = write_table(ws_t, r, 11, "Table A-6: per lb milk (by fat %)", ["Fat %"] + a6h, data.A6_MILK, "a6L")
r = write_table(ws_t, r, 11, "Table A-3: heart girth (in) -> weight (lb)", ["Girth in", "Weight lb"], data.HEART_GIRTH, "hg")
for c in range(1, 20):
    ws_t.column_dimensions[L(c)].width = 11


def interp(x, key, col):
    t = T[key]
    X, Y, n = t["col"](0), t["col"](col), t["n"]
    xc = f"MIN(MAX({x},INDEX({X},1)),INDEX({X},{n}))"
    i = f"MIN(MATCH({xc},{X},1),{n - 1})"
    return (f"(INDEX({Y},{i})+(INDEX({Y},{i}+1)-INDEX({Y},{i}))*({xc}-INDEX({X},{i}))"
            f"/(INDEX({X},{i}+1)-INDEX({X},{i})))")


# ---------------------------------------------------------------- Feeds sheet
feeds = data.feeds()
fh = ["Feed", "Group", "DM % (as fed)", "CP %DM", "UIP %CP", "DIP %CP", "SIP %CP", "ADF %DM", "NDF %DM",
      "NFC %DM", "TDN %DM", "NEL Mcal/lb DM", "NEG Mcal/lb DM", "Fat %DM", "Ash %DM", "Ca %DM", "P %DM",
      "Max % of DMI", "Starch (F fast / S slow)", "NEL used, Mcal/kg DM", "DM% source"]
header_row(ws_f, 1, 1, fh)
ws_f.row_dimensions[1].height = 42
keys = ["name", "group", "dm", "cp", "uip", "dip", "sip", "adf", "ndf", "nfc", "tdn", "nel", "neg", "fat", "ash", "ca", "p", "max", "starch"]
grp_rows = {}
for i, fd in enumerate(feeds):
    row = i + 2
    for j, k in enumerate(keys):
        v = fd[k]
        if k == "group":
            v = v.capitalize()
        cell = put(ws_f, f"{L(j + 1)}{row}", v if v is not None else None, f_base, border=box)
        if k == "dm" and fd["dm_assumed"]:
            cell.font = f_input
    put(ws_f, f"T{row}", f'=IF(Controller!$C$20="Formula",MAX(0,K{row}*0.01114-0.054),L{row})*2.20462262', f_base, fmt="0.000", border=box)
    put(ws_f, f"U{row}", "assumed (table gives none), editable" if fd["dm_assumed"] else "Table A-9", f_note)
    g = fd["group"]
    grp_rows.setdefault(g, [row, row])[1] = row
NF = len(feeds) + 1
ws_f.column_dimensions["A"].width = 38
for c in range(2, 22):
    ws_f.column_dimensions[L(c)].width = 10
ws_f.column_dimensions["U"].width = 34
ws_f.freeze_panes = "B2"
put(ws_f, f"A{NF + 2}", "Sources: Tables A-9 (forages), A-10 (energy concentrates), A-11 (protein concentrates), course p.22-23. "
     "A-10/A-11 print no DM%: blue DM% values are typical assumptions, edit them to your feed analysis. "
     "Column T: NEL used by the calculator (Table value, or the course formula NE = TDN x 0.01114 - 0.054, which gives Mcal per lb; x 2.2046 converts to Mcal/kg).", f_note)
FEED_NAMES = f"Feeds!$A$2:$A${NF}"
fcol = lambda c: f"Feeds!${c}$2:${c}${NF}"

# ---------------------------------------------------------------- Controller inputs
ws_c.column_dimensions["A"].width = 2
ws_c.column_dimensions["B"].width = 44
ws_c.column_dimensions["C"].width = 36
ws_c.column_dimensions["D"].width = 12
ws_c.column_dimensions["E"].width = 12
for c, w in zip("FGHIJKL", [34, 9, 12, 12, 9, 10, 3]):
    ws_c.column_dimensions[c].width = w

put(ws_c, "B1", "Dairy cow ration calculator", f_title)
put(ws_c, "B2", "Edit only the yellow cells (blue text). Everything else recalculates. Course: Nutrition des Ruminants (Prof. C. Hosri).", f_note)

D = data.DEFAULTS
inputs = [
    (4, "Body weight (kg)", D["bw"], "0"),
    (5, "Milk yield (kg/day)", D["milk"], "0.0"),
    (6, "Milk fat (%)", D["fat"], "0.0"),
    (7, "Body condition score (0.5 to 5)", D["bcs"], "0.0"),
    (8, "Week of lactation", D["lactWeek"], "0"),
    (9, "Lactation number (1, 2, 3 = 3 or more)", D["lactNo"], "0"),
    (10, "Week of gestation (0 if not pregnant)", D["gestWeek"], "0"),
    (11, "Age (months)", D["age"], "0"),
    (12, "Body weight change (kg/day, + gain, - loss)", D["bwChange"], "0.00"),
    (13, "DMI override (kg DM/day, blank = INRA)", None, "0.00"),
    (14, "Number of cows (herd)", D["herd"], "0"),
    (16, "Mode (Auto / Fixed / Kg)", "Auto", None),
    (17, "Forage % of DM (Fixed mode)", D["forageFixed"], "0"),
    (18, "Forage minimum % (Auto)", D["forageMin"], "0"),
    (19, "Forage maximum % (Auto)", D["forageMax"], "0"),
    (20, "NE source (Table / Formula)", "Table", None),
    (21, "Salt (% of DMI)", D["saltPct"], "0.00"),
]
put(ws_c, "B3", "1. The cow", f_bold, fill_sub)
put(ws_c, "C3", "", fill=fill_sub)
put(ws_c, "B15", "2. Ration settings", f_bold, fill_sub)
put(ws_c, "C15", "", fill=fill_sub)
for row, lab, val, fmt in inputs:
    put(ws_c, f"B{row}", lab)
    put(ws_c, f"C{row}", val, f_input, fill_in, fmt=fmt, border=box, align=Alignment(horizontal="center"))
ws_c["C16"].comment = Comment("Auto: forage share as high as possible (rule 4) while meeting NEL and CP, within min/max.\n"
                              "Fixed: you set forage %, the protein concentrate is balanced to meet CP (Pearson square).\n"
                              "Kg: you type the kg DM of every feed in column E (the class method). Nothing is balanced for you.", "calc")
ws_c["C13"].comment = Comment("Leave blank to use the INRA ingestion capacity (course p.18).", "calc")
dv_mode = DataValidation(type="list", formula1='"Auto,Fixed,Kg"', allow_blank=False)
dv_ne = DataValidation(type="list", formula1='"Table,Formula"', allow_blank=False)
dv_lact = DataValidation(type="list", formula1='"1,2,3"', allow_blank=False)
for dv, ref in [(dv_mode, "C16"), (dv_ne, "C20"), (dv_lact, "C9")]:
    ws_c.add_data_validation(dv)
    dv.add(ref)

# feed selection rows
put(ws_c, "B23", "3. Feeds (% for Auto and Fixed, kg for Kg mode)", f_bold, fill_sub)
put(ws_c, "C23", "", fill=fill_sub)
put(ws_c, "D23", "", fill=fill_sub)
put(ws_c, "E23", "", fill=fill_sub)
header_row(ws_c, 24, 2, ["Group", "Feed", "% of group", "kg DM"])
ckg = {n: k for rows_ in data.CLASS_KG.values() for n, k in rows_}
slots = [("Forage", 5, D["forages"]), ("Energy", 6, D["energy"]), ("Protein", 4, D["protein"])]
SLOT_ROWS = []
row = 25
for grp, n, defaults in slots:
    a, b = grp_rows[grp.lower()]
    dv = DataValidation(type="list", formula1=f"=Feeds!$A${a}:$A${b}", allow_blank=True)
    ws_c.add_data_validation(dv)
    for k in range(n):
        name, pct_ = defaults[k] if k < len(defaults) else (None, None)
        put(ws_c, f"B{row}", grp + (" concentrate" if grp != "Forage" else ""), f_base, border=box)
        put(ws_c, f"C{row}", name, f_input, fill_in, border=box)
        put(ws_c, f"D{row}", pct_, f_input, fill_in, fmt="0.0", border=box, align=Alignment(horizontal="center"))
        put(ws_c, f"E{row}", ckg.get(name), f_input, fill_in, fmt="0.00", border=box, align=Alignment(horizontal="center"))
        dv.add(f"C{row}")
        SLOT_ROWS.append((grp, row))
        row += 1
SLOT_END = row - 1
r_ = 25
for grp, n, _ in slots:
    put(ws_c, f"B{row}", f"{grp} adds to", f_bold, fill_out, border=box)
    put(ws_c, f"C{row}", f'=IF(SUM(D{r_}:D{r_ + n - 1})=0,"no feed in %",IF(ABS(SUM(D{r_}:D{r_ + n - 1})-100)<0.15,"ok","not 100%: scaled to 100% for you"))', f_note, fill_out, border=box)
    put(ws_c, f"D{row}", f"=SUM(D{r_}:D{r_ + n - 1})", f_bold, fill_out, fmt="0.0", border=box, align=Alignment(horizontal="center"))
    put(ws_c, f"E{row}", f"=SUM(E{r_}:E{r_ + n - 1})", f_bold, fill_out, fmt="0.00", border=box, align=Alignment(horizontal="center"))
    r_ += n
    row += 1
put(ws_c, f"B{row}", "% = share of that group on a dry matter basis. The kg column is used only in Kg mode; shown here: the class ration (8 kg forage + 8 kg concentrate).", f_note)
row -= 1
put(ws_c, f"B{row + 3}", "Helper: heart girth (cm) -> body weight (Table A-3)", f_bold, fill_sub)
put(ws_c, f"C{row + 3}", "", fill=fill_sub)
HG_ROW = row + 4
put(ws_c, f"B{HG_ROW}", "Heart girth (cm)")
put(ws_c, f"C{HG_ROW}", 190, f_input, fill_in, fmt="0", border=box, align=Alignment(horizontal="center"))
put(ws_c, f"B{HG_ROW + 1}", "Estimated body weight (kg), copy into C4 if useful")
put(ws_c, f"C{HG_ROW + 1}", "=" + interp(f"C{HG_ROW}/2.54", "hg", 1) + "*0.45359237", f_bold, fmt="0", align=Alignment(horizontal="center"))

# ---------------------------------------------------------------- Calc sheet
ws_calc.column_dimensions["A"].width = 52
ws_calc.column_dimensions["B"].width = 14
ws_calc.column_dimensions["C"].width = 12
ws_calc.column_dimensions["D"].width = 70
CR = {}
crow = [1]


def calc(key, label, formula, unit="", note="", fmt="0.000", bold=False):
    r_ = crow[0]
    put(ws_calc, f"A{r_}", label, f_bold if bold else f_base)
    put(ws_calc, f"B{r_}", formula, f_bold if bold else f_base, fmt=fmt, border=box)
    put(ws_calc, f"C{r_}", unit, f_note)
    put(ws_calc, f"D{r_}", note, f_note)
    CR[key] = f"Calc!$B${r_}"
    crow[0] += 1
    return f"$B${r_}"


def section(title):
    crow[0] += 1
    put(ws_calc, f"A{crow[0]}", title, f_h, fill_h)
    for c in "BCD":
        put(ws_calc, f"{c}{crow[0]}", "", fill=fill_h)
    crow[0] += 1


I = lambda r_: f"Controller!$C${r_}"
put(ws_calc, "A1", "Calculation sheet (no inputs here)", f_title)
crow[0] = 2
section("Inputs (linked from Controller)")
bw = calc("bw", "Body weight", f"={I(4)}", "kg", fmt="0.0")
milk = calc("milk", "Milk", f"={I(5)}", "kg/d", fmt="0.0")
fat = calc("fat", "Milk fat", f"={I(6)}", "%", fmt="0.00")
bcs = calc("bcs", "BCS", f"={I(7)}", fmt="0.0")
wk = calc("wk", "Week of lactation", f"={I(8)}", fmt="0")
lno = calc("lno", "Lactation number", f"={I(9)}", fmt="0")
gw = calc("gw", "Week of gestation", f"={I(10)}", fmt="0")
age = calc("age", "Age", f"={I(11)}", "months", fmt="0")
dbw = calc("dbw", "Body weight change", f"={I(12)}", "kg/d", fmt="0.00")
bwlb = calc("bwlb", "Body weight", f"={bw}*2.20462262", "lb", fmt="0.0")
milklb = calc("milklb", "Milk", f"={milk}*2.20462262", "lb/d", fmt="0.0")

section("Dry matter intake: INRA ingestion capacity (course p.18)")
fmt_ = calc("fmt", "Format (body weight)", "=" + interp(bw, "fmt", 1))
mp = calc("mp", "Milk potential", "=" + interp(milk, "milk", 1))
res = calc("res", "Reserves (BCS)", "=" + interp(bcs, "bcs", 1))
lact = calc("lact", "Lactation factor", f"=IF({milk}>0,IF({lno}=1," + interp(f"MAX(1,{wk})", "lact", 1) + "," + interp(f"MAX(1,{wk})", "lact", 2) + "),1)",
            note="Primiparous column if lactation number = 1; 1 for a dry cow")
gest = calc("gest", "Gestation factor", "=" + interp(gw, "gest", 1))
mat = calc("mat", "Maturity factor", "=" + interp(age, "mat", 1))
dmiI = calc("dmiInra", "INRA capacity = (Format + Milk + Reserves) x Lact x Gest x Mat", f"=({fmt_}+{mp}+{res})*{lact}*{gest}*{mat}", "kg DM", bold=True)
dmi = calc("dmi", "DMI used", f"=IF(AND(ISNUMBER({I(13)}),{I(13)}>0),{I(13)},{dmiI})", "kg DM", "Override from Controller C13 if given", bold=True)

section("Requirement modifiers")
gf = calc("gf", "Growth allowance on maintenance", f"=IF({lno}=1,1.2,IF({lno}=2,1.1,1))", "x", "Table A-6 footnote: +20% 1st lactation, +10% 2nd")
gm = calc("gm", "Month of gestation", f"={gw}/4.345", "month", fmt="0.0")
pidx = calc("pidx", "ICAR pregnancy band (0 none, 1 = 6-7, 2 = 7-8, 3 = 8-9)", f"=IF({gm}>=8,3,IF({gm}>=7,2,IF({gm}>=6,1,0)))", fmt="0")
late = calc("late", "Last 2 months of gestation (A-6 add)?", f"=IF({gw}>=32,1,0)", "1/0", "Applied from week 32 of gestation", fmt="0")

section("Requirements per day")


def icar_parts(key, label, col, unit, bwc_expr, fmt="0.0"):
    m = calc(key + "_m", f"{label}: maintenance (ICAR) x growth", "=" + interp(bw, "icarM", col) + f"*{gf}", unit, fmt=fmt)
    p = calc(key + "_p", f"{label}: pregnancy (ICAR)", f"=IF({pidx}=0,0,INDEX({T['icarP']['col'](col)},{pidx}))", unit, fmt=fmt)
    l = calc(key + "_l", f"{label}: milk (ICAR per kg x milk)", "=" + interp(fat, "icarL", col) + f"*{milk}", unit, fmt=fmt)
    c = calc(key + "_c", f"{label}: body weight change", "=" + bwc_expr, unit, fmt=fmt)
    return calc(key, f"{label}: TOTAL", f"={m}+{p}+{l}+{c}", unit, fmt=fmt, bold=True)


def a6_parts(key, label, col, unit, bwc_expr, fmt="0.0"):
    m = calc(key + "_m", f"{label}: maintenance (A-6) x growth", "=" + interp(bwlb, "a6M", col) + f"*{gf}", unit, fmt=fmt)
    p = calc(key + "_p", f"{label}: late gestation (A-6)", f"={late}*" + interp(bwlb, "a6G", col), unit, fmt=fmt)
    l = calc(key + "_l", f"{label}: milk (A-6 per lb x milk lb)", "=" + interp(fat, "a6L", col) + f"*{milklb}", unit, fmt=fmt)
    c = calc(key + "_c", f"{label}: body weight change", "=" + bwc_expr, unit, fmt=fmt)
    return calc(key, f"{label}: TOTAL", f"={m}+{p}+{l}+{c}", unit, fmt=fmt, bold=True)


cpR = icar_parts("cp", "Crude protein", 7, "g", f"320*{dbw}", "0")
rdpR = icar_parts("rdp", "RDP", 5, "g", "0", "0")
udpR = icar_parts("udp", "UDP", 6, "g", "0", "0")
tdnR = icar_parts("tdn", "TDN", 2, "kg", f"IF({dbw}>=0,2.26,2.17)*{dbw}", "0.00")
nelR = a6_parts("nel", "NEL", 2, "Mcal", f"IF({dbw}>=0,2.32,2.23)*{dbw}*2.20462262", "0.00")
caR = a6_parts("ca", "Calcium", 4, "g", "0", "0")
pR = a6_parts("p", "Phosphorus", 5, "g", "0", "0")
vaR = calc("va", "Vitamin A (A-6 maintenance)", "=" + interp(bwlb, "a6M", 6), "1000 IU", fmt="0")
vdR = calc("vd", "Vitamin D (A-6 maintenance)", "=" + interp(bwlb, "a6M", 7), "1000 IU", fmt="0")

# ---------------------------------------------------------------- Ration sheet (line items)
RH = ["Group", "Feed", "Amount (% or kg)", "Valid", "Weight in group", "CP %DM", "NEL Mcal/kg DM", "DM %", "UIP %CP", "DIP %CP",
      "TDN %DM", "Fat %DM", "NDF %DM", "ADF %DM", "Ca %DM", "P %DM", "Max % DMI", "Starch", "Group share of DM",
      "kg DM", "kg as fed", "CP g", "NEL Mcal", "RDP g", "UDP g", "TDN kg", "Fat kg", "NDF kg", "ADF kg", "Ca g", "P g",
      "% of DMI", "Max check"]
put(ws_r, "A1", "Ration line items (all formulas)", f_title)
header_row(ws_r, 3, 1, RH)
ws_r.row_dimensions[3].height = 42
R0 = 4
lines = []
for k, (grp, crow_) in enumerate(SLOT_ROWS):
    rr = R0 + k
    lines.append(rr)
    look = lambda col: f'IF($D{rr}=1,INDEX({fcol(col)},MATCH($B{rr},{FEED_NAMES},0)),0)'
    vals = {
        "A": grp,
        "B": f'=IF(Controller!$C${crow_}="","",Controller!$C${crow_})',
        "C": f'=IF(B{rr}="",0,IF(Controller!$C$16="Kg",N(Controller!$E${crow_}),N(Controller!$D${crow_})))',
        "D": f'=IF(AND(B{rr}<>"",C{rr}>0),IF(ISNUMBER(MATCH(B{rr},{FEED_NAMES},0)),1,0),0)',
        "E": f'=IF(D{rr}=1,C{rr}/SUMIFS($C${R0}:$C${R0 + len(SLOT_ROWS) - 1},$A${R0}:$A${R0 + len(SLOT_ROWS) - 1},A{rr},$D${R0}:$D${R0 + len(SLOT_ROWS) - 1},1),0)',
        "F": "=" + look("D"), "G": "=" + look("T"), "H": "=" + look("C"), "I": "=" + look("E"),
        "J": "=" + look("F"), "K": "=" + look("K"), "L": "=" + look("N"), "M": "=" + look("I"),
        "N": "=" + look("H"), "O": "=" + look("P"), "P": "=" + look("Q"), "Q": "=" + look("R"),
        "R": f'=IF(D{rr}=1,INDEX({fcol("S")},MATCH($B{rr},{FEED_NAMES},0))&"","")',
        "S": f'=IF(A{rr}="Forage",Calc!$B$F_,IF(A{rr}="Energy",Calc!$B$R_,Calc!$B$Q_))',
        "T": f"=Calc!$B$FED_*S{rr}*E{rr}",
        "U": f"=IF(H{rr}>0,T{rr}/(H{rr}/100),0)",
        "V": f"=T{rr}*F{rr}*10", "W": f"=T{rr}*G{rr}", "X": f"=V{rr}*J{rr}/100", "Y": f"=V{rr}*I{rr}/100",
        "Z": f"=T{rr}*K{rr}/100", "AA": f"=T{rr}*L{rr}/100", "AB": f"=T{rr}*M{rr}/100", "AC": f"=T{rr}*N{rr}/100",
        "AD": f"=T{rr}*O{rr}*10", "AE": f"=T{rr}*P{rr}*10", "AF": f"=IF(Calc!$B$FED_>0,100*T{rr}/Calc!$B$FED_,0)",
        "AG": f'=IF(D{rr}=0,"",IF(AND(Q{rr}>0,AF{rr}>Q{rr}+0.000001),"OVER MAX","ok"))',
    }
    for col, v in vals.items():
        fmt = "0.00" if col in ("E", "S", "T", "U", "W", "Z", "AA", "AB", "AC", "AF") else ("0" if col in ("V", "X", "Y", "AD", "AE") else None)
        put(ws_r, f"{col}{rr}", v, f_link if col in ("B", "C") else f_base, fmt=fmt, border=box)
RL = R0 + len(SLOT_ROWS) - 1
rng = lambda col: f"Ration!${col}${R0}:${col}${RL}"
ws_r.column_dimensions["B"].width = 36
for c in range(3, 34):
    ws_r.column_dimensions[L(c)].width = 9.5
ws_r.column_dimensions["A"].width = 9
ws_r.freeze_panes = "C4"

# ---------------------------------------------------------------- Calc: mixes and solving
section("Feed group mixes (weighted by % or kg)")
mixes = {}
for grp in ("Forage", "Energy", "Protein"):
    g = grp[0]
    mixes[g + "parts"] = calc(g + "parts", f"{grp}: total amount (% or kg)", f'=SUMIFS({rng("C")},{rng("A")},"{grp}",{rng("D")},1)', fmt="0.00")
    mixes[g + "cp"] = calc(g + "cp", f"{grp} mix: CP", f'=SUMPRODUCT(({rng("A")}="{grp}")*{rng("E")}*{rng("F")})*10', "g/kg DM", fmt="0.0")
    mixes[g + "ne"] = calc(g + "ne", f"{grp} mix: NEL", f'=SUMPRODUCT(({rng("A")}="{grp}")*{rng("E")}*{rng("G")})', "Mcal/kg DM")
    mixes[g + "has"] = calc(g + "has", f"{grp}: present?", f"=IF({mixes[g + 'parts']}>0,1,0)", "1/0", fmt="0")
Fh, Eh, Ph = mixes["Fhas"], mixes["Ehas"], mixes["Phas"]
Fcp, Ecp, Pcp, Fne, Ene, Pne = (mixes[k] for k in ("Fcp", "Ecp", "Pcp", "Fne", "Ene", "Pne"))

section("Solving the forage / energy / protein shares")
mode = calc("mode", "Mode", f"={I(16)}", fmt="@")
kgTot = calc("kgTot", "Total entered (kg DM in Kg mode)", f"={mixes['Fparts']}+{mixes['Eparts']}+{mixes['Pparts']}", fmt="0.00")
fed = calc("fed", "DRY MATTER OFFERED", f'=IF({mode}="Kg",{kgTot},{dmi})', "kg DM", "Kg mode: what you typed. Otherwise: the intake capacity", fmt="0.00", bold=True)
cT = calc("cT", "Target CP density = CP need / DMI", f"={cpR}/{dmi}", "g/kg DM", fmt="0.0")
eT = calc("eT", "Target NEL density = NEL need / DMI", f"={nelR}/{dmi}", "Mcal/kg DM")
a1 = calc("a1", "a1 = CPf - CPe", f"={Fcp}-{Ecp}")
b1 = calc("b1", "b1 = CPp - CPe", f"={Pcp}-{Ecp}")
c1 = calc("c1", "c1 = CPtarget - CPe", f"={cT}-{Ecp}")
a2 = calc("a2", "a2 = NEf - NEe", f"={Fne}-{Ene}")
b2 = calc("b2", "b2 = NEp - NEe", f"={Pne}-{Ene}")
c2 = calc("c2", "c2 = NEtarget - NEe", f"={eT}-{Ene}")
det = calc("det", "Determinant a1*b2 - b1*a2", f"={a1}*{b2}-{b1}*{a2}", fmt="0.000000")
fmin = calc("fmin", "Forage min (fraction)", f"={I(18)}/100")
fmax = calc("fmax", "Forage max (fraction)", f"={I(19)}/100")
solved = calc("solvedF", "Exact forage share meeting both CP and NEL (Cramer's rule)",
              f"=IF(AND({Eh}=1,{Ph}=1,ABS({det})>0.000000001),({c1}*{b2}-{b1}*{c2})/{det},IF(AND({Eh}=1,ABS({a2})>0.000000001),({eT}-{Ene})/{a2},{fmax}))",
              note="f + q + r = 1; f*CPf + q*CPp + r*CPe = CPtarget; same for NEL")
fraw = calc("fraw", "Forage share before edge cases",
            f'=IF({Fh}=0,0,IF({mode}="Auto",MIN(MAX({solved},{fmin}),{fmax}),IF({mode}="Kg",{mixes["Fparts"]}/{kgTot},{I(17)}/100)))')
fS = calc("f", "FORAGE share of DM (f)", f"=MIN(MAX(IF(AND({Eh}=0,{Ph}=0),IF({Fh}=1,1,0),{fraw}),0),1)", fmt="0.0%", bold=True)
qP = calc("qP", "Protein share by Pearson square (meets CP)",
          f"=IF({Ph}=0,0,IF({Eh}=0,1-{fS},IF(ABS({Pcp}-{Ecp})<0.000000001,0,MIN(MAX(({cT}-IF({Fh}=1,{fS}*{Fcp},0)-(1-{fS})*{Ecp})/({Pcp}-{Ecp}),0),1-{fS}))))")
qM = calc("qM", "Protein share from kg entered (Kg mode)", f"=IF({kgTot}>0,{mixes['Pparts']}/{kgTot},0)")
qS = calc("q", "PROTEIN concentrate share of DM (q)", f'=IF({Eh}=0,IF({Ph}=1,1-{fS},0),IF({mode}="Kg",{qM},{qP}))', fmt="0.0%", bold=True)
rS = calc("r", "ENERGY concentrate share of DM (r)", f"=IF({Eh}=0,0,1-{fS}-{qS})", fmt="0.0%", bold=True)
for rr in lines:
    ws_r[f"S{rr}"].value = ws_r[f"S{rr}"].value.replace("Calc!$B$F_", CR["f"]).replace("Calc!$B$R_", CR["r"]).replace("Calc!$B$Q_", CR["q"])
    for c_ in ("T", "AF"):
        ws_r[f"{c_}{rr}"].value = ws_r[f"{c_}{rr}"].value.replace("Calc!$B$FED_", CR["fed"])

section("Supply from the ration")
S = {}
for key, col, lab, unit, fm in [("dm", "T", "Dry matter", "kg", "0.00"), ("fed", "U", "As fed", "kg", "0.00"),
                                 ("cp", "V", "Crude protein", "g", "0"), ("nel", "W", "NEL", "Mcal", "0.00"),
                                 ("rdp", "X", "RDP", "g", "0"), ("udp", "Y", "UDP", "g", "0"), ("tdn", "Z", "TDN", "kg", "0.00"),
                                 ("fat", "AA", "Fat", "kg", "0.000"), ("ndf", "AB", "NDF", "kg", "0.00"), ("adf", "AC", "ADF", "kg", "0.00"),
                                 ("ca", "AD", "Calcium (feeds)", "g", "0"), ("p", "AE", "Phosphorus (feeds)", "g", "0")]:
    S[key] = calc("s_" + key, lab, f"=SUM({rng(col)})", unit, fmt=fm)
S["fnel"] = calc("s_fnel", "NEL from forage", f'=SUMIFS({rng("W")},{rng("A")},"Forage")', "Mcal", fmt="0.00")
S["fcp"] = calc("s_fcp", "CP from forage", f'=SUMIFS({rng("V")},{rng("A")},"Forage")', "g", fmt="0")

section("Mineral additives (standard composition, not from course tables)")
M = data.MINERALS
pdef = calc("pdef", "P gap", f"=MAX(0,{pR}-{S['p']})", "g", fmt="0")
dcp = calc("dcp", f"{M['dcp']['name']} (P {M['dcp']['p']}%, Ca {M['dcp']['ca']}%)", f"={pdef}/{M['dcp']['p'] * 10}", "kg", fmt="0.000")
cadef = calc("cadef", "Ca gap after DCP", f"=MAX(0,{caR}-({S['ca']}+{dcp}*{M['dcp']['ca'] * 10}))", "g", fmt="0")
lime = calc("lime", f"{M['lime']['name']} (Ca {M['lime']['ca']}%)", f"={cadef}/{M['lime']['ca'] * 10}", "kg", fmt="0.000")
salt = calc("salt", "Salt", f"={fed}*{I(21)}/100", "kg", fmt="0.000")
caT = calc("caT", "Calcium total incl. additives", f"={S['ca']}+{dcp}*{M['dcp']['ca'] * 10}+{lime}*{M['lime']['ca'] * 10}", "g", fmt="0")
pT = calc("pT", "Phosphorus total incl. additives", f"={S['p']}+{dcp}*{M['dcp']['p'] * 10}", "g", fmt="0")

section("Rule checks")
fatpct = calc("fatpct", "Fat % of ration DM", f"=IF({S['dm']}>0,100*{S['fat']}/{S['dm']},0)", "%", fmt="0.00")
nst = calc("nst", "Starch sources in ration", f'=SUMPRODUCT(({rng("R")}<>"")*({rng("T")}>0.01))', fmt="0")
fast = calc("fast", "Fast starch present", f'=IF(COUNTIFS({rng("R")},"F",{rng("T")},">0.01")>0,1,0)', fmt="0")
slow = calc("slow", "Slow starch present", f'=IF(COUNTIFS({rng("R")},"S",{rng("T")},">0.01")>0,1,0)', fmt="0")
over = calc("over", "Feeds above their max % of DMI", f'=COUNTIF({rng("AG")},"OVER MAX")', fmt="0")

# ---------------------------------------------------------------- Controller results
put(ws_c, "F3", "4. Requirements vs ration (per cow per day)", f_bold, fill_sub)
for c in "GHIJK":
    put(ws_c, f"{c}3", "", fill=fill_sub)
header_row(ws_c, 4, 6, ["Nutrient", "Unit", "Required", "Supplied", "% of need", "Status"])
nut = [("Dry matter (need = intake capacity)", "kg DM", dmi, S["dm"], None),
       ("Net energy of lactation (NEL)", "Mcal", nelR, S["nel"], 1.10),
       ("Crude protein (CP)", "g", cpR, S["cp"], 1.15),
       ("Rumen degradable protein (RDP)", "g", rdpR, S["rdp"], 1.25),
       ("Rumen undegradable protein (UDP)", "g", udpR, S["udp"], 1.6),
       ("TDN (ICAR)", "kg", tdnR, S["tdn"], 1.10),
       ("Calcium, with additives", "g", caR, caT, 1.6),
       ("Phosphorus, with additives", "g", pR, pT, 1.4)]
for i, (lab, unit, rq, sp, hi) in enumerate(nut):
    rr = 5 + i
    put(ws_c, f"F{rr}", lab, border=box)
    put(ws_c, f"G{rr}", unit, border=box)
    put(ws_c, f"H{rr}", f"=Calc!{rq}", f_link, fill_out, fmt="0.00" if unit in ("kg DM", "kg", "Mcal") else "0", border=box)
    put(ws_c, f"I{rr}", f"=Calc!{sp}", f_link, fill_out, fmt="0.00" if unit in ("kg DM", "kg", "Mcal") else "0", border=box)
    put(ws_c, f"J{rr}", f"=IF(H{rr}>0,I{rr}/H{rr},0)", fmt="0%", border=box)
    st = '"OK"' if hi is None else f'IF(J{rr}<0.95,"LOW",IF(J{rr}>{hi},"HIGH","OK"))'
    put(ws_c, f"K{rr}", f"={st}" if hi is not None else '=IF(J5>1.02,"HIGH",IF(J5<0.95,"CHECK","OK"))', f_bold, border=box, align=Alignment(horizontal="center"))
put(ws_c, "F13", "Vitamin A (premix)", border=box); put(ws_c, "G13", "1000 IU", border=box)
put(ws_c, "H13", f"={CR['va']}", f_link, fill_out, fmt="0", border=box); put(ws_c, "I13", "premix", border=box)
put(ws_c, "F14", "Vitamin D (premix)", border=box); put(ws_c, "G14", "1000 IU", border=box)
put(ws_c, "H14", f"={CR['vd']}", f_link, fill_out, fmt="0", border=box); put(ws_c, "I14", "premix", border=box)
put(ws_c, "F15", "INRA ingestion capacity", border=box); put(ws_c, "G15", "kg DM", border=box)
put(ws_c, "H15", f"={CR['dmiInra']}", f_link, fill_out, fmt="0.00", border=box)

put(ws_c, "F17", "5. The four rules", f_bold, fill_sub)
for c in "GHIJK":
    put(ws_c, f"{c}17", "", fill=fill_sub)
rules = [
    ("1. Forage : concentrate (min 50% forage, 60/40 better)", f'=TEXT({CR["f"]},"0%")&" / "&TEXT(1-{CR["f"]},"0%")',
     f'=IF({CR["f"]}<0.4999,"FAIL",IF({CR["f"]}<0.5999,"CHECK","PASS"))'),
    ("2. Fat at most 5% of DM", f'=TEXT({CR["fatpct"]},"0.0")&"% fat"', f'=IF({CR["fatpct"]}>5,"FAIL","PASS")'),
    ("3. Diverse starch sources (fast + slow)", f'={CR["nst"]}&" sources"&IF({CR["fast"]}=1," | fast","")&IF({CR["slow"]}=1," | slow","")',
     f'=IF(AND({CR["nst"]}>=2,{CR["fast"]}=1,{CR["slow"]}=1),"PASS",IF({CR["nst"]}>=2,"CHECK","FAIL"))'),
    ("4. Forage = base, concentrate covers the needs", f'="forage covers "&TEXT({CR["s_fnel"]}/{CR["nel"]},"0%")&" NEL, "&TEXT({CR["s_fcp"]}/{CR["cp"]},"0%")&" CP"',
     f'=IF({CR["f"]}>=0.4999,"PASS","FAIL")'),
    ("Feeds within their max % of DMI (Tables A-10, A-11)", f'={CR["over"]}&" over max"', f'=IF({CR["over"]}=0,"PASS","CHECK")'),
]
for i, (lab, det_, st) in enumerate(rules):
    rr = 18 + i
    put(ws_c, f"F{rr}", lab, border=box)
    ws_c.merge_cells(f"G{rr}:J{rr}")
    put(ws_c, f"G{rr}", det_, border=box)
    put(ws_c, f"K{rr}", st, f_bold, border=box, align=Alignment(horizontal="center"))

put(ws_c, "F24", "6. Ration to feed (kg per cow per day)", f_bold, fill_sub)
for c in "GHIJK":
    put(ws_c, f"{c}24", "", fill=fill_sub)
header_row(ws_c, 25, 6, ["Feed", "Share", "kg DM", "kg as fed", "% DMI", "Herd kg/day"])
put(ws_c, "F26", f'="Forage "&TEXT({CR["f"]},"0%")&" | energy conc. "&TEXT({CR["r"]},"0%")&" | protein conc. "&TEXT({CR["q"]},"0%")', f_note)
rr = 27
for k, lr in enumerate(lines):
    put(ws_c, f"F{rr}", f'=IF(Ration!$T${lr}>0,Ration!$B${lr},"")', f_link, border=box)
    put(ws_c, f"G{rr}", f'=IF(Ration!$T${lr}>0,Ration!$A${lr},"")', f_link, border=box)
    put(ws_c, f"H{rr}", f'=IF(Ration!$T${lr}>0,Ration!$T${lr},"")', f_link, fmt="0.00", border=box)
    put(ws_c, f"I{rr}", f'=IF(Ration!$T${lr}>0,Ration!$U${lr},"")', f_bold, fmt="0.00", border=box)
    put(ws_c, f"J{rr}", f'=IF(Ration!$T${lr}>0,Ration!$AF${lr}/100,"")', fmt="0.0%", border=box)
    put(ws_c, f"K{rr}", f'=IF(Ration!$T${lr}>0,Ration!$U${lr}*{I(14)},"")', fmt="0.0", border=box)
    rr += 1
for lab, ref, dmv in [(M["salt"]["name"], CR["salt"], M["salt"]["dm"]), (M["dcp"]["name"], CR["dcp"], M["dcp"]["dm"]), (M["lime"]["name"], CR["lime"], M["lime"]["dm"])]:
    put(ws_c, f"F{rr}", lab, border=box)
    put(ws_c, f"G{rr}", "Additive", border=box)
    put(ws_c, f"H{rr}", f"={ref}", f_link, fmt="0.000", border=box)
    put(ws_c, f"I{rr}", f"={ref}/{dmv / 100}", f_bold, fmt="0.000", border=box)
    put(ws_c, f"J{rr}", f"=IF({CR['fed']}>0,{ref}/{CR['fed']},0)", fmt="0.0%", border=box)
    put(ws_c, f"K{rr}", f"=I{rr}*{I(14)}", fmt="0.0", border=box)
    rr += 1
put(ws_c, f"F{rr}", "TOTAL", f_bold, fill_sub, border=box)
put(ws_c, f"G{rr}", "", fill=fill_sub, border=box)
put(ws_c, f"H{rr}", f"=SUM(H27:H{rr - 1})", f_bold, fill_sub, fmt="0.00", border=box)
put(ws_c, f"I{rr}", f"=SUM(I27:I{rr - 1})", f_bold, fill_sub, fmt="0.00", border=box)
put(ws_c, f"J{rr}", "", fill=fill_sub, border=box)
put(ws_c, f"K{rr}", f"=SUM(K27:K{rr - 1})", f_bold, fill_sub, fmt="0.0", border=box)
TOTAL_ROW = rr
put(ws_c, f"F{rr + 1}", "kg as fed = kg DM / (DM% / 100). Example: 2.1 kg DM of corn silage at 30% DM = 7 kg fresh.", f_note)

# conditional formatting for status cells
green = PatternFill("solid", fgColor="C6EFCE"); red = PatternFill("solid", fgColor="FFC7CE"); amber = PatternFill("solid", fgColor="FFEB9C")
for rng_ in ("K5:K12", "K18:K22"):
    for txt, fl in (("OK", green), ("PASS", green), ("LOW", red), ("FAIL", red), ("HIGH", amber), ("CHECK", amber)):
        ws_c.conditional_formatting.add(rng_, CellIsRule(operator="equal", formula=[f'"{txt}"'], fill=fl))
ws_r.conditional_formatting.add(f"AG{R0}:AG{RL}", CellIsRule(operator="equal", formula=['"OVER MAX"'], fill=red))
ws_c.freeze_panes = "A4"
ws_c.sheet_view.zoomScale = 90

# ---------------------------------------------------------------- Scenarios sheet
import json, pathlib, subprocess
here = pathlib.Path(__file__).parent
scen = json.loads(subprocess.run(["node", str(here / "scenarios_cli.cjs"), sys.executable], check=True,
                                 capture_output=True, text=True, encoding="utf-8").stdout)
ws_s = wb.create_sheet("Scenarios", 1)
SR0, SN = 6, 26
SRL = SR0 + SN - 1
put(ws_s, "A1", "Three scenarios for this cow", f_title)
put(ws_s, "A2", "Three rations that cover her energy and protein, chosen from all the course feeds (not from your selection), in kg DM per day. Yellow cells can be edited; every check below is live against the cow on Controller.", f_note)
put(ws_s, "A3", "New cow? Set it on projects.lynnhamad.com/cow-ration, press Copy for Excel, then paste on cell A6.", f_note)
header_row(ws_s, 5, 1, ["Feed"] + [f"{d['id']}. {d['title']} (kg DM)" for d in data.SCENARIOS])
ws_s.row_dimensions[5].height = 44
names = [f["name"] for f in feeds if any(f["name"] in c for c in scen)]
assert len(names) <= SN
attrs = [("Group", "B"), ("DM %", "C"), ("CP", "D"), ("UIP", "E"), ("DIP", "F"), ("TDN", "K"), ("NEL /kg", "T"), ("Fat", "N"), ("Ca", "P"), ("P", "Q"), ("Max %", "R"), ("Starch", "S")]
header_row(ws_s, 5, 6, [a for a, _ in attrs])
dv_s = DataValidation(type="list", formula1=f"={FEED_NAMES}", allow_blank=True)
ws_s.add_data_validation(dv_s)
dv_s.add(f"A{SR0}:A{SRL}")
for i in range(SN):
    rr = SR0 + i
    nm = names[i] if i < len(names) else None
    put(ws_s, f"A{rr}", nm, f_input, fill_in, border=box)
    for k, c_ in enumerate("BCD"):
        put(ws_s, f"{c_}{rr}", scen[k].get(nm) if nm else None, f_input, fill_in, fmt="0.00", border=box)
    for k, (a, fc) in enumerate(attrs):
        txt = a in ("Group", "Starch")
        look_ = f'INDEX({fcol(fc)},MATCH($A{rr},{FEED_NAMES},0))'
        put(ws_s, f"{L(6 + k)}{rr}", f'=IF($A{rr}="","",{look_}&"")' if txt else f'=IF($A{rr}="",0,N({look_}))', f_note, fmt=None if txt else "0.00")
SC = {a: f"${L(6 + k)}${SR0}:${L(6 + k)}${SRL}" for k, (a, _) in enumerate(attrs)}
r_ = SRL + 2
header_row(ws_s, r_, 1, ["Per cow per day"] + [d["id"] for d in data.SCENARIOS] + ["Need"])
SRES = {}


def srow(key, label, fn, need=None, fmt="0.00", bold=False):
    global r_
    r_ += 1
    SRES[key] = r_
    put(ws_s, f"A{r_}", label, f_bold if bold else f_base, border=box)
    for c_ in "BCD":
        put(ws_s, f"{c_}{r_}", fn(c_, f"{c_}${SR0}:{c_}${SRL}"), f_bold if bold else f_base, fmt=fmt, border=box)
    put(ws_s, f"E{r_}", need, f_link, fmt=fmt, border=box)


def nrow(key, label, fn, need, hi, fmt="0.00"):
    srow(key, label, fn, f"={need}", fmt)
    k = SRES[key]
    srow(key + "_st", "   % of need, status", lambda c_, g: f'=TEXT({c_}{k}/$E{k},"0%")&IF({c_}{k}/$E{k}<0.95," LOW",IF({c_}{k}/$E{k}>{hi}," HIGH"," OK"))', None, None)


nrow("dm", "Dry matter, kg (need = intake capacity)", lambda c_, g: f"=SUM({g})", CR["dmi"], 1.02)
for c_ in "BCD":  # eating less than capacity is fine when the needs are met
    k = SRES["dm"]
    ws_s[f"{c_}{SRES['dm_st']}"].value = f'=TEXT({c_}{k}/$E{k},"0%")&IF({c_}{k}/$E{k}>1.02," ABOVE CAPACITY"," of capacity")'
srow("fed", "As fed, kg", lambda c_, g: f"=SUMPRODUCT(({SC['DM %']}>0)*{g}/({SC['DM %']}+({SC['DM %']}=0))*100)", bold=True)
nrow("nel", "Net energy NEL, Mcal", lambda c_, g: f"=SUMPRODUCT({g},{SC['NEL /kg']})", CR["nel"], 1.10)
nrow("cp", "Crude protein, g", lambda c_, g: f"=SUMPRODUCT({g},{SC['CP']})*10", CR["cp"], 1.15, "0")
nrow("rdp", "RDP, g", lambda c_, g: f"=SUMPRODUCT({g},{SC['CP']},{SC['DIP']})/10", CR["rdp"], 1.25, "0")
nrow("udp", "UDP, g", lambda c_, g: f"=SUMPRODUCT({g},{SC['CP']},{SC['UIP']})/10", CR["udp"], 1.6, "0")
nrow("tdn", "TDN, kg", lambda c_, g: f"=SUMPRODUCT({g},{SC['TDN']})/100", CR["tdn"], 1.10)
srow("ca", "Calcium from feeds, g", lambda c_, g: f"=SUMPRODUCT({g},{SC['Ca']})*10", f"={CR['ca']}", "0")
srow("p", "Phosphorus from feeds, g", lambda c_, g: f"=SUMPRODUCT({g},{SC['P']})*10", f"={CR['p']}", "0")
srow("dcp", "Add dicalcium phosphate, kg", lambda c_, g: f"=MAX(0,$E{SRES['p']}-{c_}{SRES['p']})/{M['dcp']['p'] * 10}", fmt="0.000")
srow("lime", "Add limestone, kg", lambda c_, g: f"=MAX(0,$E{SRES['ca']}-{c_}{SRES['ca']}-{c_}{SRES['dcp']}*{M['dcp']['ca'] * 10})/{M['lime']['ca'] * 10}", fmt="0.000")
srow("salt", "Add salt, kg", lambda c_, g: f"={c_}{SRES['dm']}*{I(21)}/100", fmt="0.000")
srow("f", "Rule 1 and 4: forage share", lambda c_, g: f'=IF({c_}{SRES["dm"]}>0,SUMPRODUCT(({SC["Group"]}="Forage")*{g})/{c_}{SRES["dm"]},0)', 0.5, "0.0%")
srow("fat", "Rule 2: fat % of DM (max 5)", lambda c_, g: f"=IF({c_}{SRES['dm']}>0,SUMPRODUCT({g},{SC['Fat']})/{c_}{SRES['dm']},0)", 5)
srow("st", "Rule 3: starch sources", lambda c_, g: f'=IF(AND(SUMPRODUCT(({SC["Starch"]}="F")*({g}>0.01))>0,SUMPRODUCT(({SC["Starch"]}="S")*({g}>0.01))>0),"fast + slow","CHECK")')
srow("mx", "Feeds above their max % of DMI", lambda c_, g: f"=IF({c_}{SRES['dm']}>0,SUMPRODUCT(({SC['Max %']}>0)*({g}/{c_}{SRES['dm']}*100>{SC['Max %']}+0.000001)),0)", 0, "0")
sg = f"B{SRL + 3}:D{r_}"
for txt, fl in (("LOW", "FFC7CE"), ("ABOVE", "FFEB9C"), ("CHECK", "FFEB9C"), ("HIGH", "FFEB9C"), (" OK", "C6EFCE")):
    ws_s.conditional_formatting.add(sg, FormulaRule(formula=[f'ISNUMBER(SEARCH("{txt}",B{SRL + 3}))'], fill=PatternFill("solid", bgColor=fl), stopIfTrue=True))
for d in data.SCENARIOS:
    r_ += 1
    put(ws_s, f"A{r_ + 1}", f"{d['id']}. {d['title']}: {d['why']}", f_note)
put(ws_s, f"A{r_ + 2}", "Straw is limited to 40% of DM (practical limit, not from the course).", f_note)
ws_s.column_dimensions["A"].width = 44
for c_ in "BCDE":
    ws_s.column_dimensions[c_].width = 17
for k in range(len(attrs)):
    ws_s.column_dimensions[L(6 + k)].width = 9
ws_s.freeze_panes = "B6"

# ---------------------------------------------------------------- Energy fixed sheet (inverse problem)
ws_e = wb.create_sheet("Energy fixed", 2)
put(ws_e, "A1", "Energy fixed: what does this cow need?", f_title)
put(ws_e, "A2", "Give the energy she receives. The sheet works backwards to the milk (or the weight change) it can pay for, then to all the other needs.", f_note)
put(ws_e, "A4", "Energy fixed at (Mcal NEL/day), blank = what the Controller ration supplies")
put(ws_e, "B4", None, f_input, fill_in, fmt="0.00", border=box)
put(ws_e, "A5", "Energy used", f_bold)
put(ws_e, "B5", f"=IF(N(B4)>0,B4,{CR['s_nel']})", f_bold, fmt="0.00", border=box)
header_row(ws_e, 7, 1, ["", "Cow as entered", "Weight change as entered, solve for milk", "Milk as entered, solve for weight change"])
ws_e.row_dimensions[7].height = 44
put(ws_e, "A8", "Milk, kg/day", f_bold, border=box)
put(ws_e, "B8", f"={CR['milk']}", fmt="0.0", border=box)
put(ws_e, "C8", f"=MAX(0,(B5-{CR['nel_m']}-{CR['nel_p']}-{CR['nel_c']})/(" + interp(CR["fat"], "a6L", 2) + "*2.20462262))", f_bold, fmt="0.0", border=box)
put(ws_e, "D8", f"={CR['milk']}", fmt="0.0", border=box)
put(ws_e, "A9", "Body weight change, kg/day", f_bold, border=box)
put(ws_e, "B9", f"={CR['dbw']}", fmt="0.00", border=box)
put(ws_e, "C9", f"={CR['dbw']}", fmt="0.00", border=box)
left_ = f"(B5-{CR['nel_m']}-{CR['nel_p']}-{CR['nel_l']})"
put(ws_e, "D9", f"={left_}/(IF({left_}>=0,2.32,2.23)*2.20462262)", f_bold, fmt="0.00", border=box)


def erow(r_, label, fn, fmt):
    put(ws_e, f"A{r_}", label, border=box)
    for c_ in "BCD":
        put(ws_e, f"{c_}{r_}", "=" + fn(f"{c_}$8", f"{c_}$9"), fmt=fmt, border=box)


lin = lambda key, tkey, col, unit: (lambda m_, w_: f"{CR[key + '_m']}+{CR[key + '_p']}+" + interp(CR["fat"], tkey, col) + f"*{m_}*{unit}")
erow(10, "NEL need, Mcal (check: equals the energy used)", lambda m_, w_: lin("nel", "a6L", 2, "2.20462262")(m_, w_) + f"+IF({w_}>=0,2.32,2.23)*{w_}*2.20462262", "0.00")
erow(11, "Crude protein, g", lambda m_, w_: lin("cp", "icarL", 7, "1")(m_, w_) + f"+320*{w_}", "0")
erow(12, "RDP, g", lin("rdp", "icarL", 5, "1"), "0")
erow(13, "UDP, g", lin("udp", "icarL", 6, "1"), "0")
erow(14, "TDN, kg", lambda m_, w_: lin("tdn", "icarL", 2, "1")(m_, w_) + f"+IF({w_}>=0,2.26,2.17)*{w_}", "0.00")
erow(15, "Calcium, g", lin("ca", "a6L", 4, "2.20462262"), "0")
erow(16, "Phosphorus, g", lin("p", "a6L", 5, "2.20462262"), "0")
erow(17, "Intake capacity, kg DM", lambda m_, w_: f"IF(AND(ISNUMBER({I(13)}),{I(13)}>0),{I(13)},({CR['fmt']}+" + interp(m_, "milk", 1) + f"+{CR['res']})*IF({m_}>0,IF({CR['lno']}=1," + interp(f"MAX(1,{CR['wk']})", "lact", 1) + "," + interp(f"MAX(1,{CR['wk']})", "lact", 2) + f"),1)*{CR['gest']}*{CR['mat']})", "0.00")
put(ws_e, "A18", "Energy density needed, Mcal per kg DM", border=box)
for c_ in "BCD":
    put(ws_e, f"{c_}18", f"={c_}10/{c_}17", fmt="0.00", border=box)
put(ws_e, "A19", "CP density needed, % of DM", border=box)
for c_ in "BCD":
    put(ws_e, f"{c_}19", f"={c_}11/{c_}17/1000", fmt="0.0%", border=box)
put(ws_e, "A21", f'=IF(B5<{CR["nel_m"]}+{CR["nel_p"]}+{CR["nel_c"]},"This energy does not even cover maintenance: no milk can be paid for.","")', f_bold)
put(ws_e, "A22", "Weight change: 1 kg gained costs 5.11 Mcal and 1 kg lost gives 4.92 Mcal (Table A-6).", f_note)
put(ws_e, "A24", "What to feed her for this energy (kg DM per day)", f_title)
put(ws_e, "A25", "The three rations of the Scenarios sheet, scaled so each supplies exactly the energy above. Live.", f_note)
header_row(ws_e, 26, 1, ["Feed"] + [f"{d['id']}. {d['title']}" for d in data.SCENARIOS])
for i in range(SN):
    rr, sr = 27 + i, SR0 + i
    put(ws_e, f"A{rr}", f'=IF(Scenarios!A{sr}="","",Scenarios!A{sr})', border=box)
    for c_ in "BCD":
        put(ws_e, f"{c_}{rr}", f'=IF(N(Scenarios!{c_}{sr})=0,"",Scenarios!{c_}{sr}*$B$5/Scenarios!{c_}${SRES["nel"]})', fmt="0.00", border=box)
EB = 27 + SN
for k, (lab, key, need, fm) in enumerate([("Total, kg DM", "dm", "C17", "0.00"), ("Total as fed, kg", "fed", None, "0.00"), ("Energy NEL, Mcal", "nel", "C10", "0.00"), ("Crude protein, g", "cp", "C11", "0"), ("UDP, g", "udp", "C13", "0")]):
    put(ws_e, f"A{EB + k}", lab, f_bold, border=box)
    for c_ in "BCD":
        put(ws_e, f"{c_}{EB + k}", f"=Scenarios!{c_}{SRES[key]}*$B$5/Scenarios!{c_}{SRES['nel']}", f_bold, fmt=fm, border=box)
    if need:
        put(ws_e, f"E{EB + k}", f"={need}", f_link, fmt=fm, border=box)
put(ws_e, f"E{EB - 1}", "Need (solved for milk)", f_note)
ws_e.column_dimensions["E"].width = 22
ws_e.column_dimensions["A"].width = 66
for c_ in "BCD":
    ws_e.column_dimensions[c_].width = 22

# ---------------------------------------------------------------- Food facts sheet (per 100 g)
ws_n = wb.create_sheet("Food facts", 3)
put(ws_n, "A1", "Food facts per 100 g", f_title)
put(ws_n, "A2", "Every food in the calculator. Choose the basis in the yellow cell: dry matter (course table values) or as fed (water included).", f_note)
put(ws_n, "A3", "Values per 100 g of", f_bold)
put(ws_n, "B3", "Dry matter", f_input, fill_in, border=box)
dv_b = DataValidation(type="list", formula1='"Dry matter,As fed"', allow_blank=False)
ws_n.add_data_validation(dv_b)
dv_b.add("B3")
NC = [("Energy NEL, kcal", "{s}L{r}*220.462262", "0"), ("Protein, g", "{s}D{r}", "0.0"), ("RDP, g", "{s}D{r}*{s}F{r}/100", "0.0"),
      ("UDP, g", "{s}D{r}*{s}E{r}/100", "0.0"), ("Fat, g", "{s}N{r}", "0.0"), ("Fiber NDF, g", "{s}I{r}", "0.0"), ("Fiber ADF, g", "{s}H{r}", "0.0"),
      ("Starch and sugar (NFC), g", "{s}J{r}", "0.0"), ("TDN, g", "{s}K{r}", "0.0"), ("Minerals (ash), g", "{s}O{r}", "0.0"),
      ("Calcium, mg", "{s}P{r}*1000", "0"), ("Phosphorus, mg", "{s}Q{r}*1000", "0")]
header_row(ws_n, 5, 1, ["Substance", "Type", "Dry matter, %"] + [c[0] for c in NC])
ws_n.row_dimensions[5].height = 42
for i in range(len(feeds)):
    rr, fr = 6 + i, 2 + i
    put(ws_n, f"A{rr}", f"=Feeds!A{fr}", border=box)
    put(ws_n, f"B{rr}", f"=Feeds!B{fr}", border=box)
    put(ws_n, f"C{rr}", f"=Feeds!C{fr}", fmt="0", border=box)
    for k, (_, fx, fm) in enumerate(NC):
        put(ws_n, f"{L(4 + k)}{rr}", "=" + fx.format(s="Feeds!", r=fr) + f'*IF($B$3="As fed",$C{rr}/100,1)', fmt=fm, border=box)
for i, m_ in enumerate(M.values()):
    rr = 6 + len(feeds) + i
    put(ws_n, f"A{rr}", m_["name"], border=box)
    put(ws_n, f"B{rr}", "Mineral", border=box)
    put(ws_n, f"C{rr}", m_["dm"], fmt="0", border=box)
    for k in range(10):
        put(ws_n, f"{L(4 + k)}{rr}", "-", border=box, align=Alignment(horizontal="right"))
    for col_, key_ in (("N", "ca"), ("O", "p")):
        put(ws_n, f"{col_}{rr}", f'={m_[key_]}*1000*IF($B$3="As fed",$C{rr}/100,1)', fmt="0", border=box)
put(ws_n, f"A{rr + 2}", "Sources: Tables A-9, A-10, A-11 (course p.22-23). Concentrate dry matter % is assumed (edit it on Feeds). Minerals: standard values. Urea: protein value is nitrogen x 6.25.", f_note)
ws_n.column_dimensions["A"].width = 38
for k in range(2, 16):
    ws_n.column_dimensions[L(k)].width = 12
ws_n.freeze_panes = "B6"
ws_n.auto_filter.ref = f"A5:O{rr}"

# ---------------------------------------------------------------- Method sheet
ws_m.column_dimensions["A"].width = 120
lines_m = [
    ("How this calculator works", f_title),
    ("Edit the yellow cells on Controller (blue text). Feeds come from drop-down lists; enter the % of each feed inside its group, or the kg DM in Kg mode.", f_base),
    ("", f_base),
    ("1. Dry matter intake (DMI)", f_bold),
    ("INRA 2007 tableau 2.2 (course p.18): CI = (Format + Potentiel lait + Reserves) x Lactation x Gestation x Maturite. Values between table rows are linearly interpolated.", f_base),
    ("Check against the course example (575 kg, 33 L, BCS 2.5, week 16, 40 months): (13.55 + 4.95 + 0.75) x 0.98 x 1 x 0.96 = 18.11 kg DM (class: 18.16 with milk value rounded to 5).", f_base),
    ("2. Protein (CP, RDP, UDP) and TDN: ICAR 2013 table (course p.19): maintenance (by body weight) + pregnancy band (months 6-7, 7-8, 8-9) + per kg milk (by fat %).", f_bold),
    ("Course example: (591 + 553)/2 = 572 g maintenance + 33 x 96 = 3168 g milk = 3740 g CP per day. The calculator gives the same 3740 g.", f_base),
    ("3. Energy (NEL), Ca, P, vitamins A and D: Table A-6 (course p.20, lb units converted to kg). Growth allowance +20% (1st lactation) / +10% (2nd) on maintenance, per the table footnote.", f_bold),
    ("4. Feed values: Tables A-9, A-10, A-11 (course p.22-23). NEL per kg DM = NEL per lb x 2.2046.", f_bold),
    ("Course formula NE = TDN x 0.01114 - 0.054 returns Mcal per lb (TDN 66 -> 0.68, matching the table's 0.68 Mcal/lb), not per kg. Set NE source = Formula to use it.", f_base),
    ("5. Formulation", f_bold),
    ("DMI is split into forage (f), energy concentrate (r) and protein concentrate (q), f + q + r = 1. Inside each group, kg follow the percentages you enter.", f_base),
    ("Auto: solves f, q, r so that CP and NEL densities are met exactly (3 equations, Cramer's rule), then keeps f within your min/max (rule 4: as much forage as possible).", f_base),
    ("Fixed: you choose f (e.g. 50 or 60%), the Pearson square finds the protein share that meets CP. Kg: you type the kg DM of every feed (the class method).", f_base),
    ("6. Rules: (1) forage at least 50% of DM, 60/40 better; (2) fat at most 5% of DM; (3) starch sources diverse (fast: barley, wheat, oats, rye, HM corn, molasses, whey; slow: dry corn, sorghum, hominy); (4) forage is the base, concentrate covers the needs.", f_base),
    ("7. Minerals: P gap closed with dicalcium phosphate (18% P, 23% Ca), then Ca gap with limestone (38% Ca); salt as % of DMI. These are standard values, not from the course.", f_base),
    ("8. kg as fed = kg DM / DM%. Concentrate DM% are assumptions (the tables give none) shown in blue on Feeds; edit them to your feed analysis.", f_base),
    ("9. Scenarios sheet: three different rations that cover the cow on energy and protein, from all the course feeds. The kg shown were optimised by the web page for the cow on Controller when this file was built. If you change the cow, the needs and checks update at once; to get new kg, set the same cow on projects.lynnhamad.com/cow-ration, press Copy for Excel and paste on the first yellow cell.", f_base),
    ("10. Energy fixed sheet: the inverse problem. Energy is given; it solves for the milk (or the weight change) it can pay for, then for every other requirement, and suggests three rations that supply exactly that energy (the Scenarios rations scaled to it). Exact, because needs are linear in milk and in weight change.", f_base),
    ("Status: LOW below 95% of need; HIGH above the tolerance shown; OK in between.", f_base),
    ("Limitation: INRA gives an ingestion capacity in fill units; concentrates fill less than forage, so real DMI with 40-50% concentrate is usually higher. Use the DMI override with a measured intake.", f_base),
    ("Sources: Nutrition des Ruminants, Prof. Chadi Hosri, Universite Libanaise, Faculte d'Agronomie (INRA 2007, ICAR 2013, NRC-style tables A-3, A-6, A-9, A-10, A-11).", f_note),
]
for i, (t, fnt) in enumerate(lines_m):
    c = put(ws_m, f"A{i + 1}", t, fnt)
    c.alignment = Alignment(wrap_text=True, vertical="top")

wb.calculation.fullCalcOnLoad = True
out = sys.argv[1] if len(sys.argv) > 1 else "cow-ration-calculator.xlsx"
wb.save(out)
print("saved", out, "lines", lines[0], lines[-1], "total row", TOTAL_ROW)
