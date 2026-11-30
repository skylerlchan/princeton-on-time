# Princeton On Time

Fixing the Loop Local. This repository logs Princeton's free Loop bus every 30 seconds from public feeds, scores each
departure against the timetable in force that day, and replays timetable fixes on held-out weeks before anyone is asked to
adopt them. The logger also collects other Princeton feeds (campus buses, NJ Transit, trains); the report covers the Loop only.

CEE 420 Urban AI, Princeton University, Fall 2026. Skyler Chan and Victoria Spradlin.
Repository: https://github.com/skylerlchan/princeton-on-time
Report to the Municipality of Princeton: [report/Princeton On Time - Final Report.pdf](report/Princeton%20On%20Time%20-%20Final%20Report.pdf).
Poster (40 x 30 in): [poster/Princeton On Time - poster v4.pdf](poster/Princeton%20On%20Time%20-%20poster%20v4.pdf). Every field: [DATA.md](DATA.md).
Sample weekly reliability page: [results/weekly.html](results/weekly.html).

## Findings, Sep 30 to Nov 15, 2026

- The Loop Local left 70.0% of stops on time (1 min early to 5 min late): 13% left early, 17% over 5 min late. The Loop Express: 87.2%.
- Lateness peaks from 1 to 3 pm, mainly around downtown: 29% and 39% of Loop Local departures in those hours are over 5 min late, against 17% overall.
- Replayed on held-out weeks, having early Loop Local buses wait on every trip lifts it from 72% to 77%, and to 82% with a
  re-timed schedule.

## Run it

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt                 # core; add requirements-optional.txt for the map and the logger
python run_all.py                               # (or: make sample) three-day sample, about 1 minute, into results_sample/ and figures_sample/
python -m pytest -q                             # 13 tests, about 1 to 2 minutes (one runs the whole pipeline on the sample)
POT_DATA=/path/to/princeton-on-time-data python run_all.py   # full log (GitHub Release below) behind the report, about 6 to 8 minutes, into results/ and figures/
```

Check the sample run: `results_sample/summary.json` should show TigerTransit `n` 6,895 at 88.1% on time and the Loop Local
576 departures at 73.6% with 66 skipped visits (the test suite asserts these). Every headline number in the report is checked
against `results/*.json` by `tests/test_report_numbers.py`.

The poster needs Node.js 18 or later (built with Node 22) and `npm install` in `poster/` (pptxgenjs 4.0.1, pinned in the lockfile).

| Variable | Default | Meaning |
|---|---|---|
| `POT_DATA` | `data/sample` | folder of raw feed logs and `gtfs/` snapshots |
| `POT_OUT` | `results/` (`results_sample/` for the sample) | where tables and JSON go |
| `POT_FIG` | `figures/` (`figures_sample/` for the sample) | where charts go |
| `POT_SPLIT` | `2026-11-01` | first test day for the timetable replay |
| `POT_SINCE` | none | read only log files from this date on, e.g. the last 5 weeks for the weekly page |
| `POT_BASEMAP` | none | optional GeoPackage with `roads` and `boundary` layers for the map (we built ours from the Municipality of Princeton's open GIS data; without it the map draws routes and stops only) |

On the three-day sample the split falls back to the middle day, so replay numbers there are a smoke test only,
and they go to separate folders so they never overwrite the full-data run in `results/` and `figures/` (log: `results/run_all_full.log`).

## Rebuilding the report and poster

- **Report:** `report/report.md` is the text. `python report/build_gdoc.py` writes the HTML pasted into the Google Doc,
  `report/style_gdoc.py` applies its typography through the Google Docs API, and the PDF is the Doc's PDF export.
- **Poster:** `python poster/aspect.py && (cd poster && npm install) && node poster/poster.js` writes the .pptx; the PDF is
  its Google Slides export. Google's export sets the page breaks and compresses images to about 150 to 190 dpi.
- The submitted version is the commit tagged `final-report`. `results/MANIFEST.sha256` lists SHA-256 hashes of the committed
  full-data outputs; after a full rerun, `cd results && shasum -a 256 -c MANIFEST.sha256` checks they match.

## What each step does

| Step | Module | Writes |
|---|---|---|
| 1 measure | `pot/measure.py` | `tt_arrivals.csv` (TigerTransit departures), `tt_dropped.json`, `loop_visits.csv`, `loop_skips.csv`, `loop_trips.csv`, `rail.csv`, `njt_bus.csv`, `weather.csv`, `coverage.json` |
| 2 summarize | `pot/summarize.py` | `summary.json` (every number in the report), `tt_stops.csv` |
| 2b validate | `pot/validate.py` | `validation.json`: two records of the same Loop stop, how often they agree |
| 4 timetable | `pot/timetable.py` | `timetable_test.csv`, `timetable_segments.csv` (proposed minutes from the first stop), `timetable.json` |
| 5 figures | `pot/figures.py` | `figures/fig1` to `fig9` (fig7b: poster), `retime_grid.csv` (re-timing minutes by stop and time of day) |
| 6 map | `pot/map.py` | `figures/fig2_map.png` (needs geopandas) |
| 7 weekly page | `pot/weekly.py` | `weekly.html`: last 7 days by route and stop, skipped stops |
| poster | `poster/poster.js` | `python poster/aspect.py && (cd poster && npm install) && node poster/poster.js`; the PDF is the Google Slides export of that file |

Per-departure tables (`tt_arrivals.csv`, `loop_*.csv`) are written by the run but not
committed: each Loop route runs one bus, so departure times by route can reveal a driver's shift.

## Definitions

- **Lateness** = actual departure minus timetable departure, minutes. **On time** = between 1 minute early and 5 minutes late.
- **TigerTransit departure**: a stop visit is the run of GPS fixes in which a bus names that stop as its next stop; departure is
  the last fix within 40 m, or the moment it names the following stop. Repeat visits to a stop on one trip are matched in order.
- **Loop departure**: the time the operator's device logged (TripShot ride records). **Skipped** is the operator's own state.
- **Trains and NJ Transit buses**: the last countdown or prediction before departure. Trains cannot leave early, so negative
  estimates count as on time. NJ Transit predictions with no live bus behind them are dropped.
- A trip's last stop is drop-off only and is not scored.
- Each service day is scored against the GTFS snapshot published that day. TigerTransit departures more than 5 min early or
  60 min late are treated as a different trip and dropped (385 matches, under 0.5%); counts by reason are in `results/tt_dropped.json`.
- 95% intervals resample whole service days (1,000 draws). The replay is fitted on Sep 30 to Oct 31 and scored only on
  the held-out Nov 1 to 15.

## Handover runbook (one page for town staff)

| Item | Plan |
|---|---|
| Owner | Proposed: the municipal transit contract manager, with Municipal IT as backup. To be agreed by the town; nothing here assumes it |
| Who runs it until then | The student team, on its own cloud account, through June 30, 2027. Contacts: Skyler Chan (sc8742@princeton.edu) and Victoria Spradlin; backup: the CEE 420 course staff |
| Skills needed | Basic Linux and Python. Without them, hire a contractor for the weekly run and upkeep: about 5 hours a month, roughly $400 to $700 a month at local IT rates |
| Moving it over | Municipal IT creates a small Linux server (any provider, 2 GB RAM). The team copies the code, the timetable snapshots (`gtfs/`, about 50 MB) and scrubbed feed files, then hands over the server login. The town holds all keys; the logger needs none |
| Monthly cost | Server under $30; storage about 18 GB a year, gzipped (a few dollars) |
| Weekly task (about 1 hour) | `POT_OUT=weekly POT_SINCE=$(date -d '6 weeks ago' +%F) POT_DATA=logger/data python run_all.py --weekly` (a few minutes; writes to `weekly/` by default, never touching the report's `results/`; needs at least 6 weeks of logs, or the comparison column shows n/a). Then follow the checklist below and post `weekly/weekly.html`. Once the University agrees to TigerTransit figures, add `POT_UNIVERSITY_AGREED=1` |
| When a feed breaks | A cron check emails within an hour (step 3), for the GPS, Loop and arrival-prediction feeds, during service hours only. TripShot page changes are the likeliest cause. Keep the other feeds running and contact the team; affected weeks show as partial on the page. The Loop figures come from TripShot's public live pages, which are undocumented: if TripShot changes them, Loop figures stop until the code is updated or a direct feed is agreed |
| Before publishing | Agree the page with WeDriveU and a labour review: each Loop route runs one bus, so even a weekly route total can describe one driver's week. TigerTransit figures stay off the page until the University agrees (`POT_UNIVERSITY_AGREED=1`). Confirm the town website can host a plain HTML page |
| Data terms | Feeds belong to TripShot and NJ Transit; seek a data agreement with TripShot, ideally a direct feed, before republishing |
| Sunset | If nobody owns it by June 30, 2027, the team stops the logger and deletes its raw files |

### Setting it up, in order

1. **Install.** On the server: `git clone` the repository, then
   `python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-optional.txt`.
2. **Run the logger as a service** (replace `USER`), then `sudo systemctl enable --now on-time`:

```ini
# /etc/systemd/system/on-time.service
[Unit]
Description=Princeton On Time logger
After=network-online.target

[Service]
User=USER
WorkingDirectory=/home/USER/princeton-on-time
ExecStart=/home/USER/princeton-on-time/.venv/bin/python logger/logger.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

   The logger writes one file per feed per day to `logger/data/` and saves each day's timetable as
   `logger/data/gtfs/gtfs_YYYY-MM-DD.zip`; the analysis needs those snapshots, so never delete them.
3. **Add the cron jobs** (`crontab -e` as the logger's user). Email needs a mail agent on the server (for example `msmtp`
   configured with a town mailbox); without one, the alerts go nowhere.

```cron
CRON_TZ=America/New_York   # run times below are Eastern; feed file names are UTC dates, which the checks handle
MAILTO=transit-staff@example.org   # placeholder: replace with a real town mailbox
# 02:30 daily: gzip feed files older than two days (never the gtfs/ snapshots)
30 2 * * * find /home/USER/princeton-on-time/logger/data -maxdepth 1 -name '*.jsonl' -mtime +2 -exec gzip {} \;
# daily 07:00: email if the disk is over 80% full
0 7 * * * df --output=pcent / | tail -1 | tr -dc 0-9 | awk '$1 > 80 {print "Princeton On Time: disk " $1 "% full"}'
# hourly 8 am to 10 pm: email if a feed file has not grown in the last hour. Files are named by UTC date, so the check accepts
# today's or yesterday's UTC file (the name changes at 7 or 8 pm Eastern). The Loop feed is skipped on Sundays (no service).
0 8-22 * * * cd /home/USER/princeton-on-time/logger/data && for f in vp loop tu; do [ "$f" = loop ] && [ "$(date +\%u)" = 7 ] && continue; test -n "$(find . -maxdepth 1 \( -name "${f}_$(date -u +\%F).jsonl" -o -name "${f}_$(date -u -d yesterday +\%F).jsonl" \) -mmin -60)" || echo "Princeton On Time: $f feed stalled"; done
# during University breaks TigerTransit runs less; expect occasional alerts then, or comment out "vp tu" for the break
```

4. **Each week**, run the weekly task in the table above, then check before posting:
   - every route row is present (routes under 50 departures are dropped by design; a missing Loop route means a feed problem);
   - no partial day is flagged, or if one is, add a note or hold the page for a week;
   - the "Data through" date is the last service day.
   Hold the page if a feed was down for more than a day of the week.
5. **Is it working?** Each morning the newest files in `logger/data/` should have grown overnight, `logger/data/errors.log`
   should not be growing fast, and no alert email should have arrived. **Restoring:** on a new server, repeat steps 1 to 3, copy
   back `logger/data/gtfs/` and any gzipped feed files from the off-server copy, and start the service; gaps show as partial days.
6. **Housekeeping.** Copy `logger/data/gtfs/` and the gzipped feed files off the server monthly (to the town's file share or
   cloud storage; the timetable snapshots cannot be re-downloaded), apply OS updates monthly (Municipal IT), and
   watch disk space (about 18 GB a year).

## Data and privacy

The full raw log, Sep 30 to Nov 27, 2026 (481 MB, every feed), is published as a GitHub Release:
https://github.com/skylerlchan/princeton-on-time/releases/tag/data-2026-11-27. Driver, device, shift and account
identifiers are removed from every record (the same fields `_scrub` in `logger/logger.py` drops). It keeps bus numbers, which
are painted on each bus. `data/sample/` holds Nov 11 to 13 in the same form, so the package runs without the download.

Per-departure result tables (`tt_arrivals.csv`, `loop_*.csv`) are not committed; the full run rebuilds them. The logger has
dropped the identifiers before saving since Nov 15 (tested in `tests/test_logger.py`).

## Limits

No field timing (departures are checked against other public records only); trains and NJ Transit buses are operator estimates; the timetable fixes are a replay that depends on
driver compliance, not a trial. See section 6 of the report.

## AI note

Code, analysis and drafts were written with Claude Code (Anthropic). The team chose the questions, rules and splits. Appendix B
of the report lists the errors independent reviews found and how each was fixed.

## Licence and contact

Code under the MIT licence (`LICENSE`). Feed data belong to TripShot, NJ Transit, Amtrak, NWS and USGS under their own terms.
Questions: Skyler Chan (sc8742@princeton.edu) and Victoria Spradlin, Princeton University.
