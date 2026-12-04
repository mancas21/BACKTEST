# Por par: SOLUSDT — 380 estrategias


| # | TF | Estrategia | Ret declarado | Ret costo cero | Ret 11bps RT | PF | n | maxDD | Ventana (años) | Veredicto | run_id |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 15m | 13_vwap_fade | 420868.95 | 148147893492045.8 | — | 1.079 | 17914 | -76.34 | 6.17 | SIN VEREDICTO | a476deaab7cb77bc |
| 2 | 1h | ds3 | 8483.28 | 8483.28 | 4150.77 | 1.169 | 286 | -67.29 | — | medido a 11 bps RT: +4150.8% | 85401329ff6193c9 |
| 3 | 1h | id=81 | 6440.56 | — | — | 0.268 | 215 | -11.89 | — | SIN VEREDICTO | 34c24f1a3799d8ba |
| 4 | 1h | ds7 | 1469.22 | — | — | 1.232 | 1111 | -33.0 | — | SIN VEREDICTO | 1cefcebb085c9ff7 |
| 5 | 1h | Regression slope | 354.99 | — | — | 1.258 | 1096 | -26.5 | 6.12 | KILLED (OOS PF bajo el gate) | 805f2d1edbbd61fc |
| 6 | 1h | ds1 | 333.7 | 333.7 | 49.81 | 1.3 | 1765 | -19.14 | — | medido a 11 bps RT: +49.8% | 4f0256716eb571e9 |
| 7 | 1h | card=SOLUSDT | 119.15 | 2029.16 | — | 1.013 | 2011 | 78.93 | 6.13 | KILLED 0/11 (PF ex-cost 0.69-1.01, OOS PF < 1.11, CI bootstrap negativo x11; el claim externo es irreproducible desde sus propios outputs) | 11e4de79af6387e7 |
| 8 | 1h | id=34 | 118.68 | — | — | 1.085 | 1561 | -36.8 | — | SIN VEREDICTO | 75a0f540815c83a9 |
| 9 | 1h | 15_squeeze_rank_breakout | 89.98 | 302.79 | — | 1.076 | 684 | -33.71 | 6.13 | SIN VEREDICTO | 22e79f14c85cf270 |
| 10 | 1h | S10 Vol-Targeted Time-Series Momentum | 86.25 | — | — | 1.725 | 176 | -20.43 | 2.03 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 30cf4a07c3814ec6 |
| 11 | 1h | QS-029 Breakout with retest confirmation | 78.05 | — | — | 1.389 | 351 | -15.54 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | e2cf2e0aae688a2c |
| 12 | 4h | ATR-expansion breakout | 64.91 | 84.58 | — | 1.093 | 94 | 56.22 | 2.03 | KILLED 0/48 | 36581f107346f80f |
| 13 | 1h | 10_rsi2_connors | 64.32 | 2142.54 | — | 1.014 | 2374 | -69.29 | 6.13 | SIN VEREDICTO | aa6c9d276a9a0c03 |
| 14 | 1h | ema921 | 62.47 | 305.42 | — | 1.054 | 2376 | -25.59 | 6.13 | KILLED 0/101 (ninguna celda pasa la bateria; las 2 con PF>1.2 mueren por CI bootstrap y por B&H; ruina por coste de giro en 1m-1h; 1d sin muestra) | 92673dd0f4212d57 |
| 15 | 1h | QS-006 ADX-filtered directional continuation | 60.21 | — | — | 1.379 | 279 | -16.11 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 88b366e2e7b1add9 |
| 16 | 1h | id=68 | 55.03 | — | — | 1.325 | 263 | -24.81 | — | SIN VEREDICTO | 92a8c3fc84a2efaa |
| 17 | 1h | QS-025 Donchian breakout with volume confirmation | 53.3 | — | — | 1.399 | 240 | -15.34 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 829abb112d6b3564 |
| 18 | 15m | QS-001 Moving-average trend continuation | 43.65 | — | — | 1.286 | 203 | -25.05 | 2.0 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 6cef67892f5c1402 |
| 19 | 1h | Range expansion | 40.94 | — | — | 1.249 | 533 | -17.25 | 6.12 | KILLED (OOS PF bajo el gate) | 14bf1f0ec9b63682 |
| 20 | 1h | botstrat | 38.98 | — | — | 1.461 | 134 | -9.78 | — | SIN VEREDICTO (15m = duplicado del 1h: engine hardcodea 1h) | 7a080ed866c97b16 |
| 21 | 1h | QS-035 Range sweep and reversal | 35.94 | — | — | 1.29 | 137 | -14.83 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 3fe037783fb12904 |
| 22 | 1h | QS-003 Supertrend continuation | 32.92 | — | — | 1.232 | 340 | -22.43 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 3829df669e17a50b |
| 23 | 1h | QS-033 Confirmed change-of-character reversal | 32.07 | — | — | 1.399 | 180 | -11.86 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 53c79260fac01e20 |
| 24 | 15m | 01_liq_fvg | 29.67 | 38.69 | — | 1.332 | 61 | -13.77 | 6.15 | SIN VEREDICTO | 280e88028bd44e31 |
| 25 | 1h | S02 Donchian + Flow Breakout | 29.53 | — | — | 1.15 | 269 | -23.9 | 2.03 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 30cf4a07c3814ec6 |
| 26 | 1h | QS-004 Donchian channel breakout | 28.25 | — | — | 1.315 | 228 | -19.95 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 314e1dad56a74613 |
| 27 | 1h | B25-1h Keltner breakout (long) | 27.86 | — | — | — | 183 | 26.8 | 2.03 | KILLED 0/100 | 244be1e23b4045a1 |
| 28 | 1h | qs096 | 27.23 | 41.11 | — | 1.273 | 269 | -11.79 | — | SIN VEREDICTO | 2b7bc76f88084065 |
| 29 | 1h | QS-030 Breakout filtered by higher-timeframe regime | 23.7 | — | — | 1.347 | 138 | -16.01 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 00915ec321531a5d |
| 30 | 1h | QS-002 EMA alignment with volatility confirmation | 23.65 | — | — | 1.294 | 240 | -19.52 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 5f1b8101c21825c5 |
| 31 | 15m | QS-030 Breakout filtered by higher-timeframe regime | 23.57 | — | — | 1.097 | 595 | -18.29 | 2.0 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 7b0022b3bbf0a0f7 |
| 32 | 1h | cvrmd | 22.16 | — | — | 1.575 | 84 | -5.55 | — | FRAGILE/SUSPENDED (PF ~1.02 historia completa) | 73010b20871fce71 |
| 33 | 1h | QS-044 Cumulative volume delta divergence | 21.87 | — | — | 1.318 | 247 | -16.6 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 9b05e75173045ed4 |
| 34 | 1h | smqe | 21.4 | 21.4 | — | 1.649 | 84 | 6.02 | 6.13 | SUSPENDED (sin OOS posible) | 0d1c4cf446c06ae7 |
| 35 | 1h | QS-022 Bollinger Band squeeze breakout | 20.59 | — | — | 1.22 | 177 | -19.54 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 1531130936c7e113 |
| 36 | 1h | S03 Squeeze Release | 18.58 | — | — | 1.169 | 170 | -9.84 | 2.03 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 30cf4a07c3814ec6 |
| 37 | 1h | S06 Session Range Breakout (UTC) | 18.54 | — | — | 1.068 | 583 | -15.75 | 2.03 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 30cf4a07c3814ec6 |
| 38 | 1h | QS-011 RSI oversold reversal (V1 event) | 16.67 | — | — | 1.309 | 81 | -8.77 | 2.03 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 6df5df81357b57b3 |
| 39 | 1h | QS-011V2 RSI oversold reversal (V2 persistent) | 16.67 | — | — | 1.309 | 81 | -8.77 | 2.03 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | da693d38d4bc9011 |
| 40 | 1h | QS-021 ATR compression followed by expansion | 16.66 | — | — | 1.392 | 51 | -17.31 | 2.03 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 7a7bd74f7f402e07 |
| 41 | 15m | QS-022 Bollinger Band squeeze breakout | 15.91 | — | — | 1.098 | 354 | -23.12 | 2.0 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | fbe36d5d0fb630d4 |
| 42 | 15m | S10 Vol-Targeted Time-Series Momentum | 15.14 | — | — | 1.026 | 709 | -42.98 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | b6dc3abb12963368 |
| 43 | 1h | smqe11 | 14.99 | 21.4 | — | 1.424 | 84 | 7.99 | 6.13 | SIN VEREDICTO | 2bdc4afdf0d51f93 |
| 44 | 1h | QS-023 Realized-volatility regime breakout | 11.13 | — | — | 1.859 | 19 | -11.25 | 2.03 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | d49c956fb644e2d9 |
| 45 | 15m | QS-011 RSI oversold reversal (V1 event) | 10.68 | — | — | 1.063 | 313 | -18.93 | 2.0 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 43b167e59c20a508 |
| 46 | 15m | QS-011V2 RSI oversold reversal (V2 persistent) | 10.68 | — | — | 1.063 | 313 | -18.93 | 2.0 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 51d554ef5cd014c4 |
| 47 | 1h | S07 Funding Extreme Fade | 9.53 | — | — | 1.598 | 27 | -7.78 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 0c8732e7a5562c2e |
| 48 | 1h | QS-005 Time-series momentum | 9.36 | — | — | 1.213 | 68 | -14.78 | 2.03 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 09cc771c12475c5f |
| 49 | 15m | qs096 | 8.82 | 60.45 | — | 1.033 | 1183 | -18.86 | — | SIN VEREDICTO | b55f4301053944a2 |
| 50 | 1h | QS-031 Confirmed swing-high/swing-low breakout | 7.28 | — | — | 1.052 | 384 | -21.41 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 1cc6f7489bcaa85a |
| 51 | 1d | id=3 | 5.86 | 5.95 | — | 4.396 | 11 | -2.6 | — | SIN VEREDICTO | 1b0691b940662427 |
| 52 | 15m | botstrat | 4.89 | — | — | 1.047 | 536 | -18.19 | — | SIN VEREDICTO (15m = duplicado del 1h: engine hardcodea 1h) | fbc666a39ec615e6 |
| 53 | 1h | 01_liq_fvg | 4.33 | 8.62 | — | 1.046 | 36 | -35.94 | 6.13 | SIN VEREDICTO | ddb39cfadb02ce59 |
| 54 | 1h | S05 HTF Trend Pullback (RSI-2) | 3.65 | — | — | 1.022 | 637 | -12.88 | 2.03 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 30cf4a07c3814ec6 |
| 55 | 1h | cand7 | 2.92 | — | — | 1.583 | 33 | 1.75 | — | SIN VEREDICTO | d58e61d3ec1d702c |
| 56 | 15m | QS-023 Realized-volatility regime breakout | 2.91 | — | — | 1.07 | 77 | -20.2 | 2.0 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | cd3546ca776ad295 |
| 57 | 1h | QS-012 Bollinger Band reversion | 2.49 | — | — | 1.037 | 203 | -9.6 | 2.03 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 340cc709bc4aeee9 |
| 58 | 15m | QS-014W Anchored VWAP reversion (week anchor) | 2.46 | — | — | 1.011 | 325 | -25.04 | 2.0 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 28c0994cdbf23f38 |
| 59 | 15m | QS-005 Time-series momentum | 2.44 | — | — | 1.034 | 215 | -25.17 | 2.0 | fila FAIL (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 8ecf7cba8c73643a |
| 60 | 15m | QS-020 Liquidity-dislocation wick fade | 1.96 | — | — | 1.262 | 24 | -3.08 | 2.0 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | ae23ce71e4986a41 |
| 61 | 15m | QS-050 Trade-flow and price-displacement divergence | 1.95 | — | — | 1.503 | 20 | -2.82 | 2.0 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | aed220fd58f34aa9 |
| 62 | 15m | QS-004 Donchian channel breakout | 1.47 | — | — | 1.02 | 294 | -25.01 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 93231444f55ea0c7 |
| 63 | 1h | QS-007 Higher-timeframe trend, lower-timeframe entries | 1.05 | — | — | 1.07 | 30 | -12.89 | 2.03 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 51f2b24c979cba04 |
| 64 | 5m | QS-038 Momentum exhaustion reversal | 0.67 | — | — | 1.024 | 46 | -8.35 | 2.0 | fila INCONCLUSIVE (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 6e693e7bd4dd8608 |
| 65 | 1d | ema921 | 0.33 | 0.43 | — | 1.132 | 10 | -2.18 | 0.87 | KILLED 0/101 (ninguna celda pasa la bateria; las 2 con PF>1.2 mueren por CI bootstrap y por B&H; ruina por coste de giro en 1m-1h; 1d sin muestra) | da457e2254f0ae5e |
| 66 | 1h | QS-028 Failed breakout reversal | 0.17 | — | — | 1.0 | 506 | -23.24 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 1c8839b830c9682a |
| 67 | 1h | id=21 | -0.34 | — | — | 0.995 | 27 | -7.31 | — | SIN VEREDICTO | d11e79a2cdd2c7e2 |
| 68 | 1h | QS-037 Compression inside a prior range | -0.5 | — | — | 0.998 | 156 | -23.66 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 586a6a37b4df4e3a |
| 69 | 1h | S04 VWAP Fade (range regime only) | -0.9 | — | — | 0.991 | 198 | -15.35 | 2.03 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 30cf4a07c3814ec6 |
| 70 | 1h | QS-026 NR7 range expansion | -0.95 | — | — | 0.988 | 114 | -25.21 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 27bd0ee031daf813 |
| 71 | 1h | daily-level bounce | -1.51 | — | — | 0.988 | 114 | 33.09 | 2.03 | KILLED 0/48 | 93e523512bba996c |
| 72 | 15m | QS-010 Breakout continuation after consolidation | -1.81 | — | — | 0.292 | 13 | -1.81 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | fa2e8bc36162ce5f |
| 73 | 15m | id=71 | -2.11 | — | — | 0.99 | 885 | -11.28 | — | SIN VEREDICTO | 02efeba9885a819e |
| 74 | 15m | QS-038 Momentum exhaustion reversal | -3.22 | — | — | 0.587 | 11 | -7.19 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | dc09ea94c0c306d3 |
| 75 | 1h | QS-039 Multi-timeframe structural alignment | -3.26 | — | — | 0.921 | 120 | -16.64 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 4ff7b66b2ade0b87 |
| 76 | 1h | QS-020 Liquidity-dislocation wick fade | -3.31 | — | — | 0.504 | 15 | -5.51 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 9c44b0d782320293 |
| 77 | 1h | QS-093 VWAP plus trade-flow confluence | -3.99 | — | — | 0.316 | 20 | -4.53 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | e11fe84622bfcce3 |
| 78 | 1h | QS-036 Breakout retest (pivot level + higher low) | -4.4 | — | — | 0.914 | 119 | -25.15 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | c26fb231f456c47f |
| 79 | 1m | rsi7_meanrev_ema200 | -4.53 | -1.85 | — | 0.431 | 16 | -7.97 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 94bf64ef6f3a2c16 |
| 80 | 15m | QS-029 Breakout with retest confirmation | -4.73 | — | — | 0.894 | 53 | -25.1 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 7a40cf32eafcbf35 |
| 81 | 5m | qs096 | -5.62 | -2.45 | — | 0.571 | 33 | -7.37 | — | SIN VEREDICTO | 7551f99611d9d726 |
| 82 | 1h | card=SOLUSDT | -6.08 | 1.77 | — | 0.92 | 181 | -18.63 | — | SIN VEREDICTO | a0e52120fc8bb050 |
| 83 | 5m | QS-010 Breakout continuation after consolidation | -6.32 | — | — | 0.042 | 25 | -6.32 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | d14753cd4d85a112 |
| 84 | 15m | QS-035 Range sweep and reversal | -6.52 | — | — | 0.934 | 159 | -25.09 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 75ffe8bf65d88feb |
| 85 | 5m | QS-001 Moving-average trend continuation | -6.75 | — | — | 0.94 | 248 | -25.04 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 42d192fb81b85bfd |
| 86 | 5m | QS-049 Volume absorption with price-only confirmation | -6.86 | — | — | 0.23 | 13 | -8.05 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | ee754e8bd16772f0 |
| 87 | 1h | 09_macd_momentum | -6.86 | 1450.43 | — | 0.999 | 2554 | -85.57 | 6.13 | SIN VEREDICTO | 5ace3bfa0286fe88 |
| 88 | 5m | fingrad | -7.4 | 2.43 | — | 0.691 | 61 | 17.14 | 0.08 | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) | d0e33b7a3423368f |
| 89 | 1h | QS-040 Price displacement with continuation | -7.4 | — | — | 0.732 | 58 | -10.98 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 826dbc40bae038b8 |
| 90 | 5m | QS-028 Failed breakout reversal | -7.56 | — | — | 0.94 | 214 | -25.13 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 2d6aa50e697e4ea4 |
| 91 | 1h | C41-1h Bollinger Band walk (long) | -8.73 | — | — | — | 122 | 51.38 | 2.03 | KILLED 0/100 | 7ce4f4b46bdec707 |
| 92 | 15m | G79-15m London-open fade | -8.98 | — | — | — | 90 | 10.94 | 2.0 | KILLED 0/100 | 18d241a50df16a95 |
| 93 | 5m | QS-030 Breakout filtered by higher-timeframe regime | -9.19 | — | — | 0.85 | 83 | -25.1 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | a0cd94c290d9fc90 |
| 94 | 15m | id=46 | -9.4 | — | — | 0.0 | 10 | -9.4 | — | SIN VEREDICTO | cb10462d025e7f33 |
| 95 | 5m | QS-026 NR7 range expansion | -9.59 | — | — | 0.891 | 147 | -25.09 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | e36270395b60dab6 |
| 96 | 5m | QS-033 Confirmed change-of-character reversal | -9.68 | — | — | 0.869 | 253 | -25.05 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | a45182e162bccc0d |
| 97 | 1h | id=1 | -9.76 | — | — | 0.882 | 123 | -25.54 | — | SIN VEREDICTO | 3cc228209a901bfb |
| 98 | 30m | P29 VWAP breakout | -10.01 | — | — | — | 354 | 27.77 | 2.0 | KILLED 0/48 | 9cbf5900f6574b65 |
| 99 | 5m | QS-020 Liquidity-dislocation wick fade | -10.31 | — | — | 0.374 | 39 | -13.58 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | b2c7ee98b4c3c124 |
| 100 | 15m | QS-040 Price displacement with continuation | -10.37 | — | — | 0.685 | 82 | -16.15 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | f11f31f44aba5da9 |
| 101 | 1h | 16_ttm_squeeze | -11.18 | 1206.22 | — | 0.995 | 2443 | -67.73 | 6.13 | SIN VEREDICTO | c1f4091c72dc2e6f |
| 102 | 15m | card=SOLUSDT | -11.3 | 121.76 | — | 0.987 | 898 | -57.9 | — | SIN VEREDICTO | fd9ff01e8a1ed64e |
| 103 | 15m | QS-018 Volatility-expansion fade | -11.63 | — | — | 0.618 | 68 | -12.1 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | fccb9796068310e7 |
| 104 | 15m | QS-025 Donchian breakout with volume confirmation | -11.93 | — | — | 0.919 | 295 | -25.03 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | c965745354daa6b5 |
| 105 | 1h | QS-034 Support/resistance rejection | -12.29 | — | — | 0.837 | 201 | -22.91 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 586e4bfbebde5076 |
| 106 | 15m | QS-043 Aggressive buy/sell trade-flow imbalance | -12.34 | — | — | 0.2 | 56 | -12.37 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 6e9626c80ecf22af |
| 107 | 1h | QS-008 Trend pullback continuation | -12.65 | — | — | 0.801 | 234 | -20.25 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 867a095ae18b7193 |
| 108 | 15m | QS-032 Trend structure continuation | -12.84 | — | — | 0.848 | 209 | -25.02 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 1f9fea811a3f1d2d |
| 109 | 1h | Parabolic SAR trend | -12.98 | — | — | 0.962 | 360 | 42.93 | 2.03 | KILLED 0/48 | 6e2c370ad9a43c21 |
| 110 | 5m | QS-022 Bollinger Band squeeze breakout | -13.37 | — | — | 0.78 | 85 | -25.08 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | f1b587d4a8b9bd78 |
| 111 | 1h | QS-001 Moving-average trend continuation | -13.59 | — | — | 0.543 | 69 | -18.21 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 423bc0ed2a02ab74 |
| 112 | 15m | QS-002 EMA alignment with volatility confirmation | -13.6 | — | — | 0.814 | 192 | -25.15 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 84b7951b36eec125 |
| 113 | 1h | fingrad | -14.21 | 6.65 | — | 0.882 | 559 | 19.84 | 6.09 | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) | 407a2588ab7a8404 |
| 114 | 15m | S07 Funding Extreme Fade | -14.21 | — | — | 0.811 | 101 | -23.99 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | b6dc3abb12963368 |
| 115 | 5m | QS-058 Trade-flow reversal after aggressive execution | -14.61 | — | — | 0.179 | 31 | -14.61 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 9140566242ba3111 |
| 116 | 5m | QS-037 Compression inside a prior range | -14.74 | — | — | 0.696 | 165 | -25.16 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 334a633d4c1b9873 |
| 117 | 15m | card=SOLUSDT | -15.8 | 14.19 | — | 0.899 | 445 | -25.03 | — | SIN VEREDICTO | d5be17501172e803 |
| 118 | 5m | QS-004 Donchian channel breakout | -16.09 | — | — | 0.737 | 113 | -25.08 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | bb6045f7f84df428 |
| 119 | 1h | QS-009 Volatility-adjusted momentum | -16.18 | — | — | 0.885 | 356 | -25.06 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 9792660e935cbaab |
| 120 | 15m | QS-028 Failed breakout reversal | -16.28 | — | — | 0.775 | 121 | -25.15 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 1ed358d7730bb5b5 |
| 121 | 5m | QS-014W Anchored VWAP reversion (week anchor) | -16.59 | — | — | 0.877 | 266 | -25.14 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 61d41d04cdb7e56e |
| 122 | 15m | QS-036 Breakout retest (pivot level + higher low) | -16.63 | — | — | 0.679 | 108 | -25.06 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | b6c657ef204c00d9 |
| 123 | 5m | QS-031 Confirmed swing-high/swing-low breakout | -16.75 | — | — | 0.812 | 228 | -25.05 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 8eb7f268a8827238 |
| 124 | 15m | QS-024 Opening-range breakout (UTC 00:00 anchor) | -16.76 | — | — | 0.773 | 134 | -25.17 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 230d74c340c41553 |
| 125 | 1h | QS-016 Displacement-candle fade | -16.93 | — | — | 0.625 | 102 | -18.94 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | bc7ebaabc23debf2 |
| 126 | 5m | QS-023 Realized-volatility regime breakout | -17.07 | — | — | 0.79 | 124 | -25.04 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 406fafc984e73fd9 |
| 127 | 5m | QS-021 ATR compression followed by expansion | -17.21 | — | — | 0.79 | 192 | -25.14 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | afc9570f11573d78 |
| 128 | 5m | QS-025 Donchian breakout with volume confirmation | -17.41 | — | — | 0.743 | 131 | -25.09 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 2fc3930ea465046c |
| 129 | 5m | QS-018 Volatility-expansion fade | -17.5 | — | — | 0.419 | 101 | -19.45 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 3d24977d4f80be29 |
| 130 | 15m | QS-009 Volatility-adjusted momentum | -17.94 | — | — | 0.881 | 437 | -25.02 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 4a53eecd45d83952 |
| 131 | 1h | QS-014W Anchored VWAP reversion (week anchor) | -18.11 | — | — | 0.624 | 117 | -19.11 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 0d43958b0be19ac9 |
| 132 | 15m | QS-003 Supertrend continuation | -18.11 | — | — | 0.853 | 489 | -25.02 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 9c86c084739e1f6b |
| 133 | 15m | QS-044 Cumulative volume delta divergence | -18.72 | — | — | 0.702 | 259 | -25.13 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 4615d4f5a8f6feb3 |
| 134 | 1h | id=59 | -18.75 | — | — | 0.306 | 30 | -27.14 | — | SIN VEREDICTO | 9a549a354e01e216 |
| 135 | 15m | QS-008 Trend pullback continuation | -18.75 | — | — | 0.571 | 176 | -25.06 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | da3998f05b50d0a6 |
| 136 | 15m | QS-013 Z-score deviation reversion | -18.86 | — | — | 0.836 | 289 | -25.03 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | ee5e8d3a48e69110 |
| 137 | 5m | QS-002 EMA alignment with volatility confirmation | -19.1 | — | — | 0.615 | 143 | -25.12 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | b94db5f4a3daeb91 |
| 138 | 15m | QS-027 Chandelier stop-and-reverse | -19.13 | — | — | 0.548 | 82 | -25.28 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 261442e42b209a06 |
| 139 | 1h | QS-027 Chandelier stop-and-reverse | -19.16 | — | — | 0.264 | 49 | -25.21 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | d3806c840b2d5edf |
| 140 | 1h | QS-014 Anchored VWAP reversion (day anchor) | -19.29 | — | — | 0.588 | 169 | -19.56 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 00251d7ed4a17735 |
| 141 | 5m | QS-006 ADX-filtered directional continuation | -19.51 | — | — | 0.53 | 112 | -25.08 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 8d503975dbf6cbc1 |
| 142 | 15m | QS-033 Confirmed change-of-character reversal | -19.7 | — | — | 0.752 | 328 | -23.76 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 9b7548cf6a934d88 |
| 143 | 5m | QS-036 Breakout retest (pivot level + higher low) | -19.77 | — | — | 0.708 | 150 | -25.02 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | cc1072c914c48a98 |
| 144 | 15m | QS-093 VWAP plus trade-flow confluence | -19.81 | — | — | 0.605 | 219 | -25.12 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | bd0050f4be622def |
| 145 | 1h | QS-013 Z-score deviation reversion | -19.82 | — | — | 0.569 | 88 | -22.09 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | f238d9ad379c3fb6 |
| 146 | 5m | QS-011V2 RSI oversold reversal (V2 persistent) | -19.99 | — | — | 0.812 | 183 | -25.01 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | f1950cbce70d77cc |
| 147 | 5m | QS-011 RSI oversold reversal (V1 event) | -19.99 | — | — | 0.812 | 183 | -25.01 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 3e561a4f45e70fae |
| 148 | 5m | QS-024 Opening-range breakout (UTC 00:00 anchor) | -20.05 | — | — | 0.636 | 115 | -25.06 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 4165b3d6eb11e5a6 |
| 149 | 5m | QS-003 Supertrend continuation | -20.1 | — | — | 0.755 | 229 | -25.05 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 78858ec8fdd528a6 |
| 150 | 15m | QS-021 ATR compression followed by expansion | -20.24 | — | — | 0.455 | 76 | -25.09 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | f30c866844a6657f |
| 151 | 5m | G79-5m London-open fade | -20.25 | — | — | — | 261 | 26.76 | 2.0 | KILLED 0/100 | 4e050e4c6df2bc76 |
| 152 | 5m | QS-034 Support/resistance rejection | -20.39 | — | — | 0.586 | 123 | -25.03 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | c0b13c6f7173a804 |
| 153 | 15m | QS-016 Displacement-candle fade | -20.42 | — | — | 0.569 | 95 | -25.02 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 7a845586b6397aef |
| 154 | 15m | QS-039 Multi-timeframe structural alignment | -20.58 | — | — | 0.75 | 334 | -25.08 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 0abf4781f8f79cef |
| 155 | 15m | QS-014 Anchored VWAP reversion (day anchor) | -20.6 | — | — | 0.704 | 224 | -25.02 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 4366d900c49494d2 |
| 156 | 5m | QS-040 Price displacement with continuation | -20.95 | — | — | 0.729 | 267 | -25.04 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 1b2ff2e0335664cb |
| 157 | 1h | QS-053 Price impact versus signed trade volume | -21.45 | — | — | 0.67 | 298 | -24.24 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 71bad95dacb6037a |
| 158 | 5m | QS-016 Displacement-candle fade | -21.52 | — | — | 0.482 | 95 | -25.13 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 6267cf8bc0560b94 |
| 159 | 1h | S09 Liquidity Sweep Reversal | -21.92 | — | — | 0.825 | 225 | -34.02 | 2.03 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 30cf4a07c3814ec6 |
| 160 | 15m | QS-007 Higher-timeframe trend, lower-timeframe entries | -22.43 | — | — | 0.791 | 329 | -25.05 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 03f735797a0d2c90 |
| 161 | 15m | QS-006 ADX-filtered directional continuation | -22.75 | — | — | 0.815 | 464 | -25.13 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 1506dc34a80dfc9c |
| 162 | 15m | QS-026 NR7 range expansion | -23.0 | — | — | 0.523 | 98 | -25.09 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | de666d17e6bdf502 |
| 163 | 15m | E65-15m volume-profile POC | -23.02 | — | — | — | 1147 | 43.9 | 2.0 | KILLED 0/100 | 130288bb21810b88 |
| 164 | 5m | QS-029 Breakout with retest confirmation | -23.23 | — | — | 0.622 | 129 | -25.02 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | a3876ee5780840f6 |
| 165 | 5m | QS-039 Multi-timeframe structural alignment | -23.4 | — | — | 0.546 | 193 | -25.05 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | b619deafa3b82bd7 |
| 166 | 5m | QS-093 VWAP plus trade-flow confluence | -23.46 | — | — | 0.679 | 308 | -25.09 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 91128a7293626db6 |
| 167 | 15m | QS-012 Bollinger Band reversion | -23.49 | — | — | 0.692 | 368 | -25.08 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 89779c69e8f6726a |
| 168 | 15m | QS-031 Confirmed swing-high/swing-low breakout | -23.73 | — | — | 0.796 | 498 | -25.08 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 9e785a5900c72fcf |
| 169 | 5m | QS-013 Z-score deviation reversion | -23.75 | — | — | 0.6 | 176 | -25.03 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | d51f9b5e2ac57e41 |
| 170 | 5m | QS-050 Trade-flow and price-displacement divergence | -23.92 | — | — | 0.297 | 130 | -24.39 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 67dd16640fcc55ba |
| 171 | 5m | QS-027 Chandelier stop-and-reverse | -23.92 | — | — | 0.206 | 70 | -25.28 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | ef8929b117a614c2 |
| 172 | 5m | QS-007 Higher-timeframe trend, lower-timeframe entries | -24.1 | — | — | 0.54 | 126 | -25.03 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 42b58bffe9d6eba1 |
| 173 | 5m | QS-048 Trade-flow exhaustion | -24.2 | — | — | 0.352 | 101 | -25.22 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | dd4934b630f6138a |
| 174 | 15m | QS-037 Compression inside a prior range | -24.25 | — | — | 0.708 | 309 | -25.17 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 49db8817e6d88d5e |
| 175 | 5m | QS-032 Trend structure continuation | -24.35 | — | — | 0.512 | 135 | -25.06 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | d0275ff9f7f11ba3 |
| 176 | 5m | QS-005 Time-series momentum | -24.37 | — | — | 0.355 | 90 | -25.07 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 418ef17fe4acd4a2 |
| 177 | 5m | QS-035 Range sweep and reversal | -24.39 | — | — | 0.473 | 97 | -25.01 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | dc44989f344ef96e |
| 178 | 1h | QS-032 Trend structure continuation | -24.53 | — | — | 0.421 | 106 | -25.02 | 2.03 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 1871db186bf5945b |
| 179 | 5m | QS-044 Cumulative volume delta divergence | -24.61 | — | — | 0.591 | 180 | -25.06 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | cabb924fd99f640d |
| 180 | 5m | QS-053 Price impact versus signed trade volume | -24.66 | — | — | 0.498 | 208 | -25.09 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | c922fe55b2d96e46 |
| 181 | 5m | QS-009 Volatility-adjusted momentum | -24.78 | — | — | 0.572 | 215 | -25.03 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 9d405627ea95bbb2 |
| 182 | 5m | QS-014 Anchored VWAP reversion (day anchor) | -24.93 | — | — | 0.356 | 102 | -25.04 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 6b210c6858b8076a |
| 183 | 5m | QS-043 Aggressive buy/sell trade-flow imbalance | -25.01 | — | — | 0.252 | 176 | -25.01 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | fb285e6c3eb485c2 |
| 184 | 15m | QS-053 Price impact versus signed trade volume | -25.02 | — | — | 0.608 | 439 | -25.02 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 30443569f5db12d4 |
| 185 | 5m | QS-008 Trend pullback continuation | -25.03 | — | — | 0.337 | 173 | -25.03 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 869c6c0f681b2602 |
| 186 | 5m | QS-012 Bollinger Band reversion | -25.04 | — | — | 0.494 | 255 | -25.06 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 2284bbdc460599d5 |
| 187 | 15m | QS-034 Support/resistance rejection | -25.05 | — | — | 0.14 | 58 | -25.05 | 2.0 | fila REJECT (pack 0/10 + 0/8 + 0/12 + 0/10 + 0/10) | 869d55459a21e2d7 |
| 188 | 15m | S02 Donchian + Flow Breakout | -25.45 | — | — | 0.944 | 677 | -49.21 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | b6dc3abb12963368 |
| 189 | 1h | D03 EMA 21/55 cross + ADX | -26.89 | -18.54 | — | 0.751 | 77 | 40.91 | 2.03 | KILLED 0/46 | 76c9378059a7a72f |
| 190 | 15m | smqe | -27.98 | -18.29 | — | 0.764 | 247 | 30.04 | 6.11 | SUSPENDED (sin OOS posible) | 28eb57a6b5b54e2a |
| 191 | 1d | 16_ttm_squeeze | -28.36 | -27.29 | — | 0.14 | 13 | -28.36 | 0.87 | SIN VEREDICTO | aad2259e13128112 |
| 192 | 1d | weekend-gap fade | -30.32 | -27.42 | — | 0.539 | 34 | 30.76 | 0.87 | KILLED 0/48 | f1f89505011e4bbe |
| 193 | 5m | smqe | -30.35 | -8.04 | — | 0.508 | 103 | 30.34 | 2.0 | SUSPENDED (sin OOS posible) | 89f0bbaef14cbf2a |
| 194 | 15m | id=121 | -32.36 | — | — | 0.676 | 282 | -33.6 | — | KILLED 0/37 (ruina por costes en intradia; ninguna celda pasa la bateria estandar) | 3d91371a976554bc |
| 195 | 1h | F73-1h double-bottom breakout | -34.42 | — | — | — | 131 | 41.83 | 2.03 | KILLED 0/100 | 66a293ca2e72ec77 |
| 196 | 1h | S01 Taker-Flow Drift Bands | -34.43 | — | — | 0.82 | 342 | -40.18 | 2.03 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 30cf4a07c3814ec6 |
| 197 | 1m | id=119 | -34.66 | — | — | 0.205 | 92 | -34.86 | — | KILLED 0/37 (ruina por costes en intradia; ninguna celda pasa la bateria estandar) | 045288fbe3452bb6 |
| 198 | 1h | ffs | -37.31 | — | — | 0.801 | 348 | -42.42 | — | KILLED (window-pick) | e85aa74274cd3f1e |
| 199 | 5m | sax | -37.84 | — | — | 0.537 | 500 | -38.84 | — | UNRUNNABLE (engine borrado; 49 artefactos huerfanos) | f214c67ab0a0fc01 |
| 200 | 1h | C33-1h TTM squeeze momentum | -39.17 | — | — | — | 698 | 52.92 | 2.03 | KILLED 0/100 | 4879588b99da63a1 |
| 201 | 15m | cvrmd | -40.26 | — | — | 0.769 | 341 | -43.37 | — | FRAGILE/SUSPENDED (PF ~1.02 historia completa) | d72c3cf61c7f4e85 |
| 202 | 4h | MACD histogram momentum | -40.9 | — | — | 0.8 | 111 | 55.01 | 2.03 | KILLED 0/48 | c369a033970af267 |
| 203 | 1h | ds5 | -41.98 | — | — | 0.913 | 1185 | -57.01 | — | SIN MEDIR A COSTOS REPO (preset author = costo cero) | bd348d97235bb48a |
| 204 | 5m | P19 London open fade | -42.21 | — | — | — | 315 | 42.58 | 2.0 | KILLED 0/48 | 0a9e5e4a7e25b684 |
| 205 | 15m | D11 Asian range breakout | -42.25 | 44.04 | — | 0.896 | 653 | 51.94 | 2.0 | KILLED 0/46 | e2bc291d5aadd515 |
| 206 | 15m | id=65 | -44.1 | — | — | 0.401 | 291 | -44.11 | — | SIN VEREDICTO | 99e1801ffc9bbfeb |
| 207 | 5m | S07 Funding Extreme Fade | -44.72 | — | — | 0.708 | 252 | -48.89 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 29a2e5f494b11a14 |
| 208 | 15m | P43 session extreme fade | -45.62 | — | — | — | 177 | 49.56 | 2.0 | KILLED 0/48 | 41f1705cdace611b |
| 209 | 1m | stochrsi_hma34 | -49.35 | 5.76 | — | 0.572 | 191 | -53.22 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 01092070e97c61b2 |
| 210 | 15m | id=74 | -49.98 | — | — | 0.655 | 373 | -52.7 | — | SIN VEREDICTO | d96ba952a4682d88 |
| 211 | 1h | emaadx | -53.15 | -40.76 | — | 0.825 | 233 | 77.8 | 6.09 | KILLED | 77dfda43aca269c7 |
| 212 | 15m | C41-15m Bollinger Band walk (long) | -54.49 | — | — | — | 447 | 58.57 | 2.0 | KILLED 0/100 | e4647a95c9d4b010 |
| 213 | 1h | E57-1h anchored-VWAP pullback (long) | -56.0 | — | — | — | 628 | 75.69 | 2.03 | KILLED 0/100 | 7e8a10b20089f5b6 |
| 214 | 1h | E65-1h volume-profile POC | -59.89 | — | — | — | 292 | 68.89 | 2.03 | KILLED 0/100 | 3b9bbe6a6767f102 |
| 215 | 1h | hmaaoadx | -60.27 | — | — | 0.613 | 835 | -60.9 | 6.11 | SIN VEREDICTO | 5666e45fecdc714a |
| 216 | 1h | 06_ema_pullback | -61.18 | 8.89 | — | 0.929 | 936 | -74.07 | 6.13 | SIN VEREDICTO | 28e28b634abf8183 |
| 217 | 15m | S04 VWAP Fade (range regime only) | -62.61 | — | — | 0.801 | 847 | -62.82 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | b6dc3abb12963368 |
| 218 | 1h | H92-1h RSI + MACD + EMA confluence (long) | -63.98 | — | — | — | 740 | 77.7 | 2.03 | KILLED 0/100 | b6d930e6c59a5559 |
| 219 | 1h | 18_logreg_walkforward | -64.9 | 4975.98 | — | 0.993 | 4520 | -96.75 | 6.13 | SIN VEREDICTO | 189104d2e1548020 |
| 220 | 1m | bb_squeeze_break | -65.1 | 16.01 | — | 0.588 | 286 | -67.31 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 4e45cab873586fc4 |
| 221 | 30m | D21 fast Supertrend(7,2.5) | -67.79 | -25.79 | — | 0.811 | 596 | 68.36 | 2.0 | KILLED 0/46 | f2a6b91da259748d |
| 222 | 1h | P09 LinReg slope + R2 | -68.68 | — | — | — | 872 | 79.59 | 2.03 | KILLED 0/48 | 2663e9040e7bec23 |
| 223 | 15m | P03 Donchian 20 breakout | -69.01 | — | — | — | 1240 | 73.44 | 2.0 | KILLED 0/48 | 8128f1260b8b6378 |
| 224 | 1h | 17_atr_vol_breakout | -70.29 | -55.06 | — | 0.766 | 374 | -83.19 | 6.13 | SIN VEREDICTO | 2f34c2bd38e00c7e |
| 225 | 1h | D49-1h Awesome Oscillator zero-cross | -70.83 | — | — | — | 464 | 80.31 | 2.03 | KILLED 0/100 | 05ab8f9a5feac3c6 |
| 226 | 5m | C41-5m Bollinger Band walk (long) | -71.91 | — | — | — | 1132 | 72.11 | 2.0 | KILLED 0/100 | 1894b701c654c8d2 |
| 227 | 15m | ffs | -72.33 | — | — | 0.847 | 1336 | -74.43 | — | KILLED (window-pick) | dadfd123db4f8448 |
| 228 | 15m | B25-15m Keltner breakout (long) | -72.95 | — | — | — | 721 | 76.16 | 2.0 | KILLED 0/100 | 32ff94aa8c55ccf7 |
| 229 | 15m | D49-15m Awesome Oscillator zero-cross | -74.03 | — | — | — | 1942 | 74.35 | 2.0 | KILLED 0/100 | 91fb0937449b907d |
| 230 | 15m | S06 Session Range Breakout (UTC) | -75.47 | — | — | 0.76 | 730 | -76.04 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | b6dc3abb12963368 |
| 231 | 1m | vwap_cross_ema21 | -77.02 | -33.32 | — | 0.321 | 264 | -77.89 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 9d713c890c02f0e4 |
| 232 | 1h | ds2 | -77.08 | — | — | 0.819 | 1363 | -82.15 | — | SIN MEDIR A COSTOS REPO (preset author = costo cero) | 5c359379b06a41d1 |
| 233 | 5m | id=80 | -77.85 | — | — | 0.457 | 361 | -79.36 | — | SIN VEREDICTO | 40839e8fb189420e |
| 234 | 15m | F73-15m double-bottom breakout | -79.28 | — | — | — | 796 | 80.62 | 2.0 | KILLED 0/100 | 13c63093026103aa |
| 235 | 15m | id=67 | -81.23 | — | — | 0.893 | 4415 | -83.8 | — | SIN VEREDICTO | 970202ce140f2ced |
| 236 | 1h | sax | -82.23 | — | — | 0.937 | 3181 | -85.88 | — | UNRUNNABLE (engine borrado; 49 artefactos huerfanos) | 1d95815493a2ec34 |
| 237 | 1m | ema8_21_adx | -84.99 | -21.67 | — | 0.496 | 417 | -85.06 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | a2e8dc5d12c52bf5 |
| 238 | 1h | 02_order_block | -85.95 | -54.01 | — | 0.944 | 1070 | -90.82 | 6.13 | SIN VEREDICTO | 461121aac27e958b |
| 239 | 5m | G83-5m funding-timestamp run-up (long) | -86.33 | — | — | — | 2190 | 86.84 | 2.0 | KILLED 0/100 | 36267c75f95fb98b |
| 240 | 1h | ds6 | -86.38 | — | — | 0.503 | 623 | -86.42 | — | SIN VEREDICTO | e917dd60fa38a494 |
| 241 | 15m | S03 Squeeze Release | -87.52 | — | — | 0.651 | 814 | -88.44 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | b6dc3abb12963368 |
| 242 | 1m | supertrend_10_2_ema200 | -87.85 | -31.09 | — | 0.429 | 431 | -88.08 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | a4b29ac3a374ad62 |
| 243 | 1m | scalpwave | -88.26 | -16.21 | — | 0.723 | 1871 | -96.23 | — | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) | 628e8d2fdd6fcbb9 |
| 244 | 15m | fingrad | -88.55 | 20.78 | — | 0.787 | 2944 | 89.57 | 6.09 | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) | 23f80b1aa54ed56d |
| 245 | 15m | S05 HTF Trend Pullback (RSI-2) | -88.58 | — | — | 0.689 | 1990 | -88.84 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | b6dc3abb12963368 |
| 246 | 1h | trendmagic | -90.28 | — | — | 1.029 | 1632 | -93.86 | 6.13 | KILLED (PF ~1.0-1.03 en BTC 1h, ETH 1h, SOL 1h; pierde a B&H por ordenes de magnitud; DD -87% a -97%; 20/20 tests sinteticos PASS) | ab2fca42179d99c9 |
| 247 | 3m | id=122 | -90.61 | — | — | 0.247 | 608 | -90.61 | — | KILLED 0/37 (ruina por costes en intradia; ninguna celda pasa la bateria estandar) | 0217abd952ba9480 |
| 248 | 15m | 02_order_block | -90.97 | 622.41 | — | 0.96 | 3977 | -94.88 | 6.15 | SIN VEREDICTO | 4546f7beb12740a5 |
| 249 | 15m | S01 Taker-Flow Drift Bands | -91.15 | — | — | 0.846 | 1571 | -92.25 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | b6dc3abb12963368 |
| 250 | 15m | G83-15m funding-timestamp run-up (long) | -91.38 | — | — | — | 2189 | 91.83 | 2.0 | KILLED 0/100 | 79431a6d511a6813 |
| 251 | 15m | id=15 | -91.74 | — | — | 0.721 | 1143 | -92.28 | — | SIN VEREDICTO | 939072b175a4e69b |
| 252 | 1m | kama10_er | -92.11 | -24.56 | — | 0.469 | 583 | -92.24 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 18fa49a498a87f8a |
| 253 | 5m | S06 Session Range Breakout (UTC) | -93.01 | — | — | 0.62 | 793 | -93.17 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 29a2e5f494b11a14 |
| 254 | 1h | P13 VWAP reversion | -93.13 | — | — | — | 1330 | 93.69 | 2.03 | KILLED 0/48 | 26347694cfd0636a |
| 255 | 1m | hma16_turn_hma55 | -93.16 | 21.67 | — | 0.497 | 723 | -93.23 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 6c990ece04ed9dd0 |
| 256 | 1h | 05_asian_sweep | -93.25 | -69.22 | — | 0.859 | 1377 | -95.25 | 6.13 | SIN VEREDICTO | 65fd8a716acd4823 |
| 257 | 5m | B25-5m Keltner breakout (long) | -93.37 | — | — | — | 2273 | 93.56 | 2.0 | KILLED 0/100 | 07f61c37e0916a2a |
| 258 | 15m | S09 Liquidity Sweep Reversal | -93.53 | — | — | 0.622 | 939 | -93.67 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | b6dc3abb12963368 |
| 259 | 1m | dema10_30_rsi | -93.6 | -9.57 | — | 0.489 | 660 | -93.76 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 4f286f00f7e14a76 |
| 260 | 1h | 08_donchian_turtle | -94.45 | -71.35 | — | 0.884 | 1486 | -95.67 | 6.13 | SIN VEREDICTO | c6f7d35df638f7eb |
| 261 | 1h | id=13 | -94.71 | -90.9 | — | 0.74 | 1480 | -95.84 | — | SIN VEREDICTO | 05ffda4a157f02ea |
| 262 | 5m | S10 Vol-Targeted Time-Series Momentum | -94.83 | — | — | 0.829 | 2182 | -96.2 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 29a2e5f494b11a14 |
| 263 | 15m | 05_asian_sweep | -94.89 | -51.32 | — | 0.868 | 2047 | -96.51 | 6.15 | SIN VEREDICTO | 0aaa569e5d24e23a |
| 264 | 1m | ema5_13_x_ema50 | -95.79 | -26.25 | — | 0.522 | 704 | -95.88 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 3a850412dfd1dde1 |
| 265 | 1m | S06 Session Range Breakout (UTC) | -96.21 | — | — | 0.461 | 839 | -96.28 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 734d9552bb5d95b2 |
| 266 | 1m | ema_ribbon_pullback | -96.24 | -19.06 | — | 0.517 | 763 | -96.24 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 054b8adec42bf12f |
| 267 | 5m | id=53 | -96.3 | — | — | 0.542 | 711 | -96.35 | — | SIN VEREDICTO | a53e5fd8df72a13d |
| 268 | 15m | H92-15m RSI + MACD + EMA confluence (long) | -96.46 | — | — | — | 3041 | 96.53 | 2.0 | KILLED 0/100 | 76c34d14318d2897 |
| 269 | 15m | 15_squeeze_rank_breakout | -96.62 | -12.87 | — | 0.93 | 2953 | -98.5 | 6.15 | SIN VEREDICTO | 79b411f3b092e683 |
| 270 | 1m | ema20_wick_pullback | -97.22 | -9.56 | — | 0.545 | 869 | -97.37 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | abce86298d090831 |
| 271 | 1m | vol_spike_tema_momo | -97.4 | -20.63 | — | 0.596 | 865 | -97.48 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | b014f299156b3cea |
| 272 | 1m | macd_6_19_5_ema100 | -97.54 | 26.32 | — | 0.514 | 988 | -97.62 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 6491fc9ab794844c |
| 273 | 1m | keltner_break_hma | -97.61 | -13.27 | — | 0.534 | 899 | -97.67 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 83456e721669aaa2 |
| 274 | 5m | E65-5m volume-profile POC | -97.62 | — | — | — | 3424 | 97.69 | 2.0 | KILLED 0/100 | 24173bade2d79244 |
| 275 | 1m | donchian20_adx | -97.76 | -22.04 | — | 0.504 | 898 | -97.79 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 22d9fc72682f610e |
| 276 | 1h | 03_breaker_block | -97.78 | -41.67 | — | 0.908 | 2970 | -99.22 | 6.13 | SIN VEREDICTO | 0134f607450be5a9 |
| 277 | 15m | E57-15m anchored-VWAP pullback (long) | -97.81 | — | — | — | 2650 | 98.02 | 2.0 | KILLED 0/100 | 0728a4d094c52323 |
| 278 | 15m | 06_ema_pullback | -98.0 | 64.39 | — | 0.963 | 4006 | -99.39 | 6.15 | SIN VEREDICTO | f0c030322ac92b20 |
| 279 | 1h | 13_vwap_fade | -98.05 | -2.14 | — | 0.953 | 3555 | -99.24 | 6.13 | SIN VEREDICTO | a3cd5e64b1daa808 |
| 280 | 5m | F73-5m double-bottom breakout | -98.33 | — | — | — | 2728 | 98.33 | 2.0 | KILLED 0/100 | 4e65fe5aba2df070 |
| 281 | 1h | 19_hmm_regime_switch | -98.48 | -93.01 | — | 0.857 | 1379 | -99.5 | 6.13 | SIN VEREDICTO | 94f2c064054e9eea |
| 282 | 1m | S07 Funding Extreme Fade | -98.7 | — | — | 0.58 | 1258 | -98.71 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 734d9552bb5d95b2 |
| 283 | 15m | C33-15m TTM squeeze momentum | -98.84 | — | — | — | 2888 | 98.86 | 2.0 | KILLED 0/100 | 53729b263c8f0eb3 |
| 284 | 1h | 11_bb_mean_revert | -98.89 | -71.25 | — | 0.942 | 2960 | -99.71 | 6.13 | SIN VEREDICTO | 2ccd2a8923bc0ab4 |
| 285 | 1h | 14_ou_stationary_fade | -98.9 | -97.57 | — | 0.625 | 718 | -99.04 | 6.13 | SIN VEREDICTO | 8fd71461b1ea5198 |
| 286 | 5m | S02 Donchian + Flow Breakout | -99.04 | — | — | 0.752 | 1850 | -99.19 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 29a2e5f494b11a14 |
| 287 | 5m | id=70 | -99.09 | — | — | 0.774 | 3601 | -99.13 | — | SIN VEREDICTO | 125a8d2017875279 |
| 288 | 5m | rsi7_meanrev_ema200 | -99.1 | 25.36 | — | 0.699 | 3471 | -99.15 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 2c7966b39b4df0b7 |
| 289 | 5m | S04 VWAP Fade (range regime only) | -99.25 | — | — | 0.748 | 2683 | -99.27 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 29a2e5f494b11a14 |
| 290 | 3m | id=118 | -99.37 | — | — | 0.154 | 2516 | -99.37 | — | KILLED 0/37 (ruina por costes en intradia; ninguna celda pasa la bateria estandar) | 1e13fba43c681530 |
| 291 | 15m | 17_atr_vol_breakout | -99.48 | -96.73 | — | 0.549 | 1663 | -99.51 | 6.15 | SIN VEREDICTO | 0e73c72daf6d6a7c |
| 292 | 1h | ds9 | -99.63 | — | — | 0.771 | 2880 | -99.68 | — | SIN VEREDICTO | 330ad867bd1f8d9f |
| 293 | 1h | 12_zscore_fade | -99.64 | -98.97 | — | 0.795 | 960 | -99.78 | 6.13 | SIN VEREDICTO | f62c7d5aafb6930f |
| 294 | 15m | 07_adx_di_trend | -99.68 | -23.24 | — | 0.878 | 4972 | -99.84 | 6.15 | SIN VEREDICTO | ba2050460f75b672 |
| 295 | 15m | ema921 | -99.71 | 1394.04 | — | 0.954 | 9905 | -99.9 | 6.17 | KILLED 0/101 (ninguna celda pasa la bateria; las 2 con PF>1.2 mueren por CI bootstrap y por B&H; ruina por coste de giro en 1m-1h; 1d sin muestra) | abc036cc36e2849c |
| 296 | 1h | 07_adx_di_trend | -99.71 | -98.66 | — | 0.783 | 1386 | -99.81 | 6.13 | SIN VEREDICTO | 617ed42aa0980acd |
| 297 | 30m | Q37 Keltner breakout | -99.76 | — | — | — | 4222 | 99.77 | 2.0 | KILLED 0/42 | 4ce424a180ab9670 |
| 298 | 15m | 14_ou_stationary_fade | -99.83 | -95.54 | — | 0.92 | 2959 | -99.92 | 6.15 | SIN VEREDICTO | fe588401976bce7b |
| 299 | 15m | Q43 PSAR reversal | -99.84 | — | — | — | 5860 | 99.84 | 2.0 | KILLED 0/42 | 14e7e6dd14206d6f |
| 300 | 15m | P50 MTF confluence | -99.86 | — | — | — | 7033 | 99.86 | 2.0 | KILLED 0/48 | 29efbee27fe03581 |
| 301 | 1h | 04_pdh_sweep | -99.88 | -99.11 | — | 0.746 | 1775 | -99.9 | 6.13 | SIN VEREDICTO | 7e370b07f6528c72 |
| 302 | 5m | S10 Supertrend + 1h EMA50 slope | -99.89 | -51.76 | — | 0.734 | 4324 | 99.89 | 2.0 | KILLED 0/46 | d6801d06e5155c64 |
| 303 | 5m | S03 Squeeze Release | -99.89 | — | — | 0.63 | 1934 | -99.9 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 29a2e5f494b11a14 |
| 304 | 1m | tema20_turn_ema100 | -99.9 | -14.09 | — | 0.404 | 1680 | -99.9 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | ea92a8b653526184 |
| 305 | 15m | 12_zscore_fade | -99.9 | -92.04 | — | 0.926 | 3957 | -99.95 | 6.15 | SIN VEREDICTO | 36c1914c7c52d88e |
| 306 | 3m | P33 RSI 50 cross | -99.91 | — | — | — | 6492 | 99.91 | — | KILLED 0/48 | 5a44bbd82e7ab2d6 |
| 307 | 15m | Q31 MACD histogram, S/R | -99.91 | — | — | — | 4652 | 99.91 | 2.0 | KILLED 0/42 | c9b25dac593875b1 |
| 308 | 1m | zlema12_26_cross | -99.91 | 31.62 | — | 0.522 | 1847 | -99.91 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 5181634e74960031 |
| 309 | 1m | tema9_21_cross | -99.94 | 31.33 | — | 0.514 | 1926 | -99.94 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 05fa7a3989f6e844 |
| 310 | 15m | 08_donchian_turtle | -99.96 | -72.96 | — | 0.89 | 5993 | -99.97 | 6.15 | SIN VEREDICTO | 3d9571a10aa9c624 |
| 311 | 15m | 04_pdh_sweep | -99.96 | -98.74 | — | 0.787 | 3214 | -99.97 | 6.15 | SIN VEREDICTO | e2c9bff5811a70c1 |
| 312 | 5m | D49-5m Awesome Oscillator zero-cross | -99.97 | — | — | — | 5908 | 99.97 | 2.0 | KILLED 0/100 | 794c0ab695484537 |
| 313 | 15m | 10_rsi2_connors | -99.97 | 1023.76 | — | 0.829 | 9512 | -99.97 | 6.15 | SIN VEREDICTO | faf3a776205c0662 |
| 314 | 15m | VWAP deviation reversion | -99.98 | -63.3 | — | 0.597 | 6200 | 99.98 | 2.0 | KILLED 0/48 | 3d977bd5fdb24204 |
| 315 | 5m | id=9 | -99.98 | — | — | 0.596 | 2036 | -99.98 | — | SIN VEREDICTO | 561f30aa6474f8f3 |
| 316 | 5m | C33-5m TTM squeeze momentum | -99.99 | — | — | — | 7192 | 99.99 | 2.0 | KILLED 0/100 | 123925165cc46298 |
| 317 | 1m | hma9_21_cross | -99.99 | 67.18 | — | 0.439 | 2485 | -99.99 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 45cad897ccc88719 |
| 318 | 5m | S09 Liquidity Sweep Reversal | -99.99 | — | — | 0.638 | 2600 | -99.99 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 29a2e5f494b11a14 |
| 319 | 15m | sax | -99.99 | — | — | 0.902 | 12691 | -99.99 | — | UNRUNNABLE (engine borrado; 49 artefactos huerfanos) | 26caa8c5e4563a18 |
| 320 | 5m | E57-5m anchored-VWAP pullback (long) | -99.99 | — | — | — | 8236 | 99.99 | 2.0 | KILLED 0/100 | 2307e026eeeb322e |
| 321 | 5m | id=120 | -99.99 | — | — | 0.549 | 2821 | -99.99 | — | KILLED 0/37 (ruina por costes en intradia; ninguna celda pasa la bateria estandar) | ba0f14004fbc8c60 |
| 322 | 15m | 19_hmm_regime_switch | -100.0 | -97.16 | — | 0.888 | 5773 | -100.0 | 6.15 | SIN VEREDICTO | b7bab11d144e5ffd |
| 323 | 15m | id=117 | -100.0 | — | — | 0.28 | 5146 | -100.0 | — | KILLED 0/37 (ruina por costes en intradia; ninguna celda pasa la bateria estandar) | c7b48df5c9af2381 |
| 324 | 5m | H92-5m RSI + MACD + EMA confluence (long) | -100.0 | — | — | — | 9531 | 100.0 | 2.0 | KILLED 0/100 | 082fb4ed5d471c0d |
| 325 | 5m | S05 HTF Trend Pullback (RSI-2) | -100.0 | — | — | 0.432 | 4479 | -100.0 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 29a2e5f494b11a14 |
| 326 | 15m | 09_macd_momentum | -100.0 | 180.35 | — | 0.951 | 10674 | -100.0 | 6.15 | SIN VEREDICTO | d0e18ec3dd990d35 |
| 327 | 1h | 20_gbm_walkforward | -100.0 | -44.66 | — | 0.965 | 9699 | -100.0 | 6.13 | SIN VEREDICTO | 4fd912b238550e7d |
| 328 | 1m | Q07 DI cross, ADX>25 | -100.0 | — | — | — | 10005 | 100.0 | 2.0 | KILLED 0/42 | 60a2a9de7ad41206 |
| 329 | 15m | 16_ttm_squeeze | -100.0 | -56.37 | — | 0.964 | 10173 | -100.0 | 6.15 | SIN VEREDICTO | e798bd564a3358b9 |
| 330 | 5m | EMA 5/13 volume-hour scalp | -100.0 | -36.15 | — | 0.303 | 6476 | 100.0 | 2.0 | KILLED 0/48 | 3a487848b68b17c2 |
| 331 | 5m | stochrsi_hma34 | -100.0 | -51.81 | — | 0.826 | 5013 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 58f80a4e5fc13634 |
| 332 | 15m | Q50 stochastic cross, S/R | -100.0 | — | — | — | 10928 | 100.0 | 2.0 | KILLED 0/42 | 2eb5711049ca4fa5 |
| 333 | 15m | scalpwave | -100.0 | -97.83 | — | 0.821 | 10477 | -100.0 | — | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) | b99fd9a5ef57871c |
| 334 | 15m | 11_bb_mean_revert | -100.0 | -87.28 | — | 0.85 | 11692 | -100.0 | 6.15 | SIN VEREDICTO | e75883623ecc476f |
| 335 | 15m | 03_breaker_block | -100.0 | -94.08 | — | 0.903 | 11802 | -100.0 | 6.15 | SIN VEREDICTO | d3ec9d168a4cd14b |
| 336 | 5m | S01 Taker-Flow Drift Bands | -100.0 | — | — | 0.633 | 4920 | -100.0 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 29a2e5f494b11a14 |
| 337 | 1m | Q16 DI cross, ADX>25 | -100.0 | — | — | — | 12595 | 100.0 | 2.0 | KILLED 0/42 | 7889b45cf034d8de |
| 338 | 3m | id=69 | -100.0 | — | — | 0.659 | 10236 | -100.0 | — | SIN VEREDICTO | 488f78102dd33a64 |
| 339 | 5m | id=66 | -100.0 | — | — | 0.901 | 20687 | -100.0 | — | SIN VEREDICTO | 1d001ccb1e012d05 |
| 340 | 5m | id=116 | -100.0 | — | — | 0.782 | 8502 | -100.0 | — | KILLED 0/37 (ruina por costes en intradia; ninguna celda pasa la bateria estandar) | 38a90613e50e8800 |
| 341 | 3m | Q45 Supertrend | -100.0 | — | — | — | 16007 | 100.0 | — | KILLED 0/42 | 4e49116a1483759e |
| 342 | 15m | id=27 | -100.0 | — | — | 0.162 | 2220 | -100.0 | — | SIN VEREDICTO | 867e639a1322ed51 |
| 343 | 5m | scalpwave | -100.0 | -98.23 | — | 0.783 | 16008 | -100.0 | — | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) | a3ba999fbaa607f5 |
| 344 | 15m | 18_logreg_walkforward | -100.0 | 40.24 | — | 0.95 | 19244 | -100.0 | 6.15 | SIN VEREDICTO | 13075ac72ab7151f |
| 345 | 3m | Q10 Bollinger breakout | -100.0 | — | — | — | 16656 | 100.0 | — | KILLED 0/42 | 51e757c144076762 |
| 346 | 5m | id=40 | -100.0 | — | — | 0.646 | 5739 | -100.0 | — | SIN VEREDICTO | aa8ae6e0dd6d7c60 |
| 347 | 1m | S03 Squeeze Release | -100.0 | — | — | 0.422 | 6177 | -100.0 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 734d9552bb5d95b2 |
| 348 | 5m | ema8_21_adx | -100.0 | -94.51 | — | 0.83 | 12055 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 0c1f2ea6a2a29edf |
| 349 | 5m | supertrend_10_2_ema200 | -100.0 | 817.2 | — | 0.854 | 13726 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 0c1cde06b960faf5 |
| 350 | 5m | bb_squeeze_break | -100.0 | 134.59 | — | 0.874 | 13731 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 1cc6dfd6d252dccb |
| 351 | 3m | S20 Heikin-Ashi flip | -100.0 | 9.64 | — | 0.526 | 26328 | 100.0 | — | KILLED 0/46 | beb15589cdb2277b |
| 352 | 5m | ema_ribbon_pullback | -100.0 | 523.81 | — | 0.85 | 23921 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 022b89d74ae68e90 |
| 353 | 5m | ema5_13_x_ema50 | -100.0 | 39748.7 | — | 0.855 | 27612 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 02b9558516640e3f |
| 354 | 5m | tema9_21_cross | -100.0 | 451.29 | — | 0.783 | 61951 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 076d8e8eaab73699 |
| 355 | 5m | hma9_21_cross | -100.0 | -73.09 | — | 0.693 | 80038 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 0d3419f10c45ce5d |
| 356 | 5m | ema20_wick_pullback | -100.0 | 320.84 | — | 0.81 | 29095 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 0d810380f4d3610d |
| 357 | 5m | keltner_break_hma | -100.0 | 985.91 | — | 0.937 | 27882 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 0e65bca180992c19 |
| 358 | 5m | donchian20_adx | -100.0 | -99.78 | — | 0.86 | 24708 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 13958e16af9cc07a |
| 359 | 1m | P39 CVD proxy | -100.0 | — | — | — | 290139 | 100.0 | 2.0 | KILLED 0/48 | 27c3aaf8062cd8b0 |
| 360 | 1m | S03 RSI(2) mean reversion | -100.0 | 4166.76 | — | 0.116 | 54708 | 100.0 | 2.0 | KILLED 0/46 | 2981e2a8fd579f43 |
| 361 | 5m | dema10_30_rsi | -100.0 | 72803.85 | — | 0.868 | 24567 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 29cfe69f7ffd21e5 |
| 362 | 5m | kama10_er | -100.0 | -96.13 | — | 0.795 | 16411 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 2d9af55d76da711f |
| 363 | 1m | Q18 Ichimoku breakout | -100.0 | — | — | — | 80855 | 100.0 | 2.0 | KILLED 0/42 | 2e3a0d4c99c37991 |
| 364 | 5m | hma16_turn_hma55 | -100.0 | 341.07 | — | 0.758 | 25121 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 3dc8130fffafea18 |
| 365 | 5m | macd_6_19_5_ema100 | -100.0 | 3974.02 | — | 0.854 | 34658 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 4d088e7f7d7fe9f7 |
| 366 | 5m | vol_spike_tema_momo | -100.0 | -66.82 | — | 0.906 | 23982 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 4f499932e092eeaf |
| 367 | 5m | tema20_turn_ema100 | -100.0 | 9058.95 | — | 0.748 | 57719 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 5b17642c00317494 |
| 368 | 1m | S01 Taker-Flow Drift Bands | -100.0 | — | — | 0.41 | 25876 | -100.0 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 734d9552bb5d95b2 |
| 369 | 1m | S02 Donchian + Flow Breakout | -100.0 | — | — | 0.483 | 9585 | -100.0 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 734d9552bb5d95b2 |
| 370 | 1m | S04 VWAP Fade (range regime only) | -100.0 | — | — | 0.515 | 13340 | -100.0 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 734d9552bb5d95b2 |
| 371 | 1m | S05 HTF Trend Pullback (RSI-2) | -100.0 | — | — | 0.121 | 18450 | -100.0 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 734d9552bb5d95b2 |
| 372 | 1m | S09 Liquidity Sweep Reversal | -100.0 | — | — | 0.291 | 10412 | -100.0 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 734d9552bb5d95b2 |
| 373 | 1m | S10 Vol-Targeted Time-Series Momentum | -100.0 | — | — | 0.45 | 11744 | -100.0 | 2.0 | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | 734d9552bb5d95b2 |
| 374 | 1m | id=68 | -100.0 | — | — | 0.251 | 27413 | -100.0 | — | SIN VEREDICTO | 76bfaa00b89c60c0 |
| 375 | 5m | zlema12_26_cross | -100.0 | -83.64 | — | 0.738 | 60333 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | 7ecb0bf005feb9ab |
| 376 | 1m | sax | -100.0 | — | — | 0.54 | 125195 | -100.0 | — | UNRUNNABLE (engine borrado; 49 artefactos huerfanos) | 7feaf8c656199759 |
| 377 | 15m | 20_gbm_walkforward | -100.0 | 2624.98 | — | 0.829 | 39857 | -100.0 | 6.15 | SIN VEREDICTO | a7ebd850eea78d74 |
| 378 | 5m | ema921 | -100.0 | 1154.7 | — | 0.908 | 30627 | -100.0 | 6.15 | KILLED 0/101 (ninguna celda pasa la bateria; las 2 con PF>1.2 mueren por CI bootstrap y por B&H; ruina por coste de giro en 1m-1h; 1d sin muestra) | bca8d364dc1b0f9f |
| 379 | 1m | ema921 | -100.0 | -99.99 | — | 0.461 | 92126 | -100.0 | 3.75 | KILLED 0/101 (ninguna celda pasa la bateria; las 2 con PF>1.2 mueren por CI bootstrap y por B&H; ruina por coste de giro en 1m-1h; 1d sin muestra) | c5bf4c8cd53fd2a0 |
| 380 | 5m | vwap_cross_ema21 | -100.0 | 315.39 | — | 0.723 | 17892 | -100.0 | — | KILLED 0/120 (PF neto 0.32-0.94, net -100% a -4.5%, OOS PF<1 salvo 1 celda degenerada inf/16 trades; zero-cost PF max 1.1195 < gate 1.2: sin filo bruto sobre el gate + ruina por turnover a 11 bps; paridad de senal 100/100 vs fuente adjunta, self-test 40/40, 120 artefactos verify bit-a-bit) | d16c347b28da89a3 |
