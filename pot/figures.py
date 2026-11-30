"""Step 5. Every figure in the poster and report, drawn from results/ only."""
from __future__ import annotations
import json, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from .common import FIG, OUT

DARK, AMBER, PAPER, TEAL, RED, INK, MUTE, GREY = "#102A30", "#F2B134", "#FFFFFF", "#5C8F94", "#C8443F", "#1C2A2E", "#5E6E72", "#C9CED0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "xtick.labelsize": 12, "ytick.labelsize": 12, "legend.fontsize": 11, "axes.edgecolor": MUTE, "axes.labelcolor": INK, "xtick.color": INK,
                     "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 200})


def _save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True); fig.savefig(FIG / name, bbox_inches="tight", facecolor="white", dpi=300); plt.close(fig)


def scorecard(S):
    """The two Loop routes: share leaving early, on time and over 5 minutes late, with the 95% interval of the on-time share."""
    rows = [("Loop Express", S["loop_route"]["TPLEXP"]), ("Loop Local", S["loop_route"]["TPL"])]
    fig, ax = plt.subplots(figsize=(7.4, 2.6))
    for i, (name, r) in enumerate(rows):
        e, o, l = r["early"], r["on_time"], r["late5"]
        ax.barh(i, e, color="#7FA7C9", height=0.58); ax.barh(i, o, left=e, color=DARK if o >= 80 else RED, height=0.58); ax.barh(i, l, left=e + o, color=GREY, height=0.58)
        ax.text(e + o / 2, i, f"{o:.0f}% on time", ha="center", va="center", color="white", fontsize=13, fontweight="bold")
        if e >= 3: ax.text(e / 2, i, f"{e:.0f}%", ha="center", va="center", color=INK, fontsize=11)
        ax.text(e + o + l / 2, i, f"{l:.0f}%", ha="center", va="center", color=INK, fontsize=11)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([n for n, _ in rows], fontsize=13); ax.set_xlim(0, 100); ax.set_xlabel("Share of departures (%)")
    ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=l) for l, c in (("Left over 1 min early", "#7FA7C9"), ("On time (red: under 80%)", RED), ("Over 5 min late", GREY))],
              frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.45, 1.0), fontsize=10.5)
    _save(fig, "fig1_scorecard.png")


def hours(S):
    """Loop Local only: every departure as a dot by scheduled hour, the hourly median and 90th percentile, and a 95% band
    for the 90th percentile from resampling whole days (each hour holds only 3 to 5 trips a day on one bus)."""
    v = pd.read_csv(OUT / "loop_visits.csv", dtype={"route": str}); v = v[v.route == "TPL"].copy()
    v["hour"] = v.sched_s // 3600; v = v[v.groupby("hour").delay.transform("size") >= 30]
    hrs = sorted(v.hour.unique()); rng = np.random.default_rng(0)
    med = v.groupby("hour").delay.median(); p90 = v.groupby("hour").delay.quantile(0.9); lo, hi = [], []
    for h in hrs:
        days = [g.delay.values for _, g in v[v.hour == h].groupby("date")]
        b = [np.quantile(np.concatenate([days[i] for i in rng.integers(0, len(days), len(days))]), 0.9) for _ in range(300)]
        lo.append(np.percentile(b, 2.5)); hi.append(np.percentile(b, 97.5))
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = v.hour + rng.uniform(-0.32, 0.32, len(v))
    ax.scatter(x, v.delay.clip(-3, 20), s=3, color="#9AA5A8", alpha=0.25, lw=0, zorder=1, label="One departure")
    xs = np.array(hrs)
    ax.fill_between(xs, lo, hi, color=RED, alpha=0.15, lw=0, zorder=2, label="95% range of the 90th pct (resampling days)")
    ax.plot(xs, p90[hrs], color=RED, lw=1.6, ls="--", marker="o", ms=3, zorder=3, label="90th percentile")
    ax.plot(xs, med[hrs], color=DARK, lw=2.2, marker="o", ms=3, zorder=4, label="Median")
    ax.axhline(5, color=AMBER, lw=1.2, ls=":"); ax.text(hrs[-1] + 0.45, 5.3, "5 min = late", color="#8A6200", fontsize=10.5, ha="right")
    ax.set_xticks([h for h in hrs if h % 2 == 0]); ax.set_xticklabels([f"{h}:00" for h in hrs if h % 2 == 0], fontsize=11)
    ax.set_ylim(-3, 20); ax.set_xlabel("Scheduled hour"); ax.set_ylabel("Minutes behind timetable")
    ax.legend(frameon=False, fontsize=9.5, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.25))
    _save(fig, "fig3_hours.png")


def daily(S):
    l = pd.DataFrame(S["loop_day"]); l = l[l.n >= 50]
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.axvspan(pd.Timestamp("2026-10-17"), pd.Timestamp("2026-10-25"), color=GREY, alpha=0.35, lw=0)
    ax.text(pd.Timestamp("2026-10-17 12:00"), 52, "fall recess", fontsize=11, color=MUTE)
    ax.plot(pd.to_datetime(l.date), l.on_time, color=RED, marker="o", ms=3, lw=1.5, label="Loop, both routes")
    ax.axhline(80, color=AMBER, ls="--", lw=1.2); ax.set_ylim(50, 100); ax.set_ylabel("On time (%)")
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %-d")); ax.legend(frameon=False, fontsize=11, loc="lower left")
    _save(fig, "fig4_daily.png")


def skips(S):
    """Skip rate (skipped / scheduled visits) by stop and by scheduled hour, from the Loop tables."""
    from .summarize import SENIOR as senior
    v = pd.read_csv(OUT / "loop_visits.csv"); k = pd.read_csv(OUT / "loop_skips.csv"); v["hour"] = v.sched_s // 3600
    st = pd.concat([v.groupby("stop").size().rename("s"), k.groupby("stop").size().rename("k")], axis=1).fillna(0)
    st["rate"] = st.k / (st.s + st.k) * 100; st = st[st.s + st.k >= 100].sort_values("rate").tail(8)
    hr = pd.concat([v.groupby("hour").size().rename("s"), k.groupby("hour").size().rename("k")], axis=1).fillna(0)
    hr = hr[hr.s + hr.k >= 100]; hr["rate"] = hr.k / (hr.s + hr.k) * 100
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.2), gridspec_kw=dict(width_ratios=[1.35, 1]))
    a1.barh(st.index, st.rate, color=[RED if any(x in n for x in senior) else GREY for n in st.index])
    for i, (r, n) in enumerate(zip(st.rate, st.k)): a1.text(r + 0.4, i, f"{r:.0f}%  ({int(n)})", va="center", fontsize=11)
    a1.set_xlabel("Share of scheduled visits skipped (%)"); a1.tick_params(axis="y", labelsize=11); a1.set_xlim(0, st.rate.max() * 1.3)
    a2.bar(hr.index, hr.rate, color=TEAL); a2.set_xlabel("Scheduled hour"); a2.set_ylabel("Skipped (%)")
    a2.set_xticks([7, 11, 15, 19]); a2.set_xticklabels(["7am", "11am", "3pm", "7pm"], fontsize=11)
    fig.tight_layout(); _save(fig, "fig5_skips.png")


def timetable(T):
    """Test-week on-time share on the two Loop routes: today's timetable, early buses waiting, and the re-timed schedule with waiting."""
    R = pd.read_csv(OUT / "timetable_test.csv", dtype={"route": str})
    val = lambda r, k, c="on_time": R[(R.route == r) & (R.timetable == k)][c].iloc[0]
    series = [("Today's timetable", GREY, "today"), ("Early buses wait", TEAL, "today + hold"), ("Re-timed + early buses wait", DARK, "re-timed + hold")]
    fig, ax = plt.subplots(figsize=(8, 3.4)); x = np.arange(2); w = 0.25
    for i, (l, c, k) in enumerate(series):
        v = [val(r, k) for r in ("TPL", "TPLEXP")]; ax.bar(x + (i - 1) * w, v, w, color=c, label=l)
        for xx, vv in zip(x + (i - 1) * w, v): ax.text(xx, vv + 1, f"{vv:.0f}", ha="center", fontsize=11, fontweight="bold", color=INK)
    ax.axhline(80, color=RED, ls=":", lw=1.2); ax.text(-0.5, 81.5, "80% benchmark", color=RED, fontsize=10, ha="left")
    ax.set_xticks(x); ax.set_xticklabels(["Loop Local", "Loop Express"], fontsize=13); ax.set_ylim(0, 105); ax.set_ylabel("On time, Nov 1 to 15 (%)")
    ax.legend(frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=10)
    _save(fig, "fig7_timetable.png")


def timetable_poster(T):
    """Poster version of the replay: Loop Local only, one bar per rule, from today's timetable to the full fix."""
    R = pd.read_csv(OUT / "timetable_test.csv", dtype={"route": str})
    val = lambda k, c="on_time": R[(R.route == "TPL") & (R.timetable == k)][c].iloc[0]
    rows = [("Today's timetable", GREY, "today"), ("Early buses wait", TEAL, "today + hold"), ("Re-timed + early buses wait", DARK, "re-timed + hold")]
    fig, ax = plt.subplots(figsize=(8, 3.6)); y = np.arange(len(rows))[::-1]
    for yy, (l, c, k) in zip(y, rows):
        v = val(k); ax.barh(yy, v, color=c, height=0.62)
        ax.text(101, yy, f"{v:.0f}%", va="center", ha="left", fontsize=18, fontweight="bold", color=INK)
        ax.text(1.5, yy, l, va="center", fontsize=14, color="white" if c in (TEAL, DARK) else INK, fontweight="bold")
    ax.axvline(80, color=RED, ls="--", lw=1.6, zorder=0); ax.text(80, len(rows) - 0.42, "80% benchmark", color=RED, fontsize=13, ha="center")
    ax.set_yticks([]); ax.set_xlim(0, 100); ax.set_xlabel("Loop Local departures on time, replay of Nov 1 to 15 (%)", fontsize=13)
    ax.spines["left"].set_visible(False)
    _save(fig, "fig7b_timetable_poster.png")


SHORT = {"Princeton Senior Resource Ctr.": "Senior Resource Ctr.", "Nassau St at Palmer Square (EB)": "Palmer Square (EB)", "Firestone Library on Nassau St.": "Firestone Library",
         "North Harrison St at Spruce Circle": "N Harrison at Spruce Cir.", "Witherspoon St at Green St.": "Witherspoon at Green St.", "Princeton Municipal Bldg": "Municipal Building",
         "Princeton Shopping Center": "Shopping Center", "Princeton Community Village": "Community Village", "Center for Modern Aging Princeton": "Ctr. for Modern Aging",
         "Residences at Herrontown Rd.": "Herrontown Rd.", "Pannell Learning Center (Clay St)": "Pannell Center (Clay St)", "Witherspoon and Green St (West)": "Witherspoon at Green (W)",
         "Avalon Princeton": "Avalon", "YMCA Princeton": "YMCA"}
BANDS = [("am", "Before 9 am"), ("mid", "9 am to 3 pm"), ("pm", "3 to 7 pm"), ("eve", "After 7 pm")]


def retime_table(split):
    """Minutes the re-timed Loop Local schedule adds at each stop, by weekday time of day: re-timed (80th percentile of
    October running times from the first stop) minus the printed time from the first stop. Negative = buses get there early."""
    v = pd.read_csv(OUT / "loop_visits.csv", dtype={"route": str}); v = v[v.route == "TPL"]
    seg = pd.read_csv(OUT / "timetable_segments.csv", dtype={"route": str}); seg = seg[seg.route == "TPL"]
    v["first_sched"] = v.groupby(["date", "trip_id"]).sched_s.transform("min")
    dow = pd.to_datetime(v.date).dt.dayofweek
    v["band"] = pd.cut(v.first_sched / 3600, [0, 9, 15, 19, 30], labels=["am", "mid", "pm", "eve"]).astype(str) + np.where(dow >= 5, "_wkend", "")
    v["el"] = (v.sched_s - v.first_sched) / 60
    fit = v[v.date < split]   # the replay's fitting weeks (timetable.json 'split')
    sch = fit.groupby(["band", "stop_id", "seq"]).agg(stop=("stop", "first"), sched=("el", "median"), n=("el", "size")).reset_index()
    m = sch.merge(seg[["band", "stop_id", "seq", "p80"]], on=["band", "stop_id", "seq"], how="inner")
    m["add"] = m.p80 - m.sched
    m = m[m.band.isin([b for b, _ in BANDS])]
    cols = [b for b, _ in BANDS]
    if m.empty: return pd.DataFrame(columns=cols), pd.DataFrame(columns=cols)
    g = m.pivot_table(index=["seq", "stop"], columns="band", values="add").reindex(columns=cols)
    n = m.pivot_table(index=["seq", "stop"], columns="band", values="n").reindex(columns=cols)
    return g, n


def retime_grid(T):
    """The Loop Local timetable as a grid: stops down, weekday time of day across; each cell = minutes to add (amber/red) or where buses run early (blue)."""
    from matplotlib.colors import TwoSlopeNorm, LinearSegmentedColormap
    g, n = retime_table(T["split"])
    if g.empty: print("  re-timing grid skipped: no Loop Local trips before the split"); return
    g.round(1).to_csv(OUT / "retime_grid.csv")
    cmap = LinearSegmentedColormap.from_list("rt", list(zip([0, 0.3, 0.5, 0.62, 0.8, 1], ["#3E7CA6", "#DCEAF2", "#FFFFFF", "#FBE3B0", "#F2B134", "#C8443F"])))
    fig, ax = plt.subplots(figsize=(6.2, 9.6))
    ax.imshow(g.values, cmap=cmap, norm=TwoSlopeNorm(vmin=-3, vcenter=0, vmax=5), aspect="auto")
    for i in range(g.shape[0]):
        for j in range(g.shape[1]):
            x = g.values[i, j]
            if np.isnan(x): continue
            k = int(np.floor(abs(x) + 0.5)); t = "0" if k == 0 else f"{'+' if x > 0 else '-'}{k}"
            ax.text(j, i, t, ha="center", va="center", fontsize=16, fontweight="bold" if x >= 2 or x <= -1.5 else "normal",
                    color="white" if x >= 4 or x <= -2.5 else INK)
    ax.set_xticks(range(len(BANDS))); ax.set_xticklabels(["Before\n9 am", "9 am to\n3 pm", "3 pm to\n7 pm", "After\n7 pm"], fontsize=14); ax.xaxis.tick_top()
    ax.set_yticks(range(g.shape[0])); ax.set_yticklabels([f"{int(s)}. {SHORT.get(name, name)}" for s, name in g.index], fontsize=14)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks(np.arange(-0.5, len(BANDS)), minor=True); ax.set_yticks(np.arange(-0.5, g.shape[0]), minor=True)
    ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0)
    _save(fig, "fig9_retime_grid.png")


def run():
    S = json.load(open(OUT / "summary.json")); T = json.load(open(OUT / "timetable.json"))
    scorecard(S); hours(S); daily(S); skips(S); timetable(T); timetable_poster(T); retime_grid(T)
    print(f"  figures written to {FIG}")
