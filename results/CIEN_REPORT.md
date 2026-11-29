# CIEN — backtest del pack de 100 estrategias (Qwen 2026-11-28)

> **Cobertura honesta:** de las 100 hipótesis, **18 están implementadas** en el engine (`CATALOG`); las otras **82 son `[host ...]` sin código de enrutamiento** y NO se han backtesteado (no se inventan resultados). Engine validado: **8/8 known-answers PASS** antes de cualquier dato. Instrumentación corregida respecto al adjunto (invariante contable real, columna taker, sizing, funding acumulado). Costes: **11 bps RT + funding real**. Libro **sin apalancamiento**. Cada número cita su `run_id`.

- **Resultado:** 0 supervivientes de la batería completa (ver abajo). n_trials=1486.

| id | estrategia | símbolo·TF | n | PF neto | net % | DD % | drag pp (coste) | veredicto |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | mom_skip | BTCUSDT 1d | 5 | n/a | -4.1 | -4.3 | 0.1 | INSUFFICIENT SAMPLE (n<30) |
| 2 | ma_trend | ETHUSDT 4h | 1905 | 1.186 | 71.6 | -17.3 | 95.3 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 3 | double_mom | SOLUSDT 1d | 11 | 4.396 | 5.9 | -2.6 | 0.1 | INSUFFICIENT SAMPLE (n<30) |
| 4 | slope | XRPUSDT 1h | 2846 | 0.662 | -100.0 | -100.0 | 0.2 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 5 | er | BNBUSDT 1d | 16 | 4.330 | 9.4 | -6.4 | 0.2 | INSUFFICIENT SAMPLE (n<30) |
| 11 | zscore_mr | BTCUSDT 1h | 611 | 0.616 | -79.1 | -80.3 | 5.8 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 12 | zscore_mr | ETHUSDT 1h | 660 | 0.780 | -67.1 | -68.3 | 9.5 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 13 | ratio_mr | SOLUSDT 1h | 1480 | 0.740 | -94.7 | -95.8 | 3.8 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 15 | drop_rebound | SUIUSDT 1h | 123 | 1.001 | -9.7 | -15.0 | 3.8 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 17 | percentile_mr | ARBUSDT 15m | 3410 | 0.634 | -96.0 | -96.3 | 42.1 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 19 | weekly_drop | ETHUSDT 1d | 0 | n/a | 0.0 | 0.0 | 0.0 | ⚠ 0 TRADES (defecto spec) |
| 31 | taker_imb | BTCUSDT 1h | 0 | n/a | 0.0 | 0.0 | 0.0 | ⚠ 0 TRADES (defecto spec) |
| 41 | funding_pct | BTCUSDT 1h | 2342 | 0.517 | -85.4 | -85.5 | 71.0 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 46 | funding_z | SUIUSDT 1h | 586 | 1.118 | 39.4 | -29.8 | 23.9 | KILL batería: G1,G3,G4,G5,G6,G7,G9,G10 |
| 71 | hour_window | BTCUSDT 1h | 3357 | 0.596 | -99.5 | -99.5 | 5.9 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 84 | near_high | XRPUSDT 1h | 466 | 0.916 | -65.2 | -78.3 | 6.3 | KILL batería: G1,G3,G4,G5,G6,G7,G8,G9,G10 |
| 85 | inside_bar | HYPEUSDT 15m | 0 | n/a | 0.0 | 0.0 | 0.0 | ⚠ 0 TRADES (defecto spec) |
| 89 | ma_pullback | BTCUSDT 4h | 232 | 1.287 | 125.1 | -32.4 | 21.8 | KILL batería: G1,G3,G4,G5,G6,G7,G9,G10 |

## Batería G1–G11 (celdas con n≥30)

### id 2 · ma_trend ETHUSDT 4h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=1.1861, pf_gross=1.467, expectancy_bps=12.5815, boot_lb_bps=-0.8939, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=1.2278, pf_oos=1.0664, n_is=1282, n_oos=622, purged_at_split=1, folds_pass=2, folds_needed=4
  - G5 (FAIL): alpha_ann=0.329, beta=0.023, alpha_t_hac=1.2741, strategy_return=1.9265, bh_return=14.5639, beats_raw_bh=False, book_type=directional, mtm_series=False, days=2532
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.04, sr=0.0279, sr0=0.058, T=2532, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=1.0211, mean_bps_at_mult=1.5658, cost_share=0.3862, breakeven_mult_pf=2.1421, breakeven_rt_bps_pf=23.5972, mean_rt_cost_bps=11.0157, pf_size_aware=1.173
  - G9 (FAIL): boot_maxdd_p95=0.886, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.4268, payoff=1.5931, breakeven_wr=0.3856, wr_margin_pp=4.1134
- run_id: `b4df74e9d51b6b8c`

### id 4 · slope XRPUSDT 1h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=0.6616, pf_gross=0.7263, expectancy_bps=-53.4947, boot_lb_bps=-68.8705, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=0.6239, pf_oos=0.7832, n_is=2027, n_oos=818, purged_at_split=1, folds_pass=0, folds_needed=4
  - G5 (FAIL): alpha_ann=-2.1898, beta=-0.0532, alpha_t_hac=-4.6187, strategy_return=-1.0, bh_return=5.1171, beats_raw_bh=False, book_type=directional, mtm_series=False, days=2492
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0, sr=-0.103, sr0=0.09, T=2492, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=0.6126, mean_bps_at_mult=-64.5004, cost_share=inf, breakeven_mult_pf=0.0, breakeven_rt_bps_pf=0.0, mean_rt_cost_bps=11.0058, pf_size_aware=0.6595
  - G9 (FAIL): boot_maxdd_p95=1.0, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.2417, payoff=2.0751, breakeven_wr=0.3252, wr_margin_pp=-8.3446
- run_id: `bcc61b72e4f1dda4`

### id 11 · zscore_mr BTCUSDT 1h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=0.6164, pf_gross=0.6688, expectancy_bps=-78.9007, boot_lb_bps=-105.9683, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=0.6021, pf_oos=0.6637, n_is=422, n_oos=189, purged_at_split=0, folds_pass=0, folds_needed=4
  - G5 (FAIL): alpha_ann=-0.8488, beta=0.3765, alpha_t_hac=-5.4299, strategy_return=-0.9952, bh_return=6.7483, beats_raw_bh=False, book_type=directional, mtm_series=False, days=2612
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0, sr=-0.073, sr0=0.0557, T=2612, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=0.5758, mean_bps_at_mult=-89.8645, cost_share=inf, breakeven_mult_pf=0.0, breakeven_rt_bps_pf=0.0, mean_rt_cost_bps=10.9638, pf_size_aware=0.6147
  - G9 (FAIL): boot_maxdd_p95=0.9993, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.4288, payoff=0.821, breakeven_wr=0.5491, wr_margin_pp=-12.0331
- run_id: `fa731bf9edfab615`

### id 12 · zscore_mr ETHUSDT 1h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=0.7797, pf_gross=0.8401, expectancy_bps=-41.0364, boot_lb_bps=-65.729, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=0.7921, pf_oos=0.7548, n_is=468, n_oos=191, purged_at_split=1, folds_pass=0, folds_needed=4
  - G5 (FAIL): alpha_ann=-0.5881, beta=0.2753, alpha_t_hac=-3.6539, strategy_return=-0.9631, bh_return=14.5639, beats_raw_bh=False, book_type=directional, mtm_series=False, days=2532
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0, sr=-0.0431, sr0=0.0617, T=2532, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=0.7288, mean_bps_at_mult=-52.0205, cost_share=inf, breakeven_mult_pf=0.0, breakeven_rt_bps_pf=0.0, mean_rt_cost_bps=10.9841, pf_size_aware=0.7777
  - G9 (FAIL): boot_maxdd_p95=0.9937, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.4909, payoff=0.8086, breakeven_wr=0.5529, wr_margin_pp=-6.2015
- run_id: `9aa8fa09685aa5fc`

### id 13 · ratio_mr SOLUSDT 1h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=0.7399, pf_gross=0.7782, expectancy_bps=-56.1378, boot_lb_bps=-76.1672, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=0.7568, pf_oos=0.6323, n_is=1249, n_oos=231, purged_at_split=0, folds_pass=0, folds_needed=4
  - G5 (FAIL): alpha_ann=-1.8681, beta=0.435, alpha_t_hac=-4.9669, strategy_return=-0.9999, bh_return=26.7728, beats_raw_bh=False, book_type=directional, mtm_series=False, days=2240
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0, sr=-0.0756, sr0=0.0592, T=2240, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=0.6985, mean_bps_at_mult=-67.1121, cost_share=inf, breakeven_mult_pf=0.0, breakeven_rt_bps_pf=0.0, mean_rt_cost_bps=10.9744, pf_size_aware=0.7378
  - G9 (FAIL): boot_maxdd_p95=1.0, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.3777, payoff=1.2191, breakeven_wr=0.4506, wr_margin_pp=-7.2927
- run_id: `05ffda4a157f02ea`

### id 15 · drop_rebound SUIUSDT 1h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=1.0012, pf_gross=1.0762, expectancy_bps=0.1763, boot_lb_bps=-43.0147, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=0.9621, pf_oos=1.1238, n_is=79, n_oos=44, purged_at_split=0, folds_pass=3, folds_needed=4
  - G5 (FAIL): alpha_ann=-0.0099, beta=0.0275, alpha_t_hac=-0.0914, strategy_return=-0.0879, bh_return=-0.3556, beats_raw_bh=True, book_type=directional, mtm_series=False, days=1279
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0004, sr=0.0002, sr0=0.0942, T=1279, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=0.9303, mean_bps_at_mult=-10.8298, cost_share=0.9921, breakeven_mult_pf=1.016, breakeven_rt_bps_pf=11.1824, mean_rt_cost_bps=11.0061, pf_size_aware=0.9991
  - G9 (FAIL): boot_maxdd_p95=0.5686, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.5528, payoff=0.8098, breakeven_wr=0.5526, wr_margin_pp=0.0289
- run_id: `097890ec766df229`

### id 17 · percentile_mr ARBUSDT 15m — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=0.6344, pf_gross=0.9144, expectancy_bps=-13.8879, boot_lb_bps=-16.7392, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=0.6222, pf_oos=0.672, n_is=2402, n_oos=1008, purged_at_split=0, folds_pass=0, folds_needed=4
  - G5 (FAIL): alpha_ann=-2.3639, beta=0.1858, alpha_t_hac=-8.8657, strategy_return=-0.9932, bh_return=-0.6909, beats_raw_bh=False, book_type=directional, mtm_series=False, days=730
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0, sr=-0.2868, sr0=0.1081, T=730, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=0.4311, mean_bps_at_mult=-24.8864, cost_share=inf, breakeven_mult_pf=0.0, breakeven_rt_bps_pf=0.0, mean_rt_cost_bps=10.9984, pf_size_aware=0.6325
  - G9 (FAIL): boot_maxdd_p95=0.9977, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.5326, payoff=0.5569, breakeven_wr=0.6423, wr_margin_pp=-10.976
- run_id: `6a42fda9e8858d0d`

### id 41 · funding_pct BTCUSDT 1h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=0.5174, pf_gross=0.9296, expectancy_bps=-12.3493, boot_lb_bps=-14.3196, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=0.5289, pf_oos=0.4916, n_is=1508, n_oos=834, purged_at_split=0, folds_pass=0, folds_needed=4
  - G5 (FAIL): alpha_ann=-0.389, beta=-0.0326, alpha_t_hac=-8.9018, strategy_return=-0.9468, bh_return=6.7483, beats_raw_bh=False, book_type=directional, mtm_series=False, days=2612
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0, sr=-0.1927, sr0=0.0639, T=2612, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=0.2993, mean_bps_at_mult=-23.35, cost_share=inf, breakeven_mult_pf=0.0, breakeven_rt_bps_pf=0.0, mean_rt_cost_bps=11.0007, pf_size_aware=0.5173
  - G9 (FAIL): boot_maxdd_p95=0.9674, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.3544, payoff=0.9426, breakeven_wr=0.5148, wr_margin_pp=-16.037
- run_id: `478fa71886cadf22`

### id 46 · funding_z SUIUSDT 1h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G9, G10
  - G1 (FAIL): pf_net=1.1184, pf_gross=1.1475, expectancy_bps=28.4709, boot_lb_bps=-31.3289, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=1.0685, pf_oos=1.2353, n_is=347, n_oos=238, purged_at_split=1, folds_pass=3, folds_needed=4
  - G5 (FAIL): alpha_ann=0.5254, beta=-0.1291, alpha_t_hac=1.024, strategy_return=0.2204, bh_return=-0.3556, beats_raw_bh=True, book_type=directional, mtm_series=False, days=1279
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0089, sr=0.0265, sr0=0.0894, T=1279, n_eff_trials=1486.0
  - G8 (PASS): pf_at_mult=1.0707, mean_bps_at_mult=17.4589, cost_share=0.3152, breakeven_mult_pf=3.5854, breakeven_rt_bps_pf=39.4829, mean_rt_cost_bps=11.012, pf_size_aware=1.1158
  - G9 (FAIL): boot_maxdd_p95=0.9854, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.4181, payoff=1.5566, breakeven_wr=0.3911, wr_margin_pp=2.6949
- run_id: `7d3fd97807724819`

### id 71 · hour_window BTCUSDT 1h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=0.596, pf_gross=0.7592, expectancy_bps=-25.2843, boot_lb_bps=-29.8879, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=0.5922, pf_oos=0.6063, n_is=2308, n_oos=1049, purged_at_split=0, folds_pass=0, folds_needed=4
  - G5 (FAIL): alpha_ann=-1.3114, beta=0.2694, alpha_t_hac=-11.1932, strategy_return=-0.9999, bh_return=6.7483, beats_raw_bh=False, book_type=directional, mtm_series=False, days=2612
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0, sr=-0.1728, sr0=0.0651, T=2612, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=0.4785, mean_bps_at_mult=-36.2769, cost_share=inf, breakeven_mult_pf=0.0, breakeven_rt_bps_pf=0.0, mean_rt_cost_bps=10.9926, pf_size_aware=0.594
  - G9 (FAIL): boot_maxdd_p95=1.0, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.392, payoff=0.9244, breakeven_wr=0.5196, wr_margin_pp=-12.7629
- run_id: `ff6127ca54348757`

### id 84 · near_high XRPUSDT 1h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G8, G9, G10
  - G1 (FAIL): pf_net=0.9162, pf_gross=1.0129, expectancy_bps=-26.5812, boot_lb_bps=-125.2125, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=0.9377, pf_oos=0.8729, n_is=308, n_oos=157, purged_at_split=1, folds_pass=2, folds_needed=4
  - G5 (FAIL): alpha_ann=-0.2291, beta=0.0632, alpha_t_hac=-0.554, strategy_return=-0.9827, bh_return=5.1171, beats_raw_bh=False, book_type=directional, mtm_series=False, days=2492
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0001, sr=-0.0086, sr0=0.072, T=2492, n_eff_trials=1486.0
  - G8 (FAIL): pf_at_mult=0.885, mean_bps_at_mult=-37.5833, cost_share=2.8413, breakeven_mult_pf=0.0, breakeven_rt_bps_pf=0.0, mean_rt_cost_bps=11.0021, pf_size_aware=0.914
  - G9 (FAIL): boot_maxdd_p95=0.9996, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.1352, payoff=5.8611, breakeven_wr=0.1458, wr_margin_pp=-1.0557
- run_id: `d61c6b69493f23b8`

### id 89 · ma_pullback BTCUSDT 4h — backtest_pass=False
- Gates fallidos: G1, G3, G4, G5, G6, G7, G9, G10
  - G1 (FAIL): pf_net=1.2871, pf_gross=1.5881, expectancy_bps=38.8463, boot_lb_bps=-48.1813, boot_reps_actual=2000, zero_losers=False
  - G3 (FAIL): pf_is=1.2293, pf_oos=1.5041, n_is=163, n_oos=69, purged_at_split=0, folds_pass=3, folds_needed=4
  - G5 (FAIL): alpha_ann=0.1408, beta=-0.0319, alpha_t_hac=0.8438, strategy_return=0.4707, bh_return=6.4934, beats_raw_bh=False, book_type=directional, mtm_series=False, days=2612
  - G7 (FAIL): pbo=None, pbo_evaluated=False, dsr=0.0071, sr=0.0156, sr0=0.0573, T=2612, n_eff_trials=1486.0
  - G8 (PASS): pf_at_mult=1.1926, mean_bps_at_mult=27.8073, cost_share=0.1556, breakeven_mult_pf=4.519, breakeven_rt_bps_pf=49.8854, mean_rt_cost_bps=11.039, pf_size_aware=1.2842
  - G9 (FAIL): boot_maxdd_p95=0.8369, ruin_frac=0.0, boot_reps_actual=2000, liquidation_threshold_move=0.995, liquidated_trades=0
  - G11 (PASS): gated=False, win_rate=0.1724, payoff=6.1783, breakeven_wr=0.1393, wr_margin_pp=3.3105
- run_id: `a97efa474437e952`

## 0-trades = defectos del spec (no resultados)

- **id 31 taker_imb**: gate `imbalance>0.3 sostenido 3 barras` nunca dispara (frac con hold3>0.3 = 0.00000; im p95≈0.17). Umbral fuera del rango alcanzable.
- **id 19 weekly_drop**: stop codificado como `-sl*close` (precio negativo); el engine exige distancia positiva → entrada bloqueada siempre.
- **id 85 inside_bar**: `inside & close>prev_high` es imposible (una barra contenida no puede cerrar fuera del rango previo); el breakout debe ocurrir en la barra siguiente.

## No implementadas (82 ids)

Las hipótesis marcadas `[host ...]` (cross-sectional, pares, grid-1m, ML, equities, funding-timing) requieren los motores del repo; el adjunto no aporta código de enrutamiento y **no se ha fabricado**. Fuente preservada: `code/cien_source.md` (sha256 `70048b302cbe52311a6902176407a6b13b7b982f1076c485ce2f92bd6b5f6c79`).

---
*Sin OOS: el engine de referencia corre historia completa (no implementa split 70/30). Sin rescue loops. No es consejo financiero. Datos: `results/cien_report.json`.*