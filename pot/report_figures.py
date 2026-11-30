"""Report exhibits in a consulting style (one navy, one electric blue, greys; Inter; direct labels, no chart titles).
Same data and logic as figures.py / map.py; writes to <FIG>/report/ so the poster figures are untouched."""
from __future__ import annotations
import json, math, io, os, zipfile
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from matplotlib import font_manager
from .common import FIG, OUT
from . import figures as F

NAVY, ELEC, CYAN, GREY, LIGHT, INK, MUTE, RULE = "#051C2C", "#2251FF", "#00A9F4", "#B3B3B3", "#E6E6E6", "#000000", "#656565", "#D0D0D0"
_FONTS = os.path.join(os.path.dirname(__file__), "fonts")
for f in ("Inter-Light.ttf", "Inter-Regular.ttf", "Inter-Medium.ttf", "Inter-SemiBold.ttf"):
    p = os.path.join(_FONTS, f)
    if os.path.exists(p): font_manager.fontManager.addfont(p)
FAMILY = "Inter" if any(f.name == "Inter" for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
POSTER = os.environ.get("POT_FIG_MODE") == "poster"
OUTDIR = FIG / ("poster" if POSTER else "report")
W = 5.0 if POSTER else 6.3  # report: the text width, so 8.5 pt reads as 8.5 pt; poster: shown ~9 in wide
FS = 1.42 if POSTER else 1.0  # poster: chart text lands at ~21 pt on the 40 x 30 in sheet
HS = 1.12 if POSTER else 1.0  # poster charts get a little taller to hold the larger text
RC = {"font.family": FAMILY, "font.weight": 300, "font.size": 8.5 * FS, "axes.labelsize": 8.5 * FS, "axes.labelweight": 300, "xtick.labelsize": 8 * FS, "ytick.labelsize": 8 * FS,
      "axes.edgecolor": INK, "axes.linewidth": 0.6, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
      "xtick.major.size": 3, "ytick.major.size": 0, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "legend.frameon": False,
      "legend.fontsize": 8 * FS, "figure.dpi": 150, "savefig.dpi": 300}


def _save(fig, name):
    OUTDIR.mkdir(parents=True, exist_ok=True); fig.savefig(OUTDIR / name, bbox_inches="tight", pad_inches=0.04, facecolor="white"); plt.close(fig)


def _grid(ax, axis="y"):
    ax.grid(axis=axis, color=LIGHT, lw=0.6, zorder=0); ax.set_axisbelow(True)


def scorecard(S):
    rows = [("Loop Express", S["loop_route"]["TPLEXP"]), ("Loop Local", S["loop_route"]["TPL"])]
    fig, ax = plt.subplots(figsize=(W, 1.75 * HS))
    for i, (name, r) in enumerate(rows):
        e, o, l = r["early"], r["on_time"], r["late5"]
        ax.barh(i, e, color=CYAN, height=0.56, lw=0); ax.barh(i, o, left=e, color=NAVY, height=0.56, lw=0); ax.barh(i, l, left=e + o, color=GREY, height=0.56, lw=0)
        ax.text(e + 1.2, i, f"{o:.0f}% on time", ha="left", va="center", color="white", fontsize=9 * FS, fontweight=500)
        if e >= 3: ax.text(e / 2, i, f"{e:.0f}", ha="center", va="center", color=NAVY, fontsize=8.5 * FS, fontweight=500)
        ax.text(e + o + l / 2, i, f"{l:.0f}", ha="center", va="center", color=INK, fontsize=8.5 * FS, fontweight=500)
    top = len(rows) - 1; e, o, l = rows[top][1]["early"], rows[top][1]["on_time"], rows[top][1]["late5"]
    for x, t, c in ((e / 2, "Early\n(>1 min)", CYAN), (e + o / 2, "On time", NAVY), (e + o + l / 2, "Late\n(>5 min)", MUTE)):
        ax.text(x, top + 0.42, t, ha="center", va="bottom", fontsize=7.8 * FS, color=INK, fontweight=500, linespacing=1.1)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([n for n, _ in rows], fontsize=9 * FS, fontweight=500); ax.set_xlim(0, 100); ax.set_ylim(-0.45, top + 0.95)
    ax.set_xticks([0, 20, 40, 60, 80, 100]); ax.set_xlabel("Share of departures, %"); ax.tick_params(axis="y", length=0)
    _save(fig, "fig1_scorecard.png")


def hours(S):
    """Share of Loop Local departures more than 5 minutes late, one bar per scheduled hour (1 to 3 pm in blue)."""
    v = pd.read_csv(OUT / "loop_visits.csv", dtype={"route": str}); v = v[v.route == "TPL"].copy()
    v["hour"] = v.sched_s // 3600; v = v[v.groupby("hour").delay.transform("size") >= 30]
    late = v.groupby("hour").delay.apply(lambda d: (d > 5).mean() * 100); avg = (v.delay > 5).mean() * 100
    hrs = list(late.index)
    fig, ax = plt.subplots(figsize=(W, 3.5 * HS if POSTER else 2.7)); _grid(ax)
    ax.bar(hrs, late, width=0.68, color=[ELEC if h in (13, 14) else NAVY for h in hrs], lw=0, zorder=2)
    for h, val in late.items():
        ax.text(h, val + 0.8, f"{val:.0f}", ha="center", va="bottom", fontsize=7.8 * FS, fontweight=500, color=ELEC if h in (13, 14) else INK)
    ax.axhline(avg, color=INK, lw=0.8, ls=(0, (3, 2)), zorder=3)
    ax.set_xticks([h for h in hrs if h % 2 == 1]); ax.set_xticklabels([f"{h % 12 or 12} {'am' if h < 12 else 'pm'}" for h in hrs if h % 2 == 1])
    ax.set_ylim(0, late.max() * 1.15); ax.set_xlim(hrs[0] - 0.6, hrs[-1] + 0.6)
    ax.set_xlabel("Scheduled hour"); ax.set_ylabel("Over 5 min late, %" if POSTER else "Departures over 5 min late, %")
    ax.spines["left"].set_visible(False); ax.tick_params(axis="x", length=0)
    _save(fig, "fig3_hours.png")


def daily(S):
    l = pd.DataFrame(S["loop_day"]); l = l[l.n >= 50]; d = pd.to_datetime(l.date)
    fig, ax = plt.subplots(figsize=(W, 2.5 * HS)); _grid(ax)
    ax.axvspan(pd.Timestamp("2026-10-17"), pd.Timestamp("2026-10-25"), color=LIGHT, lw=0, zorder=0)
    ax.text(pd.Timestamp("2026-10-21"), 53, "Fall recess", fontsize=7.8 * FS, color=MUTE, ha="center")
    ax.plot(d, l.on_time, color=NAVY, marker="o", ms=2.6, lw=1.3, zorder=3)
    ax.axhline(80, color=ELEC, ls=(0, (3, 2)), lw=0.9, zorder=2); ax.text(d.min(), 81.2, "80% benchmark", color=ELEC, fontsize=7.8 * FS, fontweight=500, va="bottom")
    ax.set_ylim(50, 100); ax.set_ylabel("Departures on time, %"); ax.spines["left"].set_visible(False)
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %-d"))
    _save(fig, "fig4_daily.png")


def skips(S):
    from .summarize import SENIOR as senior
    v = pd.read_csv(OUT / "loop_visits.csv"); k = pd.read_csv(OUT / "loop_skips.csv"); v["hour"] = v.sched_s // 3600
    st = pd.concat([v.groupby("stop").size().rename("s"), k.groupby("stop").size().rename("k")], axis=1).fillna(0)
    st["rate"] = st.k / (st.s + st.k) * 100; st = st[st.s + st.k >= 100].sort_values("rate").tail(8)
    hr = pd.concat([v.groupby("hour").size().rename("s"), k.groupby("hour").size().rename("k")], axis=1).fillna(0)
    hr = hr[hr.s + hr.k >= 100]; hr["rate"] = hr.k / (hr.s + hr.k) * 100
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.6 * HS if POSTER else 2.7), gridspec_kw=dict(width_ratios=[1.45, 1], wspace=0.55))
    sen = [any(x in n for x in senior) for n in st.index]
    a1.barh([F.SHORT.get(n, n) for n in st.index], st.rate, color=[ELEC if s else NAVY for s in sen], height=0.62, lw=0)
    for i, (r, n) in enumerate(zip(st.rate, st.k)): a1.text(r + 0.6, i, f"{r:.0f}", va="center", fontsize=8 * FS, fontweight=500)
    a1.set_xlabel("Scheduled visits skipped, %"); a1.set_xlim(0, st.rate.max() * 1.18); a1.tick_params(axis="y", length=0)
    a1.set_title("By stop  (blue: senior stops)", fontsize=8.5 * FS, fontweight=500, loc="left", x=-0.62)
    a2.bar(hr.index, hr.rate, color=[ELEC if h >= 19 else NAVY for h in hr.index], width=0.7, lw=0); _grid(a2)
    a2.set_xlabel("Scheduled hour"); a2.set_xticks([7, 13, 19] if POSTER else [7, 11, 15, 19]); a2.set_xticklabels(["7 am", "1 pm", "7 pm"] if POSTER else ["7 am", "11 am", "3 pm", "7 pm"]); a2.tick_params(axis="y", length=0)
    a2.set_title("By hour, %", fontsize=8.5 * FS, fontweight=500, loc="left")
    _save(fig, "fig5_skips.png")


def timetable(T):
    R = pd.read_csv(OUT / "timetable_test.csv", dtype={"route": str})
    val = lambda r, k: R[(R.route == r) & (R.timetable == k)]["on_time"].iloc[0]
    series = [("Current published times", GREY, "today"), ("Early buses wait", CYAN, "today + hold"), ("Longer times and wait", NAVY, "re-timed + hold")]
    fig, ax = plt.subplots(figsize=(W, 2.6 * HS)); x = np.arange(2); w = 0.24; _grid(ax)
    for i, (l, c, k) in enumerate(series):
        v = [val(r, k) for r in ("TPL", "TPLEXP")]; ax.bar(x + (i - 1) * w, v, w * 0.92, color=c, lw=0, zorder=2)
        for xx, vv in zip(x + (i - 1) * w, v): ax.text(xx, vv - 3, f"{vv:.0f}", ha="center", va="top", fontsize=8.5 * FS, fontweight=500, zorder=5, color="white" if c == NAVY else INK)
    for i, (l, c, k) in enumerate(series):
        ax.scatter([], [], marker="s", s=40, color=c, label=l)
    ax.axhline(80, color=ELEC, ls=(0, (3, 2)), lw=0.9, zorder=1); ax.text(-0.48, 81, "80% benchmark", color=ELEC, fontsize=7.8 * FS, fontweight=500, va="bottom", ha="left")
    ax.set_xticks(x); ax.set_xticklabels(["Loop Local", "Loop Express"], fontsize=9 * FS, fontweight=500); ax.set_ylim(0, 100); ax.set_xlim(-0.5, 1.6)
    ax.set_ylabel("Departures on time, %"); ax.tick_params(axis="x", length=0)
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(-0.01, 1.0), handletextpad=0.2, columnspacing=1.4, fontsize=8 * FS)
    _save(fig, "fig7_timetable.png")


def timetable_poster(T):
    """Loop Local only, one bar per rule: the replay's headline for the poster."""
    R = pd.read_csv(OUT / "timetable_test.csv", dtype={"route": str})
    val = lambda k: R[(R.route == "TPL") & (R.timetable == k)]["on_time"].iloc[0]
    rows = [("Current published times", GREY, "today"), ("Early buses wait", CYAN, "today + hold"), ("Longer times and wait", NAVY, "re-timed + hold")]
    fig, ax = plt.subplots(figsize=(W, 2.3 * HS)); y = np.arange(len(rows))[::-1]
    for yy, (l, c, k) in zip(y, rows):
        v = val(k); ax.barh(yy, v, color=c, height=0.64, lw=0, zorder=2)
        ax.text(v - 1.5, yy, f"{v:.0f}%", va="center", ha="right", fontsize=10 * FS, fontweight=600, color="white" if c == NAVY else INK, zorder=4)
        ax.text(1.5, yy, l, va="center", fontsize=8.5 * FS, fontweight=500, color="white" if c == NAVY else INK, zorder=3)
    ax.axvline(80, color=ELEC, ls=(0, (3, 2)), lw=1.1, zorder=1); ax.text(80, len(rows) - 0.45, "80% benchmark", color=ELEC, fontsize=7.8 * FS, fontweight=500, ha="center", va="bottom")
    ax.set_yticks([]); ax.set_xlim(0, 100); ax.set_ylim(-0.5, len(rows) - 0.2); ax.set_xlabel("Loop Local departures on time, replay of Nov 1 to 15, %")
    _save(fig, "fig7b_timetable_poster.png")


def retime_grid(T):
    from matplotlib.colors import TwoSlopeNorm, LinearSegmentedColormap
    g, n = F.retime_table(T["split"])
    if g.empty: print("  re-timing grid skipped"); return
    cmap = LinearSegmentedColormap.from_list("rt", list(zip([0, 0.5, 0.66, 0.83, 1], ["#7FD4FA", "#FFFFFF", "#B9C7FF", ELEC, NAVY])))
    fig, ax = plt.subplots(figsize=(3.5, 5.3) if POSTER else (4.6, 6.9))
    ax.imshow(g.values, cmap=cmap, norm=TwoSlopeNorm(vmin=-3, vcenter=0, vmax=5), aspect="auto")
    for i in range(g.shape[0]):
        for j in range(g.shape[1]):
            x = g.values[i, j]
            if np.isnan(x): continue
            k = int(np.floor(abs(x) + 0.5)); t = "0" if k == 0 else f"{'+' if x > 0 else '−'}{k}"
            ax.text(j, i, t, ha="center", va="center", fontsize=8.5 * FS, fontweight=500 if abs(x) >= 1.5 else 300, color="white" if x >= 3.2 else INK)
    ax.set_xticks(range(len(F.BANDS))); ax.set_xticklabels(["Before\n9 am", "9 am to\n3 pm", "3 to\n7 pm", "After\n7 pm"], fontsize=8 * FS, fontweight=500); ax.xaxis.tick_top()
    ax.set_yticks(range(g.shape[0])); ax.set_yticklabels([f"{int(s)}  {F.SHORT.get(nm, nm)}" for s, nm in g.index], fontsize=8 * FS)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks(np.arange(-0.5, len(F.BANDS)), minor=True); ax.set_yticks(np.arange(-0.5, g.shape[0]), minor=True)
    ax.grid(which="minor", color="white", lw=1.6); ax.tick_params(which="minor", length=0)
    _save(fig, "fig9_retime_grid.png")


def loop_map():
    try:
        import geopandas as gpd  # noqa: F401
    except ImportError:
        print("  report map skipped: geopandas not installed"); return
    from .common import gtfs_snapshots
    snap = gtfs_snapshots()[-1][1]; z = zipfile.ZipFile(snap); rd = lambda nm: pd.read_csv(io.BytesIO(z.read(nm)), dtype=str)
    stops, shapes, trips, routes = rd("stops.txt"), rd("shapes.txt"), rd("trips.txt"), rd("routes.txt")
    lp = pd.read_csv(OUT / "loop_visits.csv", dtype={"route": str})
    g = lp.groupby("stop_id").delay.agg(med="median", n="size").reset_index(); g = g[g.n >= 50]
    xy = stops.set_index("stop_id"); g = g[g.stop_id.isin(xy.index)]
    g["lat"] = g.stop_id.map(xy.stop_lat).astype(float); g["lon"] = g.stop_id.map(xy.stop_lon).astype(float); g["name"] = g.stop_id.map(xy.stop_name)
    fig, ax = plt.subplots(figsize=(W, 3.9 if POSTER else 5.0))
    shapes["lat"] = shapes.shape_pt_lat.astype(float); shapes["lon"] = shapes.shape_pt_lon.astype(float); shapes["seq"] = shapes.shape_pt_sequence.astype(int)
    rn = dict(zip(routes.route_id, routes.route_short_name)); sr = {t.shape_id: rn.get(t.route_id) for t in trips.itertuples()}
    for sid, s in shapes.groupby("shape_id"):
        r = sr.get(sid)
        if r is None or not r.startswith("TPL"): continue
        s = s.sort_values("seq"); ax.plot(s.lon, s.lat, color="#C4C4C4", lw=1.6, zorder=2, solid_capstyle="round")
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("l", [CYAN, "#F2F2F2", ELEC, NAVY])
    norm = matplotlib.colors.TwoSlopeNorm(vmin=-1, vcenter=0, vmax=4)
    sc = ax.scatter(g.lon, g.lat, c=g.med, cmap=cmap, norm=norm, s=14 + g.n / 9, edgecolor="white", lw=0.6, zorder=5)
    top = g.sort_values("med", ascending=False).head(4)
    lx = g.lon.min() - (0.072 if POSTER else 0.032); span = g.lat.max() - g.lat.min()
    ax.text(lx, g.lat.min() + span * 0.80, "Latest stops (median)", fontsize=7.8 * FS, fontweight=500, color=INK, va="bottom")
    for k, r in enumerate(top.itertuples(), 1):
        nm = r.name.replace(" (WB)", "").replace(" (SB)", "").replace(" (NB)", "").replace("Princeton Senior Resource Ctr.", "Senior Resource Center")
        ax.text(r.lon - 0.0016, r.lat + 0.0012, str(k), fontsize=7.5 * FS, fontweight=600, color=INK, ha="right", va="bottom", zorder=7)
        ax.text(lx, g.lat.min() + span * (0.80 - (0.085 if POSTER else 0.065) * k), f"{k}   {nm}, +{r.med:.1f} min", fontsize=7.8 * FS, color=INK, va="bottom")
    ax.set_xlim(g.lon.min() - (0.074 if POSTER else 0.034), g.lon.max() + 0.012); ax.set_ylim(g.lat.min() - 0.006, g.lat.max() + 0.006); ax.set_aspect(1 / math.cos(math.radians(40.35)))
    ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
    cax = fig.add_axes([0.66, 0.1, 0.26, 0.022]); cb = fig.colorbar(sc, cax=cax, orientation="horizontal", ticks=[-1, 0, 2, 4])
    cb.outline.set_visible(False); cb.ax.tick_params(labelsize=7.5, length=0); cb.ax.set_xticklabels(["−1", "0", "+2", "+4"])
    cax.set_title("Median minutes late", fontsize=7.8 * FS, fontweight=500, loc="left", pad=4)
    km = 1 / (111.32 * math.cos(math.radians(40.35))); x1, y0 = g.lon.max() + 0.008, g.lat.max() - 0.002
    ax.plot([x1 - km, x1], [y0, y0], color=INK, lw=1.2, zorder=7); ax.text(x1 - km / 2, y0 + 0.0011, "1 km", ha="center", fontsize=7.5 * FS, color=INK)
    if not POSTER: ax.text(g.lon.min() - 0.03, g.lat.min() - 0.005, "Grey lines: Loop routes. Dot size: number of departures.", fontsize=7.5 * FS, color=MUTE)
    _save(fig, "fig2_map.png")


def run():
    S = json.load(open(OUT / "summary.json")); T = json.load(open(OUT / "timetable.json"))
    with plt.rc_context(RC):
        scorecard(S); hours(S); daily(S); skips(S); timetable(T); timetable_poster(T); retime_grid(T); loop_map()
    print(f"  report figures written to {OUTDIR}")


if __name__ == "__main__":
    run()
