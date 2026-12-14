/* global module */
/* Dairy cow ration engine. Pure functions, no DOM. Data tables come from data.py
   (injected as DATA by build.py). Mirrors the formulas of the Excel workbook. */
(function (root) {
  "use strict";
  const LB = 0.45359237;          // kg per lb
  const KG_TO_LB = 1 / LB;         // 2.20462

  function interp(rows, x, col) {
    col = col == null ? 1 : col;
    const n = rows.length;
    if (x <= rows[0][0]) return rows[0][col];
    if (x >= rows[n - 1][0]) return rows[n - 1][col];
    for (let i = 0; i < n - 1; i++) {
      const a = rows[i], b = rows[i + 1];
      if (x >= a[0] && x <= b[0]) return a[col] + (b[col] - a[col]) * (x - a[0]) / (b[0] - a[0]);
    }
    return rows[n - 1][col];
  }
  const inRange = (rows, x) => x >= rows[0][0] && x <= rows[rows.length - 1][0];

  function requirements(D, inp) {
    const warn = [];
    const bw = +inp.bw, milk = +inp.milk, fat = +inp.fat;
    const bwLb = bw * KG_TO_LB, milkLb = milk * KG_TO_LB;
    const primi = +inp.lactNo === 1;

    // ---- DMI: INRA ingestion capacity (course p.18)
    const fmt = interp(D.INRA_FORMAT, bw);
    if (!inRange(D.INRA_FORMAT, bw)) warn.push("Body weight is outside the INRA table (450 to 800 kg): format value clamped.");
    const milkPot = interp(D.INRA_MILK, milk);
    const reserves = interp(D.INRA_BCS, +inp.bcs);
    const lact = milk > 0 ? interp(D.INRA_LACT, Math.max(1, +inp.lactWeek), primi ? 1 : 2) : 1;
    const gest = interp(D.INRA_GEST, +inp.gestWeek);
    const mat = interp(D.INRA_MAT, +inp.age);
    const dmiInra = (fmt + milkPot + reserves) * lact * gest * mat;
    const override = inp.dmiOverride != null && inp.dmiOverride !== "" && +inp.dmiOverride > 0;
    const dmi = override ? +inp.dmiOverride : dmiInra;
    if (override && dmi > dmiInra * 1.05) warn.push("The measured intake is above the INRA ingestion capacity: the cow may not be able to eat this much.");

    // ---- growth allowance (A-6 footnote): +20% 1st lactation, +10% 2nd
    const gf = +inp.lactNo === 1 ? 1.2 : +inp.lactNo === 2 ? 1.1 : 1.0;

    // ---- pregnancy band (ICAR months 6-7, 7-8, 8-9)
    const gestMonth = +inp.gestWeek / 4.345;
    const pregIdx = gestMonth >= 8 ? 2 : gestMonth >= 7 ? 1 : gestMonth >= 6 ? 0 : -1;
    const preg = pregIdx >= 0 ? D.ICAR_PREG[pregIdx] : null;
    const lateGest = +inp.gestWeek >= 32; // A-6 gestation add, last 2 months

    // ICAR columns: [x, DM, TDN, ME, MP, RDP, UDP, CP]
    const ic = (rows, x, c) => interp(rows, x, c);
    const icarM = c => ic(D.ICAR_MAINT, bw, c) * gf;
    const icarP = c => (preg ? preg[c] : 0);
    const icarL = c => ic(D.ICAR_MILK, fat, c) * milk;
    if (!inRange(D.ICAR_MAINT, bw)) warn.push("Body weight is outside the ICAR table (200 to 800 kg): values clamped.");

    const dBW = +inp.bwChange || 0;            // kg/day, + gain, - loss
    const bwc = dBW >= 0 ? D.A6_BW_GAIN : D.A6_BW_LOSS;
    const bwcAbs = Math.abs(dBW);
    const sgn = dBW >= 0 ? 1 : -1;

    const part = (m, p, l, c) => ({ maint: m, preg: p, milk: l, bwc: c, total: m + p + l + c });

    const CP = part(icarM(7), icarP(7), icarL(7), sgn * Math.abs(bwc[0]) * bwcAbs * 1000);
    const RDP = part(icarM(5), icarP(5), icarL(5), 0);
    const UDP = part(icarM(6), icarP(6), icarL(6), 0);
    const TDN = part(icarM(2), icarP(2), icarL(2), sgn * Math.abs(bwc[2]) * bwcAbs);
    const DMicar = part(icarM(1), icarP(1), icarL(1), 0);

    // A-6 (lb basis) columns maint: [lb, CP, NEL, TDN, Ca, P, A, D]
    const a6m = c => interp(D.A6_MAINT, bwLb, c);
    const a6g = c => (lateGest ? interp(D.A6_GEST, bwLb, c) : 0);
    const a6l = c => interp(D.A6_MILK, fat, c) * milkLb;
    if (!inRange(D.A6_MAINT, bwLb)) warn.push("Body weight is outside Table A-6 (700 to 1700 lb = 318 to 771 kg): values clamped.");
    const NEL = part(a6m(2) * gf, a6g(2), a6l(2), sgn * Math.abs(bwc[1]) * bwcAbs * KG_TO_LB);
    const Ca = part(a6m(4) * gf, a6g(4), a6l(4), 0);
    const P = part(a6m(5) * gf, a6g(5), a6l(5), 0);
    const vitA = a6m(6), vitD = a6m(7);

    if (fat < 3 || fat > 5.5) warn.push("Milk fat outside 3.0 to 5.5%: per-kg-milk values clamped.");

    return {
      bwLb, milkLb, gf, gestMonth, pregBand: preg ? preg[0] : null, lateGest,
      inra: { fmt, milkPot, reserves, lact, gest, mat, dmi: dmiInra },
      dmi, dmiOverride: override, CP, RDP, UDP, TDN, NEL, Ca, P, vitA, vitD, DMicar, warn,
    };
  }

  function feedNE(f, src) {
    const perLb = src === "formula" ? Math.max(0, f.tdn * 0.01114 - 0.054) : f.nel;
    return perLb * KG_TO_LB; // Mcal / kg DM
  }

  // Weighted mix of a feed group. amt = % of the group (auto, fixed) or kg DM (kg mode).
  // Percentages that do not add to 100 are scaled to 100.
  function mix(D, list, src) {
    const rows = list.map(([name, amt]) => ({ feed: D.FEED_INDEX[name], amt: +amt || 0 }))
      .filter(r => r.feed && r.amt > 0);
    const tot = rows.reduce((s, r) => s + r.amt, 0);
    rows.forEach(r => (r.w = tot ? r.amt / tot : 0));
    const avg = k => rows.reduce((s, r) => s + r.w * k(r.feed), 0);
    return { rows, tot, cp: avg(f => f.cp * 10), ne: avg(f => feedNE(f, src)) };
  }

  function formulate(D, inp) {
    const req = requirements(D, inp);
    const src = inp.neSource || "table";
    const Fm = mix(D, inp.forages, src), Em = mix(D, inp.energy, src), Pm = mix(D, inp.protein, src);
    const dmi = req.dmi;                       // what the cow can eat
    const kgMode = inp.mode === "kg";
    const kgTot = Fm.tot + Em.tot + Pm.tot;
    const fedDM = kgMode ? kgTot : dmi;        // what is actually offered
    const cT = req.CP.total / dmi, eT = req.NEL.total / dmi;   // g CP / kg DM, Mcal / kg DM
    const fmin = inp.forageMin / 100, fmax = inp.forageMax / 100;
    const hasF = Fm.tot > 0, hasE = Em.tot > 0, hasP = Pm.tot > 0;
    const notes = [];

    // Pearson square: protein-mix share q of the concentrate that hits CP target, given f
    const pearson = f => {
      if (!hasP) return 0;
      if (!hasE) return 1 - f;
      const fc = hasF ? f * Fm.cp : 0;
      const den = Pm.cp - Em.cp;
      if (Math.abs(den) < 1e-9) return 0;
      const q = (cT - fc - (1 - f) * Em.cp) / den;
      return Math.min(Math.max(q, 0), 1 - f);
    };

    let f, q, solvedF = null;
    if (!hasF) f = 0;
    else if (kgMode) f = Fm.tot / kgTot;
    else if (inp.mode === "fixed") f = inp.forageFixed / 100;
    else {
      // auto: solve f+q+r=1, CP and NEL density targets simultaneously (Cramer)
      const a1 = Fm.cp - Em.cp, b1 = Pm.cp - Em.cp, c1 = cT - Em.cp;
      const a2 = Fm.ne - Em.ne, b2 = Pm.ne - Em.ne, c2 = eT - Em.ne;
      const det = a1 * b2 - b1 * a2;
      if (hasE && hasP && Math.abs(det) > 1e-9) solvedF = (c1 * b2 - b1 * c2) / det;
      else if (hasE && Math.abs(Fm.ne - Em.ne) > 1e-9) solvedF = (eT - Em.ne) / (Fm.ne - Em.ne);
      f = solvedF == null ? fmax : Math.min(Math.max(solvedF, fmin), fmax);
    }
    f = Math.min(Math.max(f, 0), 1);
    q = kgMode ? (kgTot ? Pm.tot / kgTot : 0) : pearson(f);
    let r = 1 - f - q;
    if (!hasE) { q = hasP ? 1 - f : 0; r = 0; }
    if (!hasE && !hasP) f = hasF ? 1 : 0;

    // ---- per-feed lines
    const lines = [];
    const add = (m, share, group) => m.rows.forEach(rw => {
      const kgDM = fedDM * share * rw.w;
      lines.push({ group, feed: rw.feed, pctGroup: 100 * rw.w, kgDM, kgFed: kgDM / (rw.feed.dm / 100) });
    });
    add(Fm, f, "forage"); add(Em, r, "energy"); add(Pm, q, "protein");

    const sum = k => lines.reduce((s, l) => s + k(l), 0);
    const sup = {
      dm: sum(l => l.kgDM), fed: sum(l => l.kgFed),
      NEL: sum(l => l.kgDM * feedNE(l.feed, src)),
      CP: sum(l => l.kgDM * l.feed.cp * 10),
      RDP: sum(l => l.kgDM * l.feed.cp * 10 * l.feed.dip / 100),
      UDP: sum(l => l.kgDM * l.feed.cp * 10 * l.feed.uip / 100),
      TDN: sum(l => l.kgDM * l.feed.tdn / 100),
      Ca: sum(l => l.kgDM * l.feed.ca * 10), P: sum(l => l.kgDM * l.feed.p * 10),
      fat: sum(l => l.kgDM * l.feed.fat / 100), ndf: sum(l => l.kgDM * l.feed.ndf / 100),
      adf: sum(l => l.kgDM * l.feed.adf / 100), nfc: sum(l => l.kgDM * l.feed.nfc / 100),
      forageNEL: sum(l => l.group === "forage" ? l.kgDM * feedNE(l.feed, src) : 0),
      forageCP: sum(l => l.group === "forage" ? l.kgDM * l.feed.cp * 10 : 0),
    };
    lines.forEach(l => {
      l.cpG = l.kgDM * l.feed.cp * 10; l.ne = l.kgDM * feedNE(l.feed, src);
      l.pctDMI = fedDM ? 100 * l.kgDM / fedDM : 0;
      l.overMax = l.feed.max != null && l.pctDMI > l.feed.max + 1e-9;
    });

    // ---- mineral additives (standard composition, not course tables)
    const M = D.MINERALS;
    const pDef = Math.max(0, req.P.total - sup.P);
    const dcp = pDef / (M.dcp.p * 10);
    const caAfterDcp = sup.Ca + dcp * M.dcp.ca * 10;
    const caDef = Math.max(0, req.Ca.total - caAfterDcp);
    const lime = caDef / (M.lime.ca * 10);
    const salt = fedDM * (+inp.saltPct || 0) / 100;
    const additives = [
      { name: M.salt.name, kg: salt, why: `${(+inp.saltPct || 0).toFixed(2)}% of DMI` },
      { name: M.dcp.name, kg: dcp, why: dcp > 0 ? `closes P gap of ${pDef.toFixed(0)} g` : "P already covered" },
      { name: M.lime.name, kg: lime, why: lime > 0 ? `closes Ca gap of ${caDef.toFixed(0)} g` : "Ca already covered" },
    ];
    const caTotal = caAfterDcp + lime * M.lime.ca * 10;
    const pTotal = sup.P + dcp * M.dcp.p * 10;

    // ---- checks
    const pct = (a, b) => (b ? a / b : 0);
    const status = (ratio, lo = 0.95, hi = 1.10) => ratio < lo ? "fail" : ratio > hi ? "warn" : "ok";
    const fatPct = 100 * pct(sup.fat, sup.dm);
    const starchFeeds = lines.filter(l => l.feed.starch && l.kgDM > 0.01);
    const speeds = new Set(starchFeeds.map(l => l.feed.starch));
    const rules = [
      { id: 1, title: "Forage : concentrate", detail: `Forage ${(100 * f).toFixed(0)}% / concentrate ${(100 * (1 - f)).toFixed(0)}% of DM. Minimum 50% forage; 60/40 is better.`,
        status: f < 0.5 - 1e-6 ? "fail" : f < 0.6 - 1e-6 ? "warn" : "ok" },
      { id: 2, title: "Fat at most 5% of DM", detail: `Ration fat = ${fatPct.toFixed(1)}% of DM.`,
        status: fatPct > 5 ? "fail" : "ok" },
      { id: 3, title: "Diverse starch sources", detail: starchFeeds.length
          ? `${starchFeeds.length} starch source(s): ${starchFeeds.map(l => l.feed.name + (l.feed.starch === "F" ? " (fast)" : " (slow)")).join(", ")}.`
          : "No starch grain in the concentrate.",
        status: starchFeeds.length >= 2 && speeds.size === 2 ? "ok" : starchFeeds.length >= 2 ? "warn" : "fail" },
      { id: 4, title: "Forage is the base, concentrate covers the needs",
        detail: `Forage alone covers ${(100 * pct(sup.forageNEL, req.NEL.total)).toFixed(0)}% of NEL and ${(100 * pct(sup.forageCP, req.CP.total)).toFixed(0)}% of CP needs; the concentrate fills the gap.`,
        status: f >= 0.5 - 1e-6 ? "ok" : "fail" },
    ];
    const nutrients = [
      { key: "NEL", label: "Net energy (NEL)", unit: "Mcal", req: req.NEL.total, sup: sup.NEL },
      { key: "CP", label: "Crude protein", unit: "g", req: req.CP.total, sup: sup.CP, hi: 1.15 },
      { key: "RDP", label: "Rumen degradable protein", unit: "g", req: req.RDP.total, sup: sup.RDP, hi: 1.25 },
      { key: "UDP", label: "Rumen undegradable protein", unit: "g", req: req.UDP.total, sup: sup.UDP, hi: 1.6 },
      { key: "TDN", label: "TDN (ICAR)", unit: "kg", req: req.TDN.total, sup: sup.TDN },
      { key: "Ca", label: "Calcium (with additives)", unit: "g", req: req.Ca.total, sup: caTotal, hi: 1.6, before: sup.Ca },
      { key: "P", label: "Phosphorus (with additives)", unit: "g", req: req.P.total, sup: pTotal, hi: 1.4, before: sup.P },
    ].map(n => ({ ...n, ratio: pct(n.sup, n.req), status: status(pct(n.sup, n.req), 0.95, n.hi || 1.10) }));

    const tips = [];
    if (kgMode && sup.dm > dmi * 1.02) tips.push(`You entered ${sup.dm.toFixed(1)} kg DM but this cow can eat about ${dmi.toFixed(1)} kg: remove ${(sup.dm - dmi).toFixed(1)} kg.`);
    if (kgMode && sup.dm < dmi * 0.95 && sup.NEL < req.NEL.total * 0.95) tips.push(`You entered ${sup.dm.toFixed(1)} kg DM and this cow can eat about ${dmi.toFixed(1)} kg: there is room for ${(dmi - sup.dm).toFixed(1)} kg more.`);
    const ne = nutrients[0], cp = nutrients[1];
    if (ne.status === "fail") {
      tips.push(`Energy is short by ${(ne.req - ne.sup).toFixed(1)} Mcal. The ration would need ${(eT).toFixed(2)} Mcal NEL per kg DM.`);
      if (f > fmin + 1e-6 && inp.mode !== "auto") tips.push("Lower the forage share toward 50% (more concentrate), or switch to Auto mode.");
      tips.push("Use a more energy-dense forage (early-cut alfalfa, corn silage high in grain) instead of straw.");
      if (fatPct < 4.5) tips.push("Add a little fat (whole cottonseed or bypass fat) while keeping total fat at 5% of DM or less.");
      tips.push("Or accept it for now: early-lactation cows draw on body reserves (set a negative body-weight change).");
    }
    if (ne.status === "warn") tips.push(inp.mode === "auto" && f >= fmax - 1e-6
      ? "Energy is in excess even at your forage maximum: raise the forage maximum (a dry cow can eat mostly forage) or use a less energy-dense forage."
      : "Energy is in excess: raise the forage share or use a less energy-dense forage.");
    if (nutrients[3].status === "fail") tips.push("Bypass protein (UDP) is short: use protein sources with high UIP, e.g. heated soybeans, corn gluten meal, distillers grains or fishmeal.");
    if (ne.status === "fail" && !req.dmiOverride) tips.push("Note: INRA gives an ingestion capacity; concentrates take up less of it than forages, so a cow on 40 to 50% concentrate usually eats more DM than this. If you know what she really eats, enter it as Measured intake under More options.");
    if (cp.status === "fail") tips.push("Protein is short: add a protein concentrate (soybean meal, canola meal) or give more of it.");
    if (cp.status === "warn") tips.push("Protein is in excess: reduce the protein concentrate (it is the most expensive part).");
    if (rules[1].status === "fail") tips.push("Fat above 5%: reduce whole cottonseed, raw soybeans or added fat.");
    if (rules[2].status !== "ok") tips.push("Combine a fast starch (barley, wheat) with a slow one (corn, sorghum) to protect rumen pH.");
    lines.filter(l => l.overMax).forEach(l => tips.push(`${l.feed.name} is ${l.pctDMI.toFixed(1)}% of DMI, above its maximum of ${l.feed.max}%.`));

    if (inp.mode === "auto" && solvedF != null && (solvedF < fmin - 1e-6 || solvedF > fmax + 1e-6))
      notes.push(`To meet energy exactly, these feeds would need ${solvedF < 0 ? "no" : Math.min(100, 100 * solvedF).toFixed(0) + "%"} forage. Kept inside your limits of ${inp.forageMin} to ${inp.forageMax}%.`);

    return { req, sup, lines, fedDM, f, q, r, cT, eT, additives, rules, nutrients, tips, notes, fatPct,
      totals: { kgDM: sup.dm + salt + dcp + lime, kgFed: sup.fed + salt / .99 + dcp / .97 + lime / .98 },
      herd: Math.max(1, +inp.herd || 1) };
  }

  // ------------------------------------------------------------------ inverse problem
  // Energy is held fixed at E (Mcal NEL/day). Requirements are linear in milk and in body
  // weight change, so both answers are exact:
  //   A) same weight change as entered, solve for the milk this energy pays for
  //   B) same milk as entered, solve for the body weight change that balances the energy
  function fromEnergy(D, inp, E) {
    const base = requirements(D, inp);
    const n = base.NEL;
    const perKgMilk = interp(D.A6_MILK, +inp.fat, 2) * KG_TO_LB;
    const fixedPart = n.maint + n.preg + n.bwc;
    const milkRaw = (E - fixedPart) / perKgMilk;
    const left = E - (n.maint + n.preg + n.milk);
    const perKgBW = (left >= 0 ? D.A6_BW_GAIN[1] : Math.abs(D.A6_BW_LOSS[1])) * KG_TO_LB;
    const bwChange = left / perKgBW;
    const milk = Math.max(0, milkRaw);
    return {
      E, perKgMilk, fixedPart, belowMaintenance: milkRaw < 0, milk, bwChange,
      now: base,
      byMilk: requirements(D, Object.assign({}, inp, { milk })),
      byWeight: requirements(D, Object.assign({}, inp, { bwChange })),
    };
  }

  // ------------------------------------------------------------------ three scenarios
  // Small dense two-phase simplex (Bland's rule). max c.x, rows {a, op, b}, x >= 0.
  function simplex(c, rows) {
    const n = c.length, m = rows.length, EPS = 1e-9;
    const R = rows.map(r => r.b < 0
      ? { a: r.a.map(v => -v), b: -r.b, op: r.op === "<=" ? ">=" : r.op === ">=" ? "<=" : "=" } : r);
    const nS = R.filter(r => r.op !== "=").length, nA = R.filter(r => r.op !== "<=").length;
    const N = n + nS + nA, T = [], basis = [];
    let s = n, a = n + nS;
    R.forEach(r => {
      const row = new Array(N + 1).fill(0);
      r.a.forEach((v, j) => (row[j] = v)); row[N] = r.b;
      if (r.op === "<=") { row[s] = 1; basis.push(s++); }
      else { if (r.op === ">=") row[s++] = -1; row[a] = 1; basis.push(a++); }
      T.push(row);
    });
    const run = (cost, lim) => {
      for (let it = 0; it < 5000; it++) {
        let e = -1;
        for (let j = 0; j < lim && e < 0; j++) {
          let z = cost[j];
          for (let i = 0; i < m; i++) z -= cost[basis[i]] * T[i][j];
          if (z > EPS) e = j;
        }
        if (e < 0) return true;
        let l = -1, best = Infinity;
        for (let i = 0; i < m; i++) if (T[i][e] > EPS) {
          const q = T[i][N] / T[i][e];
          if (q < best - EPS || (q < best + EPS && basis[i] < basis[l])) { best = q; l = i; }
        }
        if (l < 0) return false;
        const p = T[l][e];
        for (let j = 0; j <= N; j++) T[l][j] /= p;
        for (let i = 0; i < m; i++) if (i !== l && T[i][e]) {
          const k = T[i][e];
          for (let j = 0; j <= N; j++) T[i][j] -= k * T[l][j];
        }
        basis[l] = e;
      }
      return false;
    };
    const c1 = new Array(N).fill(0); for (let j = n + nS; j < N; j++) c1[j] = -1;
    run(c1, N);
    if (basis.some((b, i) => b >= n + nS && T[i][N] > 1e-6)) return null;
    run(c.concat(new Array(nS + nA).fill(0)), n + nS);
    const x = new Array(n).fill(0);
    basis.forEach((b, i) => { if (b < n) x[b] = T[i][N]; });
    return x;
  }

  // Best ration from a list of feeds. The feeding rules are hard limits. Energy comes first, then
  // protein and the rest. If the needs do not fit in what she can eat, dry matter goes above the
  // intake capacity by the smallest possible amount (xD) and the page says so.
  function optimise(D, inp, def) {
    const req = requirements(D, inp), src = inp.neSource || "table";
    const pool = def.feeds.map(n => D.FEED_INDEX[n]).filter(Boolean);
    const k = pool.length, soft = ["dE", "dC", "dU", "dR", "dT", "eE", "eC", "eR", "xD"];
    const row = (fn, extra) => {
      const a = pool.map(fn).concat(soft.map(() => 0));
      if (extra) a[k + soft.indexOf(extra[0])] = extra[1];
      return a;
    };
    const ne = f => feedNE(f, src), cp = f => f.cp * 10, udp = f => f.cp * f.uip / 10, rdp = f => f.cp * f.dip / 10;
    const [E, C, U, Rr, Td] = [req.NEL, req.CP, req.UDP, req.RDP, req.TDN].map(v => Math.max(1e-3, v.total));
    const rows = [
      { a: row(() => 1, ["xD", -req.dmi]), op: "<=", b: req.dmi },
      { a: row(ne, ["dE", E]), op: ">=", b: E }, { a: row(ne, ["eE", -E]), op: "<=", b: E * 1.01 },
      { a: row(cp, ["dC", C]), op: ">=", b: C }, { a: row(cp, ["eC", -C]), op: "<=", b: C * 1.05 },
      { a: row(udp, ["dU", U]), op: ">=", b: U },
      { a: row(rdp, ["dR", Rr]), op: ">=", b: Rr }, { a: row(rdp, ["eR", -Rr]), op: "<=", b: Rr * 1.2 },
      { a: row(f => f.tdn / 100, ["dT", Td]), op: ">=", b: Td * 0.96 },
      { a: row(f => (f.group === "forage" ? 1 : 0) - (def.forageMin + 0.15) / 100), op: ">=", b: 0 },
      { a: row(f => f.fat / 100 - 0.049), op: "<=", b: 0 },
    ];
    ["F", "S"].forEach(t => {
      if (pool.some(f => f.starch === t)) rows.push({ a: row(f => (f.starch === t ? 1 : 0) - 0.03), op: ">=", b: 0 });
    });
    pool.forEach((f, i) => {
      const lim = f.max != null ? f.max : /^Straw/.test(f.name) ? 40 : null; // straw cap: practical, not from the tables
      const lo = (def.min || {})[f.name];
      if (lim != null) rows.push({ a: row((g, j) => (j === i ? 1 : 0) - (lim - 0.2) / 100), op: "<=", b: 0 });
      const b = D.FEED_INDEX[def.base];
      if (f.group === "forage" && f !== b && !/^Straw/.test(f.name)) rows.push({ a: row(g => (g === b ? 1 : g === f ? -1 : 0)), op: ">=", b: 0 });
      if (lo) rows.push({ a: row((g, j) => (j === i ? 1 : 0) - lo / 100), op: ">=", b: 0 });
    });
    const w = { dE: -2000, dC: -800, dU: -400, dR: -300, dT: -300, xD: -100, eE: -30, eC: -20, eR: -5 };
    const c = pool.map(f => (f.group === "forage" ? 3 : 0.5) / req.dmi).concat(soft.map(s => w[s]));
    const x = simplex(c, rows);
    if (!x) return null;
    const pick = g => pool.map((f, i) => [f.name, Math.round(x[i] * 100) / 100]).filter((r, i) => pool[i].group === g && r[1] >= 0.02);
    return Object.assign({}, inp, { mode: "kg", forages: pick("forage"), energy: pick("energy"), protein: pick("protein") });
  }

  function scenarios(D, inp) {
    return D.SCENARIOS.map(def => {
      const input = optimise(D, inp, def);
      return { def, input, result: input ? formulate(D, input) : null };
    });
  }

  function prepare(DATA) {
    const D = Object.assign({}, DATA);
    D.FEEDS = DATA.FEEDS.map(f => Object.assign({}, f));
    D.FEED_INDEX = {};
    D.FEEDS.forEach(f => (D.FEED_INDEX[f.name] = f));
    return D;
  }
  function heartGirthToKg(D, cm) { return interp(D.HEART_GIRTH, cm / 2.54) * LB; }

  const api = { interp, requirements, formulate, fromEnergy, scenarios, prepare, heartGirthToKg, feedNE };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.RationEngine = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
