# TrendSpider Marketplace Strategies-100 campaign — 2026-11-27

Source of record `code/tspider100_specs/` (specs.json = the store's own condition DSL for all ninety-seven strategies, fetched 2026-11-27; matrix.json = declared triage; cells.json = reviewed registry). Engine `code/tspider_engine.py` over the audited p100 Book; audit `code/_tspider_audit.py` 43/43 PASS; known-answer TA-Lib parity on the decayed tails; pre-flight `code/_tspider_preflight.py`.

## Declared scope
- ninety-seven strategies on the TrendSpider strategy store: **eighty portable** (declared conventions), thirteen NOT PORTABLE (custom TrendSpider indicators whose internals are not published: the CHATS family is part of this, Weinstein, WVF-strat, Breakout&Fakeout, Pullback, MAVP, plus the five paid black boxes), two NO DATA (earnings calendar), two forex/futures NO DATA.
- Declared conventions (engine docstring): RTH session-anchored intraday grid derived from the 5m Alpaca base; entry next open; close-based exits fill at the trigger close; level exits intrabar stop-first with gap fills; close-anchored trailing; sizing 1x equity, no leverage; equities costs 1.2 bps RT (0.1 fee + 0.5 slip per side, eqpack-declared) with the repo 11 bps RT and zero-cost controls measured inside every artifact; crypto books 11 bps RT + funding at real settlements.
- Data: Alpaca SIP daily (2016-01-04..2026-11-25) for 38 equity symbols; Alpaca SIP 5m RTH (2019-01..2026-11-25) for 29 symbols with 15m/30m/60m/65m/120m/240m derived and datachecked (`data/ALPACA_5M_IMPORT.json`, `data/ALPACA_TF_IMPORT.json`); BTCUSDT 1d from the repo klines + funding file.

## Battery (bt.py one — REGLA 1: one cell, one verdict)

| cell | sym | tf | n | net% | PF | OOS PF | OOS net% | thirds | conc% | net w/o top5% | zero-cost net% | repo11 net% | verdict | run_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| -six--nine-ca-nine--four--auto-segmented-anchored-wi | - | 1d | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six--nine-ca-nine--four--standard-william-vix-fix-s | - | 1d | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six--nine-d-eight--zero--six--time-based-anchored-v | - | 60m | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| d-eight-c-three--seven-d-my-golden-strategy | AMD | 240m | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six--eight--six--three-f-six--bullish-fakeout--one- | BKNG | 60m | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six--nine--one--two-fb-btc_ml_slope | BTCUSDT | 60m | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six--nine--five--two--seven-b-eth-btc-cross-trend-a | ETHUSDT | 60m | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six--eight--three--seven--five-b-nflx-and-chats-lon | NFLX | 60m | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six--eight--three--seven--five-d-chats-dip-buy-long | QQQ | 15m | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six-a-eight-d-zero--two--bull-trend-pullback-soxl-t | SOXL | 1d | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six--eight--two-e-one--five--weinstein-stage--two-- | SPOT | 1w | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| -six-a-two-a-one--two--opening-hour-adf-z-long | TSLA | 60m | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| adaptive-ma-volatility-long--six--five--min-strategy | XLE | 65m | - | - | - | - | - | - | - | - | - | - | NOT_PORTABLE | - |
| pre-earnings-momentum-long-daily-strategy | NFLX | 1d | - | - | - | - | - | - | - | - | - | - | NO_DATA | - |
| -six--eight--three--seven--one-f-earnings-run-up-lon | NVDA | 1d | - | - | - | - | - | - | - | - | - | - | NO_DATA | - |
| dual-bollinger-band-forex-long-daily-strategy | EUR | 1d | - | - | - | - | - | - | - | - | - | - | NO_DATA_FOREIGN | - |
| moving-average-forex-long--six--five--min-strategy | EUR | 65m | - | - | - | - | - | - | - | - | - | - | NO_DATA_FOREIGN | - |
| candle-pattern-volume-long--one--five--min-strategy | AAPL | 15m | 291 | 509.32 | 1.41 | 1.34 | 47.63 | 3 green of three | 28.0 | 366.70 | 553.73 | 258.13 | FAIL | 6aff7b71ece2bf50 |
| williams-r-and-macd-long--one--five--min-strategy | AAPL | 15m | 1425 | 233.74 | 1.13 | 1.01 | 1.76 | 3 green of three | 37.4 | 146.36 | 295.85 | -77.05 | FAIL | 24a8820981de955c |
| relative-volume-spike-below-ema-long--one--five--min | AAPL | 15m | 318 | 334.93 | 1.41 | 1.18 | 22.46 | 3 green of three | 37.1 | 210.69 | 347.42 | 148.82 | FAIL | c5fd8fe44ad9c05f |
| ema-crossover-long-daily-strategy | AAPL | 1d | 51 | 738.11 | 2.56 | 1.62 | 26.66 | 3 green of three | 81.5 | 136.91 | 743.24 | 662.13 | FAIL | c819a681a5e0e990 |
| -six-aa-one-ca-daily-stock-pick-vwap-ema-momentum | AAPL | 240m | 241 | 401.76 | 1.61 | 1.34 | 24.16 | 3 green of three | 56.5 | 174.62 | 416.48 | 219.11 | FAIL | b68bab2880fe8009 |
| -six--eight--three--seven--five--two--vwap-scalper-l | AAPL | 30m | 749 | 161.71 | 1.17 | 1.17 | 29.37 | 3 green of three | 25.0 | 121.22 | 190.32 | -37.36 | FAIL | 5d37f8a7e3c0cc42 |
| simple-trailing-stop-long--one--hour-strategy | AAPL | 60m | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | 5e6ab5603e24f469 |
| ripster-cloud-crossover-long--one--five--min-strateg | ADBE | 15m | 1151 | -22.30 | 0.97 | 0.68 | -47.02 | 1 green of three | - | -90.50 | -11.44 | -90.66 | FAIL | 96a9b34143867643 |
| bullish-bollinger-breakout-long--one--hour-strategy | AMD | 60m | 130 | 254.38 | 1.37 | 1.29 | 40.51 | 3 green of three | 102.0 | -5.08 | 257.92 | 154.28 | FAIL | 2347d10b8748aa91 |
| inside-bar-breakout-long--one--hour-strategy | AMZN | 60m | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | d376baaacbd1acbd |
| -six--eight--three--seven--five--zero--turtle-trader | AVGO | 1d | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | 540c2c8ad309c7bb |
| hammer-volume-and-ema-long--one--hour-strategy | BABA | 60m | 26 | -13.56 | 0.52 | 1.03 | 0.12 | 1 green of three | - | -26.03 | -13.30 | -17.66 | FAIL | 79d4e4f6ca97a915 |
| -six--eight--three--seven--two--four---two--zero---f | BTCUSDT | 1d | 3 | 20.65 | 9.81 | 0.00 | 0.00 | 1 green of three | 100.0 | 0.00 | 21.37 | 20.65 | FAIL | 78cac5661e9c039d |
| smoothed-ma-crossover-crypto-long-daily-strategy | BTCUSDT | 1d | 14 | -1.49 | 1.00 | 3.66 | 17.56 | 1 green of three | - | -25.71 | 1.32 | -1.49 | FAIL | 71d24e760d4654a8 |
| -six-adaad-daily-stock-pick-bwet--one-h-macd-tight-t | BWET | 60m | 35 | 46.57 | 1.58 | 0.77 | -3.90 | 2 green of three | 106.8 | -3.19 | 47.19 | 37.26 | FAIL | 57f0471b8d8df2f6 |
| rsi-and-bollinger-bands-long-daily-strategy | CAT | 1d | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | 4df0df0220e120ea |
| hma-sma-crossover-long--three--zero--min-strategy | CMG | 30m | 846 | 387.33 | 1.26 | 1.05 | 8.09 | 3 green of three | 65.9 | 132.19 | 434.16 | 8.42 | FAIL | f8c40a70a047ec58 |
| vortex-indicator-long-daily-strategy | COST | 1d | 95 | 437.19 | 2.80 | 2.30 | 59.92 | 3 green of three | 76.4 | 103.01 | 443.34 | 349.62 | FAIL | d8939cf789ce5ec5 |
| lsma-vwap-crossover-long--five--min-strategy | CRM | 5m | 6260 | -48.07 | 0.96 | 0.93 | -24.87 | 1 green of three | - | -98.42 | 10.08 | -100.00 | FAIL | 2cc89f5c0f19744e |
| -six-ad-six--zero-a-daily-stock-pick-crwv-macd-cross | CRWV | 65m | 21 | 31.50 | 1.34 | 0.31 | -21.67 | 1 green of three | 256.9 | -49.43 | 31.83 | 26.42 | FAIL | 6ba094fd423b1c72 |
| parabolic-sar-long-daily-strategy | CVX | 1d | 123 | 176.25 | 1.58 | 1.36 | 21.38 | 3 green of three | 94.8 | 9.13 | 180.35 | 119.28 | FAIL | c9ee32d521a4aef5 |
| momentum-reversal-long--one--five--min-strategy | DIA | 15m | 3413 | 17.00 | 1.03 | 0.96 | -5.20 | 2 green of three | 176.4 | -12.98 | 76.23 | -99.81 | FAIL | 7de832077f7486d1 |
| candlestick-reversal-long--one--five--min-strategy | DIA | 15m | 7226 | -39.06 | 0.94 | 0.92 | -16.67 | 0 green of three | - | -55.96 | 45.03 | -100.00 | FAIL | 06a8dca6ea9c2a28 |
| mesa-adaptive-long--one--hour-strategy | DIA | 60m | 290 | 68.39 | 1.34 | 1.05 | 2.38 | 3 green of three | 74.3 | 17.55 | 74.35 | -2.38 | FAIL | e7404b261aa842bb |
| multiple-ema-crossover-long--one--five--min-strategy | F | 15m | 1303 | 121.83 | 1.20 | 1.17 | 17.71 | 3 green of three | 40.6 | 72.36 | 158.25 | -80.26 | FAIL | 585a3d42db3f7237 |
| keltner-bounce-long-daily-strategy | FANG | 1d | 85 | 85.44 | 1.21 | 1.20 | 12.58 | 2 green of three | 120.5 | -17.50 | 86.59 | 66.60 | FAIL | 1c064a2a142ab46b |
| bollinger-keltner-squeeze-ttm-long-daily-strategy | GOOG | 120m | 323 | 387.14 | 1.47 | 1.48 | 73.42 | 3 green of three | 74.3 | 99.50 | 406.38 | 165.52 | FAIL | bc95c7656517fdeb |
| -six--eight--three--seven--five-e-donchian-channel-l | GOOG | 30m | 840 | 96.28 | 1.07 | 0.95 | -11.65 | 2 green of three | 56.2 | 42.20 | 116.35 | -65.90 | FAIL | cc5e642073a84b93 |
| rsi-price-divergence-long-short--one--hour-strategy | GOOG | 60m | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | 99a46db518429f2d |
| -six--eight--three--seven--five-c-rvol-reversal-long | HOOD | 15m | 513 | 73.28 | 1.07 | 0.94 | -16.22 | 1 green of three | 116.5 | -12.09 | 79.83 | -37.07 | FAIL | 2ab4570c52fb3e70 |
| obv-positive-trend-long--six--five--min-strategy | JPM | 65m | 656 | 46.85 | 1.11 | 0.95 | -4.84 | 3 green of three | 83.5 | 7.74 | 58.51 | -58.43 | FAIL | 8771152c18ae7698 |
| williams-r-reversal-long-daily-strategy | META | 1d | 82 | 30.21 | 1.09 | 1.31 | 32.01 | 2 green of three | 540.7 | -133.14 | 31.50 | 11.59 | FAIL | 0620df2c4ffbda5e |
| ema-crossover-and-sar-long--six--five--min-strategy | MSFT | 65m | 299 | -7.07 | 0.97 | 0.64 | -21.42 | 2 green of three | - | -40.52 | -3.68 | -47.05 | FAIL | e76b79fb4d44e790 |
| mid-donchian-buy-long--three--zero--min-strategy | NVDA | 30m | 666 | 1499.74 | 1.22 | 1.03 | 10.30 | 3 green of three | 83.2 | 251.65 | 1632.80 | 357.62 | FAIL | ca692ca95d9b7e70 |
| alma-price-above-long--one--hour-strategy | NVDA | 60m | 1008 | 775.47 | 1.13 | 0.97 | -9.78 | 3 green of three | 106.2 | -48.06 | 888.02 | 31.57 | FAIL | f922691257842861 |
| hammer-candlestick-reversal-long--one--hour-strategy | OXY | 60m | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | 402aed6d49494326 |
| -six--eight--three--seven--five--three--macd-bull-cr | PLTR | 60m | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | 097c15221b344af5 |
| vwap-crossover-long--one--five--min-strategy | QQQ | 15m | 759 | 148.91 | 1.31 | 0.93 | -4.70 | 3 green of three | 44.7 | 82.38 | 164.17 | -34.52 | FAIL | 5cc17eefb938a6eb |
| donchian-channel-bounce-long-short-various-strategy | QQQ | 15m | 1356 | 7.23 | 1.01 | 0.96 | -9.55 | 1 green of three | 96.2 | 0.27 | 30.35 | -92.18 | FAIL | b7a59814ca6080f7 |
| -six--eight--four--zero--four-c-golden-cross-trader- | QQQ | 1d | 4 | 290.05 | - | - | 34.00 | 3 green of three | 100.0 | 0.00 | 290.23 | 287.34 | FAIL | db8ec2513d5d0f23 |
| rsi-bullish-crossover-long-daily-strategy | QQQ | 1d | 61 | 140.11 | 1.88 | 2.26 | 41.87 | 3 green of three | 62.3 | 52.80 | 141.87 | 92.07 | FAIL | 0819cb39fa0c55e5 |
| -six--eight--three--seven--two--one--blood-in-the-st | QQQ | 1w | 11 | 372.65 | 9.59 | - | 91.67 | 3 green of three | 87.6 | 46.18 | 373.27 | 363.28 | FAIL | d52aa37e377d79f3 |
| dema-crossover-long--three--zero--min-strategy | QQQ | 30m | 385 | 98.56 | 1.26 | 1.11 | 9.75 | 3 green of three | 58.1 | 41.27 | 107.95 | -3.72 | FAIL | a2fe47504d9a7572 |
| -six--eight--three--seven--five-b-ichimoku-oversold- | QQQ | 30m | 597 | 124.43 | 1.17 | 1.03 | 4.28 | 3 green of three | 49.2 | 63.22 | 140.11 | -35.71 | FAIL | 0db11aab0ba4906f |
| tema-crossover-long--three--zero--min-strategy | QQQ | 30m | 496 | 208.95 | 1.34 | 1.13 | 14.18 | 3 green of three | 43.1 | 118.81 | 227.89 | 21.60 | FAIL | faa6ae6c582a98cc |
| rsi-and-vwap-crossover-long-daily-strategy | QQQ | 60m | 694 | 168.97 | 1.20 | 0.97 | -3.62 | 3 green of three | 37.1 | 106.31 | 192.90 | -32.93 | FAIL | 42ed649e33c11367 |
| squeeze-entry-long--one--hour-strategy | QQQ | 60m | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | e21a9c8a9289e3df |
| sma-and-stochastic-long-daily-strategy | SBUX | 1d | 43 | 22.73 | 1.18 | 0.16 | -26.18 | 2 green of three | 652.6 | -125.61 | 23.37 | 13.19 | FAIL | b9032d5308773bbb |
| macd-crossover-long--one--hour-strategy | SHOP | 60m | 61 | 699.78 | 1.33 | 1.05 | 8.80 | 2 green of three | 191.7 | -642.03 | 705.64 | 627.72 | FAIL | fd8f35bb91bb85a1 |
| -six--eight--three--seven--one-a-orb-long--one--five | SPY | 15m | 4326 | -16.20 | 0.97 | 0.91 | -12.92 | 1 green of three | - | -32.51 | 40.76 | -99.97 | FAIL | 326c148e1e9c4dee |
| -six--eight--three--seven--five-a-sell-in-may-and-go | SPY | 1M | 10 | 266.12 | 14.20 | - | 59.78 | 3 green of three | 85.9 | 37.52 | 266.56 | 259.51 | FAIL | 24f45ecf4501781a |
| -six--nine-e-three--seven-c-daily-stock-pick-buy-the | SPY | 1d | 20 | 144.05 | 5.50 | - | 77.74 | 3 green of three | 66.6 | 48.14 | 144.63 | 135.14 | FAIL | 33d6d919f8b58893 |
| -six--nine-dfe-three--daily-stock-pick-vwap-strategy | SPY | 1d | 95 | 148.17 | 3.36 | 12.58 | 39.95 | 3 green of three | 23.7 | 113.13 | 151.02 | 107.65 | FAIL | 648e95ba077fd969 |
| sma-crossover-short-daily-strategy | SPY | 1d | 4 | -41.32 | 0.08 | 0.00 | -16.90 | 0 green of three | - | 0.00 | -41.28 | -41.88 | FAIL | 4eaf6d693a7af53b |
| sma-crossover-long-daily-strategy | SPY | 1d | 4 | 123.57 | 19.76 | - | 26.30 | 3 green of three | 100.0 | -0.00 | 123.68 | 121.97 | FAIL | e5e273e519e1acbc |
| -six--eight--three--seven--five--five---five---two-- | SPY | 60m | 198 | 132.02 | 1.44 | 1.05 | 2.75 | 3 green of three | 27.9 | 95.21 | 135.55 | 60.41 | FAIL | fc9956366cf664b8 |
| -six--eight--three--seven--five--seven--any-bullish- | SPY | 60m | 187 | 210.31 | 1.69 | 1.33 | 16.84 | 3 green of three | 58.6 | 87.14 | 217.35 | 118.40 | FAIL | aedc6e565fe717ef |
| rvol-and-ema-long--six--five--min-strategy | SPY | 65m | 193 | 115.13 | 1.47 | 1.19 | 8.96 | 3 green of three | 59.3 | 46.89 | 119.84 | 47.51 | FAIL | ba252d5c6903577d |
| bollinger-rsi-reversal-short--three--zero--min-strat | SQ | 30m | 325 | 8.47 | 1.02 | 1.12 | 12.28 | 2 green of three | 833.7 | -62.14 | 12.79 | -40.96 | FAIL | 26404de5e8b5fee1 |
| -two-ef-four--eight--two--daily-stock-pick-tecl-risi | TECL | 65m | 110 | 580.76 | 2.16 | 3.30 | 138.14 | 3 green of three | 54.9 | 261.65 | 589.79 | 460.80 | FAIL | cdc3a68cf971ecb2 |
| -six--nine-e-three--seven-d-daily-stock-pick-tqqq-lo | TQQQ | 1w | 7 | 1856.85 | 42.97 | 6.15 | 27.66 | 3 green of three | 102.4 | -44.24 | 1858.46 | 1833.04 | FAIL | ea1b2c1bdbe6d074 |
| -six-ac-five--two-b-daily-stock-pick-tqqq-baseline-- | TQQQ | 240m | 85 | 123.91 | 1.24 | 0.88 | -11.09 | 2 green of three | 134.2 | -42.34 | 126.20 | 90.87 | FAIL | b27abecfdd037706 |
| -six--eight--three--seven--four-c-macd-cross-long-da | TSLA | 1d | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | 1e19bf54179c96ac |
| -six--nine-dfe-four--daily-stock-pick-tesla-strategy | TSLA | 1d | 109 | 1639.91 | 1.57 | 1.00 | -0.50 | 2 green of three | 152.4 | -859.77 | 1662.79 | 1318.43 | FAIL | 710c8f6d4ca8b650 |
| -six--eight--three--seven--four-d--eight---two--one- | TSLA | 1d | 63 | 2615.00 | 1.59 | 0.76 | -23.96 | 3 green of three | 181.8 | -2138.76 | 2635.55 | 2313.80 | FAIL | d61fced997dd126e |
| ema-crossover-long--three--zero--min-strategy | TSLA | 30m | 379 | 2753.92 | 1.34 | 1.09 | 17.45 | 2 green of three | 138.4 | -1058.20 | 2914.77 | 1440.93 | FAIL | 99034c939e45b2ae |
| sma-pullback-bullish-long--three--zero--min-strategy | TSLA | 30m | 269 | 176.65 | 1.16 | 0.62 | -38.97 | 2 green of three | 122.1 | -39.08 | 194.12 | 64.07 | FAIL | 27c8ff3ff41db1e3 |
| lower-bollinger-breakthrough-short--one--hour-strate | TSLA | 60m | 105 | -14.02 | 0.95 | 0.95 | -4.58 | 1 green of three | - | -71.61 | -13.31 | -36.54 | FAIL | bc88be4020610683 |
| hilbert-transform-reversal-long--six--five--min-stra | TSLA | 65m | 549 | 1527.38 | 1.19 | 0.97 | -6.50 | 3 green of three | 160.8 | -928.05 | 1631.58 | 479.02 | FAIL | d3a61d23c0b8dea9 |
| -six--eight--five--one-c-four--udow--one--five--min- | UDOW | 15m | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | 68b7d202d7df197e |
| -six--nine-dfe-three--daily-stock-pick-liberation-da | VOO | 1w | 20 | 190.16 | 6.73 | - | 59.35 | 3 green of three | 94.7 | 10.07 | 190.85 | 179.58 | FAIL | 01e5a9fb6a64e749 |
| twap-crossover-long--five--min-strategy | XLE | 5m | 4438 | 22.16 | 1.03 | 1.00 | 0.35 | 1 green of three | 173.0 | -16.18 | 108.07 | -99.97 | FAIL | 0406c2a1637742ee |
| -six--eight--three--seven--five--six--supertrend-swi | AAPL | 120m | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | ae6f5dd8d250425a |
| -six-ac-one--seven--six--crash-guard-trend-final | AAPL | 120m | 22 | 621.71 | 5.35 | 2.41 | 25.10 | 3 green of three | 85.6 | 89.51 | 623.60 | 593.02 | FAIL | 6d13ff5edef91396 |
| slow-ma-bollinger-band-long--one--hour-strategy | AMZN | 60m | 233 | 30.13 | 1.10 | 1.27 | 24.00 | 2 green of three | 165.6 | -19.77 | 33.82 | -16.04 | FAIL | c08185639baeee7b |
| -six--eight-bf-four-f-turtle-trader-long-daily-both- | BTCUSDT | 1d | 1 | -8.69 | 0.00 | 0.00 | -22.04 | 2 green of three | - | 0.00 | -8.50 | -8.69 | FAIL | 4628f4157a86aa84 |
| -five-ecff-eight--daily-stock-pick-fix-st--seven-x-t | FIX | 1d | 30 | 743.05 | 2.57 | 2.20 | 131.83 | 3 green of three | 146.9 | -348.63 | 746.08 | 697.22 | FAIL | 44c5ead1279f8ff4 |
| -six--eight--three--seven--one-c-supertrend-scalper- | QQQ | 30m | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 green of three | - | - | 0.00 | 0.00 | FAIL | 99a659faa5d8e55a |
| -six--nine--seven--seven-b-four--orb-trading-strateg | SPY | 5m | 1228 | -18.14 | 0.92 | 1.09 | 6.02 | 1 green of three | - | -28.56 | -6.49 | -91.89 | FAIL | 56e61565be18f938 |
| -six--nine--seven--seven-b-three--orb-trading-strate | SPY | 5m | 1312 | -5.58 | 0.98 | 0.84 | -10.20 | 1 green of three | - | -20.04 | 11.44 | -91.75 | FAIL | 6c0fefba687131bd |

## Notes
- One bt_one report file per (symbol, tf) is overwritten when several cells share symbol+tf (e.g. the SPY 5m ORB pair); the per-cell verdict lives in the run artifact's battery block and in the table above.
- SQ data ends 2025-01-17 (ticker renamed); CRWV starts 2025-03-28 (IPO); BWET starts 2023-05-03 — declared windows, no padding.
- Every artifact carries the zero-cost control, the repo 11 bps RT sensitivity and (crypto cells) real funding at settlements with funding_covers_bars.
