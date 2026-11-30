"""Every headline number in the report must match the committed full-data results (catches stale text after a rerun)."""
import json, pathlib, pytest

R = pathlib.Path(__file__).parents[1]
pytestmark = pytest.mark.skipif(not (R / "results" / "summary.json").exists(), reason="full results not present")


def test_report_numbers_match_results():
    S = json.load(open(R / "results/summary.json")); T = json.load(open(R / "results/timetable.json"))
    V = json.load(open(R / "results/validation.json"))
    txt = (R / "report/report.md").read_text()
    sk, tt, lpl, lpe, nec = S["loop_skips"], S["services"]["TigerTransit"], S["loop_route"]["TPL"], S["loop_route"]["TPLEXP"], S["nec"]
    tpl = T["per_route"]["TPL"]
    want = [f"{lpl['on_time']}%", f"{lpe['on_time']}%", f"{lpl['n']:,}", f"{lpe['n']:,}", f"{lpl['early']}%", f"{lpl['late5']}%",
            f"{S['arrival_based']['Loop']['on_time']}%",
            f"{S['weather']['loop_on_time_rain']}%", f"{tpl['today']}%", f"{tpl['today + hold']}%",
            f"{tpl['re-timed + hold']}%", f"{V['gps_vs_logged']['within_1min_share']}%", f"{V['state_page_vs_logged']['within_1min_share']}%"]
    # by-hour chart (section 4.3): share of Loop Local departures more than 5 minutes late at 7 am, 1 pm, 2 pm
    # needs the per-departure table, which run_all.py rebuilds from the full data (not in git)
    if (R / "results/loop_visits.csv").exists():
        import pandas as pd
        v = pd.read_csv(R / "results/loop_visits.csv", dtype={"route": str}); v = v[v.route == "TPL"]
        late = v.groupby(v.sched_s // 3600).delay.apply(lambda d: round((d > 5).mean() * 100))
        want += [f"{late[13]}% and {late[14]}% of departures", f"{late[7]}% of departures in that hour"]
    missing = [w for w in want if w not in txt]
    assert not missing, f"report.md lacks current values: {missing}"



def test_timetable_table_matches_results():
    """Every row of the report's replay table (section 4.6) matches results/timetable.json."""
    T = json.load(open(R / "results/timetable.json"))["per_route"]; txt = (R / "report/report.md").read_text()
    name = {"TPL": "Loop Local", "TPLEXP": "Loop Express"}
    for r, v in T.items():
        if r not in name: continue   # the report covers the Loop only
        row = (f"| {name[r]} | {v['today']}% | {v['today + hold']}% | "
               f"{v['re-timed + hold']}% | {v['re-timed, no hold']}% |")
        assert row in txt, f"stale replay row for route {r}: expected {row}"
