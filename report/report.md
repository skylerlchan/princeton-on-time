---
style: consulting
eyebrow: Report to the Municipality of Princeton · CEE 420 Urban AI · Fall 2026
title: Princeton On Time
subtitle: Loop Local performance over 7 weeks against published times, and the effect of two simple improvements
author: Skyler Chan and Victoria Spradlin, Princeton University
date: December 2026
cover: false
footer: Princeton On Time · Loop Local
---

> [!summary] Summary for the Council
> - **The Loop Local departs 70% of its stops on time, against 87% on the Loop Express.** From September 30 to November 15, 2026, 70.0% of Loop Local departures were on time (from 1 minute early to 5 minutes late). 13% of departures were more than 1 minute early and 17% more than 5 minutes late. The 80% benchmark was chosen for this project. The Municipality has no published target.
> - **Lateness varies by place and time of day.** It is greatest on the stretch from the Post Office to the Municipal Building and from about midday through the afternoon. Rain did not make the Loop later in these 7 autumn weeks.
> - **Two simple improvements raise the Loop Local to 82%.** The changes were replayed on the first 2 weeks of November (72% on time). Having every early bus wait for the published time gives 77% on time. Departures more than 5 minutes late rise to 23% (from 17%) as a result. Adding about 4 minutes in total to the published times of each afternoon trip raises the on-time share to 82%. Both work only to the extent that drivers wait at stops.
> - **Three recommended changes** are given in section 5, with responsible parties and approximate costs.

# 1. No published reliability measure for the Loop

The Loop is free to all riders and is operated under contract by WeDriveU. It was relaunched on April 10, 2026, with a new Express route between the Shopping Center, the center of town and the rail station (Municipality of Princeton). The Loop Local continues as the original, longer route. One vehicle makes 9 trips a day around and through the center of Princeton, serving senior housing and other affordable housing. For many riders it may be the only way to reach shops, medical care and the rail station.

There is no published figure for Loop reliability, so it must be inferred by observing the service. Much information is available. The position of every vehicle is transmitted frequently, and a public summary is posted for each trip.

This project therefore set out to establish three things.

- The degree of lateness, and its variation with route, stop and hour.
- Its dependence on weather, season and published times.
- Other changes, not involving more equipment, that might help, assessed by replay over a suitable test period.

# 2. Public Loop data, logged at 30-second intervals

A process on a cloud server has downloaded and logged these feeds continuously since September 30, 2026, along with weather and rainfall. No information about individual riders is kept. The operator feed also carried driver and equipment IDs. These are excluded from the data that accompany this report, and since November 15 the process removes them before logging.

Exhibit: All data are public, free and continuously logged
| Data | Source | Frequency | Logged |
|---|---|---|---|
| Trips, status at each stop, GPS position | TripShot, each route | 30 seconds | 210,793 |
| Published times | TripShot GTFS | daily file | 47 |
| Weather, weather alerts, service notices | NWS Trenton, TripShot | 5 minutes | 13,144 |
| Rainfall, Stony Brook | USGS gauge 01401000 | 15 minutes | 52,472 |
Source: project logger, September 30 4:04 pm to November 15 9:30 am, 2026, with no gap longer than 5 minutes. The Loop operates Monday to Saturday, and trip records start October 1.

Published times changed during this period, so the GTFS file for each day in question has been used.

Exhibit: Median lateness is greatest at most stops between the Post Office and the Municipal Building
![Loop map](../figures/report/fig2_map.png){width=6.2}
Source: TripShot GTFS, November 2026. Lines show the 2 routes. Dots show every stop with 50 or more departures, colored by median lateness for both routes combined, from light blue (early) to dark navy (late). The 4 latest stops are numbered.

# 3. One method for every departure

All departures are treated equally. A departure more than 5 minutes after the published time is late, and one more than 1 minute before is early. These cut-offs are widely adopted by American bus operators (Kittelson & Associates et al.). Arrivals are not used. A bus arriving early and loitering causes little inconvenience, but many riders would fail to catch an early-departing bus. Most riders also allow for the longest likely delay. The true loss to the public is therefore likely to exceed the mean delay (Furth and Muller).

- **All departures.** The operator's trip summary gives arrival and departure times at each stop served, and a status of Departed, Skipped or Awaiting.
- **Final stop.** Riders can only get off at the last stop of each trip. A departure is almost never logged there, so no departure time is available (3 Loop Express cases are kept). A trip that runs past midnight is assigned to the date it started.
- **Arrivals instead.** Scored on arrival, 65.3% of visits would be on time, because buses that arrive early and wait count as early.
- **Uncertainty.** Each on-time share carries a 95% CI from resampling whole days, because departures on the same day are correlated.

The logged departure times were compared with 2 other public sources.

- **Vehicle GPS.** For 8,525 of 12,750 departures (67%), GPS placed the bus within 40 meters of the stop. 92.4% of these agree with the logged departure time within 1 minute (median difference -0.1 minutes). No usable position was logged near the stop for the rest.
- **Trip status at each stop**, logged as described in section 2. It agrees with the operator's log within 1 minute for 92.3% of 11,759 stops.

These checks show the public sources broadly agree. They all likely derive from the operator's data, so they cannot verify the accuracy of its clock.

# 4. Findings

## 4.1 The Loop Local runs 70% on time, against 87% for the Loop Express

Exhibit: Share of departures early and late
![Scorecard](../figures/report/fig1_scorecard.png){width=6.2}
Source: all departures, September 30 to November 15, 2026.

| Route | Departures | On time | 95% CI | Early | More than 5 min late |
|---|---|---|---|---|---|
| Loop Local | 7,338 | 70.0% | 67.7 to 72.3 | 13.1% | 16.9% |
| Loop Express | 5,412 | 87.2% | 85.4 to 89.0 | 0.7% | 12.0% |
Source: results/summary.json

- **The Loop Local fails in both directions.** Early and late departures are both common (13% and 17%), so both must be addressed to improve on-time performance.
- **The Loop Express rarely departs early.** Most of its misses are more than 5 minutes late, mostly at stops in the center of town.

## 4.2 Stops in the center of town run latest

Exhibit: Latest stops, all days combined
| Route | Stop | Departures | Median | More than 5 min late |
|---|---|---|---|---|
| Loop Local | US Post Office | 337 | +3.0 | 26% |
| Loop Local | Princeton Senior Resource Center | 241 | +2.8 | 20% |
| Loop Local | Avalon Princeton | 325 | +2.8 | 25% |
| Loop Local | North Harrison St at Spruce Circle | 333 | +2.8 | 26% |
| Loop Local | Witherspoon St at Green St. | 328 | +2.7 | 24% |
| Loop Express | Nassau Street at Palmer Sq. (WB) | 647 | +2.6 | 22% |
Source: results/summary.json. Stops with 50 or more departures. Medians in minutes, for each route.

On the Loop Local, most stops from the Post Office to the Municipal Building (via North Harrison St, Witherspoon St and Avalon Princeton) are considerably later than the rest. There will generally be some residual lateness from previous stops or earlier trips. It cannot be quantified, as running times over individual sections have not been studied. Nothing can therefore be said about the relative importance of slow running and the time taken to pick up and set down riders.

## 4.3 Time of day matters, while rain and the calendar do not

Exhibit: Hours with the greatest lateness, Loop Local
![Lateness by hour](../figures/report/fig3_hours.png){width=6}
Source: all 7,338 Loop Local departures, September 30 to November 15, 2026, by published hour. Each bar is the share of departures in that hour more than 5 minutes late. The dashed line is the 17% for all hours.


- **1 to 3 pm.** Departures more than 5 minutes late occur on 33 and 35 of 39 days in those two hours, largely at stops in town. That is 29% and 39% of departures in those hours, against 17% overall.
- **7 am.** Departures more than 5 minutes late occur on 18 of 39 days, 26% of departures in that hour.
- **11 am.** It has the fewest departures (179), and only 1 was more than 5 minutes late.
- **Rain.** Over the 96 hours of rain recorded at Trenton (13 days), buses were more often on time (82.0% against 76.9%). The 95% CI for the difference is +3.3 to +6.8 points, and the gap is +5.4 points when comparing the same times of day. No further analysis has been made. Rainy days may have fewer people to pick up, or faster running. Results may differ in winter, and there was no severe weather in this period.
- **Fall recess.** Little effect (76.4% on time for all trips on both routes, against 77.5% in term).
- **Saturdays.** Worse than weekdays (72.1% against 78.3%).

Exhibit: On-time performance varies widely from day to day, with an upward trend
![Daily on-time share](../figures/report/fig4_daily.png){width=6}
Source: daily share of all Loop departures on time, days with 50 or more departures, both routes

The daily share varies widely (standard deviation 7.6 points) and trends upward by about 1.3 points per week. The total change over the 7 weeks was 9 points, from 65.6% (the first, partial week of 3 service days) to 74.4% (the last complete week), with no clear pattern in between. Given this trend, comparing a trial period only with earlier performance would mislead. The trials proposed in section 5 therefore alternate weeks.

## 4.4 Early buses waiting would improve the Loop Local, and longer published times help only if buses wait

**Method.** Actual trips over a test period were replayed in 3 steps.

1. Start each trip at its actual start time, with actual running times between stops. All trips from November 1 to 15 were held back for this purpose and not used to design any improvement.
2. Apply the change, for example waiting when ahead of the published time, or revised published times based on October running times, or both.
3. Delay the same vehicle's following trips if a trip runs longer, continue to the end of the period, and score every departure as in section 3.

The replay runs departure by departure on both routes and allows 2 effects.

- **Waiting until the published time**, which carries on to later stops in the trip. Every stop on these routes is designated a timepoint, and published times vary considerably between adjacent stops. In practice drivers would likely treat only some stops as timepoints. Restricting waiting to 4 evenly spaced timepoints on each trip gives 75.4% on time, 5.5% early and 19.1% more than 5 minutes late. WeDriveU should confirm which stops drivers treat this way.
- **Delay to the following trip.** If a trip ends later than it actually did, the next trip starts later by the excess over its actual layover. Layovers longer than 3 minutes are assumed to absorb any delay.

Revised published times set each stop on each trip to the chosen percentile of the time taken to reach it from the trip's first stop in October, never earlier than the preceding stop. Trips with abnormal delays were left out. The percentile (50th to 90th) was chosen to give the best overall performance on a further reserved week (October 25 to 31, starting during fall recess), with no penalty for longer trip times. This builds in a bias toward the largest increase. The validation week was chosen before the test period was scored. The replay also includes the time to complete each trip's final segment, which may reduce the layover further.

Exhibit: Effect of waiting and longer published times
![Timetable test](../figures/report/fig7_timetable.png){width=6.4}
Source: results/timetable_test.csv, all departures November 1 to 15, 2026

| Route | Current times | All early buses wait | Longer times and wait | Longer times only | Percentile |
|---|---|---|---|---|---|
| Loop Local | 72.1% | 77.1% | 81.9% | 68.7% | 80th |
| Loop Express | 88.4% | 89.6% | 94.2% | 75.9% | 90th |
Source: results/timetable.json. Over these 2 weeks, the Loop Local was on time at 72.1% of stops, above the 70.0% average for all days. Each change should be compared with the performance just before it.

- **Waiting helps, at a cost.** Early buses waiting would raise Loop Local on-time performance by about 5 points (72.1% to 77.1%, 95% CI from resampling test days +1.7 to +8.2). Departures more than 5 minutes late would rise from 17.1% to 22.9%, because waits carry into later trips. Longer published times would bring this back to 18.1% and raise on-time performance to 81.9% (+9.9 points, 95% CI +6.9 to +13.1). This is consistent with earlier findings that holding to the published schedule works where layover is sufficient (Zhao et al., Cats et al.). Holding by headway suits high-frequency service (Daganzo) and does not apply to a roughly hourly service.
- **Longer times need waiting.** Longer published times alone would cause more early departures and lower on-time performance (68.7% on the Loop Local and 75.9% on the Express).
- **More padding scores better on the Loop Local.** With waiting throughout, setting all times at the 50th, 60th, 70th, 80th and 90th percentiles gives 75.7%, 78.7%, 79.9%, 81.9% and 82.8%. Adding several minutes to every trip is undesirable, so the choice is a judgment for the Municipality and WeDriveU.
- **The added time comes mostly out of layover.** Layover is currently 7 minutes between most consecutive afternoon trips (3 minutes for early morning trips). Scheduled trip times, from first arrival to last departure, range from 74 to 78 minutes by time of day. On weekday afternoons the median trip grows to about 78 minutes at 80th-percentile times, against 75.5 minutes actually taken. About 3 minutes of layover would remain, the minimum allowed in this calculation. Any more would require dropping trips.

The table below shows the increase at each stop by time of day. Most stops change by 1 minute or less. The substantial increases are below.

- **3 to 7 pm.** About 2 minutes up to the Post Office, rising to 4 to 5 minutes over most of the rest of the trip, from the second Shopping Center stop to the YMCA. Total trip time grows to about 78 minutes.
- **9 am to 3 pm.** 3 to 4 minutes from the Post Office to the Municipal Building, with buses catching up later. Total trip time does not grow.
- **Light blue stops** are generally reached early. They need no increase if all early buses wait, and neither do any stops on trips from 7 pm.

Exhibit: Needed increases in published times, mostly 2 to 5 minutes, around midday and from 3 pm
![Re-timing grid](../figures/report/fig9_retime_grid.png){width=5.2}
Source: results/retime_grid.csv, all weekday Loop Local trips by time of day. Each cell is the increase in published time at that stop, rounded to the nearest minute (the 80th percentile time to reach the stop from the first stop, based on October data). Light blue means most buses arrive early, and darker blue means more minutes to add. Few trips (7 to 22 per stop) contribute after 7 pm.

\pagebreak

# 5. Recommended actions

Exhibit: Summary of recommended actions
| No. | Description | Responsibility | Timing | Cost |
|---|---|---|---|---|
| 1 | 12-week trial of early buses waiting at all stops, in alternate weeks | Contract manager, WeDriveU | From March 2027 | About 30 staff hours, no additional equipment |
| 2 | Issue revised published times for the Loop Local, as in section 4.4 | Municipality, WeDriveU | From fall 2027 | About 4 minutes added to most afternoon trips |
| 3 | Publish a weekly performance page | Municipality (owner to be named) | From spring 2027 | Small server (under $30 a month) and 1 staff hour a week, or an outside contractor at about $400 to $700 a month |
Source: findings in sections 4.1 to 4.4, with details below. Staff time and server costs are the authors' estimates.

- **1. Instruct drivers to wait until the published time.** No additional equipment is required. Buses would wait an average of 1.25 minutes per trip, up to 3 minutes. Staff time is about 30 hours in total, with 4 hours to set up, about 2 hours a week to check the summary page and compliance, and 2 hours at the end. Drivers would be briefed at the start of each waiting week. The change is likely subject to the contract and any labor agreement, so it may not start before March 2027. For 12 weeks, March to May 2027, apply it in alternate weeks, equally often and evenly spread. This limits the effect of the recent upward trend, which should otherwise be included in the analysis. Each week, check compliance by counting trips with 1 or more early departures. If changing weekly instructions are hard for drivers to follow, use 2-week blocks. The main test of success is that early departures (13% over the full period and 11% in the 2-week test) fall to about 5% or less in waiting weeks (5.5% expected with only 4 timepoints). 12 weeks is enough to detect that change. Other tests are that the share more than 5 minutes late stays at or below about 23%, and the on-time share improves, though only a gain of 5 points or more can be reliably detected. Stop the trial if trips run into their layovers. Riders on waiting buses would be delayed an average of 1.25 minutes, up to 3.
- **2. Lengthen published times.** On most weekday afternoon trips, add 2 minutes up to about the Post Office and 4 to 5 minutes over most of the rest of the trip. On midday trips, add 3 to 4 minutes through the center of town (section 4.4). The total is about 4 minutes per trip. This reduces the driver's time between trips, so it should be agreed with WeDriveU. Dropping a trip would require public notice of a service change. Like action 1, it is best assessed in alternate weeks, against waiting only. Expect about a 5-point gain (77% to 82%, assuming all early buses wait) without dropping any trips.
- **3. Weekly summary page.** Server cost is minimal (under $30 a month), plus 1 staff hour a week. The authors would provide the code and a sample page. The page would show weekly totals by route and stop only. Each route has only 1 vehicle, so a week's figures could in principle show one driver's punctuality if a single driver worked the whole week. This should be discussed with WeDriveU and the relevant labor authorities. Success means the page continues for 1 academic term.

**A note for WeDriveU.** These comments all relate to the service as a whole, judged against published times. No comment is intended on the performance of any driver or group of drivers.

**Contract and data.** The WeDriveU contract has not been seen, nor is it known whether it sets requirements on punctuality. Results here should be treated with caution as a measure of compliance with its terms. All the information is supplied by the operator and should be checked as described in section 3. All the data come from public sources provided by TripShot, so the Municipality should reach an agreement with TripShot before publishing figures derived from them.

Appendix D shows the proposed weekly page for November 8 to 14.

# 6. Limitations

- **No independent timing.** Departure times were cross-checked only against other public data, all likely based on the operator's information.
- **Operator's records.** A third of departures could not be cross-checked against GPS positions.
- **Riders not counted.** Each trip summary gives a rider count, but what it represents is unclear. The maximum on a typical trip is 6 on the Loop Local and 2 on the Express. A bus several minutes late with no riders matters less than a full one, but both are weighted equally here.
- **Replay, not trial.** The changes were tested only by replaying a past period, assuming road conditions stay the same. The results are very sensitive to how often drivers actually wait. Only a real trial would be conclusive.
- **Unmarked visits.** 79 visits were recorded as neither Departed nor Skipped, and 39 trips had no Departed stops. These are counted separately here.
- **Short period.** Only 7 weeks of data, in mild weather with no snow.

# 7. Considerations

**Stakeholders.** Riders would benefit from a published target. The Municipality would gain a useful measure of overall service. WeDriveU could readily identify stops where the published timetable is too tight.

**Privacy.** The logged data relate only to vehicles. As noted in section 2, 1 operator feed provided driver and equipment IDs throughout the period. These were not used in any calculation and are excluded from the sample data. They do appear in every file logged up to November 15 (the last log) and would be revealed if those raw files were published. Since the evening of November 15 the process has removed them before logging (tested), so all later files are free of this information. A published summary page should be limited to routes and stops. Figures for individual drivers would amount to monitoring individuals and should not be published. Pooling all hours together over 7 weeks is unlikely to reveal differences by shift. A weekly breakdown by hour might, so the weekly page pools all hours.

**Fairness.** Since there are large differences from part to part of the route (section 4.2), an acceptable figure over all routes and stops is compatible with unacceptable conditions over a sizable area. The Loop Local serves all 5 senior housing and senior service stops. The tract with the Senior Resource Center and Elm Court has 37.7% of residents aged 65 or older (90% CI ±6.5 points), against 13.0% (±1.1) for the whole Municipality. Another measure of need is the share of households with no car, 27.7% against 11.9% (±2.8) town-wide, although the tract's 90% CI is as much as ±17.7 points (ACS 2020 to 2024). The tract with Thanet Senior Living and the Center for Modern Aging is similar to the town average (14.1% aged 65 or older and 4.1% without a car). It has not been possible to estimate what share of Loop riders are senior citizens. Reliability targets are therefore needed stop by stop as well as overall.

**Risk of misuse.** The number of riders appears small on the Express, which could be taken as grounds for reducing or discontinuing the service. The rider numbers proved hard to interpret, and the service had operated for only 7 months. The only conclusion these data support is that the published times need revision.

\pagebreak

# Appendix A. Replication

The repository princeton-on-time contains all code, 3 days of data (log files for November 11 to 13, which touch 4 service days), tests, and the results behind every summary. Results for each departure are produced by running the program but are not included. There is usually only 1 vehicle on a route at a time, so they could identify individual drivers. The public repository was therefore created afresh, without the earlier versions that contained them. All code is public at github.com/skylerlchan/princeton-on-time (Skyler Chan, sc8742@princeton.edu). Every calculation in this report comes from the version tagged "final-report".

| Task | Command or file | Output |
|---|---|---|
| Install packages | `pip install -r requirements.txt` (Python 3.12), plus `requirements-optional.txt` for the map and the logger | |
| Run all, sample data | `python run_all.py` | results_sample and figures_sample, in under 1 minute |
| Run all, full data | `POT_DATA=/path/to/data python run_all.py` | every result in this report, in about 7 minutes |
| Run tests | `python -m pytest -q` | checks key rules, including that the replay reproduces the observed days, and the sample run |
| Measure departures, visits, skips, weather | `pot/measure.py` | |
| Summarize and validate | `pot/summarize.py`, `pot/validate.py` | summary.json, validation.json |
| Test timetable changes | `pot/timetable.py` | timetable_test.csv, timetable.json |
| Exhibits and weekly page | `pot/figures.py`, `pot/map.py`, `pot/weekly.py` | Exhibits 1 to 9, weekly.html |
| Log public data | `logger/logger.py` | one file per day per source |
Source: repository README and DATA.md

The authors will retain all public files received (about 2.3 GB), because those received through November 15 include driver and equipment IDs. A copy of all files with these removed, as in the sample data, can be provided on request. The original files should not go to the Municipality, where they could become subject to publication as public records. The authors will remove this information from their own copy once grading is complete (December 2026).

# Appendix B. Use of AI

The project used AI, specifically Claude Code, substantially in every part. This includes finding useful public sources and testing the logger, all programming and running of the analysis, drawing the figures, and the first draft of this report from the team's detailed outline. The team chose the subject, the routes, the on-time definition and the validation and test periods. The team also made every decision on which results to include, including several negative results.

Repeated independent AI reviews of successive drafts found several significant errors, all corrected.

- Matching every day to the final timetable.
- The calculation of arrivals.
- Grouping several non-senior affordable housing stops with senior stops, and comparing them with stops on the Express.
- Padding each stop independently and simulating only 1 route at a time when replaying timetable changes, which double-counted the knock-on effect of delay.
- Mixing trips seen from their first and second stops when deriving revised times.
- Leaving out the running time after the last stop with a logged departure, and mixing trips with different patterns of skipped stops.

The last 2 corrections together lowered the Loop Local waiting result from 79% to 77%.

After these errors were corrected, every quantity was recalculated from the raw data. Tests check the key rules and other properties. One test checks almost every value reported in this document against the results files. Team members checked every exhibit against the files of calculated results.

# Appendix C. Power of the trial

Assuming normal distributions, a trial would detect a difference of about 2.8 times the standard error of the difference of means (5% two-sided significance level, 80% power). This uses the day-to-day standard deviations observed for the Loop Local, 7.6 points for the share on time and 5.9 for the share early. Over 12 alternating weeks (36 operating days each) the detectable differences are about 5 points and 4 points. This assumes all days are independent. Days in the same week are similar, so the true power would be somewhat lower. Over 6 alternating weeks (18 days each) the detectable differences would be about 7 points and 5.5 points. The share on time might show a smaller effect if many drivers do not wait, so early departures are the main comparison.

# Appendix D. Example weekly page

Exhibit: All Loop routes, totals and by stop, per week
![Weekly page](../figures/fig8_weekly_page.png){width=4.6}
Source: results/weekly.html for the week of November 8 to 14, 2026, produced by pot/weekly.py

# References

Cats, Oded, et al. "Holding Control Strategies: A Simulation-Based Evaluation and Guidelines for Implementation." *Transportation Research Record*, no. 2274, 2012.

Daganzo, Carlos F. "A Headway-Based Approach to Eliminate Bus Bunching: Systematic Analysis and Comparisons." *Transportation Research Part B*, vol. 43, no. 10, 2009, pp. 913-921.

Furth, Peter G., and Theo H. J. Muller. "Service Reliability and Hidden Waiting Time: Insights from Automatic Vehicle Location Data." *Transportation Research Record*, no. 1955, 2006.

Kittelson & Associates, et al. *Transit Capacity and Quality of Service Manual*. 3rd ed., TCRP Report 165, Transportation Research Board, 2013.

Municipality of Princeton. "Princeton Celebrates the Re-launch of the Loop Bus." 10 Apr. 2026, www.princetonnj.gov/m/newsflash/home/detail/737.

Municipality of Princeton. "Suzanne Patterson Building." Facilities, princetonnj.gov. Accessed Nov 15, 2026.

National Weather Service. Observations at station KTTN, api.weather.gov, September 30 to November 15, 2026.

TripShot. GTFS files and web pages giving times of vehicles in service, Princeton Loop, princeton.tripshot.com. Accessed Sep 30 to Nov 15, 2026.

U.S. Census Bureau. American Community Survey 2020-2024 5-Year Estimates, tables B01001 and B08201, via Census Reporter, api.censusreporter.org. Accessed Nov 15, 2026.

U.S. Geological Survey. Site 01401000, Stony Brook at Princeton, NJ, waterdata.usgs.gov. Accessed Sep 30 to Nov 15, 2026.

Zhao, Jiamin, Maged Dessouky, and Satish Bukkapatnam. "Optimal Slack Time for Schedule-Based Transit Operations." *Transportation Science*, vol. 40, no. 4, 2006, pp. 529-539.
