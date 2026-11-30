// Poster, 40 x 30 in landscape, for the Dec 7 session at the municipal building. Body text 26 pt, nothing under 22 pt.
// Same design system as the report: Libre Caslon Text headlines, Inter body, navy + one electric-blue accent, no colour boxes.
// Most numbers are read from results/; a few short facts are typed in and match the report.
// Build (from the repository root): POT_FIG_MODE=poster python -m pot.report_figures && python poster/aspect.py && (cd poster && npm install) && node poster/poster.js
// The .pptx is only a carrier: upload it to Google Slides and export the PDF from there.
const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");
const ROOT = path.resolve(__dirname, "..");
const S = require(path.join(ROOT, "results/summary.json"));
const T = require(path.join(ROOT, "results/timetable.json"));
const V = require(path.join(ROOT, "results/validation.json"));
const A = require(path.join(__dirname, "aspect.json"));
const fig = n => path.join(ROOT, "figures", "poster", n);

const W = 40, HT = 30;
const pres = new pptxgen();
pres.defineLayout({ name: "POSTER", width: W, height: HT }); pres.layout = "POSTER";
pres.title = "Princeton On Time"; pres.author = "Skyler Chan, Victoria Spradlin";
const NAVY = "051C2C", ELEC = "2251FF", INK = "000000", MUTE = "656565", RULE = "D0D0D0", WHITE = "FFFFFF";
const SERIF = "Libre Caslon Text", LIGHT = "Inter Light", MED = "Inter Medium";
const s = pres.addSlide(); s.background = { color: WHITE };
const r0 = x => Math.round(x), f1 = x => x.toFixed(1);
const lpL = S.loop_route.TPL, lpE = S.loop_route.TPLEXP, sk = S.loop_skips;
const tpl = T.per_route.TPL;
const LT = Object.fromEntries(fs.readFileSync(path.join(ROOT, "results/timetable_test.csv"), "utf8").split("\n").filter(l => l.startsWith("TPL,") && !l.startsWith("TPL,\"")).map(l => { const c = l.split(","); return [c[1].replace(/"/g, ""), +c[5]]; }));
const pmAdd = r0(T.trip_length["TPL|pm"].retimed_min - T.trip_length["TPL|pm"].scheduled_min);

// rough text height: Inter averages about 0.52 em per character; 1.25 line spacing
const lines = (t, size, w) => t.split("\n").reduce((n, p) => n + Math.max(1, Math.ceil(p.length * 0.5 * size / 72 / w)), 0);
const hgt = (t, size, w, gap = 0) => lines(t, size, w) * 1.25 * size / 72 + gap;
const plain = runs => runs.map(x => typeof x === "string" ? x : x.text).join("");
const rule = (x, y, w, color = INK, pt = 1.5) => s.addShape(pres.shapes.LINE, { x, y, w, h: 0, line: { color, width: pt } });

// ---------- header: eyebrow, title, subtitle, authors; four numbers on the right; one rule under it all
const M = 1.0;
s.addText("REPORT TO THE MUNICIPALITY OF PRINCETON", { x: M, y: 0.75, w: 20, h: 0.45, fontFace: MED, fontSize: 24, color: ELEC, margin: 0 });
s.addText("Princeton On Time", { x: M, y: 1.2, w: 21, h: 1.65, fontFace: SERIF, fontSize: 100, bold: true, color: INK, margin: 0, valign: "middle" });
s.addText("Performance of the Loop Local against the published timetable over 7 weeks, and possible improvements",
  { x: M, y: 2.9, w: 21, h: 0.95, fontFace: LIGHT, fontSize: 29, color: INK, margin: 0, valign: "top" });
s.addText([{ text: "Skyler Chan and Victoria Spradlin", options: { fontFace: MED } }, { text: "   ·   Princeton University, CEE 420 Urban AI   ·   December 2026", options: { fontFace: LIGHT, color: MUTE } }],
  { x: M, y: 3.95, w: 21, h: 0.45, fontSize: 24, color: INK, margin: 0 });
// header numbers and all wording below are the team's Pangram-checked text (blend 1, Nov 27); the numbers are asserted against results/
const chk = (shown, val) => { if (shown !== val) throw new Error(`poster text says ${shown}, results say ${val}`); return shown; };
const stats = [
  [`${chk(70, r0(lpL.on_time))}%`, "of Loop Local departures\nare on time", NAVY],
  [`${chk(13, r0(lpL.early))}%`, "depart more than\n1 minute early", NAVY],
  [`${chk(17, r0(lpL.late5))}%`, "depart more than\n5 minutes late", NAVY],
  [`${chk(82, r0(tpl["re-timed + hold"]))}%`, "on time if both suggested\nchanges are made\n(November replay)", ELEC],
];
stats.forEach(([big, lab, col], i) => {
  const x = 22.6 + i * 4.25;
  s.addText(big, { x, y: 1.1, w: 4.1, h: 1.7, fontFace: SERIF, fontSize: 84, bold: true, color: col, margin: 0, valign: "bottom" });
  s.addText(lab, { x, y: 2.95, w: 4.1, h: 1.2, fontFace: LIGHT, fontSize: 22, color: INK, margin: 0, valign: "top" });
});
const HB = 4.75; rule(M, HB, W - 2 * M, INK, 2.5);

// ---------- grid and helpers
const GAP = 0.75, COLW = (W - 2 * M - 3 * GAP) / 4, COLX = [0, 1, 2, 3].map(i => M + i * (COLW + GAP));
const TOP = HB + 0.45, FOOT = 28.75, BODY = 26, CAP = 22;
function head(col, y, n, t) {
  const x = COLX[col], h = hgt(t, 36 * 1.12, COLW - 0.9);  // Libre Caslon Bold runs wider than Inter
  rule(x, y, COLW, INK, 1.2);
  s.addText(String(n), { x, y: y + 0.2, w: 0.8, h: 0.8, fontFace: SERIF, fontSize: 36, bold: true, color: ELEC, margin: 0, valign: "top" });
  s.addText(t, { x: x + 0.8, y: y + 0.2, w: COLW - 0.8, h: Math.max(0.75, h), fontFace: SERIF, fontSize: 36, bold: true, color: INK, margin: 0, valign: "top" });
  return y + 0.2 + Math.max(0.75, h) + 0.2;
}
function para(col, y, runs, size = BODY, color = INK) {
  const h = hgt(plain(runs), size, COLW) + 0.05;
  s.addText(runs, { x: COLX[col], y, w: COLW, h, fontFace: LIGHT, fontSize: size, color, margin: 0, valign: "top" });
  return y + h + 0.2;
}
function img(col, y, name, w = COLW, cap = null) {
  const h = w * A[name];
  s.addImage({ path: fig(name), x: COLX[col], y, w, h });
  y += h + 0.1;
  if (cap) { const ch = hgt(cap, CAP, COLW); s.addText(cap, { x: COLX[col], y, w: COLW, h: ch, fontFace: LIGHT, fontSize: CAP, color: MUTE, margin: 0, valign: "top" }); y += ch; }
  return y + 0.25;
}
const b = t => ({ text: t, options: { fontFace: MED } });
const r = (t, o = {}) => ({ text: t, options: o });
const dash = { characterCode: "2014", indent: 30 };
// one em-dash bullet built from runs; the last run of the last bullet must not break the line
const bl = (runs, last = false) => runs.map((x, i) => ({ text: x.text, options: { ...x.options, bullet: dash, ...(i === runs.length - 1 && !last ? { breakLine: true } : {}) } }));
function subhead(x, y, w, t) { s.addText(t, { x, y, w, h: 0.5, fontFace: MED, fontSize: 26, color: INK, margin: 0 }); return y + 0.6; }
function bullets(x, y, w, items, size = 24, color = INK) {
  // em dash in its own box, text in a second box: a clean hanging indent that survives Google Slides
  const ind = 0.5;
  items.forEach(it => {
    const h = hgt(plain(it), size, w - ind) + 0.02;
    s.addText("—", { x, y, w: ind, h: size / 72 * 1.25, fontFace: LIGHT, fontSize: size, color: ELEC, margin: 0, valign: "top" });
    s.addText(it, { x: x + ind, y, w: w - ind, h, fontFace: LIGHT, fontSize: size, color, margin: 0, valign: "top" });
    y += h + 0.14;
  });
  return y + 0.1;
}

// ---------- column 1: question, data, method, caveats
const bottoms = [];
let y = TOP;
y = head(0, y, 1, "Question");
y = para(0, y, [r("One Loop Local bus serves downtown and all of the senior living stops, making 9 trips per day. No statistic about its performance is published. "), b("To what extent is the Loop late, and at what stops? Are there obvious and inexpensive ways to improve this?")]);
y = head(0, y + 0.1, 2, "Data");
y = img(0, y, "fig2_map.png", COLW * 0.84, "Median delay against published times for all Loop stops, from light blue (early) to very dark blue (several minutes late). Grey lines show the two Loop routes.");
y = para(0, y, [r("Trip and stop-status records from TripShot's public pages, plus NWS weather, Sep 30 to Nov 15. "), b(`${chk("211", (S.coverage.rows.loop / 1000).toFixed(0))},000 records relate to the Loop, comprising ${chk("12,750", (lpL.n + lpE.n).toLocaleString("en-US"))} departures.`)]);
y = head(0, y + 0.1, 3, "Method");
y = para(0, y, [b("1 minute early to 5 minutes late is considered on time."), r(" Each day is compared with the published times for that date.")]);
y = para(0, y, [b("Cross-checks."), r(` GPS position gives a departure time within 1 minute of the operator's record ${chk(92, r0(V.gps_vs_logged.within_1min_share))}% of the time, and the stop-status page agrees ${chk(92, r0(V.state_page_vs_logged.within_1min_share))}% of the time.`)]);
{ let yy = y + 0.1; rule(COLX[0], yy, COLW, RULE, 1); yy += 0.25;
  yy = subhead(COLX[0], yy, COLW, "Caveats");
  bottoms.push(bullets(COLX[0], yy, COLW, [[r("Only 7 weeks in fall. No information about actual passenger experience.")], [r("Proposed changes applied retrospectively to past trips.")], [r("Results depend on the operator's record of departure times.")]])); }

// ---------- column 2: findings
y = TOP;
y = head(1, y, 4, "Loop Local runs early as well as late");
y = img(1, y, "fig1_scorecard.png", COLW, "All departures, Sep 30 to Nov 15.");
y = para(1, y, [r("As many as "), b(`${chk(13, r0(lpL.early))}% of Loop Local departures are more than 1 minute early`), r(" (frustrating passengers who reach the stop on time), and "), b(`${chk(17, r0(lpL.late5))}% are more than 5 minutes late.`), r(` The Loop Express is ${chk(87, r0(lpE.on_time))}% on time.`)]);
y = head(1, y + 0.3, 5, "Most frequent lateness 1 to 3 pm");
y = img(1, y, "fig3_hours.png", COLW, "Loop Local. Share of departures more than 5 minutes late in each hour. Dashed line is the 17% for all hours.");
y = para(1, y, [b("More than 5 minutes late from 1 to 3 pm"), r(", mainly around downtown, on 33 of 39 days. No apparent relationship with rain.")]);
bottoms.push(y);

// ---------- column 3: how the changes were assessed, result, penalties
y = TOP;
y = head(2, y, 6, "Method to assess changes");
const steps = [
  ["Use actual trips", "Use actual departure times and running times for each individual bus, Nov 1 to 15."],
  ["Require departure on time, or as per revised schedule", "If early, wait until the published time (or a revised timetable calculated from October data)."],
  ["Add any accumulated delay", "Any additional delay carries onto later trips by the same bus. Calculate new proportions on time."],
];
steps.forEach(([t, d], i) => {
  const th = hgt(t, 26, COLW - 1.1), dh = hgt(d, 24, COLW - 1.1), bh = th + 0.05 + dh + 0.15;
  s.addText(String(i + 1), { x: COLX[2], y: y - 0.05, w: 0.9, h: 0.9, fontFace: SERIF, fontSize: 48, bold: true, color: ELEC, margin: 0, valign: "top" });
  s.addText(t, { x: COLX[2] + 1.1, y, w: COLW - 1.1, h: th, fontFace: MED, fontSize: 26, color: INK, margin: 0, valign: "top" });
  s.addText(d, { x: COLX[2] + 1.1, y: y + th + 0.05, w: COLW - 1.1, h: dh, fontFace: LIGHT, fontSize: 24, color: INK, margin: 0, valign: "top" });
  y += bh;
  if (i < steps.length - 1) { rule(COLX[2] + 1.1, y + 0.05, COLW - 1.1, RULE, 1); y += 0.25; }
});
y = para(2, y + 0.15, [r("Not an experiment. "), b("Results depend on drivers following the rule.")], 24, MUTE);
y = img(2, y + 0.05, "fig7b_timetable_poster.png", COLW, `For the Loop Local, departures more than 5 minutes late would rise to ${chk(23, r0(LT["today + hold"]))}% from ${chk(17, r0(LT.today))}% with waiting. Revised times reduce this to ${chk(18, r0(LT["re-timed + hold"]))}%.`);
{ let yy = y + 0.05; rule(COLX[2], yy, COLW, RULE, 1); yy += 0.25;
  yy = subhead(COLX[2], yy, COLW, "Penalties");
  bottoms.push(bullets(COLX[2], yy, COLW, [
    [r(`Passengers on the bus are delayed an average of about ${chk(1.25, T.loop_local_wait_added_min_per_trip)} min per trip, up to about 3 min.`)],
    [r(`Revised times add about ${chk(4, pmAdd)} min to afternoon trips, out of the 7 min the bus waits before its next trip.`)],
    [r("Requires willing cooperation of drivers over 12 weeks of trials.")],
  ], 26)); }

// ---------- column 4: the timetable change, stop by stop, then the recommended action
y = TOP;
y = head(3, y, 7, "Add to times where usually late");
y = img(3, y, "fig9_retime_grid.png", COLW * 0.9, "Loop Local, Monday to Friday. Minutes to add to the published time at each stop. Light blue indicates typical early arrival.");
y = bullets(COLX[3], y, COLW, [
  [b("3 to 7 pm. "), r("2 minutes extra up to the Post Office, and 4 to 5 minutes extra from the second Shopping Center stop to the YMCA.")],
  [b("9 am to 3 pm. "), r("3 to 4 minutes around downtown, recovering the time later.")],
], 26);
{ let yy = y + 0.05; rule(COLX[3], yy, COLW, ELEC, 4); yy += 0.3;
  s.addText("Recommended action", { x: COLX[3], y: yy, w: COLW, h: 0.7, fontFace: SERIF, fontSize: 36, bold: true, color: INK, margin: 0 }); yy += 0.85;
  yy = bullets(COLX[3], yy, COLW, [
    [b("From spring 2027, "), r("require drivers to wait for published times, every other week for 12 weeks. Requires about 30 hours of staff time and no additional equipment.")],
    [r("Aim for 5% or less early (currently 11%).")],
    [b("From fall 2027, "), r("adopt the times shown in panel 7, subject to the terms of the WeDriveU agreement.")],
    [r("Provide a web page of on-time performance each week, by route and stop.")],
  ], 26);
  rule(COLX[3], yy - 0.05, COLW, RULE, 1); yy += 0.2;
  yy = subhead(COLX[3], yy, COLW, "Impact on residents");
  bottoms.push(bullets(COLX[3], yy, COLW, [[r("Loop Local calls at all 5 stops serving senior citizens.")], [r("38% are over 65 near the Senior Resource Center, compared with 13% for the whole municipality (ACS).")]])); }
console.log("column bottoms (footer rule at " + FOOT + "):", bottoms.map(v => v.toFixed(2)).join("  "));
bottoms.forEach((v, i) => { if (v > FOOT - 0.15) console.log(`  column ${i + 1} OVERFLOWS by ${(v - FOOT + 0.15).toFixed(2)} in`); });


// ---------- footer: hairline and two lines of small print
rule(M, FOOT, W - 2 * M, INK, 1);
s.addText([r("All code and underlying data at "), b("github.com/skylerlchan/princeton-on-time"), r(". All results can be reproduced. No information about individual riders is kept, and driver identification numbers are deleted.", { breakLine: true }),
  r("The code and first drafts of this poster were prepared with Claude Code, and all decisions were made by the team. Sources are TripShot, NWS, USGS, the American Community Survey and TCQSM 2013.   Email sc8742@princeton.edu")],
  { x: M, y: FOOT + 0.12, w: W - 2 * M, h: HT - FOOT - 0.3, fontFace: LIGHT, fontSize: 22, color: INK, margin: 0, valign: "middle" });

pres.writeFile({ fileName: path.join(__dirname, "Princeton On Time - poster.pptx") }).then(f => console.log("wrote", f));
