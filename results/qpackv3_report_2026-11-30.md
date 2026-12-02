# QUANTPACK v3 — real-data backtest (one hundred strategies)

- pack: `code/quantpack_v3/` (byte-identical copy from `Downloads/quantpack_v3-claude stategies/`)
- adapter: `qpackv3` in `code/vrun.py`; engine `code/qpackv3_engine.py`
- verification: `code/quantpack_v3/selftest.py --quick` all checks PASS on SYNTHETIC data (mechanics, not performance); PREREG pack+registry sha256 verified
- costs: 5 bps fee + 0.5 bps slip per side (11 bps round trip); funding charged at each symbol's own settlement instants
- adapter-level data mapping: repo taker column `taker_buy_base` -> pack `tb` (pack source byte-pinned by PREREG, not edited)
- one artifact per strategy id; the star grid (7 configs) supplies G7 PBO/RC and neighbour stats

## Verdict (REGLA 1 — each strategy judged only on its own artifacts)

**none of the one hundred strategies pass the full gate battery.**

The pack's G10 is False by construction — it hardcodes pre-registration and holdout flags False, so every run is a RESEARCH run, not a verdict, until PREREG is committed before the run. Even ignoring G10, no strategy clears the remaining battery: the binding failures are G1 (cluster-bootstrap expectancy lower bound), G3 (purged out-of-sample profit factor), G4 (exit-month buckets), G6 (concentration removal) and G9 (drawdown bootstrap). Where a gross edge exists (profit factor above one) it is selection/turnover, not a promotable signal.

## Cells

| id | tpl | tf | n | PF | exp bps | net % | win % | maxDD % | gates pass | gates fail | run_id |
|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| A01 | donchian_trend | 4h | 983 | 1.3378 | 110.5 | 0.97 | 42.0 | -11.72 | 8 | 3 | `d71fb7532b0c8353` |
| A02 | donchian_trend | 1h | 2246 | 1.2256 | 67.9 | 10.71 | 25.8 | -33.49 | 5 | 6 | `c8eaa1e898cda431` |
| A03 | donchian_trend | 1d | 238 | 6.1148 | 3615.9 | 7.50 | 36.1 | -59.63 | 4 | 7 | `d08e6675ecd96ca8` |
| A04 | donchian_trend | 1h | 8159 | 0.9296 | -10.7 | 0.19 | 34.9 | -64.98 | 2 | 9 | `432c6715c72b400a` |
| A05 | donchian_trend | 1h | 5401 | 0.9988 | -0.2 | 0.85 | 35.5 | -33.76 | 2 | 9 | `0aea801799b0972a` |
| A06 | donchian_trend | 1h | 4941 | 0.9675 | -4.7 | -0.38 | 34.0 | -62.11 | 2 | 9 | `8e5506c0e1f8ad35` |
| A07 | donchian_trend | 1h | 10092 | 0.9781 | -4.8 | 0.73 | 35.3 | -43.05 | 2 | 9 | `9cebf5083fe37886` |
| A08 | breakout_retest | 1h | 6590 | 0.8869 | -21.6 | -0.89 | 32.3 | -90.69 | 2 | 9 | `796cd4d357552308` |
| A09 | keltner_burst | 1h | 4683 | 0.8981 | -16.7 | -0.15 | 34.1 | -69.89 | 2 | 9 | `259bcc7e57a87fce` |
| A10 | trend_tstat | 4h | 1683 | 1.4917 | 186.6 | 4.22 | 33.7 | -25.87 | 7 | 4 | `4db3893ae61d0949` |
| A11 | trend_tstat | 1d | 248 | 4.7777 | 4609.2 | 0.78 | 33.9 | -37.24 | 3 | 8 | `7cfeecc9431ce734` |
| A12 | ema_pullback | 1h | 7217 | 0.9303 | -9.4 | -0.85 | 30.0 | -91.75 | 2 | 9 | `bce24d51740a965e` |
| A13 | ema_pullback | 4h | 2278 | 0.9267 | -20.8 | 0.05 | 29.9 | -44.47 | 2 | 9 | `4f17fce86b7cce1a` |
| A14 | ha_trend | 4h | 3565 | 0.9641 | -5.6 | 0.16 | 31.4 | -29.71 | 2 | 9 | `4e566a2b21bb19b5` |
| A15 | donchian_trend | 4h | 619 | 1.0550 | 17.9 | 0.19 | 42.8 | -10.48 | 4 | 7 | `66695e8ded510e74` |
| A16 | keltner_burst | 4h | 580 | 1.1229 | 35.8 | 0.41 | 36.9 | -6.56 | 3 | 8 | `89c09e27045fd954` |
| A17 | ema_pullback | 1d | 374 | 1.2362 | 145.1 | 0.34 | 30.7 | -16.93 | 3 | 8 | `86715d762462b9dc` |
| A18 | trend_tstat | 1h | 1969 | 1.3549 | 113.6 | 10.79 | 26.2 | -30.64 | 8 | 3 | `9977e8f223fc25df` |
| B01 | xs_factor | 1h | 308 | 1.1266 | 17.5 | 0.19 | 50.0 | -63.35 | 3 | 8 | `bc1b6c1519c5f623` |
| B02 | xs_factor | 4h | 357 | 2.0672 | 185.4 | 151.67 | 54.6 | -44.55 | 8 | 3 | `fb4fce0693649545` |
| B03 | xs_factor | 1d | 357 | 1.5070 | 59.1 | 4.51 | 52.4 | -36.97 | 7 | 4 | `93b1177b20d2d68e` |
| B04 | xs_factor | 1d | 344 | 1.5945 | 66.8 | 5.96 | 54.4 | -36.54 | 8 | 3 | `6952536218b3431a` |
| B05 | xs_factor | 1d | 350 | 1.0904 | 12.3 | -0.13 | 54.9 | -76.48 | 3 | 8 | `169f2cec881b1b9a` |
| B06 | xs_factor | 1d | 348 | 2.3050 | 127.3 | 41.83 | 59.8 | -37.27 | 8 | 3 | `af6250ee8148c14a` |
| B07 | xs_factor | 1d | 358 | 0.7281 | -48.7 | -0.93 | 50.6 | -94.31 | 2 | 9 | `ad9512bf82e8f566` |
| B08 | xs_factor | 4h | 348 | 1.5260 | 131.7 | 17.58 | 52.6 | -67.34 | 6 | 5 | `250cbc13c3957609` |
| B09 | xs_factor | 1h | 361 | 0.5167 | -87.7 | -0.99 | 38.0 | -99.22 | 2 | 9 | `7507cbfb66a3256c` |
| B10 | tsmom_vt | 1d | 360 | 1.3001 | 32.7 | 1.53 | 48.6 | -38.12 | 4 | 7 | `0b21168703fd3511` |
| B11 | tsmom_vt | 1h | 372 | 1.3539 | 46.5 | 3.02 | 48.7 | -32.63 | 6 | 5 | `5db78ddc0afa9355` |
| C01 | vol_expansion_break | 1h | 4462 | 0.8908 | -18.3 | -0.26 | 36.4 | -48.30 | 2 | 9 | `0589b10ebcdefea3` |
| C02 | vol_expansion_break | 1h | 1151 | 0.9940 | -1.0 | -0.10 | 32.8 | -32.51 | 1 | 10 | `327787e032fe6e11` |
| C03 | vol_expansion_break | 4h | 642 | 1.2438 | 81.2 | 0.71 | 43.3 | -7.95 | 5 | 6 | `713b2902771261e5` |
| C04 | squeeze_release | 1h | 4751 | 1.0851 | 11.7 | 1.99 | 31.3 | -34.93 | 2 | 9 | `d06a14dfbb27ff5a` |
| C05 | squeeze_release | 4h | 1624 | 1.1260 | 29.3 | 0.57 | 37.5 | -19.40 | 3 | 8 | `1c4c2f0f72a24742` |
| C06 | squeeze_release | 1h | 6060 | 1.0131 | 1.2 | 0.12 | 28.4 | -70.59 | 2 | 9 | `52ac6ce9a5ddbe73` |
| C07 | compression_break | 1h | 7071 | 0.8949 | -21.4 | -0.70 | 37.2 | -74.13 | 2 | 9 | `ab3888c1ad7fb159` |
| C08 | compression_break | 1h | 3404 | 0.9675 | -3.0 | -0.60 | 35.7 | -72.19 | 2 | 9 | `e06260eb585f336d` |
| C09 | compression_break | 4h | 1997 | 0.9062 | -32.0 | -0.05 | 38.8 | -27.21 | 2 | 9 | `27f71a7e7913d0fb` |
| C10 | managed_beta | 1d | 233 | 1.4397 | 61.1 | 2.26 | 49.8 | -34.33 | 6 | 5 | `2e8fbd5b3fa6a73b` |
| C11 | managed_beta | 1d | 278 | 1.6966 | 65.3 | 4.14 | 50.0 | -23.97 | 7 | 4 | `76abf8c69046e0ab` |
| C12 | vol_expansion_break | 1h | 10220 | 0.8657 | -14.8 | -0.81 | 36.8 | -85.81 | 2 | 9 | `87c85f779aa4f408` |
| C13 | xs_factor | 1d | 357 | 1.0213 | 2.9 | -0.40 | 49.0 | -69.08 | 2 | 9 | `c5db02283ad82992` |
| C14 | squeeze_release | 1d | 158 | 1.0679 | 42.5 | 0.10 | 32.9 | -21.04 | 3 | 8 | `e72eccdfaac04f05` |
| D01 | choch_retest | 1h | 3347 | 0.9498 | -7.8 | -0.60 | 31.6 | -64.13 | 2 | 9 | `364885bb898c9216` |
| D02 | choch_retest | 4h | 879 | 0.9563 | -12.9 | 0.08 | 35.8 | -25.71 | 1 | 10 | `1401ff1d7bc3649e` |
| D03 | choch_retest | 1h | 1642 | 0.9146 | -18.2 | -0.15 | 40.9 | -38.96 | 2 | 9 | `cc1d0959a3817d4e` |
| D04 | choch_retest | 1h | 2231 | 0.9410 | -9.2 | -0.74 | 30.0 | -74.42 | 2 | 9 | `b5137334061371a1` |
| D05 | bos_continuation | 1h | 3683 | 0.8861 | -18.8 | -0.46 | 34.9 | -60.38 | 2 | 9 | `98d5b2e4fb6efb06` |
| D06 | bos_continuation | 1h | 7296 | 0.8541 | -26.7 | -0.81 | 30.3 | -81.58 | 2 | 9 | `46207fd8f469cdb4` |
| D07 | bos_continuation | 1h | 2447 | 0.9565 | -7.3 | -0.31 | 35.3 | -45.91 | 2 | 9 | `56c4b3abeb9f46b6` |
| D08 | fvg_retrace | 1h | 1411 | 1.0538 | 6.9 | -0.31 | 37.2 | -54.76 | 1 | 10 | `ae89897e9b8a4bec` |
| D09 | fvg_retrace | 15m | 1637 | 0.7916 | -17.2 | -0.61 | 38.1 | -62.83 | 2 | 9 | `124bd0759e3e96ee` |
| D10 | fvg_retrace | 4h | 2537 | 0.9679 | -7.9 | -0.19 | 37.2 | -43.48 | 2 | 9 | `abc5605f9367ad15` |
| D11 | order_block_retest | 1h | 2083 | 0.9541 | -7.0 | -0.56 | 30.9 | -66.93 | 2 | 9 | `25a2771dd6a468df` |
| D12 | order_block_retest | 4h | 1039 | 1.0882 | 22.0 | 0.18 | 37.3 | -29.10 | 2 | 9 | `2bdb9e90e42a0d2c` |
| D13 | displacement_hold | 1h | 3297 | 1.0738 | 15.3 | 1.03 | 40.1 | -27.19 | 3 | 8 | `1fa56e1a7499bd51` |
| D14 | displacement_hold | 4h | 1616 | 1.0536 | 13.6 | 0.40 | 39.0 | -31.08 | 3 | 8 | `dc11bfd13549a1b9` |
| D15 | bos_continuation | 4h | 777 | 1.2678 | 78.0 | 0.32 | 41.7 | -9.36 | 5 | 6 | `8ef65ce2a6394035` |
| D16 | choch_retest | 1d | 228 | 0.9805 | -12.2 | -0.02 | 37.7 | -17.14 | 1 | 10 | `8e878aecc13cf938` |
| D17 | order_block_retest | 1h | 906 | 1.0628 | 8.4 | -0.24 | 31.1 | -39.44 | 2 | 9 | `acdc5d8071de3a80` |
| D18 | displacement_hold | 1h | 1475 | 1.2708 | 51.7 | 0.52 | 40.3 | -23.40 | 4 | 7 | `9a3f464854107ca4` |
| E01 | range_sweep_reversal | 1h | 2605 | 0.9245 | -9.8 | -0.71 | 44.2 | -74.37 | 2 | 9 | `badfaf36cf7377ba` |
| E02 | range_sweep_reversal | 1h | 17685 | 0.9013 | -9.4 | -1.00 | 53.6 | -99.92 | 2 | 9 | `2685ac8ba7ce80e9` |
| E03 | range_sweep_reversal | 1h | 6109 | 0.8523 | -13.9 | -0.99 | 39.0 | -99.05 | 2 | 9 | `77f1e72c6662c51b` |
| E04 | range_sweep_reversal | 1h | 9743 | 0.8412 | -15.3 | -1.00 | 44.2 | -99.76 | 2 | 9 | `665d104c9881a42a` |
| E05 | range_sweep_reversal | 4h | 1548 | 0.8610 | -27.8 | -0.45 | 47.1 | -50.07 | 2 | 9 | `4b599e88af486083` |
| E06 | range_sweep_reversal | 4h | 2077 | 1.0566 | 9.8 | -0.20 | 50.3 | -39.23 | 2 | 9 | `87d74891c75e1049` |
| E07 | range_sweep_reversal | 1h | 198 | 0.8622 | -16.2 | -0.11 | 43.9 | -13.54 | 2 | 9 | `91b03a8fd2b6c970` |
| F01 | zscore_fade | 1h | 443 | 0.9404 | -4.9 | -0.07 | 51.7 | -10.10 | 3 | 8 | `049239993f564df1` |
| F02 | zscore_fade | 4h | 1315 | 0.8635 | -47.3 | -0.41 | 50.7 | -43.49 | 1 | 10 | `851f20b35b739ad5` |
| F03 | zscore_fade | 1h | 208 | 0.7207 | -23.4 | -0.06 | 45.7 | -7.84 | 2 | 9 | `ba6ccd7e33329894` |
| F04 | rsi_snap | 1d | 740 | 1.0929 | 28.5 | -0.11 | 62.3 | -18.30 | 4 | 7 | `7d0ce28b0bc12a71` |
| F05 | rsi_snap | 4h | 3175 | 0.9456 | -6.9 | -0.28 | 64.2 | -35.98 | 2 | 9 | `bc75b7ba48302ddb` |
| F06 | rsi_snap | 1h | 63 | 1.3486 | 44.1 | 0.03 | 60.3 | -2.96 | 3 | 8 | `16bfcf520854cf91` |
| F07 | exhaustion_fade | 1h | 6234 | 0.7885 | -18.6 | -1.00 | 37.6 | -99.57 | 2 | 9 | `3ab66ae30182c1b5` |
| F08 | exhaustion_fade | 4h | 3993 | 0.7991 | -29.7 | -0.94 | 39.5 | -95.19 | 2 | 9 | `059a830ea2ba831a` |
| F09 | pairs_spread | 1h | 333 | 0.5958 | -48.2 | -0.83 | 47.1 | -83.36 | 2 | 9 | `6d8303b6f08d58da` |
| F10 | pairs_spread | 4h | 286 | 0.6869 | -38.9 | -0.73 | 49.0 | -77.40 | 2 | 9 | `1a470db10febc1c4` |
| F11 | zscore_fade | 1h | 2014 | 1.0780 | 12.9 | -0.23 | 55.8 | -43.08 | 3 | 8 | `8f7fe54aa5e7c87e` |
| F12 | zscore_fade | 1h | 2058 | 0.8549 | -15.5 | -0.50 | 62.1 | -53.48 | 2 | 9 | `6e8b716a46fc49c7` |
| F13 | exhaustion_fade | 1d | 515 | 0.8504 | -44.8 | -0.22 | 48.3 | -36.15 | 2 | 9 | `d701ae4a3444c812` |
| F14 | pairs_spread | 1d | 238 | 0.6989 | -27.8 | -0.54 | 51.7 | -63.09 | 2 | 9 | `bfb4bcc834e909cb` |
| F15 | zscore_fade | 1h | 337 | 1.1171 | 14.6 | -0.05 | 56.4 | -8.42 | 3 | 8 | `2a67556a302524d5` |
| G01 | funding_fade | 1h | 607 | 1.2711 | 39.1 | 0.02 | 66.4 | -8.00 | 5 | 6 | `96b1c8a9370806df` |
| G02 | funding_fade | 4h | 163 | 0.5269 | -147.0 | -0.14 | 52.1 | -13.64 | 2 | 9 | `e9619030fbbc495d` |
| G03 | flow_drift | 1h | 2073 | 0.9768 | -2.5 | 0.05 | 34.2 | -50.54 | 2 | 9 | `495a8361b6af7c2a` |
| G04 | donchian_trend | 1h | 1395 | 0.9421 | -7.6 | -0.09 | 33.3 | -34.80 | 2 | 9 | `11f0198e5ab4eca2` |
| G05 | flow_divergence | 1h | 2607 | 0.8232 | -15.5 | -0.90 | 32.9 | -89.51 | 2 | 9 | `2ae2f4492250de01` |
| G06 | flow_divergence | 4h | 2865 | 0.8083 | -31.3 | -0.91 | 33.3 | -92.17 | 2 | 9 | `3812853cdde75643` |
| G07 | absorption_reversal | 1h | 0 | - | nan | 0.00 | 0.0 | 0.00 | 0 | 11 | `21403dfa3a25782b` |
| G08 | lead_lag | 1h | 8805 | 0.8728 | -14.5 | -0.56 | 44.6 | -65.40 | 1 | 10 | `6f7181562b38de94` |
| G09 | lead_lag | 4h | 2478 | 0.9907 | -1.8 | 0.17 | 46.6 | -20.62 | 1 | 10 | `8feab261601c3c7f` |
| G10 | xs_factor | 4h | 358 | 1.2367 | 34.0 | 1.10 | 45.8 | -48.68 | 3 | 8 | `778a61eb811007f9` |
| G11 | xs_factor | 1d | 358 | 1.1910 | 24.6 | 0.52 | 52.8 | -63.33 | 4 | 7 | `a688f22b7bed8160` |
| G12 | flow_drift | 4h | 1355 | 1.2708 | 45.6 | 0.69 | 41.8 | -10.22 | 9 | 2 | `c1039466beb24de8` |
| H01 | calendar_window | 1h | 432 | 0.6787 | -69.0 | -0.38 | 28.9 | -45.49 | 2 | 9 | `ab057b7b4aa2c0e9` |
| H02 | calendar_window | 1h | 262 | 0.8465 | -20.5 | -0.08 | 42.7 | -25.10 | 2 | 9 | `523445dfafde9ace` |
| H03 | calendar_window | 1h | 10178 | 0.8242 | -16.8 | -0.81 | 45.0 | -88.84 | 2 | 9 | `120a24ba26792967` |
| H04 | calendar_window | 1h | 525 | 1.1969 | 37.3 | 0.01 | 36.2 | -44.96 | 3 | 8 | `f5da71775a22cb5b` |
| H05 | calendar_window | 1h | 6427 | 0.9290 | -7.4 | -0.59 | 44.8 | -64.81 | 2 | 9 | `210629270d2d515b` |

Artifacts: one JSON per strategy under `results/runs/<run_id>.json`; each re-verifies with `python code/vrun.py verify <run_id>`.

## Reading the numbers

- `PF` is the per-trade profit factor at fixed size, net of costs and funding, read from the artifact's trade metrics.
- `exp bps` is the mean net return per trade in basis points (the G1 point estimate); G1 passes only if the cluster-bootstrap 5th percentile is above zero AND PF is above the gate.
- `net %` is the pooled capped-portfolio total return on daily equity; `maxDD %` its maximum drawdown; G9 requires the bootstrap P95 drawdown at or below the threshold.
- `gates pass`/`gates fail` are counts in the artifact's verdict; a strategy passes only when the failed list is empty (G10 is Always False here by construction).

## Caveats

- Day-0 forward holdout is not available yet (data ends before the pack's 2026-11-29 freeze date); no holdout claim is made.
- The 15m base is available for only a subset of the LIQ12/FLOW7 universe; 15m books use the symbols that have a 15m file, declared inside each artifact.
- Synthetic selftest numbers are labelled `SYN-` and are never mixed into this results table.
