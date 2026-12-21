Time in the Market vs. Timing the Market: Visualizing Cash Drag and Volatility Over Seventeen Years

Author: Joshua Rojas

Date: December 2026

1. Question and Data

Many retail investors enter the stock market hoping to outperform average returns by buying the dip. The core idea is intuitive: hold cash during calm, expensive markets and wait for a major crash to buy shares at a steep discount. I wanted to test whether this strategy actually works when guided by an objective, quantitative measure of Wall Street fear rather than emotion. Specifically, if an investor hoards biweekly contributions in an interest bearing cash reserve and deploys capital aggressively only when the CBOE Volatility Index (VIX) spikes, do they meaningfully beat a disciplined investor who blindly buys the S&P 500 every two weeks regardless of market conditions?

To investigate this question empirically, I combined two public domain datasets sourced from Kaggle: daily historical closing prices for the S&P 500 Index and daily historical closing values for the CBOE Volatility Index. Both raw files contain over seven thousand daily trading records. Using a reproducible Python script (prepare_data.py), I standardized column headers, parsed calendar dates, removed missing entries, and performed an inner join on the trading date. I then filtered the merged dataset to cover a seventeen year window from January 2, 2004 through November 4, 2020. This span captures two historic market crashes, the 2008 Global Financial Crisis and the March 2020 pandemic selloff, separated by the longest low volatility bull market in modern history.

On the daily series, I simulated two portfolios that begin with identical starting capital of $10,000 invested in the S&P 500 and receive identical $250 contributions every ten trading days to mirror a biweekly paycheck schedule:

Blind DCA (Time in the Market): Immediately purchases $250 worth of the S&P 500 every ten trading days without ever checking the VIX.

Panic Buyer (Timing the Market): Deposits every $250 biweekly contribution into a cash reserve earning a 4% annual percentage yield accrued daily. The Panic Buyer deploys that cash into the S&P 500 only during elevated fear regimes: 10% of available cash when the VIX reaches 25, 50% when the VIX reaches 35, and 100% when the VIX reaches 45.

Because animating more than four thousand daily rows introduces high frequency visual noise and creates an overly long playback experience, I sampled the simulated daily results every ten trading days to align directly with the biweekly contribution rhythm. This produced a clean, reproducible dataset (merged_portfolios.csv) containing roughly five hundred biweekly frames.

2. The Insight

From January 2, 2004 to November 4, 2020, the Blind DCA portfolio grows to $268,033.03 while the VIX guided Panic Buyer finishes at $264,536.82, leaving a narrow terminal wealth gap of just $3,496.21 or 1.30%. Although the Panic Buyer sharply compresses the wealth gap during extreme volatility events like October 2008 and March 2020, the relentless cash drag of holding uninvested capital during quiet bull markets neutralizes their crash timing advantage, proving that disciplined market timing merely ties an automated biweekly schedule.

3. Static vs. Animated

To give the static medium a genuine best effort, I designed two complementary Altair visualizations in the static charts Jupyter notebook (static_charts.ipynb). Attempt 1 presents a synchronized seventeen year dual panel overview. The top panel layers crimson vertical bands marking every VIX reading of 30 or higher behind the S&P 500 price curve, with direct text annotations for the 2008 Global Financial Crisis and the 2020 pandemic crash. The bottom panel plots both portfolio trajectories together with a shaded area highlighting the dollar gap between them. Attempt 2 addresses the vertical scale compression of a multi decade chart by faceting the two major crashes into independent small multiples that isolate how the wealth gap (DCA_Value minus Panic_Value) shrinks during periods of market panic.

The static charts excel at macro level lookup and direct cross era comparison. In Attempt 1, a reader can verify the seventeen year terminal convergence in two seconds without scrubbing a timeline or waiting for playback. In Attempt 2, a viewer can immediately compare the exact dollar compression of the 2008 crisis right next to the 2020 pandemic crash. For quickly reading exact start and end values, static small multiples are hard to beat.

However, even with small multiples, static charts suffer from hindsight bias. Because the viewer already sees the multi year recovery sitting directly to the right of every crash, buying the dip looks calm and effortless. Furthermore, because the vertical axis of a seventeen year chart must accommodate $268,033.03 at the end of 2020, the devastating 54% drawdown of 2008 appears visually tiny, almost like a minor speed bump.

The D3 animation in Observable reveals the temporal mechanism that static charts hide: the psychological rate of change. In the default two year rolling window, the vertical axis dynamically rescales to the local price range. When 2008 or March 2020 enters the viewport, the market drop fills the entire vertical panel, red VIX panic bands sweep across the screen, and amber deployment dots appear along the Panic Buyer curve as their cash reserve floods into the market. Then, as the animation glides into the quiet 2010s bull run, the viewer physically experiences the slow, steady patience required as Blind DCA quietly rebuilds its lead frame after frame. That rhythm of long stretches of boring cash drag punctuated by violent, sudden catch up bursts is only truly felt when time drives the visualization.

![Full Timeline Altair Chart](altair/static_full_timeline.png)
![Faceted Crash Multiples](altair/static_crash_multiples.png)
![Observable D3 Animation](observable/gif_or_screenshots/animation_preview.png)

4. Design Decisions

Visual Encodings

Horizontal Axis (Time): Synchronized across both the top market panel and the bottom portfolio panel so any VIX spike on top maps vertically to the exact portfolio reaction below.

Vertical Axes: The top panel pairs the S&P 500 price on the left axis with the VIX level (scaled from 0 to 90) on the right axis. The bottom panel maps dollar portfolio wealth on the left axis. In rolling window modes, both primary vertical axes rescale smoothly using exponential damping so local crashes fill the frame without jarring jumps.

Color Palette: A crisp editorial palette on a white background separates market context from strategy outcomes. Dark slate encodes the S&P 500, crimson is reserved exclusively for VIX fear levels and panic bands, royal blue represents Blind DCA, and amber represents the Panic Buyer.

Difference Area Shading: Using SVG clipPath masks paired with d3.area, the region between the two portfolio lines is shaded blue whenever Blind DCA leads and amber whenever the Panic Buyer leads. This eliminates the need for viewers to mentally subtract two closely overlapping curves.

Object Constancy and Key Function

Every panic zone rectangle and Panic Buyer deployment circle is bound to its D3 data join using the explicit key function d => d.dateStr. Because the rolling window slides forward in time, an index based join would cause marks to jump erratically across unrelated dates. Keying on the unique date string guarantees object constancy: a specific crash date enters smoothly on the right edge, glides steadily leftward across the viewport, and exits cleanly on the left.

Animation Speed, Curves, and Easing

Each biweekly step advances at a steady pace using linear easing (d3.easeLinear). Because time progresses at a constant rate, non linear easing would create an artificial pulsing stutter between frames. To eliminate visual oscillation when points enter and exit the sliding window, all lines use linear segments (d3.curveLinear), sliding paths update directly without index based path morphing, and smooth transitions are applied cleanly to entering and exiting keyed marks.

Viewer Controls and Interactions

Play, Pause, and Scrubber: Implemented using Observable's Scrubber control so viewers can pause mid crash, step backward, or jump straight to 2020 without ever being stuck waiting.

Viewport Scale Dropdown: Allows viewers to switch between a 1 Year Zoom, 2 Year Rolling Window, 3 Year Window, 5 Year Window, and the Full 17 Year Timeline to compare local crash intensity against long term convergence.

Synchronized Hover Crosshair and Tooltip: Moving the cursor over either panel displays a vertical crosshair across both charts along with exact values for the date, VIX reading, S&P 500 drawdown percentage, and both portfolio balances.

5. Limitations

Several modeling and visual limitations should be considered when interpreting these results:

Constant Cash Yield Assumption: The simulation assumes uninvested cash earns a flat 4% annual yield across all seventeen years. In reality, United States Treasury bill yields hovered near 0% from 2009 to 2015 and again in 2020. Applying historical Treasury rates would increase cash drag and cause the Panic Buyer to trail Blind DCA by a wider margin.

Excluded Dividends, Taxes, and Fees: Because the simulation uses the S&P 500 price index rather than the total return index, reinvested dividends are omitted. Including dividends would further favor the fully invested Blind DCA portfolio. Brokerage commissions and capital gains taxes are also excluded.

Biweekly Sampling and Fast Moving Scenes: Stepping every ten trading days smooths out brief intraweek volatility spikes, which can slightly understate single day VIX extremes. Additionally, during rapid crashes like March 2020, multiple deployment dots appear within a few frames; viewers watching at full speed may miss exact dollar shifts unless they pause and inspect the hover tooltip.

Future Work: With additional time, I would incorporate historical three month Treasury bill rates from FRED, add dividend reinvestment, and introduce interactive sliders in Observable so viewers could test custom VIX deployment thresholds live.

6. References

Joe Beach Capital. VIX CBOE Volatility Index Historical Data. Kaggle Public Domain Dataset.

Henry Han. S&P 500 Historical Data. Kaggle Public Domain Dataset.

Mike Bostock. Difference Chart Pattern. Observable D3 Gallery.

Mike Bostock. Scrubber Control Notebook. Observable.

Mike Bostock. Object Constancy in D3.