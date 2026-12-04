# Índice legible de estrategias con backtest

Generado con: `python code/_build_indice_legible.py`. Una entrada por backtest guardado en el registro.

## Cómo leer esto (lenguaje normal)

- **Estrategia** = una regla con nombre (ej. «reversión de residuo contra la canasta»).
- **Mercado** = el par y el timeframe donde se corrió. La misma regla puede correr en BTC 1h, ETH 1h, SOL 1h…; cada una es un backtest distinto.
- **Artefacto** = el fichero `results/runs/<id>.json` con los números reales. Un número solo existe si su artefacto se puede verificar (`python code/vrun.py verify <id>`).
- **Retorno** = ganancia/pérdida total del backtest. **PF** = factor de beneficio (ganancias brutas / pérdidas brutas; arriba de 1.2 es el objetivo). **n** = número de operaciones cerradas. **MaxDD** = peor caída desde el máximo.
- **Veredicto** = por qué se aceptó o rechazó. «KILLED» = no sirve. «Sin veredicto» = se midió pero no se evaluó con la batería completa.

## Cómo se corren los backtests (contrato de ejecución)

- Las señales se calculan sobre velas **cerradas**; las órdenes se ejecutan en la **apertura de la vela siguiente** (salvo packs que declaran explícitamente ejecución al cierre).
- Costes estándar de la casa: **5 bps de comisión + 0.5 bps de deslizamiento por lado = 11 bps ida y vuelta**. Los packs extranjeros que usaban otros costes se re-miden a 11 bps cuando es posible.
- En perps se cobra **funding** en cada liquidación real, si el engine lo modela; cuando no, se declara como limitación.
- Empate stop/target en la misma vela: **el stop gana**. Salto por encima del stop: se llena en la apertura.
- Una celda solo se promociona si pasa la batería: significancia bootstrap (G1), muestra suficiente (G2), consistencia fuera de muestra (G3), estabilidad mensual (G4), alfa sobre buy & hold (G5), no concentrarse en pocas operaciones (G6), no ser el mejor de muchos intentos al azar (G7), resistir el doble de costes (G8), drawdown/apalancamiento seguros (G9), pre-registro (G10) y tasa de acierto creíble (G11).
- Todo número se lee de un artefacto verificado. Los valores degenerados (retornos astronómicos por bugs de sizing) se marcan como «no citar».

## Familias

| Familia | Estrategias | Pass | Rechazadas / sin veredicto |
|---|---:|---:|---|
| risk_sized_book | 787 | 0 | 787 |
| llm_pack | 424 | 0 | 424 |
| pack_S01-S10_taker_flow | 272 | 0 | 272 |
| pack20 | 166 | 0 | 166 |
| scalp_ma_suite | 120 | 0 | 120 |
| quantpack_v3 | 99 | 0 | 99 |
| trend_ema_crossover | 97 | 0 | 97 |
| p100screen | 87 | 0 | 87 |
| deepseek_ds1-ds5 | 53 | 0 | 53 |
| tspider_store | 51 | 0 | 51 |
| qwen50 | 46 | 0 | 46 |
| deepseek_ds6-ds10 | 40 | 0 | 40 |
| trend_hma_ao_adx | 37 | 0 | 37 |
| strategies_101_150 | 36 | 0 | 36 |
| qs096 | 35 | 0 | 35 |
| sax_scalper | 31 | 0 | 31 |
| smc_composite | 28 | 0 | 28 |
| minimax_multi_pair | 20 | 0 | 20 |
| ffs | 20 | 0 | 20 |
| pivot_box_breakout | 19 | 0 | 19 |
| vwap_cvd_divergence | 19 | 0 | 19 |
| cien | 14 | 0 | 14 |
| scalp_wave | 14 | 0 | 14 |
| trend_ema_adx | 13 | 0 | 13 |
| qs097 | 12 | 0 | 12 |
| trend_hma_simple | 11 | 0 | 11 |
| llm_pack_shortlist | 10 | 2 | 8 |
| qwen_cards | 6 | 0 | 6 |
| htffvg | 6 | 0 | 6 |
| smqe11 | 5 | 0 | 5 |
| fvg_system | 4 | 0 | 4 |
| grid_neutral | 3 | 0 | 3 |
| prespecified_candidates | 3 | 0 | 3 |
| xs_factor | 3 | 0 | 3 |
| trend_magic_cci_atr | 3 | 0 | 3 |
| xs_relative_value | 2 | 0 | 2 |
| smcrot | 1 | 0 | 1 |
| portfolio_momentum | 1 | 0 | 1 |
| ml4tfund | 1 | 0 | 1 |
| ewexh | 1 | 0 | 1 |
| rsi_mean_reversion | 1 | 0 | 1 |
| ml_cross_sectional | 1 | 0 | 1 |
| xs_funding_filter | 1 | 0 | 1 |
| capfloor | 1 | 0 | 1 |

---

## Familia: risk_sized_book

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| Moving-average trend continuation | ETHUSDT 5m | 119.89% | 1.31 | 489.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `35580b18a43c357b` |
| Moving-average trend continuation | BTCUSDT 15m | 44.89% | 1.29 | 252.00 | -20.70% | Rechazada: su fila dentro del pack falló los controles. | `15a86e9f500f2612` |
| Moving-average trend continuation | SOLUSDT 15m | 43.65% | 1.29 | 203.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `6cef67892f5c1402` |
| Moving-average trend continuation | HYPEUSDT 15m | 35.47% | 1.25 | 313.00 | -21.88% | Rechazada: su fila dentro del pack falló los controles. | `5fcd43b88a1d6abf` |
| Moving-average trend continuation | HYPEUSDT 1h | 27.79% | 1.74 | 72.00 | -7.58% | Rechazada: su fila dentro del pack falló los controles. | `1b8a119240535015` |
| Moving-average trend continuation | SUIUSDT 15m | 17.68% | 1.14 | 285.00 | -22.30% | Rechazada: su fila dentro del pack falló los controles. | `3b0d21798b2c02f2` |
| Moving-average trend continuation | JUPUSDT 1h | 9.89% | 1.15 | 117.00 | -17.08% | Rechazada: su fila dentro del pack falló los controles. | `ab0fe922464903c6` |
| Moving-average trend continuation | SUIUSDT 1h | 0.80% | 1.03 | 63.00 | -14.25% | Rechazada: su fila dentro del pack falló los controles. | `0beb1eae85f709be` |
| Moving-average trend continuation | ETHUSDT 1h | -2.09% | 0.97 | 131.00 | -20.44% | Rechazada: su fila dentro del pack falló los controles. | `ca7b6760a2a793df` |
| Moving-average trend continuation | BTCUSDT 1h | -5.99% | 0.86 | 71.00 | -19.05% | Rechazada: su fila dentro del pack falló los controles. | `09a24fd4d1fafae1` |
| Moving-average trend continuation | SOLUSDT 5m | -6.75% | 0.94 | 248.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `42d192fb81b85bfd` |
| Moving-average trend continuation | SUIUSDT 5m | -8.98% | 0.90 | 211.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `a88d41b42cd88f48` |
| Moving-average trend continuation | BTCUSDT 5m | -12.30% | 0.83 | 174.00 | -25.20% | Rechazada: su fila dentro del pack falló los controles. | `d11d828301f3d204` |
| Moving-average trend continuation | SOLUSDT 1h | -13.59% | 0.54 | 69.00 | -18.21% | Rechazada: su fila dentro del pack falló los controles. | `423bc0ed2a02ab74` |
| Moving-average trend continuation | JUPUSDT 15m | -15.26% | 0.82 | 264.00 | -22.84% | Rechazada: su fila dentro del pack falló los controles. | `27dd187d71fc5bb0` |
| Moving-average trend continuation | ETHUSDT 15m | -15.43% | 0.85 | 237.00 | -25.17% | Rechazada: su fila dentro del pack falló los controles. | `ab2b9e2ef90a124f` |
| Moving-average trend continuation | HYPEUSDT 5m | -21.36% | 0.48 | 114.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `cc28affaed9464d6` |
| Moving-average trend continuation | JUPUSDT 5m | -22.01% | 0.61 | 119.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `01875c2997fe388b` |
| EMA alignment with volatility confirmation | HYPEUSDT 15m | 39.34% | 1.26 | 356.00 | -19.35% | Rechazada: su fila dentro del pack falló los controles. | `bc53ded2edf08db5` |
| EMA alignment with volatility confirmation | HYPEUSDT 1h | 24.95% | 1.50 | 80.00 | -8.92% | Rechazada: su fila dentro del pack falló los controles. | `2e11749ccdc9d13b` |
| EMA alignment with volatility confirmation | SOLUSDT 1h | 23.65% | 1.29 | 240.00 | -19.52% | Rechazada: su fila dentro del pack falló los controles. | `5f1b8101c21825c5` |
| EMA alignment with volatility confirmation | JUPUSDT 1h | 19.91% | 1.18 | 241.00 | -18.69% | Rechazada: su fila dentro del pack falló los controles. | `5740a5c4b14e7bd9` |
| EMA alignment with volatility confirmation | SUIUSDT 1h | -2.20% | 0.97 | 236.00 | -18.39% | Rechazada: su fila dentro del pack falló los controles. | `aa21b45cb932d064` |
| EMA alignment with volatility confirmation | BTCUSDT 1h | -5.85% | 0.93 | 135.00 | -18.55% | Rechazada: su fila dentro del pack falló los controles. | `eca5c854a767b410` |
| EMA alignment with volatility confirmation | JUPUSDT 15m | -6.54% | 0.95 | 529.00 | -23.13% | Rechazada: su fila dentro del pack falló los controles. | `186e6748b178499e` |
| EMA alignment with volatility confirmation | ETHUSDT 1h | -10.00% | 0.89 | 276.00 | -23.18% | Rechazada: su fila dentro del pack falló los controles. | `8e9280b6ad80a247` |
| EMA alignment with volatility confirmation | BTCUSDT 5m | -13.07% | 0.82 | 146.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `c667e4bba46eb92f` |
| EMA alignment with volatility confirmation | SUIUSDT 5m | -13.36% | 0.77 | 115.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `03c101c777139c4c` |
| EMA alignment with volatility confirmation | SOLUSDT 15m | -13.60% | 0.81 | 192.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `84b7951b36eec125` |
| EMA alignment with volatility confirmation | BTCUSDT 15m | -13.96% | 0.77 | 161.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `d5e4ead73c4faa49` |
| EMA alignment with volatility confirmation | ETHUSDT 15m | -15.45% | 0.90 | 404.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `9bee638c7af7a9c7` |
| EMA alignment with volatility confirmation | SUIUSDT 15m | -16.46% | 0.85 | 319.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `35ca286761afe17a` |
| EMA alignment with volatility confirmation | ETHUSDT 5m | -17.44% | 0.62 | 108.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `c8d47155317898d5` |
| EMA alignment with volatility confirmation | HYPEUSDT 5m | -18.90% | 0.69 | 141.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `339b8efad4bb1541` |
| EMA alignment with volatility confirmation | SOLUSDT 5m | -19.10% | 0.61 | 143.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `b94db5f4a3daeb91` |
| EMA alignment with volatility confirmation | JUPUSDT 5m | -21.54% | 0.71 | 203.00 | -25.16% | Rechazada: su fila dentro del pack falló los controles. | `b7875948e92305ee` |
| Supertrend continuation | SUIUSDT 1h | 36.87% | 1.22 | 311.00 | -20.62% | Rechazada: su fila dentro del pack falló los controles. | `f33be5852a602f60` |
| Supertrend continuation | JUPUSDT 1h | 35.03% | 1.20 | 324.00 | -15.52% | Rechazada: su fila dentro del pack falló los controles. | `4d53d6a930b924f4` |
| Supertrend continuation | SOLUSDT 1h | 32.92% | 1.23 | 340.00 | -22.43% | Rechazada: su fila dentro del pack falló los controles. | `3829df669e17a50b` |
| Supertrend continuation | HYPEUSDT 1h | 3.84% | 1.07 | 131.00 | -12.83% | Rechazada: su fila dentro del pack falló los controles. | `63044c0cf7532be9` |
| Supertrend continuation | BTCUSDT 1h | -2.18% | 0.99 | 182.00 | -18.47% | Rechazada: su fila dentro del pack falló los controles. | `138ded6a45674397` |
| Supertrend continuation | ETHUSDT 1h | -4.05% | 0.96 | 307.00 | -19.14% | Rechazada: su fila dentro del pack falló los controles. | `57ef9d90dc060623` |
| Supertrend continuation | JUPUSDT 5m | -9.24% | 0.92 | 321.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `04ce17fbc43b0ada` |
| Supertrend continuation | SUIUSDT 5m | -10.75% | 0.85 | 195.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `83f4403cd37f7d55` |
| Supertrend continuation | SUIUSDT 15m | -11.68% | 0.84 | 199.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `0965f24c6e9ef1df` |
| Supertrend continuation | BTCUSDT 15m | -13.24% | 0.85 | 235.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `7646f1a27b44e4c1` |
| Supertrend continuation | ETHUSDT 15m | -15.59% | 0.74 | 171.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `4195deceaa7990e8` |
| Supertrend continuation | JUPUSDT 15m | -17.42% | 0.80 | 281.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `fed4ebc43a15e900` |
| Supertrend continuation | SOLUSDT 15m | -18.11% | 0.85 | 489.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `9c86c084739e1f6b` |
| Supertrend continuation | HYPEUSDT 5m | -18.62% | 0.87 | 472.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `26620a4caff9af3b` |
| Supertrend continuation | HYPEUSDT 15m | -19.41% | 0.74 | 251.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `35ea5e4a42450ec6` |
| Supertrend continuation | SOLUSDT 5m | -20.10% | 0.76 | 229.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `78858ec8fdd528a6` |
| Supertrend continuation | ETHUSDT 5m | -22.24% | 0.72 | 272.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `bfc4abf7300c1dd9` |
| Supertrend continuation | BTCUSDT 5m | -25.05% | 0.69 | 263.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `c08b4e659a1458a7` |
| Donchian channel breakout | ETHUSDT 1h | 56.31% | 1.37 | 199.00 | -17.16% | Rechazada: su fila dentro del pack falló los controles. | `d504de1ef687ba01` |
| Donchian channel breakout | SUIUSDT 1h | 54.21% | 1.85 | 91.00 | -11.53% | Rechazada: su fila dentro del pack falló los controles. | `ce79a657509de5cb` |
| Donchian channel breakout | SOLUSDT 1h | 28.25% | 1.31 | 228.00 | -19.95% | Rechazada: su fila dentro del pack falló los controles. | `314e1dad56a74613` |
| Donchian channel breakout | HYPEUSDT 1h | 23.53% | 1.53 | 75.00 | -9.66% | Rechazada: su fila dentro del pack falló los controles. | `bedb5b0be0177494` |
| Donchian channel breakout | JUPUSDT 1h | 16.85% | 1.17 | 215.00 | -16.75% | Rechazada: su fila dentro del pack falló los controles. | `b29726f28a5c0b9e` |
| Donchian channel breakout | SUIUSDT 15m | 14.72% | 1.09 | 457.00 | -16.11% | Rechazada: su fila dentro del pack falló los controles. | `80ba3679231d07e9` |
| Donchian channel breakout | SOLUSDT 15m | 1.47% | 1.02 | 294.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `93231444f55ea0c7` |
| Donchian channel breakout | BTCUSDT 1h | -5.04% | 0.95 | 223.00 | -21.66% | Rechazada: su fila dentro del pack falló los controles. | `013126aa444f758d` |
| Donchian channel breakout | JUPUSDT 15m | -9.23% | 0.94 | 484.00 | -23.52% | Rechazada: su fila dentro del pack falló los controles. | `df8ca0d407499ac1` |
| Donchian channel breakout | SUIUSDT 5m | -9.53% | 0.85 | 138.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `d6dd94823e4cc00a` |
| Donchian channel breakout | SOLUSDT 5m | -16.09% | 0.74 | 113.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `bb6045f7f84df428` |
| Donchian channel breakout | ETHUSDT 15m | -17.78% | 0.89 | 389.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `cd9e865e769b882c` |
| Donchian channel breakout | BTCUSDT 15m | -18.19% | 0.62 | 117.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `25f09a418953f16c` |
| Donchian channel breakout | JUPUSDT 5m | -18.37% | 0.75 | 165.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `fb48be2958ce1317` |
| Donchian channel breakout | ETHUSDT 5m | -19.88% | 0.56 | 121.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `9cc58180e3f024d4` |
| Donchian channel breakout | HYPEUSDT 15m | -20.44% | 0.63 | 126.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `1b83caee25e2d05b` |
| Donchian channel breakout | BTCUSDT 5m | -21.99% | 0.69 | 148.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `c1aa23211be842df` |
| Donchian channel breakout | HYPEUSDT 5m | -22.39% | 0.45 | 109.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `467655807ccf7732` |
| Time-series momentum | SUIUSDT 1h | 47.37% | 1.99 | 62.00 | -13.26% | Rechazada: su fila dentro del pack falló los controles. | `24e233561353b906` |
| Time-series momentum | HYPEUSDT 1h | 47.10% | 2.44 | 46.00 | -9.84% | Rechazada: su fila dentro del pack falló los controles. | `0c4c7e142677ffe8` |
| Time-series momentum | ETHUSDT 1h | 29.49% | 1.33 | 140.00 | -20.10% | Rechazada: su fila dentro del pack falló los controles. | `de05613646c7d9f6` |
| Time-series momentum | SOLUSDT 1h | 9.36% | 1.21 | 68.00 | -14.78% | Rechazada: su fila dentro del pack falló los controles. | `09cc771c12475c5f` |
| Time-series momentum | SOLUSDT 15m | 2.44% | 1.03 | 215.00 | -25.17% | Rechazada: su fila dentro del pack falló los controles. | `8ecf7cba8c73643a` |
| Time-series momentum | JUPUSDT 15m | 1.07% | 1.01 | 302.00 | -21.06% | Rechazada: su fila dentro del pack falló los controles. | `16fbce7fc47a55a8` |
| Time-series momentum | BTCUSDT 1h | -3.26% | 0.95 | 74.00 | -16.00% | Rechazada: su fila dentro del pack falló los controles. | `3aef5f1397573ffe` |
| Time-series momentum | SUIUSDT 15m | -5.00% | 0.97 | 280.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `13fc92fd1b03f8c3` |
| Time-series momentum | ETHUSDT 5m | -5.16% | 0.95 | 145.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `ba9cb50a194dd66c` |
| Time-series momentum | BTCUSDT 15m | -6.05% | 0.94 | 147.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `c6ab7952eef2266c` |
| Time-series momentum | HYPEUSDT 15m | -6.45% | 0.94 | 224.00 | -23.55% | Rechazada: su fila dentro del pack falló los controles. | `2258700a25d21584` |
| Time-series momentum | JUPUSDT 1h | -6.49% | 0.84 | 76.00 | -22.56% | Rechazada: su fila dentro del pack falló los controles. | `7271ff684691e748` |
| Time-series momentum | ETHUSDT 15m | -8.36% | 0.81 | 66.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `57fe5f3a80893f21` |
| Time-series momentum | BTCUSDT 5m | -12.93% | 0.75 | 99.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `2b21b5c407fb5a38` |
| Time-series momentum | JUPUSDT 5m | -17.36% | 0.51 | 82.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `4bcbc5ff1736eb5d` |
| Time-series momentum | SUIUSDT 5m | -18.80% | 0.80 | 208.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `8eb9f2d1d0ddd9c1` |
| Time-series momentum | HYPEUSDT 5m | -23.81% | 0.29 | 82.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `5dded0c7a3bdc061` |
| Time-series momentum | SOLUSDT 5m | -24.37% | 0.35 | 90.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `418ef17fe4acd4a2` |
| ADX-filtered directional continuation | SOLUSDT 1h | 60.21% | 1.38 | 279.00 | -16.11% | Rechazada: su fila dentro del pack falló los controles. | `88b366e2e7b1add9` |
| ADX-filtered directional continuation | JUPUSDT 1h | 41.78% | 1.23 | 283.00 | -14.95% | Rechazada: su fila dentro del pack falló los controles. | `5968f86e7e392aa7` |
| ADX-filtered directional continuation | SUIUSDT 1h | 38.17% | 1.30 | 283.00 | -16.11% | Rechazada: su fila dentro del pack falló los controles. | `b62406519f892a25` |
| ADX-filtered directional continuation | HYPEUSDT 1h | 34.55% | 1.32 | 194.00 | -13.77% | Rechazada: su fila dentro del pack falló los controles. | `4e4caba793b91376` |
| ADX-filtered directional continuation | ETHUSDT 1h | 28.77% | 1.30 | 292.00 | -16.58% | Rechazada: su fila dentro del pack falló los controles. | `ce371a0bc5f65615` |
| ADX-filtered directional continuation | SUIUSDT 15m | 13.16% | 1.06 | 586.00 | -21.08% | Rechazada: su fila dentro del pack falló los controles. | `69d7c9d2c10b4bd7` |
| ADX-filtered directional continuation | BTCUSDT 1h | -5.24% | 0.94 | 292.00 | -19.79% | Rechazada: su fila dentro del pack falló los controles. | `c31d723e9fb4a838` |
| ADX-filtered directional continuation | SUIUSDT 5m | -8.76% | 0.91 | 208.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `4047cf6bcdf131f5` |
| ADX-filtered directional continuation | ETHUSDT 15m | -13.62% | 0.91 | 415.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `d8f0fec425e5f7a6` |
| ADX-filtered directional continuation | JUPUSDT 5m | -13.99% | 0.82 | 168.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `5ac56361677d7393` |
| ADX-filtered directional continuation | BTCUSDT 15m | -14.13% | 0.83 | 246.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `e681d23e59c3b011` |
| ADX-filtered directional continuation | HYPEUSDT 15m | -19.27% | 0.72 | 190.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `a8cb88fd2e599754` |
| ADX-filtered directional continuation | SOLUSDT 5m | -19.51% | 0.53 | 112.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `8d503975dbf6cbc1` |
| ADX-filtered directional continuation | JUPUSDT 15m | -22.03% | 0.58 | 178.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `2b41edb83558167d` |
| ADX-filtered directional continuation | HYPEUSDT 5m | -22.67% | 0.46 | 142.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `7acfee90d6766bd9` |
| ADX-filtered directional continuation | SOLUSDT 15m | -22.75% | 0.81 | 464.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `1506dc34a80dfc9c` |
| ADX-filtered directional continuation | ETHUSDT 5m | -23.22% | 0.64 | 149.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `61856c74455d4607` |
| ADX-filtered directional continuation | BTCUSDT 5m | -25.02% | 0.42 | 141.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `d2e1c8d4fef2149f` |
| Higher-timeframe trend, lower-timeframe entries | SUIUSDT 1h | 21.28% | 1.31 | 101.00 | -14.43% | Rechazada: su fila dentro del pack falló los controles. | `cda3153b5d6ef3c7` |
| Higher-timeframe trend, lower-timeframe entries | HYPEUSDT 1h | 20.09% | 1.39 | 75.00 | -10.67% | Rechazada: su fila dentro del pack falló los controles. | `1eef58cfca0b933f` |
| Higher-timeframe trend, lower-timeframe entries | ETHUSDT 1h | 13.57% | 1.24 | 114.00 | -15.16% | Rechazada: su fila dentro del pack falló los controles. | `2332b967e16116c5` |
| Higher-timeframe trend, lower-timeframe entries | SOLUSDT 1h | 1.05% | 1.07 | 30.00 | -12.89% | Rechazada: su fila dentro del pack falló los controles. | `51f2b24c979cba04` |
| Higher-timeframe trend, lower-timeframe entries | JUPUSDT 1h | -6.66% | 0.86 | 109.00 | -16.14% | Rechazada: su fila dentro del pack falló los controles. | `a4b396e776275679` |
| Higher-timeframe trend, lower-timeframe entries | BTCUSDT 1h | -8.36% | 0.72 | 47.00 | -17.36% | Rechazada: su fila dentro del pack falló los controles. | `edd9cfe04ae26c7e` |
| Higher-timeframe trend, lower-timeframe entries | SUIUSDT 15m | -10.48% | 0.86 | 154.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `a8dfe3d31aef75fe` |
| Higher-timeframe trend, lower-timeframe entries | JUPUSDT 15m | -11.06% | 0.83 | 184.00 | -19.19% | Rechazada: su fila dentro del pack falló los controles. | `8f8193caa38a8f0f` |
| Higher-timeframe trend, lower-timeframe entries | ETHUSDT 15m | -15.96% | 0.88 | 358.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `0d45a462cef9f55a` |
| Higher-timeframe trend, lower-timeframe entries | ETHUSDT 5m | -16.13% | 0.63 | 84.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `17961e5203983b8e` |
| Higher-timeframe trend, lower-timeframe entries | BTCUSDT 5m | -16.55% | 0.59 | 75.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `9d7411dd064966e0` |
| Higher-timeframe trend, lower-timeframe entries | BTCUSDT 15m | -17.91% | 0.73 | 147.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `3ec7c54b67f0f0c5` |
| Higher-timeframe trend, lower-timeframe entries | SUIUSDT 5m | -20.43% | 0.66 | 160.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `bc7406a381522711` |
| Higher-timeframe trend, lower-timeframe entries | SOLUSDT 15m | -22.43% | 0.79 | 329.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `03f735797a0d2c90` |
| Higher-timeframe trend, lower-timeframe entries | JUPUSDT 5m | -22.75% | 0.67 | 187.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `c723f1d6a61708a0` |
| Higher-timeframe trend, lower-timeframe entries | HYPEUSDT 15m | -24.10% | 0.28 | 81.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `9d84817870b456b7` |
| Higher-timeframe trend, lower-timeframe entries | SOLUSDT 5m | -24.10% | 0.54 | 126.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `42b58bffe9d6eba1` |
| Higher-timeframe trend, lower-timeframe entries | HYPEUSDT 5m | -24.90% | 0.24 | 71.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `b028d2baf01d228a` |
| Trend pullback continuation | HYPEUSDT 1h | -1.17% | 0.98 | 159.00 | -15.57% | Rechazada: su fila dentro del pack falló los controles. | `2c06361d0b8b026e` |
| Trend pullback continuation | SUIUSDT 15m | -1.72% | 0.96 | 136.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `3e06918a6ac15bf5` |
| Trend pullback continuation | SUIUSDT 1h | -3.04% | 0.95 | 189.00 | -19.74% | Rechazada: su fila dentro del pack falló los controles. | `e36442d6a2ae94c7` |
| Trend pullback continuation | JUPUSDT 1h | -4.85% | 0.93 | 224.00 | -15.71% | Rechazada: su fila dentro del pack falló los controles. | `6bbd6efa6bd9be36` |
| Trend pullback continuation | ETHUSDT 1h | -7.09% | 0.86 | 252.00 | -22.74% | Rechazada: su fila dentro del pack falló los controles. | `2499207589d46850` |
| Trend pullback continuation | BTCUSDT 1h | -7.73% | 0.90 | 300.00 | -25.23% | Rechazada: su fila dentro del pack falló los controles. | `a5c0c64a1a200fef` |
| Trend pullback continuation | BTCUSDT 15m | -8.68% | 0.77 | 124.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `0f00bf31891935e8` |
| Trend pullback continuation | SUIUSDT 5m | -11.10% | 0.79 | 234.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `326ea75351307f98` |
| Trend pullback continuation | SOLUSDT 1h | -12.65% | 0.80 | 234.00 | -20.25% | Rechazada: su fila dentro del pack falló los controles. | `867a095ae18b7193` |
| Trend pullback continuation | JUPUSDT 5m | -13.91% | 0.68 | 170.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `87923fac795a8601` |
| Trend pullback continuation | JUPUSDT 15m | -14.24% | 0.79 | 287.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `bc47fd896ceeb5cc` |
| Trend pullback continuation | HYPEUSDT 15m | -16.31% | 0.76 | 266.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `7365947155047be8` |
| Trend pullback continuation | SOLUSDT 15m | -18.75% | 0.57 | 176.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `da3998f05b50d0a6` |
| Trend pullback continuation | ETHUSDT 5m | -21.93% | 0.41 | 169.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `666e84c3c992bf76` |
| Trend pullback continuation | ETHUSDT 15m | -22.83% | 0.35 | 136.00 | -25.17% | Rechazada: su fila dentro del pack falló los controles. | `a8b2edb9a1dd2fef` |
| Trend pullback continuation | HYPEUSDT 5m | -24.72% | 0.41 | 199.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `244017b5ca146674` |
| Trend pullback continuation | SOLUSDT 5m | -25.03% | 0.34 | 173.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `869c6c0f681b2602` |
| Trend pullback continuation | BTCUSDT 5m | -25.09% | 0.09 | 103.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `a5722834e4802f84` |
| Volatility-adjusted momentum | BTCUSDT 1h | 59.84% | 1.37 | 379.00 | -17.24% | Rechazada: su fila dentro del pack falló los controles. | `46611f80126dd193` |
| Volatility-adjusted momentum | SUIUSDT 1h | 54.15% | 1.23 | 364.00 | -19.23% | Rechazada: su fila dentro del pack falló los controles. | `c0760989624cde8d` |
| Volatility-adjusted momentum | JUPUSDT 1h | 54.01% | 1.28 | 372.00 | -16.45% | Rechazada: su fila dentro del pack falló los controles. | `d40e7af48a7b2b7c` |
| Volatility-adjusted momentum | ETHUSDT 1h | 27.35% | 1.21 | 385.00 | -16.79% | Rechazada: su fila dentro del pack falló los controles. | `5cb4f21b0e672270` |
| Volatility-adjusted momentum | SUIUSDT 15m | 8.46% | 1.05 | 460.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `ffa1f4935edc2544` |
| Volatility-adjusted momentum | SUIUSDT 5m | -3.81% | 0.98 | 471.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `8d41fb996c5806fb` |
| Volatility-adjusted momentum | HYPEUSDT 1h | -11.83% | 0.81 | 160.00 | -18.43% | Rechazada: su fila dentro del pack falló los controles. | `fb730d60a8f9d139` |
| Volatility-adjusted momentum | BTCUSDT 15m | -15.25% | 0.83 | 181.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `bae948d43b18969f` |
| Volatility-adjusted momentum | ETHUSDT 15m | -16.01% | 0.91 | 561.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `5e2b9e9f56e1f335` |
| Volatility-adjusted momentum | JUPUSDT 5m | -16.18% | 0.72 | 210.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `65e2f6d2d6627329` |
| Volatility-adjusted momentum | SOLUSDT 1h | -16.18% | 0.89 | 356.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `9792660e935cbaab` |
| Volatility-adjusted momentum | SOLUSDT 15m | -17.94% | 0.88 | 437.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `4a53eecd45d83952` |
| Volatility-adjusted momentum | HYPEUSDT 15m | -18.68% | 0.79 | 341.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `8072a634bd9f14e3` |
| Volatility-adjusted momentum | ETHUSDT 5m | -20.67% | 0.77 | 287.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `32c9a97b6d2343a0` |
| Volatility-adjusted momentum | JUPUSDT 15m | -20.84% | 0.64 | 146.00 | -25.24% | Rechazada: su fila dentro del pack falló los controles. | `ee11b34c0743e95f` |
| Volatility-adjusted momentum | HYPEUSDT 5m | -22.30% | 0.56 | 160.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `a83602b0d480bc13` |
| Volatility-adjusted momentum | SOLUSDT 5m | -24.78% | 0.57 | 215.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `9d405627ea95bbb2` |
| Volatility-adjusted momentum | BTCUSDT 5m | -25.08% | 0.29 | 94.00 | -25.20% | Rechazada: su fila dentro del pack falló los controles. | `b67091c63366c795` |
| Breakout continuation after consolidation | SUIUSDT 1h | 0.34% | 1.32 | 11.00 | -0.64% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 11 operaciones. | `43d518de62b31d7e` |
| Breakout continuation after consolidation | BTCUSDT 1h | -0.16% | 0.92 | 13.00 | -0.97% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 13 operaciones. | `548fb60e7f93f7d2` |
| Breakout continuation after consolidation | HYPEUSDT 5m | -0.42% | 0.79 | 14.00 | -1.56% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 14 operaciones. | `2c5530006c792c5d` |
| Breakout continuation after consolidation | ETHUSDT 15m | -1.49% | 0.30 | 13.00 | -2.64% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 13 operaciones. | `2f834f763e3dd3e8` |
| Breakout continuation after consolidation | SOLUSDT 15m | -1.81% | 0.29 | 13.00 | -1.81% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 13 operaciones. | `fa2e8bc36162ce5f` |
| Breakout continuation after consolidation | JUPUSDT 5m | -2.07% | 0.62 | 24.00 | -3.56% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 24 operaciones. | `316668e914a9c840` |
| Breakout continuation after consolidation | JUPUSDT 15m | -2.16% | 0.28 | 13.00 | -2.80% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 13 operaciones. | `14d1585bf6549533` |
| Breakout continuation after consolidation | BTCUSDT 15m | -2.17% | 0.48 | 15.00 | -3.46% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 15 operaciones. | `95858c88560db315` |
| Breakout continuation after consolidation | SUIUSDT 15m | -2.85% | 0.27 | 20.00 | -3.30% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 20 operaciones. | `881ca9b029b92191` |
| Breakout continuation after consolidation | ETHUSDT 5m | -5.23% | 0.54 | 43.00 | -6.32% | Rechazada: su fila dentro del pack falló los controles. | `2a13e6d10cc7d47b` |
| Breakout continuation after consolidation | BTCUSDT 5m | -5.44% | 0.07 | 16.00 | -5.84% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 16 operaciones. | `d2278a36fa712c61` |
| Breakout continuation after consolidation | SOLUSDT 5m | -6.32% | 0.04 | 25.00 | -6.32% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 25 operaciones. | `d14753cd4d85a112` |
| Breakout continuation after consolidation | SUIUSDT 5m | -8.19% | 0.04 | 35.00 | -8.40% | Rechazada: su fila dentro del pack falló los controles. | `168828c5af6f6610` |
| RSI oversold reversal (V1 event) | JUPUSDT 15m | 19.50% | 1.07 | 471.00 | -25.20% | Rechazada: su fila dentro del pack falló los controles. | `36567d2821be4afb` |
| RSI oversold reversal (V1 event) | SOLUSDT 1h | 16.67% | 1.31 | 81.00 | -8.77% | Rechazada: su fila dentro del pack falló los controles. | `6df5df81357b57b3` |
| RSI oversold reversal (V1 event) | SOLUSDT 15m | 10.68% | 1.06 | 313.00 | -18.93% | Rechazada: su fila dentro del pack falló los controles. | `43b167e59c20a508` |
| RSI oversold reversal (V1 event) | HYPEUSDT 1h | 6.08% | 1.21 | 45.00 | -6.90% | Rechazada: su fila dentro del pack falló los controles. | `2414d8ad47ab3a58` |
| RSI oversold reversal (V1 event) | SUIUSDT 15m | 2.23% | 1.01 | 268.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `54b08fba5644209c` |
| RSI oversold reversal (V1 event) | JUPUSDT 1h | -0.03% | 0.99 | 85.00 | -15.69% | Rechazada: su fila dentro del pack falló los controles. | `1e2301223ac7f560` |
| RSI oversold reversal (V1 event) | ETHUSDT 1h | -1.31% | 0.98 | 167.00 | -22.89% | Rechazada: su fila dentro del pack falló los controles. | `b30db62f3d85ab66` |
| RSI oversold reversal (V1 event) | BTCUSDT 1h | -8.42% | 0.83 | 83.00 | -19.97% | Rechazada: su fila dentro del pack falló los controles. | `c807c9493cc8cfe1` |
| RSI oversold reversal (V1 event) | SUIUSDT 1h | -10.48% | 0.87 | 151.00 | -22.02% | Rechazada: su fila dentro del pack falló los controles. | `361002f36f32a6a1` |
| RSI oversold reversal (V1 event) | ETHUSDT 15m | -10.72% | 0.92 | 198.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `a9ce38c460160d3a` |
| RSI oversold reversal (V1 event) | HYPEUSDT 15m | -18.40% | 0.78 | 185.00 | -23.58% | Rechazada: su fila dentro del pack falló los controles. | `b8af2c7bf3c97822` |
| RSI oversold reversal (V1 event) | SOLUSDT 5m | -19.99% | 0.81 | 183.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `3e561a4f45e70fae` |
| RSI oversold reversal (V1 event) | BTCUSDT 15m | -20.84% | 0.74 | 168.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `f799703eda6e8dbb` |
| RSI oversold reversal (V1 event) | JUPUSDT 5m | -21.21% | 0.56 | 117.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `7ecd7538825cbeb7` |
| RSI oversold reversal (V1 event) | SUIUSDT 5m | -22.46% | 0.84 | 287.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `c321fcc403211842` |
| RSI oversold reversal (V1 event) | HYPEUSDT 5m | -23.43% | 0.76 | 216.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `2c47dc4ac09bb137` |
| RSI oversold reversal (V1 event) | ETHUSDT 5m | -24.70% | 0.66 | 222.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `8eee4688011b70f4` |
| RSI oversold reversal (V1 event) | BTCUSDT 5m | -24.92% | 0.56 | 131.00 | -25.25% | Rechazada: su fila dentro del pack falló los controles. | `8a668fe100c62031` |
| RSI oversold reversal (V2 persistent) | JUPUSDT 15m | 19.50% | 1.07 | 471.00 | -25.20% | Rechazada: su fila dentro del pack falló los controles. | `ea939b373bf65984` |
| RSI oversold reversal (V2 persistent) | SOLUSDT 1h | 16.67% | 1.31 | 81.00 | -8.77% | Rechazada: su fila dentro del pack falló los controles. | `da693d38d4bc9011` |
| RSI oversold reversal (V2 persistent) | SOLUSDT 15m | 10.68% | 1.06 | 313.00 | -18.93% | Rechazada: su fila dentro del pack falló los controles. | `51d554ef5cd014c4` |
| RSI oversold reversal (V2 persistent) | HYPEUSDT 1h | 6.08% | 1.21 | 45.00 | -6.90% | Rechazada: su fila dentro del pack falló los controles. | `82983b1c3676311a` |
| RSI oversold reversal (V2 persistent) | SUIUSDT 15m | 2.23% | 1.01 | 268.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `16b83bafe5ed4f67` |
| RSI oversold reversal (V2 persistent) | JUPUSDT 1h | -0.03% | 0.99 | 85.00 | -15.69% | Rechazada: su fila dentro del pack falló los controles. | `f59041b797ea609d` |
| RSI oversold reversal (V2 persistent) | ETHUSDT 1h | -1.31% | 0.98 | 167.00 | -22.89% | Rechazada: su fila dentro del pack falló los controles. | `51676c4911ec36c3` |
| RSI oversold reversal (V2 persistent) | BTCUSDT 1h | -8.42% | 0.83 | 83.00 | -19.97% | Rechazada: su fila dentro del pack falló los controles. | `02f99e9e63f58387` |
| RSI oversold reversal (V2 persistent) | SUIUSDT 1h | -10.48% | 0.87 | 151.00 | -22.02% | Rechazada: su fila dentro del pack falló los controles. | `049df992b3bdcc91` |
| RSI oversold reversal (V2 persistent) | ETHUSDT 15m | -10.72% | 0.92 | 198.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `39bf5c104b5d7318` |
| RSI oversold reversal (V2 persistent) | HYPEUSDT 15m | -18.40% | 0.78 | 185.00 | -23.58% | Rechazada: su fila dentro del pack falló los controles. | `6313a6f0d6b35181` |
| RSI oversold reversal (V2 persistent) | SOLUSDT 5m | -19.99% | 0.81 | 183.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `f1950cbce70d77cc` |
| RSI oversold reversal (V2 persistent) | BTCUSDT 15m | -20.84% | 0.74 | 168.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `032335720e3587b9` |
| RSI oversold reversal (V2 persistent) | JUPUSDT 5m | -21.21% | 0.56 | 117.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `1deab4a6baf67beb` |
| RSI oversold reversal (V2 persistent) | SUIUSDT 5m | -22.46% | 0.84 | 287.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `3f23dbaf1937edab` |
| RSI oversold reversal (V2 persistent) | HYPEUSDT 5m | -23.43% | 0.76 | 216.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `3766de723edc78d4` |
| RSI oversold reversal (V2 persistent) | ETHUSDT 5m | -24.70% | 0.66 | 222.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `604325939488de24` |
| RSI oversold reversal (V2 persistent) | BTCUSDT 5m | -24.92% | 0.56 | 131.00 | -25.25% | Rechazada: su fila dentro del pack falló los controles. | `8fd7998ee5c401e7` |
| Bollinger Band reversion | ETHUSDT 1h | 3.33% | 1.06 | 173.00 | -8.03% | Rechazada: su fila dentro del pack falló los controles. | `a06afc697e239aac` |
| Bollinger Band reversion | SOLUSDT 1h | 2.49% | 1.04 | 203.00 | -9.60% | Rechazada: su fila dentro del pack falló los controles. | `340cc709bc4aeee9` |
| Bollinger Band reversion | SUIUSDT 1h | -0.15% | 1.00 | 211.00 | -9.14% | Rechazada: su fila dentro del pack falló los controles. | `25c841c9dda4b8d2` |
| Bollinger Band reversion | HYPEUSDT 1h | -8.53% | 0.82 | 146.00 | -11.87% | Rechazada: su fila dentro del pack falló los controles. | `34c03719ca5ceced` |
| Bollinger Band reversion | BTCUSDT 1h | -10.15% | 0.82 | 183.00 | -10.58% | Rechazada: su fila dentro del pack falló los controles. | `09287212dd03463f` |
| Bollinger Band reversion | JUPUSDT 1h | -10.42% | 0.81 | 197.00 | -15.52% | Rechazada: su fila dentro del pack falló los controles. | `cd7ac7203da9d41a` |
| Bollinger Band reversion | HYPEUSDT 15m | -21.64% | 0.81 | 541.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `1dd40d207ff5f2a3` |
| Bollinger Band reversion | JUPUSDT 5m | -21.89% | 0.64 | 308.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `d3efad5084068fa2` |
| Bollinger Band reversion | SUIUSDT 15m | -22.06% | 0.76 | 436.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `4b2dd80fce7c495d` |
| Bollinger Band reversion | JUPUSDT 15m | -23.33% | 0.75 | 391.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `879bafa97cfe6ca1` |
| Bollinger Band reversion | SOLUSDT 15m | -23.49% | 0.69 | 368.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `89779c69e8f6726a` |
| Bollinger Band reversion | HYPEUSDT 5m | -23.84% | 0.58 | 283.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `bd582fe37715d58b` |
| Bollinger Band reversion | ETHUSDT 15m | -24.03% | 0.58 | 243.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `5fe0f1abe430cfc3` |
| Bollinger Band reversion | BTCUSDT 15m | -24.48% | 0.56 | 241.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `bd50ec33cfdb6342` |
| Bollinger Band reversion | SUIUSDT 5m | -24.58% | 0.62 | 328.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `0b96ac4037162a06` |
| Bollinger Band reversion | ETHUSDT 5m | -25.00% | 0.46 | 254.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `7a5224c08f17fef5` |
| Bollinger Band reversion | BTCUSDT 5m | -25.00% | 0.21 | 124.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `eab61d53d49f27d4` |
| Bollinger Band reversion | SOLUSDT 5m | -25.04% | 0.49 | 255.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `2284bbdc460599d5` |
| Z-score deviation reversion | HYPEUSDT 1h | 5.50% | 1.14 | 69.00 | -5.73% | Rechazada: su fila dentro del pack falló los controles. | `273c2a4da5240282` |
| Z-score deviation reversion | ETHUSDT 1h | 1.03% | 1.02 | 89.00 | -8.87% | Rechazada: su fila dentro del pack falló los controles. | `d23c81b02919d11b` |
| Z-score deviation reversion | JUPUSDT 1h | -8.56% | 0.84 | 94.00 | -11.91% | Rechazada: su fila dentro del pack falló los controles. | `b8d59f06ca9bee25` |
| Z-score deviation reversion | BTCUSDT 1h | -14.90% | 0.72 | 94.00 | -16.29% | Rechazada: su fila dentro del pack falló los controles. | `4d7ad27d1dee7355` |
| Z-score deviation reversion | SOLUSDT 15m | -18.86% | 0.84 | 289.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `ee5e8d3a48e69110` |
| Z-score deviation reversion | JUPUSDT 15m | -19.18% | 0.87 | 433.00 | -24.93% | Rechazada: su fila dentro del pack falló los controles. | `e69274ec7587cb61` |
| Z-score deviation reversion | SOLUSDT 1h | -19.82% | 0.57 | 88.00 | -22.09% | Rechazada: su fila dentro del pack falló los controles. | `f238d9ad379c3fb6` |
| Z-score deviation reversion | SUIUSDT 1h | -19.85% | 0.62 | 116.00 | -21.04% | Rechazada: su fila dentro del pack falló los controles. | `b6ab6c84fee569dd` |
| Z-score deviation reversion | HYPEUSDT 5m | -19.89% | 0.78 | 198.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `b76a14816cdab408` |
| Z-score deviation reversion | SUIUSDT 15m | -20.39% | 0.84 | 301.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `76f63bc50225f4b8` |
| Z-score deviation reversion | ETHUSDT 15m | -21.93% | 0.80 | 232.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `a8e24c808db9272f` |
| Z-score deviation reversion | ETHUSDT 5m | -22.97% | 0.77 | 265.00 | -25.18% | Rechazada: su fila dentro del pack falló los controles. | `a7b6699595441451` |
| Z-score deviation reversion | BTCUSDT 15m | -23.24% | 0.67 | 170.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `e192952b216cc1b3` |
| Z-score deviation reversion | SOLUSDT 5m | -23.75% | 0.60 | 176.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `d51f9b5e2ac57e41` |
| Z-score deviation reversion | JUPUSDT 5m | -24.12% | 0.56 | 135.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `ec30c7c04747676e` |
| Z-score deviation reversion | HYPEUSDT 15m | -24.14% | 0.75 | 265.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `31e514848cd0900a` |
| Z-score deviation reversion | SUIUSDT 5m | -24.23% | 0.81 | 428.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `e065b32169f4e247` |
| Z-score deviation reversion | BTCUSDT 5m | -24.93% | 0.52 | 126.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `0685edcad4589c14` |
| Anchored VWAP reversion (day anchor) | HYPEUSDT 1h | 3.45% | 1.13 | 118.00 | -5.99% | Rechazada: su fila dentro del pack falló los controles. | `23bc53c798c88222` |
| Anchored VWAP reversion (day anchor) | JUPUSDT 1h | -3.24% | 0.93 | 178.00 | -6.65% | Rechazada: su fila dentro del pack falló los controles. | `e7009066d14d3727` |
| Anchored VWAP reversion (day anchor) | SUIUSDT 1h | -8.26% | 0.85 | 185.00 | -14.45% | Rechazada: su fila dentro del pack falló los controles. | `e37d56f9ccd96525` |
| Anchored VWAP reversion (day anchor) | HYPEUSDT 15m | -8.38% | 0.93 | 370.00 | -16.87% | Rechazada: su fila dentro del pack falló los controles. | `6c0b39a2115e43bf` |
| Anchored VWAP reversion (day anchor) | SUIUSDT 15m | -9.80% | 0.90 | 230.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `f86ad0e5d8ab4563` |
| Anchored VWAP reversion (day anchor) | ETHUSDT 1h | -17.89% | 0.66 | 172.00 | -18.66% | Rechazada: su fila dentro del pack falló los controles. | `3c49c01843201106` |
| Anchored VWAP reversion (day anchor) | SOLUSDT 1h | -19.29% | 0.59 | 169.00 | -19.56% | Rechazada: su fila dentro del pack falló los controles. | `00251d7ed4a17735` |
| Anchored VWAP reversion (day anchor) | ETHUSDT 15m | -20.34% | 0.65 | 136.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `7ae3321a7a8cf0c2` |
| Anchored VWAP reversion (day anchor) | BTCUSDT 1h | -20.42% | 0.57 | 189.00 | -22.28% | Rechazada: su fila dentro del pack falló los controles. | `d53673a2f11ab3af` |
| Anchored VWAP reversion (day anchor) | SOLUSDT 15m | -20.60% | 0.70 | 224.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `4366d900c49494d2` |
| Anchored VWAP reversion (day anchor) | SUIUSDT 5m | -23.99% | 0.65 | 228.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `dfb6d67907b20ddc` |
| Anchored VWAP reversion (day anchor) | JUPUSDT 15m | -24.23% | 0.74 | 284.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `ccc1dfe2e515eadc` |
| Anchored VWAP reversion (day anchor) | BTCUSDT 5m | -24.32% | 0.50 | 130.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `c03f3e14964899be` |
| Anchored VWAP reversion (day anchor) | ETHUSDT 5m | -24.37% | 0.45 | 118.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `cb257e4c409866d9` |
| Anchored VWAP reversion (day anchor) | BTCUSDT 15m | -24.42% | 0.59 | 212.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `bf3bc5075e8828a3` |
| Anchored VWAP reversion (day anchor) | JUPUSDT 5m | -24.89% | 0.67 | 258.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `8f0e3d155e538af6` |
| Anchored VWAP reversion (day anchor) | SOLUSDT 5m | -24.93% | 0.36 | 102.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `6b210c6858b8076a` |
| Anchored VWAP reversion (day anchor) | HYPEUSDT 5m | -25.05% | 0.51 | 144.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `821a1935f7cb931b` |
| Anchored VWAP reversion (week anchor) | HYPEUSDT 1h | 2.50% | 1.07 | 82.00 | -10.27% | Rechazada: su fila dentro del pack falló los controles. | `5e73bac085446a04` |
| Anchored VWAP reversion (week anchor) | SOLUSDT 15m | 2.46% | 1.01 | 325.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `28c0994cdbf23f38` |
| Anchored VWAP reversion (week anchor) | JUPUSDT 1h | -15.14% | 0.69 | 110.00 | -17.60% | Rechazada: su fila dentro del pack falló los controles. | `f1f868fcd1307eff` |
| Anchored VWAP reversion (week anchor) | BTCUSDT 1h | -15.33% | 0.74 | 125.00 | -16.67% | Rechazada: su fila dentro del pack falló los controles. | `a8e07afa45dcf867` |
| Anchored VWAP reversion (week anchor) | SOLUSDT 5m | -16.59% | 0.88 | 266.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `61d41d04cdb7e56e` |
| Anchored VWAP reversion (week anchor) | HYPEUSDT 5m | -17.03% | 0.83 | 223.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `ba3a665f537e0f7e` |
| Anchored VWAP reversion (week anchor) | SUIUSDT 1h | -17.87% | 0.64 | 118.00 | -19.33% | Rechazada: su fila dentro del pack falló los controles. | `4c4cdfc8f2029063` |
| Anchored VWAP reversion (week anchor) | SOLUSDT 1h | -18.11% | 0.62 | 117.00 | -19.11% | Rechazada: su fila dentro del pack falló los controles. | `0d43958b0be19ac9` |
| Anchored VWAP reversion (week anchor) | SUIUSDT 15m | -19.37% | 0.80 | 197.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `a2441a02178f1db7` |
| Anchored VWAP reversion (week anchor) | HYPEUSDT 15m | -19.53% | 0.85 | 354.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `6a5ca62865b328b5` |
| Anchored VWAP reversion (week anchor) | ETHUSDT 1h | -19.58% | 0.58 | 124.00 | -20.19% | Rechazada: su fila dentro del pack falló los controles. | `d4cb0e5ff8d98e98` |
| Anchored VWAP reversion (week anchor) | JUPUSDT 5m | -21.11% | 0.83 | 315.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `a5cd41643d969b3b` |
| Anchored VWAP reversion (week anchor) | ETHUSDT 15m | -21.19% | 0.77 | 218.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `e283efc9195ca9a4` |
| Anchored VWAP reversion (week anchor) | BTCUSDT 15m | -21.89% | 0.76 | 215.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `82ee9ea7f801c2ed` |
| Anchored VWAP reversion (week anchor) | SUIUSDT 5m | -22.41% | 0.80 | 341.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `8ce362671ef995ff` |
| Anchored VWAP reversion (week anchor) | JUPUSDT 15m | -23.71% | 0.74 | 193.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `05ea4a6282ae753d` |
| Anchored VWAP reversion (week anchor) | ETHUSDT 5m | -25.04% | 0.63 | 161.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `0d6ed5b7596334b9` |
| Anchored VWAP reversion (week anchor) | BTCUSDT 5m | -25.05% | 0.48 | 133.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `efbb7036d96d1163` |
| VWAP deviation, ATR-normalized | JUPUSDT 1h | 9.64% | 1.19 | 175.00 | -7.43% | Rechazada: su fila dentro del pack falló los controles. | `8a632d62a61f6365` |
| VWAP deviation, ATR-normalized | SUIUSDT 1h | -0.77% | 0.94 | 46.00 | -6.14% | Rechazada: su fila dentro del pack falló los controles. | `5c122169200c2c75` |
| VWAP deviation, ATR-normalized | SUIUSDT 15m | -19.42% | 0.60 | 129.00 | -25.18% | Rechazada: su fila dentro del pack falló los controles. | `cebfca03cb75fa8d` |
| VWAP deviation, ATR-normalized | JUPUSDT 15m | -19.48% | 0.87 | 378.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `8baea128de8db1bd` |
| VWAP deviation, ATR-normalized | SUIUSDT 5m | -21.37% | 0.57 | 154.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `07ff889ef11cd0d1` |
| VWAP deviation, ATR-normalized | JUPUSDT 5m | -24.05% | 0.70 | 211.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `aa6dd90af0632bff` |
| Displacement-candle fade | JUPUSDT 1h | 3.10% | 1.06 | 81.00 | -9.93% | Rechazada: su fila dentro del pack falló los controles. | `664875f434390562` |
| Displacement-candle fade | SUIUSDT 1h | 2.81% | 1.06 | 87.00 | -11.16% | Rechazada: su fila dentro del pack falló los controles. | `d586e2402c6352a6` |
| Displacement-candle fade | HYPEUSDT 1h | -13.45% | 0.54 | 45.00 | -15.29% | Rechazada: su fila dentro del pack falló los controles. | `67b69748ce7fb62a` |
| Displacement-candle fade | SOLUSDT 1h | -16.93% | 0.62 | 102.00 | -18.94% | Rechazada: su fila dentro del pack falló los controles. | `bc7ebaabc23debf2` |
| Displacement-candle fade | SUIUSDT 15m | -18.31% | 0.80 | 228.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `60795bc8f15eca67` |
| Displacement-candle fade | ETHUSDT 1h | -18.38% | 0.59 | 122.00 | -21.67% | Rechazada: su fila dentro del pack falló los controles. | `1bf9a4a091a253d1` |
| Displacement-candle fade | SOLUSDT 15m | -20.42% | 0.57 | 95.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `7a845586b6397aef` |
| Displacement-candle fade | HYPEUSDT 15m | -20.57% | 0.57 | 86.00 | -25.29% | Rechazada: su fila dentro del pack falló los controles. | `0bb93f5a7e3e82dc` |
| Displacement-candle fade | SOLUSDT 5m | -21.52% | 0.48 | 95.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `6267cf8bc0560b94` |
| Displacement-candle fade | ETHUSDT 15m | -22.79% | 0.66 | 169.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `760c6ca4a0684ace` |
| Displacement-candle fade | JUPUSDT 15m | -23.85% | 0.40 | 81.00 | -25.30% | Rechazada: su fila dentro del pack falló los controles. | `f2ac6a52f7bab415` |
| Displacement-candle fade | SUIUSDT 5m | -24.20% | 0.56 | 115.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `2752d772d7db7016` |
| Displacement-candle fade | ETHUSDT 5m | -24.43% | 0.59 | 141.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `2d81866ccfcbb855` |
| Displacement-candle fade | BTCUSDT 1h | -24.49% | 0.43 | 125.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `65dc97ba3bbc1c67` |
| Displacement-candle fade | JUPUSDT 5m | -24.94% | 0.57 | 138.00 | -25.34% | Rechazada: su fila dentro del pack falló los controles. | `609f501df53f1e41` |
| Displacement-candle fade | HYPEUSDT 5m | -25.01% | 0.37 | 95.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `5612970cae2e6fec` |
| Displacement-candle fade | BTCUSDT 5m | -25.07% | 0.33 | 96.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `4e72120ae22fe157` |
| Displacement-candle fade | BTCUSDT 15m | -25.09% | 0.26 | 68.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `160aa0b1ebfbf04f` |
| Volatility-expansion fade | JUPUSDT 15m | 8.19% | 1.64 | 47.00 | -4.66% | Rechazada: su fila dentro del pack falló los controles. | `cf5025e43dc25bc3` |
| Volatility-expansion fade | ETHUSDT 1h | 0.82% | 1.24 | 14.00 | -2.02% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 14 operaciones. | `ff8b4977dbf83f73` |
| Volatility-expansion fade | BTCUSDT 1h | -1.33% | 0.80 | 18.00 | -4.88% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 18 operaciones. | `5a9959ab7903c42c` |
| Volatility-expansion fade | SUIUSDT 5m | -2.22% | 0.93 | 90.00 | -9.24% | Rechazada: su fila dentro del pack falló los controles. | `842045493c760d4d` |
| Volatility-expansion fade | HYPEUSDT 15m | -5.57% | 0.44 | 18.00 | -8.35% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 18 operaciones. | `d4095ae6053a12e3` |
| Volatility-expansion fade | SUIUSDT 15m | -8.01% | 0.65 | 59.00 | -8.80% | Rechazada: su fila dentro del pack falló los controles. | `68432c418d51d39a` |
| Volatility-expansion fade | ETHUSDT 15m | -8.87% | 0.62 | 56.00 | -9.12% | Rechazada: su fila dentro del pack falló los controles. | `172e60eb4da34b77` |
| Volatility-expansion fade | HYPEUSDT 5m | -9.71% | 0.35 | 30.00 | -13.01% | Rechazada: su fila dentro del pack falló los controles. | `568f81c8fed9d4a6` |
| Volatility-expansion fade | SOLUSDT 15m | -11.63% | 0.62 | 68.00 | -12.10% | Rechazada: su fila dentro del pack falló los controles. | `fccb9796068310e7` |
| Volatility-expansion fade | JUPUSDT 5m | -12.33% | 0.58 | 69.00 | -14.49% | Rechazada: su fila dentro del pack falló los controles. | `9128f0137fac3c86` |
| Volatility-expansion fade | BTCUSDT 15m | -13.61% | 0.52 | 60.00 | -14.93% | Rechazada: su fila dentro del pack falló los controles. | `701b2122262f6917` |
| Volatility-expansion fade | SOLUSDT 5m | -17.50% | 0.42 | 101.00 | -19.45% | Rechazada: su fila dentro del pack falló los controles. | `3d24977d4f80be29` |
| Volatility-expansion fade | ETHUSDT 5m | -20.58% | 0.57 | 165.00 | -23.90% | Rechazada: su fila dentro del pack falló los controles. | `05f101ed365807b0` |
| Volatility-expansion fade | BTCUSDT 5m | -24.61% | 0.44 | 139.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `6ba6c6718b56a1e6` |
| OU-process spread reversion (BTC/ETH) | BTCUSDT+ETHUSDT 1h | 4.18% | 1.10 | 34.00 | -21.28% | Rechazada: su fila dentro del pack falló los controles. | `ad15d7fbaaf993e1` |
| OU-process spread reversion (BTC/ETH) | BTCUSDT+ETHUSDT 15m | 2.78% | 1.03 | 153.00 | -21.23% | Rechazada: su fila dentro del pack falló los controles. | `85ade7d8912a2d2a` |
| OU-process spread reversion (BTC/ETH) | BTCUSDT+ETHUSDT 5m | -28.68% | 0.61 | 304.00 | -32.79% | Rechazada: su fila dentro del pack falló los controles. | `0d65b1e656b54011` |
| Liquidity-dislocation wick fade | BTCUSDT 1h | 3.13% | 1.46 | 20.00 | -2.15% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 20 operaciones. | `5265f1af9510182e` |
| Liquidity-dislocation wick fade | SOLUSDT 15m | 1.96% | 1.26 | 24.00 | -3.08% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 24 operaciones. | `ae23ce71e4986a41` |
| Liquidity-dislocation wick fade | JUPUSDT 1h | 0.17% | 1.03 | 20.00 | -2.78% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 20 operaciones. | `592f7b2af52a8f20` |
| Liquidity-dislocation wick fade | ETHUSDT 1h | -1.26% | 0.68 | 11.00 | -2.85% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 11 operaciones. | `c7cb007b6ffd4584` |
| Liquidity-dislocation wick fade | HYPEUSDT 5m | -1.48% | 0.72 | 15.00 | -2.93% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 15 operaciones. | `6294bb2122b15cd7` |
| Liquidity-dislocation wick fade | SUIUSDT 1h | -1.49% | 0.66 | 11.00 | -2.38% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 11 operaciones. | `ba8a4a6b0f131825` |
| Liquidity-dislocation wick fade | JUPUSDT 15m | -2.06% | 0.73 | 18.00 | -3.10% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 18 operaciones. | `e74b6d4f5d9b2df2` |
| Liquidity-dislocation wick fade | JUPUSDT 5m | -2.13% | 0.82 | 35.00 | -5.45% | Rechazada: su fila dentro del pack falló los controles. | `4025ed3dbe53dfff` |
| Liquidity-dislocation wick fade | BTCUSDT 15m | -3.21% | 0.82 | 43.00 | -5.54% | Rechazada: su fila dentro del pack falló los controles. | `dcbf77809fdaa51c` |
| Liquidity-dislocation wick fade | SOLUSDT 1h | -3.31% | 0.50 | 15.00 | -5.51% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 15 operaciones. | `9c44b0d782320293` |
| Liquidity-dislocation wick fade | ETHUSDT 15m | -3.60% | 0.83 | 56.00 | -11.75% | Rechazada: su fila dentro del pack falló los controles. | `fb97135e89697b83` |
| Liquidity-dislocation wick fade | HYPEUSDT 15m | -3.65% | 0.55 | 14.00 | -4.87% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 14 operaciones. | `2e75ce53250af8b3` |
| Liquidity-dislocation wick fade | SUIUSDT 5m | -5.07% | 0.85 | 111.00 | -12.29% | Rechazada: su fila dentro del pack falló los controles. | `67d6e8fa3c9f0007` |
| Liquidity-dislocation wick fade | SUIUSDT 15m | -5.34% | 0.21 | 13.00 | -5.92% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 13 operaciones. | `813569f20aff02c2` |
| Liquidity-dislocation wick fade | SOLUSDT 5m | -10.31% | 0.37 | 39.00 | -13.58% | Rechazada: su fila dentro del pack falló los controles. | `b2c7ee98b4c3c124` |
| Liquidity-dislocation wick fade | ETHUSDT 5m | -15.56% | 0.56 | 105.00 | -16.90% | Rechazada: su fila dentro del pack falló los controles. | `278cd2ce1c61dc93` |
| Liquidity-dislocation wick fade | BTCUSDT 5m | -22.76% | 0.28 | 103.00 | -24.15% | Rechazada: su fila dentro del pack falló los controles. | `5f20dd2ad7a9d8cf` |
| ATR compression followed by expansion | BTCUSDT 1h | 26.34% | 1.70 | 46.00 | -16.85% | Rechazada: su fila dentro del pack falló los controles. | `8258a554356c82e4` |
| ATR compression followed by expansion | SOLUSDT 1h | 16.66% | 1.39 | 51.00 | -17.31% | Rechazada: su fila dentro del pack falló los controles. | `7a7bd74f7f402e07` |
| ATR compression followed by expansion | ETHUSDT 1h | -0.64% | 0.99 | 62.00 | -22.01% | Rechazada: su fila dentro del pack falló los controles. | `c47685979db2d4bd` |
| ATR compression followed by expansion | HYPEUSDT 15m | -2.97% | 0.89 | 49.00 | -19.08% | Rechazada: su fila dentro del pack falló los controles. | `76bb2d7326a2d4e9` |
| ATR compression followed by expansion | SUIUSDT 15m | -4.06% | 0.91 | 79.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `f743345ec1f0dd9b` |
| ATR compression followed by expansion | HYPEUSDT 1h | -5.10% | 0.49 | 15.00 | -11.29% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 15 operaciones. | `e5f04ab2c19239b0` |
| ATR compression followed by expansion | ETHUSDT 15m | -6.26% | 0.92 | 137.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `ace16db62324173c` |
| ATR compression followed by expansion | JUPUSDT 1h | -6.58% | 0.53 | 17.00 | -8.40% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 17 operaciones. | `fc3369567845b12f` |
| ATR compression followed by expansion | BTCUSDT 15m | -8.59% | 0.88 | 150.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `cf150f9675992d91` |
| ATR compression followed by expansion | SUIUSDT 1h | -9.56% | 0.61 | 38.00 | -15.79% | Rechazada: su fila dentro del pack falló los controles. | `67d497227907814b` |
| ATR compression followed by expansion | JUPUSDT 5m | -14.87% | 0.69 | 88.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `136921ba4f7b1e0f` |
| ATR compression followed by expansion | HYPEUSDT 5m | -16.67% | 0.48 | 59.00 | -19.85% | Rechazada: su fila dentro del pack falló los controles. | `afcbfdb53ddfa6af` |
| ATR compression followed by expansion | SOLUSDT 5m | -17.21% | 0.79 | 192.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `afc9570f11573d78` |
| ATR compression followed by expansion | JUPUSDT 15m | -17.46% | 0.48 | 72.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `8495cd4fbc13a5af` |
| ATR compression followed by expansion | SUIUSDT 5m | -20.23% | 0.67 | 112.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `ea4f1b3c4a9c8291` |
| ATR compression followed by expansion | SOLUSDT 15m | -20.24% | 0.46 | 76.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `f30c866844a6657f` |
| ATR compression followed by expansion | ETHUSDT 5m | -23.03% | 0.13 | 59.00 | -25.20% | Rechazada: su fila dentro del pack falló los controles. | `5132c466d424e5e8` |
| ATR compression followed by expansion | BTCUSDT 5m | -24.77% | 0.07 | 56.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `e6f389da3878b9dd` |
| Bollinger Band squeeze breakout | HYPEUSDT 1h | 62.55% | 1.57 | 121.00 | -14.08% | Rechazada: su fila dentro del pack falló los controles. | `5c2128e5190aa4b7` |
| Bollinger Band squeeze breakout | JUPUSDT 1h | 60.56% | 1.49 | 165.00 | -19.96% | Rechazada: su fila dentro del pack falló los controles. | `b59bf7e6e53987ac` |
| Bollinger Band squeeze breakout | SOLUSDT 1h | 20.59% | 1.22 | 177.00 | -19.54% | Rechazada: su fila dentro del pack falló los controles. | `1531130936c7e113` |
| Bollinger Band squeeze breakout | SOLUSDT 15m | 15.91% | 1.10 | 354.00 | -23.12% | Rechazada: su fila dentro del pack falló los controles. | `fbe36d5d0fb630d4` |
| Bollinger Band squeeze breakout | SUIUSDT 1h | 3.96% | 1.11 | 84.00 | -15.28% | Rechazada: su fila dentro del pack falló los controles. | `49a6811ff892309b` |
| Bollinger Band squeeze breakout | BTCUSDT 1h | -1.98% | 0.97 | 141.00 | -24.21% | Rechazada: su fila dentro del pack falló los controles. | `b275a56a8bd8e29b` |
| Bollinger Band squeeze breakout | SUIUSDT 15m | -4.08% | 0.97 | 215.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `297762da31d68873` |
| Bollinger Band squeeze breakout | SUIUSDT 5m | -7.17% | 0.96 | 374.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `76a53694833b4591` |
| Bollinger Band squeeze breakout | HYPEUSDT 5m | -11.82% | 0.82 | 120.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `618fcdabbf27f5ff` |
| Bollinger Band squeeze breakout | SOLUSDT 5m | -13.37% | 0.78 | 85.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `f1b587d4a8b9bd78` |
| Bollinger Band squeeze breakout | JUPUSDT 5m | -14.84% | 0.84 | 206.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `f62e58829e77d108` |
| Bollinger Band squeeze breakout | JUPUSDT 15m | -15.23% | 0.84 | 210.00 | -25.24% | Rechazada: su fila dentro del pack falló los controles. | `4d0db52f5158eca5` |
| Bollinger Band squeeze breakout | HYPEUSDT 15m | -15.48% | 0.64 | 99.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `a5754e01c8db0ac7` |
| Bollinger Band squeeze breakout | BTCUSDT 5m | -17.10% | 0.77 | 126.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `2e4e6af6e32aad42` |
| Bollinger Band squeeze breakout | ETHUSDT 1h | -17.37% | 0.69 | 147.00 | -24.44% | Rechazada: su fila dentro del pack falló los controles. | `abf94fb399206e64` |
| Bollinger Band squeeze breakout | ETHUSDT 15m | -17.41% | 0.72 | 136.00 | -25.24% | Rechazada: su fila dentro del pack falló los controles. | `268a1e7c9d0d4e89` |
| Bollinger Band squeeze breakout | BTCUSDT 15m | -19.08% | 0.81 | 270.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `9a95d5c03ea2c4df` |
| Bollinger Band squeeze breakout | ETHUSDT 5m | -20.78% | 0.56 | 94.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `c26d1d99cd13182d` |
| Realized-volatility regime breakout | ETHUSDT 1h | 25.89% | 1.69 | 50.00 | -12.11% | Rechazada: su fila dentro del pack falló los controles. | `f3a22e459849e2f4` |
| Realized-volatility regime breakout | ETHUSDT 5m | 24.95% | 1.21 | 161.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `c403a294e46f89e5` |
| Realized-volatility regime breakout | HYPEUSDT 15m | 22.60% | 1.64 | 48.00 | -12.17% | Rechazada: su fila dentro del pack falló los controles. | `6f2253d3fe503627` |
| Realized-volatility regime breakout | HYPEUSDT 1h | 20.01% | 2.01 | 28.00 | -8.50% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 28 operaciones. | `59d218f9854585de` |
| Realized-volatility regime breakout | SUIUSDT 15m | 16.56% | 1.37 | 69.00 | -19.26% | Rechazada: su fila dentro del pack falló los controles. | `b8b08ef84e7ce196` |
| Realized-volatility regime breakout | SUIUSDT 1h | 12.51% | 2.00 | 17.00 | -11.34% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 17 operaciones. | `0b5afb49810e5f1e` |
| Realized-volatility regime breakout | SOLUSDT 1h | 11.13% | 1.86 | 19.00 | -11.25% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 19 operaciones. | `d49c956fb644e2d9` |
| Realized-volatility regime breakout | SOLUSDT 15m | 2.91% | 1.07 | 77.00 | -20.20% | Rechazada: su fila dentro del pack falló los controles. | `cd3546ca776ad295` |
| Realized-volatility regime breakout | BTCUSDT 15m | 1.36% | 1.05 | 83.00 | -16.52% | Rechazada: su fila dentro del pack falló los controles. | `778f5b56944884de` |
| Realized-volatility regime breakout | JUPUSDT 1h | -2.05% | 0.88 | 21.00 | -14.75% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 21 operaciones. | `1cf98eddf2d9a1dd` |
| Realized-volatility regime breakout | BTCUSDT 1h | -4.04% | 0.79 | 23.00 | -11.28% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 23 operaciones. | `20549cfd95929186` |
| Realized-volatility regime breakout | JUPUSDT 15m | -8.14% | 0.93 | 179.00 | -18.17% | Rechazada: su fila dentro del pack falló los controles. | `db2f21a2c7621128` |
| Realized-volatility regime breakout | ETHUSDT 15m | -12.40% | 0.68 | 86.00 | -15.66% | Rechazada: su fila dentro del pack falló los controles. | `ff9424266af08bb6` |
| Realized-volatility regime breakout | HYPEUSDT 5m | -13.01% | 0.80 | 147.00 | -24.77% | Rechazada: su fila dentro del pack falló los controles. | `3a212df234626e18` |
| Realized-volatility regime breakout | JUPUSDT 5m | -13.27% | 0.75 | 86.00 | -25.18% | Rechazada: su fila dentro del pack falló los controles. | `dabefc3ea39f6ebc` |
| Realized-volatility regime breakout | SOLUSDT 5m | -17.07% | 0.79 | 124.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `406fafc984e73fd9` |
| Realized-volatility regime breakout | BTCUSDT 5m | -22.98% | 0.68 | 183.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `2fe5617c5ddb69fe` |
| Realized-volatility regime breakout | SUIUSDT 5m | -24.11% | 0.54 | 106.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `e2f5bcabf9e29fe3` |
| Opening-range breakout (UTC 00:00 anchor) | BTCUSDT 5m | 2.70% | 1.05 | 161.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `e4c6cb94e0f93e58` |
| Opening-range breakout (UTC 00:00 anchor) | BTCUSDT 15m | -0.01% | 1.02 | 132.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `674931057b7213c5` |
| Opening-range breakout (UTC 00:00 anchor) | ETHUSDT 15m | -14.61% | 0.95 | 749.00 | -25.16% | Rechazada: su fila dentro del pack falló los controles. | `327459f5841bde53` |
| Opening-range breakout (UTC 00:00 anchor) | SOLUSDT 15m | -16.76% | 0.77 | 134.00 | -25.17% | Rechazada: su fila dentro del pack falló los controles. | `230d74c340c41553` |
| Opening-range breakout (UTC 00:00 anchor) | ETHUSDT 5m | -19.63% | 0.74 | 167.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `6cf62b9a5881e44e` |
| Opening-range breakout (UTC 00:00 anchor) | SOLUSDT 5m | -20.05% | 0.64 | 115.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `4165b3d6eb11e5a6` |
| Donchian breakout with volume confirmation | SOLUSDT 1h | 53.30% | 1.40 | 240.00 | -15.34% | Rechazada: su fila dentro del pack falló los controles. | `829abb112d6b3564` |
| Donchian breakout with volume confirmation | HYPEUSDT 1h | 27.45% | 1.46 | 73.00 | -12.15% | Rechazada: su fila dentro del pack falló los controles. | `59a171bfcc44772c` |
| Donchian breakout with volume confirmation | SUIUSDT 1h | 18.80% | 1.23 | 226.00 | -18.53% | Rechazada: su fila dentro del pack falló los controles. | `de77151964899879` |
| Donchian breakout with volume confirmation | ETHUSDT 1h | 13.37% | 1.11 | 277.00 | -18.25% | Rechazada: su fila dentro del pack falló los controles. | `cdbed9c0749e2dee` |
| Donchian breakout with volume confirmation | SUIUSDT 5m | 5.91% | 1.03 | 311.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `177a598c398080b5` |
| Donchian breakout with volume confirmation | SUIUSDT 15m | 5.78% | 1.03 | 510.00 | -24.95% | Rechazada: su fila dentro del pack falló los controles. | `21f78ce657de0945` |
| Donchian breakout with volume confirmation | BTCUSDT 15m | -0.27% | 1.02 | 88.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `1fae20c044c98799` |
| Donchian breakout with volume confirmation | JUPUSDT 1h | -2.10% | 0.95 | 111.00 | -15.56% | Rechazada: su fila dentro del pack falló los controles. | `83166f4843f00a5c` |
| Donchian breakout with volume confirmation | BTCUSDT 1h | -7.22% | 0.90 | 137.00 | -19.39% | Rechazada: su fila dentro del pack falló los controles. | `7241ac0507d44fcc` |
| Donchian breakout with volume confirmation | JUPUSDT 15m | -8.91% | 0.89 | 179.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `54bb19e1a05de6da` |
| Donchian breakout with volume confirmation | SOLUSDT 15m | -11.93% | 0.92 | 295.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `c965745354daa6b5` |
| Donchian breakout with volume confirmation | ETHUSDT 15m | -13.99% | 0.83 | 184.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `5eb0eea3f01eb8e2` |
| Donchian breakout with volume confirmation | JUPUSDT 5m | -16.16% | 0.72 | 129.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `d52e6c7a32eebf4f` |
| Donchian breakout with volume confirmation | SOLUSDT 5m | -17.41% | 0.74 | 131.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `2fc3930ea465046c` |
| Donchian breakout with volume confirmation | BTCUSDT 5m | -19.99% | 0.77 | 182.00 | -25.18% | Rechazada: su fila dentro del pack falló los controles. | `c8fb5cb6cc176f79` |
| Donchian breakout with volume confirmation | ETHUSDT 5m | -20.39% | 0.69 | 136.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `afaabbec0ced695c` |
| Donchian breakout with volume confirmation | HYPEUSDT 15m | -20.41% | 0.42 | 76.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `5c205c0462bb6752` |
| Donchian breakout with volume confirmation | HYPEUSDT 5m | -20.88% | 0.69 | 132.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `178cb3b96913cf0d` |
| NR7 range expansion | SUIUSDT 15m | 59.28% | 1.34 | 197.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `31582c354b9a0b20` |
| NR7 range expansion | BTCUSDT 15m | -0.21% | 1.03 | 186.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `ac2476c0b072c5ce` |
| NR7 range expansion | SOLUSDT 1h | -0.95% | 0.99 | 114.00 | -25.21% | Rechazada: su fila dentro del pack falló los controles. | `27bd0ee031daf813` |
| NR7 range expansion | SUIUSDT 1h | -5.71% | 0.94 | 186.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `b166396fb245e795` |
| NR7 range expansion | JUPUSDT 5m | -9.05% | 0.83 | 119.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `e1bd963749ba394a` |
| NR7 range expansion | SOLUSDT 5m | -9.59% | 0.89 | 147.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `e36270395b60dab6` |
| NR7 range expansion | HYPEUSDT 5m | -11.40% | 0.79 | 85.00 | -25.19% | Rechazada: su fila dentro del pack falló los controles. | `15942691c94c98ea` |
| NR7 range expansion | SUIUSDT 5m | -16.47% | 0.33 | 44.00 | -25.25% | Rechazada: su fila dentro del pack falló los controles. | `8a681d65bad2d8a3` |
| NR7 range expansion | HYPEUSDT 15m | -18.94% | 0.54 | 89.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `6f32b08725eaabeb` |
| NR7 range expansion | JUPUSDT 1h | -19.72% | 0.77 | 182.00 | -25.20% | Rechazada: su fila dentro del pack falló los controles. | `00105142bc156266` |
| NR7 range expansion | HYPEUSDT 1h | -21.83% | 0.44 | 75.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `7e66113f81169f0d` |
| NR7 range expansion | JUPUSDT 15m | -22.00% | 0.54 | 139.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `bcf811f6d4292667` |
| NR7 range expansion | BTCUSDT 1h | -22.32% | 0.75 | 265.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `0524246ff48876fc` |
| NR7 range expansion | ETHUSDT 15m | -22.72% | 0.67 | 147.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `fc481e5d5e3a7dc4` |
| NR7 range expansion | SOLUSDT 15m | -23.00% | 0.52 | 98.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `de666d17e6bdf502` |
| NR7 range expansion | ETHUSDT 1h | -23.14% | 0.36 | 60.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `b23c7afc86cd1710` |
| NR7 range expansion | BTCUSDT 5m | -25.06% | 0.25 | 71.00 | -25.20% | Rechazada: su fila dentro del pack falló los controles. | `6670308c6596828a` |
| NR7 range expansion | ETHUSDT 5m | -25.15% | 0.24 | 85.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `746776655f8f1139` |
| Chandelier stop-and-reverse | SUIUSDT 1h | 16.97% | 1.25 | 130.00 | -25.16% | Rechazada: su fila dentro del pack falló los controles. | `c7616fd46d2b4b9e` |
| Chandelier stop-and-reverse | JUPUSDT 15m | -1.25% | 0.99 | 248.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `5b35df1d9e972c37` |
| Chandelier stop-and-reverse | SUIUSDT 15m | -2.48% | 0.96 | 105.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `825e1b5fad21bb19` |
| Chandelier stop-and-reverse | JUPUSDT 5m | -3.28% | 0.91 | 73.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `c3e96b4958878464` |
| Chandelier stop-and-reverse | HYPEUSDT 1h | -16.90% | 0.49 | 62.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `df890b8613f1ed9c` |
| Chandelier stop-and-reverse | ETHUSDT 15m | -17.66% | 0.46 | 73.00 | -25.22% | Rechazada: su fila dentro del pack falló los controles. | `df5a95cba507d325` |
| Chandelier stop-and-reverse | SOLUSDT 15m | -19.13% | 0.55 | 82.00 | -25.28% | Rechazada: su fila dentro del pack falló los controles. | `261442e42b209a06` |
| Chandelier stop-and-reverse | SOLUSDT 1h | -19.16% | 0.26 | 49.00 | -25.21% | Rechazada: su fila dentro del pack falló los controles. | `d3806c840b2d5edf` |
| Chandelier stop-and-reverse | BTCUSDT 15m | -19.57% | 0.63 | 105.00 | -25.23% | Rechazada: su fila dentro del pack falló los controles. | `caf275b98f7d30d6` |
| Chandelier stop-and-reverse | HYPEUSDT 5m | -20.31% | 0.20 | 51.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `d58f3a584616e27b` |
| Chandelier stop-and-reverse | ETHUSDT 1h | -20.44% | 0.30 | 58.00 | -25.26% | Rechazada: su fila dentro del pack falló los controles. | `c2e0f6ac495543e0` |
| Chandelier stop-and-reverse | BTCUSDT 1h | -22.05% | 0.07 | 49.00 | -25.16% | Rechazada: su fila dentro del pack falló los controles. | `0b1984dfa50f3cd8` |
| Chandelier stop-and-reverse | SUIUSDT 5m | -23.36% | 0.06 | 52.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `9bb774014ae5b75f` |
| Chandelier stop-and-reverse | JUPUSDT 1h | -23.82% | 0.62 | 161.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `abf12a3ba3257e8d` |
| Chandelier stop-and-reverse | SOLUSDT 5m | -23.92% | 0.21 | 70.00 | -25.28% | Rechazada: su fila dentro del pack falló los controles. | `ef8929b117a614c2` |
| Chandelier stop-and-reverse | HYPEUSDT 15m | -23.98% | 0.22 | 60.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `5ea73f4ccf1ab83f` |
| Chandelier stop-and-reverse | BTCUSDT 5m | -25.04% | 0.08 | 68.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `10310c9080dfecad` |
| Chandelier stop-and-reverse | ETHUSDT 5m | -25.21% | 0.12 | 69.00 | -25.28% | Rechazada: su fila dentro del pack falló los controles. | `89f7c9d7bd4f9341` |
| Failed breakout reversal | ETHUSDT 1h | 17.15% | 1.19 | 156.00 | -22.37% | Rechazada: su fila dentro del pack falló los controles. | `859af638421ee616` |
| Failed breakout reversal | HYPEUSDT 1h | 6.12% | 1.21 | 53.00 | -25.33% | Rechazada: su fila dentro del pack falló los controles. | `9a7204289700092d` |
| Failed breakout reversal | BTCUSDT 5m | 5.81% | 1.05 | 248.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `6738cdaccbb558de` |
| Failed breakout reversal | SUIUSDT 1h | 2.62% | 1.03 | 152.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `f12bf23e1042d8c9` |
| Failed breakout reversal | SOLUSDT 1h | 0.17% | 1.00 | 506.00 | -23.24% | Rechazada: su fila dentro del pack falló los controles. | `1c8839b830c9682a` |
| Failed breakout reversal | JUPUSDT 1h | -2.03% | 0.93 | 43.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `e34865480620daa5` |
| Failed breakout reversal | JUPUSDT 15m | -2.18% | 0.99 | 493.00 | -25.18% | Rechazada: su fila dentro del pack falló los controles. | `69124c28e763fe25` |
| Failed breakout reversal | ETHUSDT 15m | -5.06% | 0.95 | 98.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `df0363e4a0cffad6` |
| Failed breakout reversal | SOLUSDT 5m | -7.56% | 0.94 | 214.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `2d6aa50e697e4ea4` |
| Failed breakout reversal | BTCUSDT 15m | -8.40% | 0.91 | 116.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `fa4a7370b844db15` |
| Failed breakout reversal | JUPUSDT 5m | -12.33% | 0.58 | 53.00 | -25.35% | Rechazada: su fila dentro del pack falló los controles. | `0471c069366f71d7` |
| Failed breakout reversal | HYPEUSDT 15m | -14.30% | 0.51 | 63.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `831f4928df5a642d` |
| Failed breakout reversal | SOLUSDT 15m | -16.28% | 0.78 | 121.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `1ed358d7730bb5b5` |
| Failed breakout reversal | ETHUSDT 5m | -18.81% | 0.75 | 169.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `2b62cc3157642404` |
| Failed breakout reversal | HYPEUSDT 5m | -19.01% | 0.74 | 126.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `0ea47eb1f9f75682` |
| Failed breakout reversal | SUIUSDT 15m | -20.02% | 0.85 | 375.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `c250754d16866eab` |
| Failed breakout reversal | BTCUSDT 1h | -21.97% | 0.70 | 132.00 | -25.19% | Rechazada: su fila dentro del pack falló los controles. | `1560df497928722b` |
| Failed breakout reversal | SUIUSDT 5m | -23.46% | 0.43 | 83.00 | -25.21% | Rechazada: su fila dentro del pack falló los controles. | `27ef39cc62b8f4e9` |
| Breakout with retest confirmation | SOLUSDT 1h | 78.05% | 1.39 | 351.00 | -15.54% | Rechazada: su fila dentro del pack falló los controles. | `e2cf2e0aae688a2c` |
| Breakout with retest confirmation | JUPUSDT 1h | 26.02% | 1.14 | 268.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `5e7437e527e0ab54` |
| Breakout with retest confirmation | HYPEUSDT 1h | 8.93% | 1.16 | 114.00 | -23.22% | Rechazada: su fila dentro del pack falló los controles. | `f63ee39aedd7937a` |
| Breakout with retest confirmation | SUIUSDT 5m | 7.92% | 1.08 | 142.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `d9967351f855e7c1` |
| Breakout with retest confirmation | BTCUSDT 15m | 5.92% | 1.15 | 74.00 | -25.16% | Rechazada: su fila dentro del pack falló los controles. | `d20d2d4a2e6fa4e8` |
| Breakout with retest confirmation | SUIUSDT 1h | -0.94% | 1.00 | 166.00 | -24.26% | Rechazada: su fila dentro del pack falló los controles. | `42e0938656f85490` |
| Breakout with retest confirmation | ETHUSDT 1h | -2.70% | 0.98 | 215.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `5e807bd5e3e209d5` |
| Breakout with retest confirmation | SOLUSDT 15m | -4.73% | 0.89 | 53.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `7a40cf32eafcbf35` |
| Breakout with retest confirmation | JUPUSDT 5m | -11.94% | 0.78 | 110.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `30b248a98c542561` |
| Breakout with retest confirmation | SUIUSDT 15m | -11.96% | 0.94 | 365.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `6c3458e0f67b5555` |
| Breakout with retest confirmation | JUPUSDT 15m | -15.18% | 0.43 | 41.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `7c996800e29afb56` |
| Breakout with retest confirmation | HYPEUSDT 5m | -18.68% | 0.33 | 64.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `830e8ce23ee4afaa` |
| Breakout with retest confirmation | ETHUSDT 5m | -19.28% | 0.67 | 125.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `cd9220720ac4486b` |
| Breakout with retest confirmation | HYPEUSDT 15m | -20.93% | 0.69 | 182.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `1488cb5aa812762a` |
| Breakout with retest confirmation | BTCUSDT 1h | -21.04% | 0.54 | 86.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `b53236319a8f8cd2` |
| Breakout with retest confirmation | ETHUSDT 15m | -21.14% | 0.57 | 92.00 | -25.25% | Rechazada: su fila dentro del pack falló los controles. | `37d785e239e34557` |
| Breakout with retest confirmation | SOLUSDT 5m | -23.23% | 0.62 | 129.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `a3876ee5780840f6` |
| Breakout with retest confirmation | BTCUSDT 5m | -25.01% | 0.69 | 179.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `b2e4690682e3e7ea` |
| Breakout filtered by higher-timeframe regime | ETHUSDT 1h | 43.44% | 1.45 | 118.00 | -15.13% | Rechazada: su fila dentro del pack falló los controles. | `e174928decd9b917` |
| Breakout filtered by higher-timeframe regime | HYPEUSDT 1h | 28.10% | 1.78 | 45.00 | -9.34% | Rechazada: su fila dentro del pack falló los controles. | `638bcc430aab5a89` |
| Breakout filtered by higher-timeframe regime | SOLUSDT 1h | 23.70% | 1.35 | 138.00 | -16.01% | Rechazada: su fila dentro del pack falló los controles. | `00915ec321531a5d` |
| Breakout filtered by higher-timeframe regime | SOLUSDT 15m | 23.57% | 1.10 | 595.00 | -18.29% | Rechazada: su fila dentro del pack falló los controles. | `7b0022b3bbf0a0f7` |
| Breakout filtered by higher-timeframe regime | SUIUSDT 15m | 23.22% | 1.17 | 274.00 | -19.88% | Rechazada: su fila dentro del pack falló los controles. | `eb779038cf96353e` |
| Breakout filtered by higher-timeframe regime | SUIUSDT 5m | 19.54% | 1.07 | 431.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `e63b3a81499c0c76` |
| Breakout filtered by higher-timeframe regime | JUPUSDT 15m | 14.73% | 1.06 | 571.00 | -17.85% | Rechazada: su fila dentro del pack falló los controles. | `5b40bea28abe5ad9` |
| Breakout filtered by higher-timeframe regime | SUIUSDT 1h | 12.51% | 1.27 | 58.00 | -14.20% | Rechazada: su fila dentro del pack falló los controles. | `d7f16bbb7392b8f1` |
| Breakout filtered by higher-timeframe regime | HYPEUSDT 15m | 7.86% | 1.09 | 221.00 | -22.19% | Rechazada: su fila dentro del pack falló los controles. | `3f3e22e27e26315b` |
| Breakout filtered by higher-timeframe regime | ETHUSDT 5m | -6.76% | 0.94 | 218.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `d4b0ecf08253547f` |
| Breakout filtered by higher-timeframe regime | BTCUSDT 1h | -7.29% | 0.87 | 71.00 | -19.44% | Rechazada: su fila dentro del pack falló los controles. | `5f4eb808d715e75a` |
| Breakout filtered by higher-timeframe regime | SOLUSDT 5m | -9.19% | 0.85 | 83.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `a0cd94c290d9fc90` |
| Breakout filtered by higher-timeframe regime | JUPUSDT 1h | -12.62% | 0.68 | 62.00 | -19.97% | Rechazada: su fila dentro del pack falló los controles. | `554aedc3db1ab6ce` |
| Breakout filtered by higher-timeframe regime | JUPUSDT 5m | -14.36% | 0.78 | 144.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `2182122a5ec16d09` |
| Breakout filtered by higher-timeframe regime | BTCUSDT 15m | -14.55% | 0.91 | 346.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `8a91b2b95fabf379` |
| Breakout filtered by higher-timeframe regime | ETHUSDT 15m | -15.20% | 0.93 | 489.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `6b0f6853145a368a` |
| Breakout filtered by higher-timeframe regime | BTCUSDT 5m | -17.10% | 0.83 | 200.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `5ef67420df9d6672` |
| Breakout filtered by higher-timeframe regime | HYPEUSDT 5m | -19.40% | 0.84 | 280.00 | -25.18% | Rechazada: su fila dentro del pack falló los controles. | `20813d5a51f0787e` |
| Confirmed swing-high/swing-low breakout | SUIUSDT 1h | 21.05% | 1.23 | 212.00 | -15.12% | Rechazada: su fila dentro del pack falló los controles. | `595413017ab9e6f5` |
| Confirmed swing-high/swing-low breakout | JUPUSDT 1h | 15.56% | 1.10 | 366.00 | -15.11% | Rechazada: su fila dentro del pack falló los controles. | `7891ba697c8b55af` |
| Confirmed swing-high/swing-low breakout | HYPEUSDT 1h | 10.64% | 1.17 | 154.00 | -14.91% | Rechazada: su fila dentro del pack falló los controles. | `dee711960639dc16` |
| Confirmed swing-high/swing-low breakout | SOLUSDT 1h | 7.28% | 1.05 | 384.00 | -21.41% | Rechazada: su fila dentro del pack falló los controles. | `1cc6f7489bcaa85a` |
| Confirmed swing-high/swing-low breakout | BTCUSDT 1h | -4.09% | 0.96 | 380.00 | -19.27% | Rechazada: su fila dentro del pack falló los controles. | `a7bc5df6c8e4c698` |
| Confirmed swing-high/swing-low breakout | SUIUSDT 15m | -5.58% | 0.97 | 507.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `e1028e01c8a18c9c` |
| Confirmed swing-high/swing-low breakout | ETHUSDT 1h | -6.71% | 0.94 | 355.00 | -16.75% | Rechazada: su fila dentro del pack falló los controles. | `a76a092451c5585e` |
| Confirmed swing-high/swing-low breakout | JUPUSDT 5m | -7.87% | 0.91 | 270.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `d8f9abc4114aecd8` |
| Confirmed swing-high/swing-low breakout | BTCUSDT 15m | -15.94% | 0.80 | 243.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `18aee265a0cfecaa` |
| Confirmed swing-high/swing-low breakout | HYPEUSDT 5m | -16.10% | 0.78 | 243.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `42566826fe6d21d1` |
| Confirmed swing-high/swing-low breakout | JUPUSDT 15m | -16.31% | 0.81 | 336.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `14ecc96b136468bf` |
| Confirmed swing-high/swing-low breakout | SOLUSDT 5m | -16.75% | 0.81 | 228.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `8eb7f268a8827238` |
| Confirmed swing-high/swing-low breakout | ETHUSDT 15m | -18.61% | 0.71 | 183.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `7feebf7e6c0346a7` |
| Confirmed swing-high/swing-low breakout | ETHUSDT 5m | -22.61% | 0.66 | 240.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `b15c214c6d0bc13f` |
| Confirmed swing-high/swing-low breakout | SUIUSDT 5m | -23.56% | 0.81 | 500.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `8ef5993e63cbfedd` |
| Confirmed swing-high/swing-low breakout | SOLUSDT 15m | -23.73% | 0.80 | 498.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `9e785a5900c72fcf` |
| Confirmed swing-high/swing-low breakout | HYPEUSDT 15m | -23.87% | 0.65 | 224.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `db9bb84755c32c14` |
| Confirmed swing-high/swing-low breakout | BTCUSDT 5m | -24.65% | 0.60 | 213.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `67b99b25b085e9c3` |
| Trend structure continuation | SUIUSDT 1h | 8.78% | 1.08 | 199.00 | -18.51% | Rechazada: su fila dentro del pack falló los controles. | `ccff24de952452f7` |
| Trend structure continuation | SUIUSDT 5m | -10.61% | 0.88 | 183.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `bbcc0d86246e6617` |
| Trend structure continuation | JUPUSDT 1h | -10.81% | 0.74 | 86.00 | -15.92% | Rechazada: su fila dentro del pack falló los controles. | `441cf29ffcd8b112` |
| Trend structure continuation | ETHUSDT 1h | -11.14% | 0.84 | 181.00 | -16.97% | Rechazada: su fila dentro del pack falló los controles. | `92537292989e1b97` |
| Trend structure continuation | ETHUSDT 15m | -11.25% | 0.84 | 182.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `787c463b3e6c3072` |
| Trend structure continuation | SOLUSDT 15m | -12.84% | 0.85 | 209.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `1f9fea811a3f1d2d` |
| Trend structure continuation | BTCUSDT 1h | -13.75% | 0.80 | 187.00 | -19.40% | Rechazada: su fila dentro del pack falló los controles. | `f9ab536e5a2b9038` |
| Trend structure continuation | BTCUSDT 15m | -15.31% | 0.76 | 155.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `8b44c46b58d4b5d1` |
| Trend structure continuation | HYPEUSDT 1h | -16.09% | 0.68 | 115.00 | -21.03% | Rechazada: su fila dentro del pack falló los controles. | `7564d9c759f4cf5c` |
| Trend structure continuation | JUPUSDT 5m | -18.76% | 0.67 | 138.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `b355b6267c22f9d6` |
| Trend structure continuation | HYPEUSDT 15m | -19.37% | 0.63 | 161.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `e0e39aa7a06f5d27` |
| Trend structure continuation | SUIUSDT 15m | -19.55% | 0.80 | 282.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `7d01d062202ab8c7` |
| Trend structure continuation | HYPEUSDT 5m | -20.51% | 0.75 | 215.00 | -25.18% | Rechazada: su fila dentro del pack falló los controles. | `9d6fa82c40fa4897` |
| Trend structure continuation | JUPUSDT 15m | -20.52% | 0.71 | 231.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `9e9efcd8a3861827` |
| Trend structure continuation | SOLUSDT 5m | -24.35% | 0.51 | 135.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `d0275ff9f7f11ba3` |
| Trend structure continuation | SOLUSDT 1h | -24.53% | 0.42 | 106.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `1871db186bf5945b` |
| Trend structure continuation | BTCUSDT 5m | -24.57% | 0.30 | 91.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `79cd006cc9ce5add` |
| Trend structure continuation | ETHUSDT 5m | -24.73% | 0.57 | 189.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `495d748d710d7b2b` |
| Confirmed change-of-character reversal | SOLUSDT 1h | 32.07% | 1.40 | 180.00 | -11.86% | Rechazada: su fila dentro del pack falló los controles. | `53c79260fac01e20` |
| Confirmed change-of-character reversal | SUIUSDT 1h | 17.68% | 1.29 | 155.00 | -12.01% | Rechazada: su fila dentro del pack falló los controles. | `ea9d8bbda925b7ef` |
| Confirmed change-of-character reversal | HYPEUSDT 1h | 16.58% | 1.72 | 64.00 | -11.62% | Rechazada: su fila dentro del pack falló los controles. | `57c6d6f827921e73` |
| Confirmed change-of-character reversal | BTCUSDT 1h | 3.88% | 1.11 | 84.00 | -17.30% | Rechazada: su fila dentro del pack falló los controles. | `1ed3402c177b3e74` |
| Confirmed change-of-character reversal | SUIUSDT 5m | -5.50% | 0.93 | 206.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `6d47e2ee9138e5d3` |
| Confirmed change-of-character reversal | JUPUSDT 1h | -8.19% | 0.73 | 84.00 | -16.58% | Rechazada: su fila dentro del pack falló los controles. | `2db8f8885f24c382` |
| Confirmed change-of-character reversal | SOLUSDT 5m | -9.68% | 0.87 | 253.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `a45182e162bccc0d` |
| Confirmed change-of-character reversal | HYPEUSDT 5m | -12.92% | 0.78 | 195.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `6fc53a66891e67e8` |
| Confirmed change-of-character reversal | ETHUSDT 1h | -14.69% | 0.45 | 73.00 | -16.42% | Rechazada: su fila dentro del pack falló los controles. | `601aa6eaadbf9f9a` |
| Confirmed change-of-character reversal | BTCUSDT 15m | -15.05% | 0.77 | 211.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `a05e4911fac806e9` |
| Confirmed change-of-character reversal | ETHUSDT 15m | -16.33% | 0.85 | 418.00 | -25.19% | Rechazada: su fila dentro del pack falló los controles. | `5092b0cdaac804fd` |
| Confirmed change-of-character reversal | JUPUSDT 5m | -18.53% | 0.85 | 580.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `eaee2813eec95464` |
| Confirmed change-of-character reversal | SOLUSDT 15m | -19.70% | 0.75 | 328.00 | -23.76% | Rechazada: su fila dentro del pack falló los controles. | `9b7548cf6a934d88` |
| Confirmed change-of-character reversal | ETHUSDT 5m | -21.40% | 0.67 | 260.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `4f8ac09fff2db217` |
| Confirmed change-of-character reversal | JUPUSDT 15m | -21.45% | 0.67 | 311.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `dcaf3db73159dd47` |
| Confirmed change-of-character reversal | HYPEUSDT 15m | -21.75% | 0.70 | 269.00 | -23.88% | Rechazada: su fila dentro del pack falló los controles. | `52cde019c3b6a2e7` |
| Confirmed change-of-character reversal | SUIUSDT 15m | -23.72% | 0.65 | 296.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `dba33a781177243f` |
| Confirmed change-of-character reversal | BTCUSDT 5m | -23.95% | 0.41 | 130.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `dc4b6b4541fe22a2` |
| Support/resistance rejection | HYPEUSDT 1h | 6.53% | 1.12 | 70.00 | -14.66% | Rechazada: su fila dentro del pack falló los controles. | `420d404f7603fc55` |
| Support/resistance rejection | SUIUSDT 1h | 4.30% | 1.06 | 197.00 | -22.52% | Rechazada: su fila dentro del pack falló los controles. | `7efc035fd52a8911` |
| Support/resistance rejection | HYPEUSDT 5m | 0.40% | 1.01 | 143.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `320171df945f7651` |
| Support/resistance rejection | BTCUSDT 1h | -0.04% | 1.01 | 102.00 | -16.10% | Rechazada: su fila dentro del pack falló los controles. | `4da6bbd2b26e4d4a` |
| Support/resistance rejection | JUPUSDT 1h | -9.68% | 0.88 | 184.00 | -20.69% | Rechazada: su fila dentro del pack falló los controles. | `71fbce40b659d8c9` |
| Support/resistance rejection | SOLUSDT 1h | -12.29% | 0.84 | 201.00 | -22.91% | Rechazada: su fila dentro del pack falló los controles. | `586e4bfbebde5076` |
| Support/resistance rejection | BTCUSDT 5m | -13.70% | 0.84 | 161.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `2e65b45757afe02c` |
| Support/resistance rejection | ETHUSDT 1h | -15.35% | 0.78 | 149.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `18348694dfd105ce` |
| Support/resistance rejection | ETHUSDT 15m | -18.21% | 0.51 | 71.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `48cc7d4d0a501402` |
| Support/resistance rejection | SOLUSDT 5m | -20.39% | 0.59 | 123.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `c0b13c6f7173a804` |
| Support/resistance rejection | BTCUSDT 15m | -21.83% | 0.48 | 77.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `091a7658ad88e079` |
| Support/resistance rejection | ETHUSDT 5m | -22.72% | 0.52 | 91.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `db3b5a925e368a81` |
| Support/resistance rejection | HYPEUSDT 15m | -22.84% | 0.53 | 97.00 | -25.17% | Rechazada: su fila dentro del pack falló los controles. | `87aa05b32f193f35` |
| Support/resistance rejection | JUPUSDT 5m | -23.23% | 0.68 | 161.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `09391cc754d67dbd` |
| Support/resistance rejection | SUIUSDT 15m | -23.30% | 0.57 | 102.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `d7ff3fdf777de036` |
| Support/resistance rejection | JUPUSDT 15m | -24.38% | 0.80 | 345.00 | -25.17% | Rechazada: su fila dentro del pack falló los controles. | `e3c6691a11d10c0d` |
| Support/resistance rejection | SOLUSDT 15m | -25.05% | 0.14 | 58.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `869d55459a21e2d7` |
| Support/resistance rejection | SUIUSDT 5m | -25.09% | 0.44 | 103.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `f8d4d425007a7b6e` |
| Range sweep and reversal | SOLUSDT 1h | 35.94% | 1.29 | 137.00 | -14.83% | Rechazada: su fila dentro del pack falló los controles. | `3fe037783fb12904` |
| Range sweep and reversal | HYPEUSDT 1h | -3.78% | 0.86 | 42.00 | -15.44% | Rechazada: su fila dentro del pack falló los controles. | `017b7ed0083d7bbf` |
| Range sweep and reversal | SOLUSDT 15m | -6.52% | 0.93 | 159.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `75ffe8bf65d88feb` |
| Range sweep and reversal | BTCUSDT 1h | -9.04% | 0.79 | 60.00 | -14.59% | Rechazada: su fila dentro del pack falló los controles. | `6c1a731d40463407` |
| Range sweep and reversal | SUIUSDT 1h | -11.33% | 0.59 | 56.00 | -18.52% | Rechazada: su fila dentro del pack falló los controles. | `b307010af43eb559` |
| Range sweep and reversal | JUPUSDT 1h | -11.65% | 0.79 | 121.00 | -18.33% | Rechazada: su fila dentro del pack falló los controles. | `cd0fbceccdb45277` |
| Range sweep and reversal | ETHUSDT 1h | -13.62% | 0.56 | 58.00 | -19.41% | Rechazada: su fila dentro del pack falló los controles. | `2340aa3790b3393a` |
| Range sweep and reversal | JUPUSDT 5m | -17.65% | 0.79 | 193.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `41db19bce0262774` |
| Range sweep and reversal | JUPUSDT 15m | -18.45% | 0.61 | 102.00 | -25.19% | Rechazada: su fila dentro del pack falló los controles. | `b57d4d3d186e208e` |
| Range sweep and reversal | HYPEUSDT 15m | -18.96% | 0.46 | 64.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `bd1fe3a0307af5dc` |
| Range sweep and reversal | BTCUSDT 15m | -19.10% | 0.49 | 86.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `a9bdbb66009d3a5f` |
| Range sweep and reversal | HYPEUSDT 5m | -19.70% | 0.70 | 123.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `8709349a8e755d79` |
| Range sweep and reversal | ETHUSDT 5m | -19.91% | 0.75 | 205.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `a5042f7e30075474` |
| Range sweep and reversal | SUIUSDT 15m | -22.86% | 0.42 | 95.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `9bfe342e3423d3c0` |
| Range sweep and reversal | SUIUSDT 5m | -23.49% | 0.24 | 53.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `8f79365f14ca94fe` |
| Range sweep and reversal | ETHUSDT 15m | -23.78% | 0.63 | 171.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `2845fb29a6b4ba1c` |
| Range sweep and reversal | SOLUSDT 5m | -24.39% | 0.47 | 97.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `dc44989f344ef96e` |
| Range sweep and reversal | BTCUSDT 5m | -25.11% | 0.34 | 102.00 | -25.19% | Rechazada: su fila dentro del pack falló los controles. | `8f4f40aee34f5bde` |
| Breakout retest (pivot level + higher low) | SUIUSDT 1h | 45.20% | 1.32 | 225.00 | -19.04% | Rechazada: su fila dentro del pack falló los controles. | `0d65a259126d4d0f` |
| Breakout retest (pivot level + higher low) | BTCUSDT 15m | 3.05% | 1.07 | 82.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `50bba6b5da0e9f14` |
| Breakout retest (pivot level + higher low) | SOLUSDT 1h | -4.40% | 0.91 | 119.00 | -25.15% | Rechazada: su fila dentro del pack falló los controles. | `c26fb231f456c47f` |
| Breakout retest (pivot level + higher low) | JUPUSDT 1h | -5.83% | 0.94 | 243.00 | -21.25% | Rechazada: su fila dentro del pack falló los controles. | `ea88393f42682a6c` |
| Breakout retest (pivot level + higher low) | ETHUSDT 1h | -6.08% | 0.89 | 156.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `fc241352c259db81` |
| Breakout retest (pivot level + higher low) | HYPEUSDT 15m | -12.63% | 0.78 | 128.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `504a0d9423b7619f` |
| Breakout retest (pivot level + higher low) | JUPUSDT 5m | -14.80% | 0.80 | 141.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `d643875203786da9` |
| Breakout retest (pivot level + higher low) | HYPEUSDT 1h | -15.46% | 0.77 | 182.00 | -23.42% | Rechazada: su fila dentro del pack falló los controles. | `7901772fd5446fb1` |
| Breakout retest (pivot level + higher low) | JUPUSDT 15m | -15.88% | 0.75 | 158.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `6cf36b64891d8001` |
| Breakout retest (pivot level + higher low) | ETHUSDT 15m | -16.41% | 0.65 | 116.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `ed41fb99504b74a1` |
| Breakout retest (pivot level + higher low) | SOLUSDT 15m | -16.63% | 0.68 | 108.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `b6c657ef204c00d9` |
| Breakout retest (pivot level + higher low) | BTCUSDT 1h | -17.56% | 0.79 | 175.00 | -25.24% | Rechazada: su fila dentro del pack falló los controles. | `481cf312085118cb` |
| Breakout retest (pivot level + higher low) | SUIUSDT 15m | -19.14% | 0.80 | 252.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `e7d563681af6f5e5` |
| Breakout retest (pivot level + higher low) | SOLUSDT 5m | -19.77% | 0.71 | 150.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `cc1072c914c48a98` |
| Breakout retest (pivot level + higher low) | SUIUSDT 5m | -20.20% | 0.86 | 422.00 | -25.25% | Rechazada: su fila dentro del pack falló los controles. | `36c2bc6f3acc4d9c` |
| Breakout retest (pivot level + higher low) | HYPEUSDT 5m | -22.23% | 0.64 | 181.00 | -25.31% | Rechazada: su fila dentro del pack falló los controles. | `2e36a9c65947de15` |
| Breakout retest (pivot level + higher low) | ETHUSDT 5m | -23.90% | 0.33 | 84.00 | -25.16% | Rechazada: su fila dentro del pack falló los controles. | `0b9712b97e4801d8` |
| Breakout retest (pivot level + higher low) | BTCUSDT 5m | -24.47% | 0.21 | 77.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `f854e1f3233a0552` |
| Compression inside a prior range | ETHUSDT 1h | 46.13% | 1.73 | 122.00 | -13.23% | Rechazada: su fila dentro del pack falló los controles. | `21f1495a22c44230` |
| Compression inside a prior range | SUIUSDT 5m | 11.09% | 1.08 | 291.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `44b55670e7fb0ff4` |
| Compression inside a prior range | ETHUSDT 15m | 8.60% | 1.06 | 359.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `d16cf5428d8ca01d` |
| Compression inside a prior range | HYPEUSDT 1h | 4.66% | 1.25 | 43.00 | -5.86% | Rechazada: su fila dentro del pack falló los controles. | `869eee36662e39a2` |
| Compression inside a prior range | SUIUSDT 1h | 1.41% | 1.03 | 145.00 | -17.62% | Rechazada: su fila dentro del pack falló los controles. | `694b8e7e1b64e88c` |
| Compression inside a prior range | SOLUSDT 1h | -0.50% | 1.00 | 156.00 | -23.66% | Rechazada: su fila dentro del pack falló los controles. | `586a6a37b4df4e3a` |
| Compression inside a prior range | JUPUSDT 1h | -12.43% | 0.55 | 73.00 | -15.27% | Rechazada: su fila dentro del pack falló los controles. | `0b9424fd35100643` |
| Compression inside a prior range | BTCUSDT 1h | -13.73% | 0.63 | 83.00 | -18.22% | Rechazada: su fila dentro del pack falló los controles. | `63fb688e3f683b81` |
| Compression inside a prior range | SOLUSDT 5m | -14.74% | 0.70 | 165.00 | -25.16% | Rechazada: su fila dentro del pack falló los controles. | `334a633d4c1b9873` |
| Compression inside a prior range | SUIUSDT 15m | -17.27% | 0.79 | 239.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `db00e53fc3f766c6` |
| Compression inside a prior range | JUPUSDT 5m | -20.67% | 0.75 | 285.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `b7d9de6af293c734` |
| Compression inside a prior range | JUPUSDT 15m | -20.86% | 0.82 | 320.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `f298333e3133e23c` |
| Compression inside a prior range | BTCUSDT 15m | -22.08% | 0.51 | 142.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `1dc3421a15913f59` |
| Compression inside a prior range | HYPEUSDT 15m | -22.87% | 0.39 | 120.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `7159bfca4db1813e` |
| Compression inside a prior range | ETHUSDT 5m | -24.12% | 0.54 | 198.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `515d24586407ae8d` |
| Compression inside a prior range | SOLUSDT 15m | -24.25% | 0.71 | 309.00 | -25.17% | Rechazada: su fila dentro del pack falló los controles. | `49db8817e6d88d5e` |
| Compression inside a prior range | HYPEUSDT 5m | -24.57% | 0.33 | 125.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `e540a7ee8002c32a` |
| Compression inside a prior range | BTCUSDT 5m | -24.85% | 0.28 | 118.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `2c7196c8cc559c52` |
| Momentum exhaustion reversal | SUIUSDT 5m | 5.40% | 1.25 | 33.00 | -12.84% | Rechazada: su fila dentro del pack falló los controles. | `73a2506159a85ad4` |
| Momentum exhaustion reversal | JUPUSDT 15m | 2.62% | 1.44 | 11.00 | -3.79% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 11 operaciones. | `be7f215afc8f36ae` |
| Momentum exhaustion reversal | SOLUSDT 5m | 0.67% | 1.02 | 46.00 | -8.35% | Rechazada: su fila dentro del pack falló los controles. | `6e693e7bd4dd8608` |
| Momentum exhaustion reversal | SUIUSDT 15m | -0.83% | 0.87 | 10.00 | -5.81% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 10 operaciones. | `05ef8df067e96e95` |
| Momentum exhaustion reversal | SOLUSDT 15m | -3.22% | 0.59 | 11.00 | -7.19% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 11 operaciones. | `dc09ea94c0c306d3` |
| Momentum exhaustion reversal | BTCUSDT 15m | -6.34% | 0.14 | 14.00 | -6.63% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 14 operaciones. | `d52c63562340efb4` |
| Momentum exhaustion reversal | BTCUSDT 5m | -6.78% | 0.41 | 22.00 | -10.20% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 22 operaciones. | `f1ec8df58309ff29` |
| Momentum exhaustion reversal | ETHUSDT 15m | -7.48% | 0.08 | 11.00 | -7.94% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 11 operaciones. | `5304bc026bb08acd` |
| Momentum exhaustion reversal | HYPEUSDT 5m | -8.19% | 0.10 | 11.00 | -9.69% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 11 operaciones. | `6a6e89b10cb0909a` |
| Momentum exhaustion reversal | JUPUSDT 5m | -10.37% | 0.37 | 23.00 | -14.08% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 23 operaciones. | `ec36029a145d7f00` |
| Momentum exhaustion reversal | ETHUSDT 5m | -10.77% | 0.27 | 21.00 | -11.29% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 21 operaciones. | `b849a01d87b2408b` |
| Multi-timeframe structural alignment | ETHUSDT 1h | 48.32% | 1.94 | 110.00 | -7.23% | Rechazada: su fila dentro del pack falló los controles. | `aea9b2b6c8af346a` |
| Multi-timeframe structural alignment | HYPEUSDT 1h | 25.70% | 1.83 | 74.00 | -10.52% | Rechazada: su fila dentro del pack falló los controles. | `8d7abe9d10a2e0cc` |
| Multi-timeframe structural alignment | SUIUSDT 1h | 13.94% | 1.14 | 234.00 | -22.97% | Rechazada: su fila dentro del pack falló los controles. | `cae06c339ca696d7` |
| Multi-timeframe structural alignment | JUPUSDT 1h | 5.41% | 1.13 | 94.00 | -13.80% | Rechazada: su fila dentro del pack falló los controles. | `952ac17fa1317658` |
| Multi-timeframe structural alignment | BTCUSDT 1h | 5.12% | 1.12 | 118.00 | -11.11% | Rechazada: su fila dentro del pack falló los controles. | `8c71ba5537e0d631` |
| Multi-timeframe structural alignment | SOLUSDT 1h | -3.26% | 0.92 | 120.00 | -16.64% | Rechazada: su fila dentro del pack falló los controles. | `4ff7b66b2ade0b87` |
| Multi-timeframe structural alignment | HYPEUSDT 15m | -13.61% | 0.87 | 335.00 | -17.31% | Rechazada: su fila dentro del pack falló los controles. | `f02b0732bb7c5fa9` |
| Multi-timeframe structural alignment | JUPUSDT 5m | -13.63% | 0.81 | 262.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `103b99a209eebf2c` |
| Multi-timeframe structural alignment | SUIUSDT 5m | -17.48% | 0.86 | 560.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `a2d1664fda20347f` |
| Multi-timeframe structural alignment | ETHUSDT 5m | -18.48% | 0.81 | 269.00 | -25.22% | Rechazada: su fila dentro del pack falló los controles. | `f0d9c7b3da8fc25f` |
| Multi-timeframe structural alignment | JUPUSDT 15m | -19.21% | 0.87 | 697.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `a34e12cd88db8ef1` |
| Multi-timeframe structural alignment | BTCUSDT 15m | -19.80% | 0.69 | 216.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `850480457cd5381d` |
| Multi-timeframe structural alignment | SOLUSDT 15m | -20.58% | 0.75 | 334.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `0abf4781f8f79cef` |
| Multi-timeframe structural alignment | ETHUSDT 15m | -21.39% | 0.68 | 274.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `436f95a033558629` |
| Multi-timeframe structural alignment | HYPEUSDT 5m | -22.97% | 0.71 | 279.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `3c2b1b59db6df4cf` |
| Multi-timeframe structural alignment | SOLUSDT 5m | -23.40% | 0.55 | 193.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `b619deafa3b82bd7` |
| Multi-timeframe structural alignment | SUIUSDT 15m | -24.48% | 0.68 | 358.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `408bfa7612203aa2` |
| Multi-timeframe structural alignment | BTCUSDT 5m | -24.86% | 0.41 | 170.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `3c461b5bfd03e940` |
| Price displacement with continuation | SUIUSDT 1h | 27.33% | 2.39 | 50.00 | -5.01% | Rechazada: su fila dentro del pack falló los controles. | `2f21db59610c9249` |
| Price displacement with continuation | SUIUSDT 15m | 19.89% | 1.46 | 89.00 | -7.93% | Rechazada: su fila dentro del pack falló los controles. | `7a87657cbd8a6f53` |
| Price displacement with continuation | ETHUSDT 1h | 14.79% | 1.60 | 57.00 | -6.12% | Rechazada: su fila dentro del pack falló los controles. | `48bbf8b6e6ada97f` |
| Price displacement with continuation | HYPEUSDT 1h | 5.89% | 2.42 | 16.00 | -3.47% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 16 operaciones. | `ee7b02240f99be07` |
| Price displacement with continuation | JUPUSDT 1h | 3.67% | 1.19 | 45.00 | -12.56% | Rechazada: su fila dentro del pack falló los controles. | `543c494de5456a23` |
| Price displacement with continuation | HYPEUSDT 15m | -0.72% | 0.98 | 52.00 | -10.84% | Rechazada: su fila dentro del pack falló los controles. | `a806f69fafddf02b` |
| Price displacement with continuation | SOLUSDT 1h | -7.40% | 0.73 | 58.00 | -10.98% | Rechazada: su fila dentro del pack falló los controles. | `826dbc40bae038b8` |
| Price displacement with continuation | JUPUSDT 5m | -7.89% | 0.86 | 178.00 | -25.18% | Rechazada: su fila dentro del pack falló los controles. | `27ee794f6f9c1fca` |
| Price displacement with continuation | BTCUSDT 1h | -7.96% | 0.59 | 52.00 | -8.58% | Rechazada: su fila dentro del pack falló los controles. | `c7c187f9e33e9187` |
| Price displacement with continuation | JUPUSDT 15m | -8.13% | 0.79 | 87.00 | -15.60% | Rechazada: su fila dentro del pack falló los controles. | `f0c40ce7b9c25d84` |
| Price displacement with continuation | SOLUSDT 15m | -10.37% | 0.69 | 82.00 | -16.15% | Rechazada: su fila dentro del pack falló los controles. | `f11f31f44aba5da9` |
| Price displacement with continuation | ETHUSDT 15m | -17.16% | 0.64 | 159.00 | -24.40% | Rechazada: su fila dentro del pack falló los controles. | `91818038036dc60d` |
| Price displacement with continuation | SOLUSDT 5m | -20.95% | 0.73 | 267.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `1b2ff2e0335664cb` |
| Price displacement with continuation | SUIUSDT 5m | -22.15% | 0.55 | 184.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `3aa36b632f2269b9` |
| Price displacement with continuation | BTCUSDT 15m | -22.98% | 0.26 | 104.00 | -24.04% | Rechazada: su fila dentro del pack falló los controles. | `44f9e07aead7727f` |
| Price displacement with continuation | HYPEUSDT 5m | -23.34% | 0.54 | 175.00 | -25.19% | Rechazada: su fila dentro del pack falló los controles. | `9e7200c53099977e` |
| Price displacement with continuation | ETHUSDT 5m | -24.67% | 0.32 | 131.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `c8fe7a423cccdd59` |
| Price displacement with continuation | BTCUSDT 5m | -25.04% | 0.15 | 85.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `936a66819d5f0556` |
| Aggressive buy/sell trade-flow imbalance | JUPUSDT 1h | -1.61% | 0.47 | 16.00 | -2.84% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 16 operaciones. | `be5c4e263c27e06f` |
| Aggressive buy/sell trade-flow imbalance | SUIUSDT 15m | -3.62% | 0.72 | 56.00 | -3.99% | Rechazada: su fila dentro del pack falló los controles. | `8ab36c176c8b83bd` |
| Aggressive buy/sell trade-flow imbalance | ETHUSDT 15m | -11.41% | 0.20 | 45.00 | -11.48% | Rechazada: su fila dentro del pack falló los controles. | `2687aa4bb2b2ee97` |
| Aggressive buy/sell trade-flow imbalance | SOLUSDT 15m | -12.34% | 0.20 | 56.00 | -12.37% | Rechazada: su fila dentro del pack falló los controles. | `6e9626c80ecf22af` |
| Aggressive buy/sell trade-flow imbalance | HYPEUSDT 15m | -12.81% | 0.34 | 78.00 | -12.81% | Rechazada: su fila dentro del pack falló los controles. | `633ad784a86c2c1e` |
| Aggressive buy/sell trade-flow imbalance | JUPUSDT 15m | -21.93% | 0.26 | 164.00 | -22.04% | Rechazada: su fila dentro del pack falló los controles. | `d654032bfcf0da60` |
| Aggressive buy/sell trade-flow imbalance | BTCUSDT 15m | -23.07% | 0.16 | 116.00 | -23.21% | Rechazada: su fila dentro del pack falló los controles. | `7ba968078d371e4b` |
| Aggressive buy/sell trade-flow imbalance | HYPEUSDT 5m | -23.94% | 0.45 | 302.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `77e954a45494108c` |
| Aggressive buy/sell trade-flow imbalance | JUPUSDT 5m | -24.82% | 0.32 | 228.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `40584461143db459` |
| Aggressive buy/sell trade-flow imbalance | BTCUSDT 5m | -24.98% | 0.14 | 126.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `3adae3ced55cdcce` |
| Aggressive buy/sell trade-flow imbalance | ETHUSDT 5m | -24.99% | 0.32 | 173.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `fb10b3c36c24ac28` |
| Aggressive buy/sell trade-flow imbalance | SOLUSDT 5m | -25.01% | 0.25 | 176.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `fb285e6c3eb485c2` |
| Aggressive buy/sell trade-flow imbalance | SUIUSDT 5m | -25.11% | 0.36 | 251.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `8dfa03a234674ca2` |
| Cumulative volume delta divergence | SOLUSDT 1h | 21.87% | 1.32 | 247.00 | -16.60% | Rechazada: su fila dentro del pack falló los controles. | `9b05e75173045ed4` |
| Cumulative volume delta divergence | BTCUSDT 1h | 3.94% | 1.18 | 77.00 | -13.07% | Rechazada: su fila dentro del pack falló los controles. | `e17118e771cb2766` |
| Cumulative volume delta divergence | SUIUSDT 1h | -1.20% | 0.91 | 48.00 | -6.09% | Rechazada: su fila dentro del pack falló los controles. | `675afbf9ef27dc98` |
| Cumulative volume delta divergence | HYPEUSDT 1h | -5.35% | 0.28 | 20.00 | -6.65% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 20 operaciones. | `a82742db29c28c48` |
| Cumulative volume delta divergence | JUPUSDT 1h | -8.69% | 0.55 | 59.00 | -15.04% | Rechazada: su fila dentro del pack falló los controles. | `a3bc40dde90f99cd` |
| Cumulative volume delta divergence | HYPEUSDT 15m | -12.86% | 0.77 | 193.00 | -22.87% | Rechazada: su fila dentro del pack falló los controles. | `79b90235a689952a` |
| Cumulative volume delta divergence | ETHUSDT 1h | -13.12% | 0.34 | 64.00 | -15.90% | Rechazada: su fila dentro del pack falló los controles. | `d6d053add52efc0d` |
| Cumulative volume delta divergence | JUPUSDT 15m | -13.93% | 0.72 | 168.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `5a5ea589017cc921` |
| Cumulative volume delta divergence | SUIUSDT 15m | -17.99% | 0.66 | 219.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `7c0d2a97c5fd3232` |
| Cumulative volume delta divergence | BTCUSDT 15m | -18.29% | 0.56 | 136.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `275cb2aca9958dce` |
| Cumulative volume delta divergence | SOLUSDT 15m | -18.72% | 0.70 | 259.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `4615d4f5a8f6feb3` |
| Cumulative volume delta divergence | ETHUSDT 15m | -20.40% | 0.69 | 290.00 | -24.86% | Rechazada: su fila dentro del pack falló los controles. | `c47f18b00ed37f99` |
| Cumulative volume delta divergence | BTCUSDT 5m | -22.71% | 0.13 | 74.00 | -25.05% | Rechazada: su fila dentro del pack falló los controles. | `7b745e85ecac6bf1` |
| Cumulative volume delta divergence | SUIUSDT 5m | -23.21% | 0.47 | 138.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `9f7d8a2a98c1dadf` |
| Cumulative volume delta divergence | JUPUSDT 5m | -24.15% | 0.50 | 180.00 | -25.14% | Rechazada: su fila dentro del pack falló los controles. | `98af7f52c09824d5` |
| Cumulative volume delta divergence | SOLUSDT 5m | -24.61% | 0.59 | 180.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `cabb924fd99f640d` |
| Cumulative volume delta divergence | HYPEUSDT 5m | -25.06% | 0.25 | 116.00 | -25.06% | Rechazada: su fila dentro del pack falló los controles. | `a6a4cbd40bca8378` |
| Cumulative volume delta divergence | ETHUSDT 5m | -25.07% | 0.58 | 225.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `f42c8cbc36cb0e5d` |
| Trade-flow exhaustion | JUPUSDT 15m | 2.00% | 1.26 | 24.00 | -5.88% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 24 operaciones. | `ec2fbbad084aae29` |
| Trade-flow exhaustion | SUIUSDT 15m | -0.75% | 0.90 | 10.00 | -2.96% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 10 operaciones. | `0c1cbe15bd7213aa` |
| Trade-flow exhaustion | HYPEUSDT 15m | -2.67% | 0.61 | 11.00 | -4.82% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 11 operaciones. | `4a78aa7dabee22f0` |
| Trade-flow exhaustion | BTCUSDT 15m | -3.41% | 0.39 | 10.00 | -4.89% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 10 operaciones. | `9cf10a7ac8b4bcd0` |
| Trade-flow exhaustion | JUPUSDT 5m | -14.03% | 0.79 | 169.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `6810d44fbaf65c80` |
| Trade-flow exhaustion | HYPEUSDT 5m | -17.02% | 0.68 | 134.00 | -25.10% | Rechazada: su fila dentro del pack falló los controles. | `26d4f3a094d786a3` |
| Trade-flow exhaustion | BTCUSDT 5m | -21.02% | 0.40 | 87.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `d2b68551103e1b8c` |
| Trade-flow exhaustion | SUIUSDT 5m | -23.03% | 0.48 | 121.00 | -24.03% | Rechazada: su fila dentro del pack falló los controles. | `3eea1b8983b55638` |
| Trade-flow exhaustion | SOLUSDT 5m | -24.20% | 0.35 | 101.00 | -25.22% | Rechazada: su fila dentro del pack falló los controles. | `dd4934b630f6138a` |
| Trade-flow exhaustion | ETHUSDT 5m | -24.57% | 0.40 | 106.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `3ee27cf6f9d8dada` |
| Volume absorption with price-only confirmation | SUIUSDT 5m | 11.68% | 2.06 | 17.00 | -5.42% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 17 operaciones. | `dd4ae8baf8036dcb` |
| Volume absorption with price-only confirmation | BTCUSDT 5m | -1.60% | 0.71 | 12.00 | -3.80% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 12 operaciones. | `0741da9f349c5203` |
| Volume absorption with price-only confirmation | HYPEUSDT 5m | -2.90% | 0.71 | 13.00 | -4.55% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 13 operaciones. | `62f65ceb4a8918f2` |
| Volume absorption with price-only confirmation | SOLUSDT 5m | -6.86% | 0.23 | 13.00 | -8.05% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 13 operaciones. | `ee754e8bd16772f0` |
| Volume absorption with price-only confirmation | ETHUSDT 5m | -10.46% | 0.00 | 13.00 | -10.85% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 13 operaciones. | `aa23db921c04b6aa` |
| Volume absorption with price-only confirmation | JUPUSDT 5m | -14.36% | 0.39 | 31.00 | -15.41% | Rechazada: su fila dentro del pack falló los controles. | `1e9c01da25c549c3` |
| Trade-flow and price-displacement divergence | SOLUSDT 15m | 1.95% | 1.50 | 20.00 | -2.82% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 20 operaciones. | `aed220fd58f34aa9` |
| Trade-flow and price-displacement divergence | BTCUSDT 1h | 1.60% | 1.68 | 10.00 | -1.88% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 10 operaciones. | `244636f1593b29b6` |
| Trade-flow and price-displacement divergence | HYPEUSDT 15m | -1.32% | 0.81 | 20.00 | -5.40% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 20 operaciones. | `6a4851b98fffb1ca` |
| Trade-flow and price-displacement divergence | ETHUSDT 15m | -1.79% | 0.80 | 25.00 | -5.24% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 25 operaciones. | `f4f3688cea9083cd` |
| Trade-flow and price-displacement divergence | SUIUSDT 15m | -2.02% | 0.80 | 38.00 | -6.27% | Rechazada: su fila dentro del pack falló los controles. | `d38964621f613fbd` |
| Trade-flow and price-displacement divergence | SUIUSDT 1h | -2.05% | 0.68 | 18.00 | -3.82% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 18 operaciones. | `22b4625ea9181f87` |
| Trade-flow and price-displacement divergence | HYPEUSDT 1h | -2.28% | 0.52 | 10.00 | -4.55% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 10 operaciones. | `ed0cf5e4660e759d` |
| Trade-flow and price-displacement divergence | JUPUSDT 1h | -2.62% | 0.73 | 30.00 | -6.28% | Rechazada: su fila dentro del pack falló los controles. | `8e6332cfaa98c911` |
| Trade-flow and price-displacement divergence | BTCUSDT 15m | -8.21% | 0.13 | 24.00 | -8.21% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 24 operaciones. | `fa1769b7300a7aaa` |
| Trade-flow and price-displacement divergence | JUPUSDT 15m | -11.30% | 0.39 | 50.00 | -13.82% | Rechazada: su fila dentro del pack falló los controles. | `b90d3de33dfd6474` |
| Trade-flow and price-displacement divergence | ETHUSDT 5m | -18.27% | 0.40 | 102.00 | -19.34% | Rechazada: su fila dentro del pack falló los controles. | `cc687c1892e17160` |
| Trade-flow and price-displacement divergence | SUIUSDT 5m | -19.83% | 0.67 | 237.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `c6c462dbdca93116` |
| Trade-flow and price-displacement divergence | HYPEUSDT 5m | -20.12% | 0.55 | 144.00 | -20.60% | Rechazada: su fila dentro del pack falló los controles. | `4fc386bec22daf37` |
| Trade-flow and price-displacement divergence | SOLUSDT 5m | -23.92% | 0.30 | 130.00 | -24.39% | Rechazada: su fila dentro del pack falló los controles. | `67dd16640fcc55ba` |
| Trade-flow and price-displacement divergence | JUPUSDT 5m | -24.12% | 0.53 | 271.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `eba175e0804b906e` |
| Trade-flow and price-displacement divergence | BTCUSDT 5m | -25.01% | 0.11 | 104.00 | -25.01% | Rechazada: su fila dentro del pack falló los controles. | `480f54188a3dd75d` |
| Price impact versus signed trade volume | JUPUSDT 1h | -7.29% | 0.88 | 297.00 | -16.49% | Rechazada: su fila dentro del pack falló los controles. | `f4a172919454be56` |
| Price impact versus signed trade volume | HYPEUSDT 1h | -7.75% | 0.88 | 180.00 | -15.63% | Rechazada: su fila dentro del pack falló los controles. | `c79fce0c81299aa4` |
| Price impact versus signed trade volume | SUIUSDT 15m | -19.31% | 0.82 | 423.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `b8cc8be5ebb8d597` |
| Price impact versus signed trade volume | SUIUSDT 1h | -19.69% | 0.70 | 313.00 | -22.56% | Rechazada: su fila dentro del pack falló los controles. | `876a3b6102bca21b` |
| Price impact versus signed trade volume | JUPUSDT 5m | -19.96% | 0.85 | 709.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `6b301c08d6e7e671` |
| Price impact versus signed trade volume | SOLUSDT 1h | -21.45% | 0.67 | 298.00 | -24.24% | Rechazada: su fila dentro del pack falló los controles. | `71bad95dacb6037a` |
| Price impact versus signed trade volume | BTCUSDT 1h | -21.45% | 0.64 | 280.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `701766d63f618281` |
| Price impact versus signed trade volume | ETHUSDT 15m | -22.06% | 0.63 | 274.00 | -25.28% | Rechazada: su fila dentro del pack falló los controles. | `1f7f7847287b1ce7` |
| Price impact versus signed trade volume | ETHUSDT 1h | -23.61% | 0.58 | 284.00 | -25.00% | Rechazada: su fila dentro del pack falló los controles. | `af40b081b2f51a81` |
| Price impact versus signed trade volume | HYPEUSDT 15m | -23.64% | 0.64 | 492.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `b8f5b0e5c669a9b3` |
| Price impact versus signed trade volume | HYPEUSDT 5m | -23.67% | 0.62 | 271.00 | -25.18% | Rechazada: su fila dentro del pack falló los controles. | `ccccd70e41f83858` |
| Price impact versus signed trade volume | BTCUSDT 15m | -23.99% | 0.45 | 207.00 | -25.03% | Rechazada: su fila dentro del pack falló los controles. | `57f9a2bb8eedd48a` |
| Price impact versus signed trade volume | SOLUSDT 5m | -24.66% | 0.50 | 208.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `c922fe55b2d96e46` |
| Price impact versus signed trade volume | SUIUSDT 5m | -24.98% | 0.56 | 452.00 | -25.04% | Rechazada: su fila dentro del pack falló los controles. | `69dd389c24908490` |
| Price impact versus signed trade volume | JUPUSDT 15m | -25.01% | 0.73 | 618.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `6b6a2f0a044e1352` |
| Price impact versus signed trade volume | SOLUSDT 15m | -25.02% | 0.61 | 439.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `30443569f5db12d4` |
| Price impact versus signed trade volume | ETHUSDT 5m | -25.08% | 0.53 | 291.00 | -25.08% | Rechazada: su fila dentro del pack falló los controles. | `90e567191f1b993f` |
| Price impact versus signed trade volume | BTCUSDT 5m | -25.09% | 0.32 | 167.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `24c12d53067c69bf` |
| Trade-flow reversal after aggressive execution | SUIUSDT 5m | -5.64% | 0.66 | 35.00 | -7.86% | Rechazada: su fila dentro del pack falló los controles. | `7f80fa0825591475` |
| Trade-flow reversal after aggressive execution | ETHUSDT 5m | -8.67% | 0.27 | 23.00 | -9.30% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 23 operaciones. | `811fdc2652311b08` |
| Trade-flow reversal after aggressive execution | HYPEUSDT 5m | -8.86% | 0.74 | 71.00 | -13.02% | Rechazada: su fila dentro del pack falló los controles. | `284274305624ec31` |
| Trade-flow reversal after aggressive execution | JUPUSDT 5m | -9.12% | 0.67 | 59.00 | -10.62% | Rechazada: su fila dentro del pack falló los controles. | `a923ce711afdca48` |
| Trade-flow reversal after aggressive execution | BTCUSDT 5m | -14.55% | 0.41 | 69.00 | -15.44% | Rechazada: su fila dentro del pack falló los controles. | `b5357ed4baead951` |
| Trade-flow reversal after aggressive execution | SOLUSDT 5m | -14.61% | 0.18 | 31.00 | -14.61% | Rechazada: su fila dentro del pack falló los controles. | `9140566242ba3111` |
| VWAP plus trade-flow confluence | JUPUSDT 1h | 12.64% | 1.59 | 95.00 | -5.39% | Rechazada: su fila dentro del pack falló los controles. | `3329b4466ab7b15b` |
| VWAP plus trade-flow confluence | ETHUSDT 1h | -3.72% | 0.07 | 13.00 | -3.72% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 13 operaciones. | `398bf3ba29372b66` |
| VWAP plus trade-flow confluence | SUIUSDT 1h | -3.89% | 0.52 | 27.00 | -6.00% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 27 operaciones. | `5a580da44622027c` |
| VWAP plus trade-flow confluence | SOLUSDT 1h | -3.99% | 0.32 | 20.00 | -4.53% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 20 operaciones. | `e11fe84622bfcce3` |
| VWAP plus trade-flow confluence | HYPEUSDT 1h | -4.14% | 0.52 | 30.00 | -4.64% | Rechazada: su fila dentro del pack falló los controles. | `fbe8482b1ce94ea4` |
| VWAP plus trade-flow confluence | BTCUSDT 1h | -5.69% | 0.42 | 28.00 | -5.92% | Rechazada: su fila dentro del pack falló los controles. Falló: solo 28 operaciones. | `82186a321b2194a5` |
| VWAP plus trade-flow confluence | JUPUSDT 5m | -15.20% | 0.78 | 270.00 | -25.13% | Rechazada: su fila dentro del pack falló los controles. | `18dd3d89550a4132` |
| VWAP plus trade-flow confluence | HYPEUSDT 15m | -19.41% | 0.54 | 162.00 | -21.56% | Rechazada: su fila dentro del pack falló los controles. | `d5c9cb7933d5f513` |
| VWAP plus trade-flow confluence | ETHUSDT 15m | -19.64% | 0.56 | 195.00 | -25.16% | Rechazada: su fila dentro del pack falló los controles. | `b0e10b0543e52c37` |
| VWAP plus trade-flow confluence | SOLUSDT 15m | -19.81% | 0.60 | 219.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `bd0050f4be622def` |
| VWAP plus trade-flow confluence | HYPEUSDT 5m | -19.82% | 0.63 | 182.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `5dca9f923129ee27` |
| VWAP plus trade-flow confluence | JUPUSDT 15m | -20.00% | 0.73 | 309.00 | -22.38% | Rechazada: su fila dentro del pack falló los controles. | `a7fa860a2b3b41bb` |
| VWAP plus trade-flow confluence | ETHUSDT 5m | -22.14% | 0.56 | 193.00 | -25.02% | Rechazada: su fila dentro del pack falló los controles. | `cc98d017f01ba0a8` |
| VWAP plus trade-flow confluence | SOLUSDT 5m | -23.46% | 0.68 | 308.00 | -25.09% | Rechazada: su fila dentro del pack falló los controles. | `91128a7293626db6` |
| VWAP plus trade-flow confluence | SUIUSDT 5m | -24.47% | 0.60 | 342.00 | -25.07% | Rechazada: su fila dentro del pack falló los controles. | `90dda0cb7445756d` |
| VWAP plus trade-flow confluence | BTCUSDT 5m | -24.81% | 0.32 | 125.00 | -25.12% | Rechazada: su fila dentro del pack falló los controles. | `156677c9957aa4f6` |
| VWAP plus trade-flow confluence | SUIUSDT 15m | -24.88% | 0.34 | 169.00 | -24.88% | Rechazada: su fila dentro del pack falló los controles. | `0a4919aeda4b32f0` |
| VWAP plus trade-flow confluence | BTCUSDT 15m | -24.89% | 0.22 | 120.00 | -25.11% | Rechazada: su fila dentro del pack falló los controles. | `3764096db7816805` |

## Familia: llm_pack

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| 168-bar breakout | BTCUSDT 1h | 367.97% | 2.54 | — | -21.40% | KILLED (screen 2026-10-29) | `2c92741c86a3605a` |
| 1m range-expansion fade | ETHUSDT 1m | -99.07% | 0.00 | 2,553.00 | 99.07% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.00 (objetivo >1.2). | `07bf0698d8b278b7` |
| RSI14 L/S mean-reversion | SPXUSDT 15m | 47.66% | — | 237.00 | 21.41% | Rechazada: ninguna de sus celdas pasó todos los controles. | `eb017a535c69cc11` |
| RSI14 L/S mean-reversion | SPXUSDT 1h | -21.28% | — | 407.00 | 76.93% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5b4bcbac0d962756` |
| RSI14 L/S mean-reversion | SPXUSDT 5m | -42.55% | — | 792.00 | 58.92% | Rechazada: ninguna de sus celdas pasó todos los controles. | `541c360f4a84015f` |
| RSI2 Connors pullback (long) | JUPUSDT 15m | -71.65% | — | 1,361.00 | 74.73% | Rechazada: ninguna de sus celdas pasó todos los controles. | `8af0f6acc762e3a4` |
| RSI2 Connors pullback (long) | JUPUSDT 1h | -31.04% | — | 308.00 | 54.92% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2c47d21aa0fd4fbf` |
| RSI2 Connors pullback (long) | JUPUSDT 5m | -97.67% | — | 4,310.00 | 97.78% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2e5273452b74ccf1` |
| Bollinger(20,2) reversion | SPXUSDT 15m | -16.78% | — | 519.00 | 42.08% | Rechazada: ninguna de sus celdas pasó todos los controles. | `9ad4a7be697f1a91` |
| Bollinger(20,2) reversion | SPXUSDT 1h | -84.56% | — | 832.00 | 92.64% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4a465af2c64c9605` |
| Bollinger(20,2) reversion | SPXUSDT 5m | -83.59% | — | 1,508.00 | 86.48% | Rechazada: ninguna de sus celdas pasó todos los controles. | `286c276453e06510` |
| price z-score reversion | JUPUSDT 15m | -92.40% | — | 2,380.00 | 94.95% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5c24af8c3288df21` |
| price z-score reversion | JUPUSDT 1h | -89.68% | — | 584.00 | 94.23% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4a377012be8fadfc` |
| price z-score reversion | JUPUSDT 5m | -99.83% | — | 7,182.00 | 99.85% | Rechazada: ninguna de sus celdas pasó todos los controles. | `759e26b69fda1fc6` |
| Stochastic(14,3,3) reversion | SPXUSDT 15m | -19.07% | — | 436.00 | 44.92% | Rechazada: ninguna de sus celdas pasó todos los controles. | `40995cc3c983532c` |
| Stochastic(14,3,3) reversion | SPXUSDT 1h | -0.37% | — | 712.00 | 65.72% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0c29bf1a131c0dc6` |
| Stochastic(14,3,3) reversion | SPXUSDT 5m | -77.07% | — | 1,405.00 | 81.40% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0d808425baa199f1` |
| Williams %R reversal (long) | HYPEUSDT 15m | -72.63% | — | 1,066.00 | 74.18% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ac46ea21257463f8` |
| Williams %R reversal (long) | HYPEUSDT 1h | -54.86% | — | 236.00 | 64.75% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3f7b62322a482008` |
| Williams %R reversal (long) | HYPEUSDT 5m | -96.71% | — | 3,331.00 | 96.82% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0f51d3767760d00c` |
| MFI+RSI oversold (long) | SUIUSDT 15m | 12.43% | — | 761.00 | 53.03% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6b43c03b6c71fe23` |
| MFI+RSI oversold (long) | SUIUSDT 1h | -62.28% | — | 195.00 | 70.40% | Rechazada: ninguna de sus celdas pasó todos los controles. | `45f7b1968df00c06` |
| MFI+RSI oversold (long) | SUIUSDT 5m | -90.68% | — | 2,498.00 | 92.41% | Rechazada: ninguna de sus celdas pasó todos los controles. | `602a29e4c98a874e` |
| IBS reversion (long) | ETHUSDT 15m | -99.57% | — | 4,761.00 | 99.57% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0684d4622f1c77f9` |
| IBS reversion (long) | ETHUSDT 1h | -63.72% | — | 1,003.00 | 67.87% | Rechazada: ninguna de sus celdas pasó todos los controles. | `28a9d260dd1f9b0b` |
| IBS reversion (long) | ETHUSDT 5m | -100.00% | — | 15,409.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4cd8b0e3a91494a3` |
| session-VWAP deviation reversion | SUIUSDT 15m | -99.99% | — | 7,885.00 | 99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `09dd26b079717c94` |
| session-VWAP deviation reversion | SUIUSDT 1h | -96.82% | — | 2,871.00 | 97.38% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5da17c875e298a65` |
| session-VWAP deviation reversion | SUIUSDT 5m | -100.00% | — | 16,771.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `78fdc38a322fd997` |
| Keltner fade | ETHUSDT 15m | -80.67% | — | 1,962.00 | 83.32% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0afdc2b01b910abe` |
| Keltner fade | ETHUSDT 1h | -75.10% | — | 492.00 | 76.92% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3c157994dd8313d7` |
| Keltner fade | ETHUSDT 5m | -99.94% | — | 6,593.00 | 99.94% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5f83bd1d7c0b1341` |
| consecutive-down-bars bounce (long) | BTCUSDT 15m | -99.99% | — | 8,308.00 | 99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1fc4f63d2ec65135` |
| consecutive-down-bars bounce (long) | BTCUSDT 1h | -81.28% | — | 2,042.00 | 83.76% | Rechazada: ninguna de sus celdas pasó todos los controles. | `19dc726eae367b8f` |
| consecutive-down-bars bounce (long) | BTCUSDT 5m | -100.00% | — | 26,331.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2a3a45298c0db7f4` |
| RSI(7) 20-bar-low reversal (long) | JUPUSDT 15m | -47.63% | — | 966.00 | 72.32% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0acead9ada7f978c` |
| RSI(7) 20-bar-low reversal (long) | JUPUSDT 1h | -30.52% | — | 256.00 | 57.41% | Rechazada: ninguna de sus celdas pasó todos los controles. | `044fc515c49cbf62` |
| RSI(7) 20-bar-low reversal (long) | JUPUSDT 5m | -74.34% | — | 2,972.00 | 79.13% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5aa0dd4005a8bc20` |
| EMA(50) overextension reversion | SPXUSDT 15m | 12.28% | — | 229.00 | 40.51% | Rechazada: ninguna de sus celdas pasó todos los controles. | `8389ecb85a1a8d1a` |
| EMA(50) overextension reversion | SPXUSDT 1h | -73.02% | — | 428.00 | 86.47% | Rechazada: ninguna de sus celdas pasó todos los controles. | `688d2af5126eef15` |
| EMA(50) overextension reversion | SPXUSDT 5m | -22.59% | — | 849.00 | 45.28% | Rechazada: ninguna de sus celdas pasó todos los controles. | `8c150ac3f0a52c62` |
| ADX-gated DI cross | HYPEUSDT 4h | -29.88% | 0.40 | 29.00 | 35.10% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.40 (objetivo >1.2), solo 29 operaciones. | `674834c1010324d2` |
| ATR-expansion breakout | SOLUSDT 4h | 64.91% | 1.09 | 94.00 | 56.22% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.09 (objetivo >1.2). | `36581f107346f80f` |
| EMA 20/50 trend + EMA200 filter (long) | HYPEUSDT 15m | -16.23% | — | 295.00 | 63.88% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7782dec3ded26549` |
| EMA 20/50 trend + EMA200 filter (long) | HYPEUSDT 1h | 74.15% | — | 77.00 | 36.74% | Rechazada: ninguna de sus celdas pasó todos los controles. | `aad389671aaf3115` |
| EMA 20/50 trend + EMA200 filter (long) | HYPEUSDT 5m | -75.38% | — | 923.00 | 83.05% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1d462e75ffe493ed` |
| Supertrend(10,3) flip | HYPEUSDT 15m | -76.00% | — | 643.00 | 83.20% | Rechazada: ninguna de sus celdas pasó todos los controles. | `33a3950af4ce6b12` |
| Supertrend(10,3) flip | HYPEUSDT 1h | -73.84% | — | 167.00 | 74.65% | Rechazada: ninguna de sus celdas pasó todos los controles. | `429f377d2fe71075` |
| Supertrend(10,3) flip | HYPEUSDT 5m | -95.57% | — | 2,124.00 | 96.08% | Rechazada: ninguna de sus celdas pasó todos los controles. | `04db018f381570ec` |
| Donchian(20/10) breakout | SUIUSDT 15m | -95.90% | — | 1,928.00 | 96.82% | Rechazada: ninguna de sus celdas pasó todos los controles. | `119411455e217144` |
| Donchian(20/10) breakout | SUIUSDT 1h | -45.41% | — | 455.00 | 78.32% | Rechazada: ninguna de sus celdas pasó todos los controles. | `c3a372e6573a77ab` |
| Donchian(20/10) breakout | SUIUSDT 5m | -99.98% | — | 5,886.00 | 99.98% | Rechazada: ninguna de sus celdas pasó todos los controles. | `d996623f3fd96d71` |
| ADX + DI crossover (long) | ETHUSDT 15m | 2.46% | — | 14.00 | 6.57% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 14 operaciones. | `3a568e0ea9a0083d` |
| ADX + DI crossover (long) | ETHUSDT 5m | -9.74% | — | 24.00 | 10.44% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 24 operaciones. | `3c13d46de33e7805` |
| MACD trend (long) | BTCUSDT 15m | -74.23% | — | 1,564.00 | 74.66% | Rechazada: ninguna de sus celdas pasó todos los controles. | `13c25dadae2092d3` |
| MACD trend (long) | BTCUSDT 1h | -34.59% | — | 398.00 | 46.01% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6dee8ec6a19aac01` |
| MACD trend (long) | BTCUSDT 5m | -99.60% | — | 4,843.00 | 99.61% | Rechazada: ninguna de sus celdas pasó todos los controles. | `231621e6f2e393d4` |
| Ichimoku cloud breakout (long) | JUPUSDT 15m | -96.11% | — | 2,388.00 | 96.64% | Rechazada: ninguna de sus celdas pasó todos los controles. | `01bb14ad9ac58a1a` |
| Ichimoku cloud breakout (long) | JUPUSDT 1h | -7.23% | — | 591.00 | 54.40% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6d9a39555891b582` |
| Ichimoku cloud breakout (long) | JUPUSDT 5m | -99.98% | — | 7,370.00 | 99.98% | Rechazada: ninguna de sus celdas pasó todos los controles. | `60c4116f3be4c0cc` |
| Parabolic SAR + EMA100 (long) | SPXUSDT 15m | -52.51% | — | 215.00 | 54.82% | Rechazada: ninguna de sus celdas pasó todos los controles. | `11a2b3c3f17be2a4` |
| Parabolic SAR + EMA100 (long) | SPXUSDT 1h | -74.19% | — | 336.00 | 89.79% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5b3c7aac7c871427` |
| Parabolic SAR + EMA100 (long) | SPXUSDT 5m | -59.41% | — | 625.00 | 61.06% | Rechazada: ninguna de sus celdas pasó todos los controles. | `8ce569c046c5744f` |
| Keltner breakout (long) | SOLUSDT 15m | -72.95% | — | 721.00 | 76.16% | Rechazada: ninguna de sus celdas pasó todos los controles. | `32ff94aa8c55ccf7` |
| Keltner breakout (long) | SOLUSDT 1h | 27.86% | — | 183.00 | 26.80% | Rechazada: ninguna de sus celdas pasó todos los controles. | `244be1e23b4045a1` |
| Keltner breakout (long) | SOLUSDT 5m | -93.37% | — | 2,273.00 | 93.56% | Rechazada: ninguna de sus celdas pasó todos los controles. | `07f61c37e0916a2a` |
| triple-EMA pullback (long) | HYPEUSDT 15m | -28.62% | — | 520.00 | 57.49% | Rechazada: ninguna de sus celdas pasó todos los controles. | `14b0e86051d28ebb` |
| triple-EMA pullback (long) | HYPEUSDT 1h | -21.91% | — | 119.00 | 52.71% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3961291f395783b3` |
| triple-EMA pullback (long) | HYPEUSDT 5m | -86.75% | — | 1,531.00 | 87.81% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2a17d124a51c1b47` |
| Aroon(25) trend (long) | SUIUSDT 15m | -86.66% | — | 1,514.00 | 89.57% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6622f2173e13a972` |
| Aroon(25) trend (long) | SUIUSDT 1h | 14.51% | — | 348.00 | 55.78% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1e07f32125c7ee75` |
| Aroon(25) trend (long) | SUIUSDT 5m | -99.71% | — | 4,585.00 | 99.78% | Rechazada: ninguna de sus celdas pasó todos los controles. | `813e6def6c9832ad` |
| KAMA(10,2,30) trend | BTCUSDT 15m | -100.00% | — | 8,110.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `31da4aaf5ba987c8` |
| KAMA(10,2,30) trend | BTCUSDT 1h | -87.62% | — | 1,933.00 | 89.18% | Rechazada: ninguna de sus celdas pasó todos los controles. | `82db8dd282eb9dff` |
| KAMA(10,2,30) trend | BTCUSDT 5m | -100.00% | — | 24,366.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `50e4a6e9130d63f1` |
| Turtle 55/20 breakout | JUPUSDT 15m | -77.67% | — | 1,166.00 | 85.26% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2de91bccc5823e5e` |
| Turtle 55/20 breakout | JUPUSDT 1h | -46.85% | — | 279.00 | 69.54% | Rechazada: ninguna de sus celdas pasó todos los controles. | `134277fa4b8457a2` |
| Turtle 55/20 breakout | JUPUSDT 5m | -99.72% | — | 3,642.00 | 99.81% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2864a3260847fa66` |
| Bollinger 2.2 sigma reversion | ETHUSDT 15m | -74.79% | 0.72 | 873.00 | 75.22% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.72 (objetivo >1.2). | `4e98340d69db8ddd` |
| Bollinger squeeze scalp | HYPEUSDT 3m | -98.54% | 0.59 | 2,343.00 | 98.55% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.59 (objetivo >1.2). | `dbb04ee79de80020` |
| Bollinger-Keltner squeeze | BTCUSDT 1h | -9.57% | 0.91 | 84.00 | 21.87% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.91 (objetivo >1.2). | `19b42d07d003c39d` |
| opening-range breakout | SPXUSDT 15m | -40.32% | — | 14.00 | 50.83% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 14 operaciones. | `43b47d1a733582a6` |
| opening-range breakout | SPXUSDT 5m | -33.27% | — | 251.00 | 48.64% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2c89d4ead28f7da3` |
| TTM squeeze momentum | SOLUSDT 15m | -98.84% | — | 2,888.00 | 98.86% | Rechazada: ninguna de sus celdas pasó todos los controles. | `53729b263c8f0eb3` |
| TTM squeeze momentum | SOLUSDT 1h | -39.17% | — | 698.00 | 52.92% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4879588b99da63a1` |
| TTM squeeze momentum | SOLUSDT 5m | -99.99% | — | 7,192.00 | 99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `123925165cc46298` |
| NR7 breakout | HYPEUSDT 15m | -99.98% | — | 5,833.00 | 99.98% | Rechazada: ninguna de sus celdas pasó todos los controles. | `8c4e4ab4727f942a` |
| NR7 breakout | HYPEUSDT 1h | -97.91% | — | 1,505.00 | 98.13% | Rechazada: ninguna de sus celdas pasó todos los controles. | `246e9706c534c371` |
| NR7 breakout | HYPEUSDT 5m | -100.00% | — | 17,973.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `896ef256a0ed54a4` |
| inside-bar breakout | SUIUSDT 15m | -100.00% | — | 8,644.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7d1a1530a160f990` |
| inside-bar breakout | SUIUSDT 1h | -98.96% | — | 2,334.00 | 99.09% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2e3e605fe562862a` |
| inside-bar breakout | SUIUSDT 5m | -100.00% | — | 24,609.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4614ceee2659a1dd` |
| ATR expansion momentum (long) | ETHUSDT 15m | -50.11% | — | 754.00 | 51.29% | Rechazada: ninguna de sus celdas pasó todos los controles. | `07faf01118e47db7` |
| ATR expansion momentum (long) | ETHUSDT 1h | -6.87% | — | 242.00 | 27.26% | Rechazada: ninguna de sus celdas pasó todos los controles. | `39a981247cb376cb` |
| ATR expansion momentum (long) | ETHUSDT 5m | -88.47% | — | 2,156.00 | 88.66% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6617dd6eda6566f6` |
| 20-bar high breakout + volume (long) | JUPUSDT 15m | -85.70% | — | 718.00 | 89.69% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1068346f51a960b9` |
| 20-bar high breakout + volume (long) | JUPUSDT 1h | -44.52% | — | 180.00 | 57.66% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2f1aa8b4a21ae6b5` |
| 20-bar high breakout + volume (long) | JUPUSDT 5m | -97.16% | — | 2,116.00 | 97.70% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1dd4954f779ce0ef` |
| previous-day high/low breakout | SPXUSDT 15m | -19.61% | — | 22.00 | 41.14% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 22 operaciones. | `302dee130ad66190` |
| previous-day high/low breakout | SPXUSDT 1h | -74.49% | — | 25.00 | 89.24% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 25 operaciones. | `385551b4d84d5bc1` |
| previous-day high/low breakout | SPXUSDT 5m | -30.94% | — | 200.00 | 41.26% | Rechazada: ninguna de sus celdas pasó todos los controles. | `532c344d73a8c1a2` |
| previous-week high/low breakout | BTCUSDT 1h | -51.22% | — | 284.00 | 60.58% | Rechazada: ninguna de sus celdas pasó todos los controles. | `00f977adc63abd42` |
| Bollinger Band walk (long) | SOLUSDT 15m | -54.49% | — | 447.00 | 58.57% | Rechazada: ninguna de sus celdas pasó todos los controles. | `e4647a95c9d4b010` |
| Bollinger Band walk (long) | SOLUSDT 1h | -8.73% | — | 122.00 | 51.38% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7ce4f4b46bdec707` |
| Bollinger Band walk (long) | SOLUSDT 5m | -71.91% | — | 1,132.00 | 72.11% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1894b701c654c8d2` |
| Donchian(55) + volatility filter | SUIUSDT 15m | -77.85% | — | 704.00 | 83.23% | Rechazada: ninguna de sus celdas pasó todos los controles. | `01772670656aab82` |
| Donchian(55) + volatility filter | SUIUSDT 1h | 92.46% | — | 151.00 | 70.10% | Rechazada: ninguna de sus celdas pasó todos los controles. | `72028900e5397e7c` |
| Donchian(55) + volatility filter | SUIUSDT 5m | -96.89% | — | 2,069.00 | 97.51% | Rechazada: ninguna de sus celdas pasó todos los controles. | `541e314f3af2198c` |
| fractal breakout | ETHUSDT 15m | -69.01% | — | 1,622.00 | 82.56% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1b3091222c66406b` |
| fractal breakout | ETHUSDT 1h | 103.40% | — | 381.00 | 61.52% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2a5af8f7aed9ac76` |
| fractal breakout | ETHUSDT 5m | -99.70% | — | 4,908.00 | 99.70% | Rechazada: ninguna de sus celdas pasó todos los controles. | `9f81193cfd5bce6b` |
| impulse-bar continuation | BTCUSDT 15m | -35.34% | — | 950.00 | 41.74% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7accd54771b5b08e` |
| impulse-bar continuation | BTCUSDT 1h | -3.52% | — | 294.00 | 37.44% | Rechazada: ninguna de sus celdas pasó todos los controles. | `16a2eed10933a01a` |
| impulse-bar continuation | BTCUSDT 5m | -93.72% | — | 2,684.00 | 93.86% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4002650fee663034` |
| Chandelier breakout | ETHUSDT 4h | -22.42% | 0.94 | 181.00 | 68.28% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.94 (objetivo >1.2). | `56051a9835e556da` |
| Supertrend(10,3) + EMA200 | BTCUSDT 1h | -57.56% | 0.56 | 215.00 | 59.68% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.56 (objetivo >1.2). | `9d312a35957eeb02` |
| Donchian 55 breakout | ETHUSDT 30m | -9.10% | 0.99 | 832.00 | 44.07% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.99 (objetivo >1.2). | `579192b36954b8a7` |
| EMA 21/55 cross + ADX | SOLUSDT 1h | -26.89% | 0.75 | 77.00 | 40.91% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.75 (objetivo >1.2). | `76c9378059a7a72f` |
| Ichimoku cloud breakout | HYPEUSDT 30m | 82.93% | 1.04 | 1,512.00 | 58.73% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.04 (objetivo >1.2). | `fcd9d45747711567` |
| TTM squeeze release | SUIUSDT 1h | 39.80% | 1.07 | 328.00 | 48.67% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.07 (objetivo >1.2). | `86f4ca910fe12ca5` |
| RSI pullback in trend | JUPUSDT 30m | -82.51% | 0.90 | 861.00 | 86.33% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.90 (objetivo >1.2). | `7c5a47a6082ca6a8` |
| previous-day high/low breakout | SPXUSDT 1h | -42.85% | 0.96 | 477.00 | 73.28% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.96 (objetivo >1.2). | `74525c721c1e5df7` |
| anchored VWAP reclaim | BTCUSDT 15m | -87.72% | 0.60 | 1,271.00 | 87.72% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.60 (objetivo >1.2). | `6e6b695e5a02533c` |
| MACD cross + EMA200 | ETHUSDT 1h | -66.28% | 0.86 | 456.00 | 75.76% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.86 (objetivo >1.2). | `43ddc403102a57ee` |
| Asian range breakout | SOLUSDT 15m | -42.25% | 0.90 | 653.00 | 51.94% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.90 (objetivo >1.2). | `e2bc291d5aadd515` |
| Parabolic SAR + ADX | HYPEUSDT 1h | -87.68% | 0.77 | 408.00 | 91.96% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.77 (objetivo >1.2). | `3d301e9901f798ee` |
| Fibonacci pullback | SUIUSDT 30m | 13.11% | 1.10 | 113.00 | 18.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.10 (objetivo >1.2). | `7bc4da0aec131154` |
| Chandelier trend follower | JUPUSDT 1h | -8.99% | 0.99 | 384.00 | 64.08% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.99 (objetivo >1.2). | `e100aa2c68ea7f98` |
| range reversion, ADX<20 | BTCUSDT 30m | -24.04% | 0.60 | 118.00 | 24.17% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.60 (objetivo >1.2). | `57ae06f29347c04d` |
| ETH/BTC ratio trend pair | ETHUSDT+BTCUSDT 1h | -35.74% | 0.59 | 356.00 | 38.72% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.59 (objetivo >1.2). | `f4b9c3dec4b63f0c` |
| SOL/BTC z-score pair | SOLUSDT+BTCUSDT 1h | -43.52% | 0.67 | 220.00 | 44.46% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.67 (objetivo >1.2). | `77ea10f315b34a45` |
| previous-day sweep reversal | BTCUSDT 1h | -44.90% | 0.74 | 459.00 | 46.13% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.74 (objetivo >1.2). | `be9ac050152cedc4` |
| OBV volume breakout | ETHUSDT 15m | -79.55% | 0.88 | 1,809.00 | 80.03% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.88 (objetivo >1.2). | `65ba854ef5ab151c` |
| fast Supertrend(7,2.5) | SOLUSDT 30m | -67.79% | 0.81 | 596.00 | 68.36% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.81 (objetivo >1.2). | `f2a6b91da259748d` |
| Keltner squeeze breakout | HYPEUSDT 15m | -52.52% | 0.78 | 418.00 | 53.30% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.78 (objetivo >1.2). | `0152f94b96b229f7` |
| daily pivot bounce | SUIUSDT 15m | 4.75% | 1.06 | 87.00 | 21.24% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.07 (objetivo >1.2). | `6cd6359d97a3f6ea` |
| stochastic cross + EMA200 | JUPUSDT 15m | -91.04% | 0.81 | 1,614.00 | 92.26% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.81 (objetivo >1.2). | `dc1de6fce2ba4295` |
| EMA ribbon trend | SPXUSDT 15m | -63.78% | 0.68 | 286.00 | 67.46% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.68 (objetivo >1.2). | `a5ef053c86b989e7` |
| ROC(24) momentum (long) | JUPUSDT 15m | -97.84% | — | 3,046.00 | 98.40% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5c0b634fdaede0e4` |
| ROC(24) momentum (long) | JUPUSDT 1h | -42.15% | — | 703.00 | 60.15% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0654d1e8defd038e` |
| ROC(24) momentum (long) | JUPUSDT 5m | -100.00% | — | 8,903.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `441d46feebbf4741` |
| time-series momentum (long) | SPXUSDT 15m | -58.07% | — | 349.00 | 59.56% | Rechazada: ninguna de sus celdas pasó todos los controles. | `c0b85b73e150692b` |
| time-series momentum (long) | SPXUSDT 1h | -58.63% | — | 488.00 | 88.24% | Rechazada: ninguna de sus celdas pasó todos los controles. | `314bff1cf3e2c7bf` |
| time-series momentum (long) | SPXUSDT 5m | -68.85% | — | 921.00 | 69.94% | Rechazada: ninguna de sus celdas pasó todos los controles. | `65aa73d6580934a6` |
| Awesome Oscillator zero-cross | SOLUSDT 15m | -74.03% | — | 1,942.00 | 74.35% | Rechazada: ninguna de sus celdas pasó todos los controles. | `91fb0937449b907d` |
| Awesome Oscillator zero-cross | SOLUSDT 1h | -70.83% | — | 464.00 | 80.31% | Rechazada: ninguna de sus celdas pasó todos los controles. | `05ab8f9a5feac3c6` |
| Awesome Oscillator zero-cross | SOLUSDT 5m | -99.97% | — | 5,908.00 | 99.97% | Rechazada: ninguna de sus celdas pasó todos los controles. | `794c0ab695484537` |
| Elder Impulse (long) | HYPEUSDT 15m | -99.96% | — | 5,600.00 | 99.96% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2673529dacd42882` |
| Elder Impulse (long) | HYPEUSDT 1h | -92.17% | — | 1,398.00 | 93.20% | Rechazada: ninguna de sus celdas pasó todos los controles. | `b97ecfc2eb0c0164` |
| Elder Impulse (long) | HYPEUSDT 5m | -100.00% | — | 16,675.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `09749f57b8a2e9c3` |
| relative-strength-vs-BTC (long) | SUIUSDT+BTCUSDT 15m | -83.18% | — | 1,832.00 | 91.40% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3390c480f707807f` |
| relative-strength-vs-BTC (long) | SUIUSDT+BTCUSDT 1h | 78.63% | — | 307.00 | 49.58% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6cdb8b713a67d05e` |
| relative-strength-vs-BTC (long) | SUIUSDT+BTCUSDT 5m | -99.75% | — | 5,527.00 | 99.81% | Rechazada: ninguna de sus celdas pasó todos los controles. | `18104ff4e8782dd6` |
| TRIX(15) zero-cross | ETHUSDT 15m | -57.17% | — | 1,188.00 | 68.40% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7c81bd767635afb8` |
| TRIX(15) zero-cross | ETHUSDT 1h | -69.21% | — | 297.00 | 75.55% | Rechazada: ninguna de sus celdas pasó todos los controles. | `bb382bb4aac74a1b` |
| TRIX(15) zero-cross | ETHUSDT 5m | -98.65% | — | 3,773.00 | 98.70% | Rechazada: ninguna de sus celdas pasó todos los controles. | `84ca821cafb8db23` |
| True Strength Index (long) | BTCUSDT 15m | -55.24% | — | 941.00 | 57.78% | Rechazada: ninguna de sus celdas pasó todos los controles. | `09b1d756b24fd189` |
| True Strength Index (long) | BTCUSDT 1h | 3.30% | — | 233.00 | 22.48% | Rechazada: ninguna de sus celdas pasó todos los controles. | `85ca846eef50178c` |
| True Strength Index (long) | BTCUSDT 5m | -94.32% | — | 2,745.00 | 94.33% | Rechazada: ninguna de sus celdas pasó todos los controles. | `25eb720f2f1e4230` |
| MACD histogram acceleration (long) | JUPUSDT 15m | -90.47% | — | 2,279.00 | 93.23% | Rechazada: ninguna de sus celdas pasó todos los controles. | `091856f2528c3303` |
| MACD histogram acceleration (long) | JUPUSDT 1h | -66.11% | — | 550.00 | 75.12% | Rechazada: ninguna de sus celdas pasó todos los controles. | `333f66782c352e2f` |
| MACD histogram acceleration (long) | JUPUSDT 5m | -99.96% | — | 7,093.00 | 99.96% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4c9ff1f87bdfa415` |
| momentum acceleration | SPXUSDT 15m | -91.44% | — | 1,511.00 | 91.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3a3e56c989d5270b` |
| momentum acceleration | SPXUSDT 1h | -99.91% | — | 2,378.00 | 99.95% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ab53dde01e54511c` |
| momentum acceleration | SPXUSDT 5m | -99.10% | — | 4,394.00 | 99.15% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4b1141a4c0a4e0fe` |
| Donchian breakout | BTCUSDT 1h | 113.71% | 1.37 | — | -21.39% | KILLED (screen 2026-10-29) | `5bab921c9169c282` |
| Donchian-55 breakout | BTCUSDT 4h | 12.41% | 1.15 | 53.00 | 23.73% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.15 (objetivo >1.2). | `245680f774f9975e` |
| anchored-VWAP pullback (long) | SOLUSDT 15m | -97.81% | — | 2,650.00 | 98.02% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0728a4d094c52323` |
| anchored-VWAP pullback (long) | SOLUSDT 1h | -56.00% | — | 628.00 | 75.69% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7e8a10b20089f5b6` |
| anchored-VWAP pullback (long) | SOLUSDT 5m | -99.99% | — | 8,236.00 | 99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2307e026eeeb322e` |
| OBV breakout (long) | HYPEUSDT 15m | -68.72% | — | 645.00 | 69.73% | Rechazada: ninguna de sus celdas pasó todos los controles. | `01c91ca5c1b078f0` |
| OBV breakout (long) | HYPEUSDT 1h | -2.11% | — | 166.00 | 37.95% | Rechazada: ninguna de sus celdas pasó todos los controles. | `110881fd7ebd36ef` |
| OBV breakout (long) | HYPEUSDT 5m | -96.20% | — | 1,902.00 | 96.49% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6fb045e8b41aebfc` |
| Chaikin Money Flow (long) | SUIUSDT 15m | -83.67% | — | 1,210.00 | 88.48% | Rechazada: ninguna de sus celdas pasó todos los controles. | `48eaad233f70ffb0` |
| Chaikin Money Flow (long) | SUIUSDT 1h | -18.15% | — | 282.00 | 57.40% | Rechazada: ninguna de sus celdas pasó todos los controles. | `aa599d837e058cf2` |
| Chaikin Money Flow (long) | SUIUSDT 5m | -98.80% | — | 3,636.00 | 98.83% | Rechazada: ninguna de sus celdas pasó todos los controles. | `526632492eb03e21` |
| volume-climax reversal (long) | ETHUSDT 15m | -13.96% | — | 38.00 | 17.73% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2c49060426d846a3` |
| volume-climax reversal (long) | ETHUSDT 5m | -18.60% | — | 125.00 | 19.01% | Rechazada: ninguna de sus celdas pasó todos los controles. | `a482d7db55469ea9` |
| delta-proxy momentum (long) | BTCUSDT 15m | -44.38% | — | 589.00 | 50.55% | Rechazada: ninguna de sus celdas pasó todos los controles. | `265e5048a4872268` |
| delta-proxy momentum (long) | BTCUSDT 1h | 11.64% | — | 144.00 | 19.80% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1bff1c41937b6c73` |
| delta-proxy momentum (long) | BTCUSDT 5m | -89.28% | — | 1,850.00 | 89.51% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7fff39282bf60780` |
| VWMA vs SMA volume trend | JUPUSDT 15m | -99.90% | — | 4,441.00 | 99.93% | Rechazada: ninguna de sus celdas pasó todos los controles. | `22fe4d479f9e4a70` |
| VWMA vs SMA volume trend | JUPUSDT 1h | -98.91% | — | 1,117.00 | 99.24% | Rechazada: ninguna de sus celdas pasó todos los controles. | `17d9859226356959` |
| VWMA vs SMA volume trend | JUPUSDT 5m | -100.00% | — | 13,278.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0049a29649ae349c` |
| Force Index trend (long) | SPXUSDT 15m | -62.84% | — | 339.00 | 64.58% | Rechazada: ninguna de sus celdas pasó todos los controles. | `19cd56c9a87f3453` |
| Force Index trend (long) | SPXUSDT 1h | -70.16% | — | 493.00 | 85.93% | Rechazada: ninguna de sus celdas pasó todos los controles. | `45a1ee605647c5e7` |
| Force Index trend (long) | SPXUSDT 5m | -81.58% | — | 834.00 | 82.20% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6402b17e3c36fb87` |
| volume-profile POC | SOLUSDT 15m | -23.02% | — | 1,147.00 | 43.90% | Rechazada: ninguna de sus celdas pasó todos los controles. | `130288bb21810b88` |
| volume-profile POC | SOLUSDT 1h | -59.89% | — | 292.00 | 68.89% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3b9bbe6a6767f102` |
| volume-profile POC | SOLUSDT 5m | -97.62% | — | 3,424.00 | 97.69% | Rechazada: ninguna de sus celdas pasó todos los controles. | `24173bade2d79244` |
| EMA 5/13 volume-hour scalp | SOLUSDT 5m | -100.00% | 0.30 | 6,476.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.30 (objetivo >1.2). | `3a487848b68b17c2` |
| ETH/BTC dominance proxy | ETHUSDT+BTCUSDT 1d | 73.36% | 4.80 | 24.00 | 12.81% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 24 operaciones. | `343b1530beb9f479` |
| liquidity sweep reversal | HYPEUSDT 15m | -99.53% | — | 4,605.00 | 99.54% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5681037e1f2fa2ba` |
| liquidity sweep reversal | HYPEUSDT 1h | -92.58% | — | 1,269.00 | 94.48% | Rechazada: ninguna de sus celdas pasó todos los controles. | `22e9c2125c91795a` |
| liquidity sweep reversal | HYPEUSDT 5m | -100.00% | — | 10,658.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `422c87571282b746` |
| Fair Value Gap retest | SUIUSDT 15m | -96.90% | — | 3,569.00 | 96.93% | Rechazada: ninguna de sus celdas pasó todos los controles. | `42aa40716a743cd1` |
| Fair Value Gap retest | SUIUSDT 1h | -71.18% | — | 907.00 | 88.58% | Rechazada: ninguna de sus celdas pasó todos los controles. | `153cea6d168fb30f` |
| Fair Value Gap retest | SUIUSDT 5m | -100.00% | — | 9,550.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3284a8a5dfb83db3` |
| break-of-structure pullback | BTCUSDT 15m | -71.68% | — | 1,258.00 | 78.59% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2fcdd92b789c1d07` |
| break-of-structure pullback | BTCUSDT 1h | -34.07% | — | 323.00 | 44.84% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5741cee92cfe3f34` |
| break-of-structure pullback | BTCUSDT 5m | -97.82% | — | 3,853.00 | 97.88% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7266f373e5b1b2bd` |
| pin-bar at EMA(50) (long) | JUPUSDT 15m | -84.86% | — | 1,362.00 | 85.42% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6808d6fab9997e71` |
| pin-bar at EMA(50) (long) | JUPUSDT 1h | -37.74% | — | 344.00 | 51.88% | Rechazada: ninguna de sus celdas pasó todos los controles. | `17b1da432505de4c` |
| pin-bar at EMA(50) (long) | JUPUSDT 5m | -99.21% | — | 4,167.00 | 99.21% | Rechazada: ninguna de sus celdas pasó todos los controles. | `57381f998edc5e82` |
| engulfing-at-extreme | SPXUSDT 15m | -9.95% | — | 97.00 | 17.27% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1ef2b8ead85852f3` |
| engulfing-at-extreme | SPXUSDT 1h | -38.73% | — | 130.00 | 55.78% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2bae2e2cca86cfe3` |
| engulfing-at-extreme | SPXUSDT 5m | -32.46% | — | 286.00 | 33.05% | Rechazada: ninguna de sus celdas pasó todos los controles. | `326acd9dd3da4831` |
| double-bottom breakout | SOLUSDT 15m | -79.28% | — | 796.00 | 80.62% | Rechazada: ninguna de sus celdas pasó todos los controles. | `13c63093026103aa` |
| double-bottom breakout | SOLUSDT 1h | -34.42% | — | 131.00 | 41.83% | Rechazada: ninguna de sus celdas pasó todos los controles. | `66a293ca2e72ec77` |
| double-bottom breakout | SOLUSDT 5m | -98.33% | — | 2,728.00 | 98.33% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4e65fe5aba2df070` |
| market-structure HH/HL trend | HYPEUSDT 15m | 87.23% | — | 38.00 | 66.90% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6d0076ef99310982` |
| market-structure HH/HL trend | HYPEUSDT 1h | 18.15% | — | 37.00 | 72.39% | Rechazada: ninguna de sus celdas pasó todos los controles. | `711122410123d4f9` |
| market-structure HH/HL trend | HYPEUSDT 5m | 50.05% | — | 72.00 | 70.39% | Rechazada: ninguna de sus celdas pasó todos los controles. | `889dbba043307b30` |
| equal-highs liquidity grab (short) | SUIUSDT 15m | 70.92% | — | 388.00 | 8.41% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4951f4ee7bee5e40` |
| equal-highs liquidity grab (short) | SUIUSDT 1h | 17.85% | — | 50.00 | 7.93% | Rechazada: ninguna de sus celdas pasó todos los controles. | `d6c388d65446d6f2` |
| equal-highs liquidity grab (short) | SUIUSDT 5m | -85.58% | — | 1,788.00 | 86.90% | Rechazada: ninguna de sus celdas pasó todos los controles. | `43b40e955e317676` |
| support/resistance flip (long) | ETHUSDT 15m | -92.21% | — | 2,210.00 | 92.42% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0cff31af43ff59c6` |
| support/resistance flip (long) | ETHUSDT 1h | -59.55% | — | 496.00 | 65.58% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7820634a3d435fb8` |
| support/resistance flip (long) | ETHUSDT 5m | -99.93% | — | 6,360.00 | 99.93% | Rechazada: ninguna de sus celdas pasó todos los controles. | `22d86044f49d3989` |
| previous-day low sweep | BTCUSDT 15m | -73.45% | — | 1,325.00 | 73.84% | Rechazada: ninguna de sus celdas pasó todos los controles. | `15d4134496ccca71` |
| previous-day low sweep | BTCUSDT 1h | -60.52% | — | 848.00 | 60.89% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2c2d4b89658ff0d2` |
| previous-day low sweep | BTCUSDT 5m | -87.81% | — | 1,971.00 | 87.97% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1b963b17ececd396` |
| Asia-range breakout at London | ETHUSDT 15m | -99.99% | — | 7,724.00 | 99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2861c88a5e6a758b` |
| Asia-range breakout at London | ETHUSDT 5m | -100.00% | — | 22,125.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7700cd1777804c0f` |
| London-open fade | SOLUSDT 15m | -8.98% | — | 90.00 | 10.94% | Rechazada: ninguna de sus celdas pasó todos los controles. | `18d241a50df16a95` |
| London-open fade | SOLUSDT 5m | -20.25% | — | 261.00 | 26.76% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4e050e4c6df2bc76` |
| hour-of-day seasonality | BTCUSDT 1h | -90.05% | — | 1,841.00 | 90.65% | Rechazada: ninguna de sus celdas pasó todos los controles. | `a0e94936558e0f8d` |
| weekend effect (long) | BTCUSDT 1h | 18.20% | — | 104.00 | 14.89% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3d1888c2df77572b` |
| funding-timestamp run-up (long) | SOLUSDT 15m | -91.38% | — | 2,189.00 | 91.83% | Rechazada: ninguna de sus celdas pasó todos los controles. | `79431a6d511a6813` |
| funding-timestamp run-up (long) | SOLUSDT 5m | -86.33% | — | 2,190.00 | 86.84% | Rechazada: ninguna de sus celdas pasó todos los controles. | `36267c75f95fb98b` |
| daily-open reversion | HYPEUSDT 15m | -100.00% | — | 9,320.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `36ddd0478a2f1e8d` |
| daily-open reversion | HYPEUSDT 1h | -88.15% | — | 1,774.00 | 90.36% | Rechazada: ninguna de sus celdas pasó todos los controles. | `c9263cd9df3b7972` |
| daily-open reversion | HYPEUSDT 5m | -100.00% | — | 31,347.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `8d145cdc697ba34b` |
| mid-day-lull mean-reversion | SUIUSDT 15m | -38.09% | — | 156.00 | 44.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `9f4c55d3314cb25d` |
| mid-day-lull mean-reversion | SUIUSDT 5m | -43.45% | — | 347.00 | 50.76% | Rechazada: ninguna de sus celdas pasó todos los controles. | `14aa300745c7ac9c` |
| HYPE/BTC relative-strength trend (dollar-neutral) | HYPEUSDT+BTCUSDT 15m | -99.79% | — | 4,425.00 | 99.80% | Rechazada: ninguna de sus celdas pasó todos los controles. | `09ca8bd9aba563db` |
| HYPE/BTC relative-strength trend (dollar-neutral) | HYPEUSDT+BTCUSDT 1h | -78.83% | — | 1,055.00 | 79.68% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0bf41e48a9d8e7bb` |
| HYPE/BTC relative-strength trend (dollar-neutral) | HYPEUSDT+BTCUSDT 5m | -100.00% | — | 13,257.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `24af3a764f6d5e36` |
| ADX regime-switching | JUPUSDT 15m | -82.80% | — | 1,867.00 | 86.84% | Rechazada: ninguna de sus celdas pasó todos los controles. | `b847886b7d787c18` |
| ADX regime-switching | JUPUSDT 1h | -64.33% | — | 450.00 | 74.32% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5bb4881eb4f666e4` |
| ADX regime-switching | JUPUSDT 5m | -99.93% | — | 5,899.00 | 99.93% | Rechazada: ninguna de sus celdas pasó todos los controles. | `183cf35f452d0ab6` |
| BTC-regime-filtered trend (long) | SOLUSDT+BTCUSDT 15m | -62.08% | — | 399.00 | 68.85% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3b8e2dc2959749e9` |
| BTC-regime-filtered trend (long) | SOLUSDT+BTCUSDT 1h | -14.43% | — | 93.00 | 45.02% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7989753735967995` |
| BTC-regime-filtered trend (long) | SOLUSDT+BTCUSDT 5m | -64.82% | — | 1,280.00 | 66.83% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3b729100a58024d2` |
| multi-timeframe trend + pullback (long) | HYPEUSDT 15m | -56.77% | — | 292.00 | 58.79% | Rechazada: ninguna de sus celdas pasó todos los controles. | `212857a490a4affb` |
| multi-timeframe trend + pullback (long) | HYPEUSDT 5m | -76.49% | — | 963.00 | 76.94% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4220bc1969e3f7c2` |
| multi-timeframe Donchian breakout | SUIUSDT 15m | -96.64% | — | 2,383.00 | 97.49% | Rechazada: ninguna de sus celdas pasó todos los controles. | `527f96722d334b92` |
| RSI + MACD + EMA confluence (long) | SOLUSDT 15m | -96.46% | — | 3,041.00 | 96.53% | Rechazada: ninguna de sus celdas pasó todos los controles. | `76c34d14318d2897` |
| RSI + MACD + EMA confluence (long) | SOLUSDT 1h | -63.98% | — | 740.00 | 77.70% | Rechazada: ninguna de sus celdas pasó todos los controles. | `b6d930e6c59a5559` |
| RSI + MACD + EMA confluence (long) | SOLUSDT 5m | -100.00% | — | 9,531.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `082fb4ed5d471c0d` |
| Bollinger + RSI + volume confluence (long) | BTCUSDT 15m | -56.90% | — | 719.00 | 57.94% | Rechazada: ninguna de sus celdas pasó todos los controles. | `74c18614867a8f83` |
| Bollinger + RSI + volume confluence (long) | BTCUSDT 1h | -31.86% | — | 195.00 | 42.77% | Rechazada: ninguna de sus celdas pasó todos los controles. | `665fb55b845301b0` |
| Bollinger + RSI + volume confluence (long) | BTCUSDT 5m | -88.97% | — | 2,156.00 | 89.42% | Rechazada: ninguna de sus celdas pasó todos los controles. | `66793c35750c8090` |
| liquidation-cascade bounce (long) | HYPEUSDT 15m | -13.36% | — | 12.00 | 14.26% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 12 operaciones. | `1034267b30b30b1e` |
| liquidation-cascade bounce (long) | HYPEUSDT 5m | -24.57% | — | 45.00 | 25.42% | Rechazada: ninguna de sus celdas pasó todos los controles. | `27227b3b27418307` |
| volatility-filtered Donchian trend | HYPEUSDT 15m | -98.90% | — | 1,292.00 | 98.96% | Rechazada: ninguna de sus celdas pasó todos los controles. | `564f45bf3a1fa747` |
| volatility-filtered Donchian trend | HYPEUSDT 1h | -46.98% | — | 302.00 | 60.66% | Rechazada: ninguna de sus celdas pasó todos los controles. | `98b0b94183a8a32d` |
| volatility-filtered Donchian trend | HYPEUSDT 5m | -99.97% | — | 3,967.00 | 99.97% | Rechazada: ninguna de sus celdas pasó todos los controles. | `01ab0bc6cf254e57` |
| ETH/BTC ratio mean-reversion (dollar-neutral) | ETHUSDT+BTCUSDT 15m | -68.49% | — | 1,131.00 | 69.47% | Rechazada: ninguna de sus celdas pasó todos los controles. | `016842ce08498267` |
| ETH/BTC ratio mean-reversion (dollar-neutral) | ETHUSDT+BTCUSDT 1h | -26.89% | — | 273.00 | 29.49% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1f8f8549b7d79435` |
| ETH/BTC ratio mean-reversion (dollar-neutral) | ETHUSDT+BTCUSDT 5m | -98.28% | — | 3,395.00 | 98.28% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6d90fa3918801955` |
| HYPE/BTC beta-neutral | HYPEUSDT+BTCUSDT 4h | 4.54% | 1.15 | 28.00 | 12.42% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.15 (objetivo >1.2), solo 28 operaciones. | `97e41efcaf7b8076` |
| Heikin-Ashi trend | SUIUSDT 4h | 46.71% | 1.22 | 110.00 | 46.49% | Rechazada: ninguna de sus celdas pasó todos los controles. | `02795d4eab8bb655` |
| Heikin-Ashi trend | HYPEUSDT 1d | 7.96% | 1.22 | 10.00 | 24.11% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 10 operaciones. | `f323e2e155fc8270` |
| Hour-of-day filter | JUPUSDT 1h | 41.76% | 1.88 | — | -14.59% | KILLED (screen 2026-10-29) | `87d05e23be45b524` |
| Hull MA trend | JUPUSDT 4h | -0.40% | 1.00 | 140.00 | 65.32% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.00 (objetivo >1.2). | `0f725fc3a817c61a` |
| Hurst-gated reversion | ETHUSDT 1h | -40.93% | 0.82 | 137.00 | 66.80% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.82 (objetivo >1.2). | `1018e6dcb339dbbb` |
| JUP/SOL rotation | JUPUSDT+SOLUSDT 1d | -34.02% | 0.62 | 64.00 | 40.48% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.62 (objetivo >1.2). | `b9033295be4cc9c2` |
| Keltner breakout + 4h slope | BTCUSDT 1h | -16.12% | 0.88 | 213.00 | 44.55% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.88 (objetivo >1.2). | `28c183720f6041e1` |
| Keltner con RSI | HYPEUSDT 1h | 40.31% | 1.60 | — | -9.87% | KILLED (screen 2026-10-29) | `4f8dc290e5089b0f` |
| Keltner fade | JUPUSDT 1h | -23.86% | 0.81 | 15.00 | 84.70% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.81 (objetivo >1.2), solo 15 operaciones. | `040569ed36ebd9fa` |
| London-open breakout | BTCUSDT 15m | -31.20% | 0.91 | 165.00 | 53.82% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.91 (objetivo >1.2). | `b6cbfc76b15842c8` |
| MACD histogram momentum | SOLUSDT 4h | -40.90% | 0.80 | 111.00 | 55.01% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.80 (objetivo >1.2). | `c369a033970af267` |
| New York-open fade | ETHUSDT 15m | -22.81% | 0.25 | 72.00 | 23.79% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.25 (objetivo >1.2). | `04762c5e9604eb2a` |
| Supertrend + EMA200 | BTCUSDT 4h | 6.75% | — | 30.00 | 16.53% | Rechazada: ninguna de sus celdas pasó todos los controles. | `54aef3bd10027404` |
| EMA 20/50 cross | ETHUSDT 1h | -42.89% | — | 233.00 | 51.48% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4708e7dc55a409b5` |
| Donchian 20 breakout | SOLUSDT 15m | -69.01% | — | 1,240.00 | 73.44% | Rechazada: ninguna de sus celdas pasó todos los controles. | `8128f1260b8b6378` |
| MACD histogram + EMA50 | HYPEUSDT 1h | -47.31% | — | 350.00 | 65.92% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1497f626d223f473` |
| Ichimoku Kumo breakout | SUIUSDT 30m | 446.06% | — | 1,971.00 | 70.56% | Rechazada: ninguna de sus celdas pasó todos los controles. | `24702522793f8fe0` |
| Supertrend + RSI pullback | JUPUSDT 4h | 28.78% | — | 15.00 | 18.40% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 15 operaciones. | `3bb1691c2447fc38` |
| Keltner breakout | ETHUSDT 1h | 287.92% | — | 522.00 | 26.15% | Rechazada: ninguna de sus celdas pasó todos los controles. | `50268b8b42f8b857` |
| LinReg slope + R2 | SOLUSDT 1h | -68.68% | — | 872.00 | 79.59% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2663e9040e7bec23` |
| HH/HL structure break | HYPEUSDT 4h | -87.26% | — | 143.00 | 91.30% | Rechazada: ninguna de sus celdas pasó todos los controles. | `06656a8a7457eb49` |
| BB bounce + RSI | BTCUSDT 15m | -71.03% | — | 883.00 | 72.12% | Rechazada: ninguna de sus celdas pasó todos los controles. | `091db1070f191bab` |
| RSI 30/70, Asian only | ETHUSDT 5m | -81.77% | — | 1,513.00 | 82.80% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5ecce45c5540eb24` |
| VWAP reversion | SOLUSDT 1h | -93.13% | — | 1,330.00 | 93.69% | Rechazada: ninguna de sus celdas pasó todos los controles. | `26347694cfd0636a` |
| Keltner fade | SUIUSDT 15m | -88.64% | — | 832.00 | 90.88% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1a4a96ba3f9c21d3` |
| z-score reversion | JUPUSDT 5m | -99.75% | — | 4,683.00 | 99.77% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4ccc79929bcbe1b8` |
| RSI(2) Connors | BTCUSDT 1h | -62.81% | — | 780.00 | 65.20% | Rechazada: ninguna de sus celdas pasó todos los controles. | `bd742caefac0f20d` |
| ETH/SOL z-score pair | ETHUSDT+SOLUSDT 30m | -58.94% | — | 904.00 | 58.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3b84965499084ec8` |
| Bollinger %B | HYPEUSDT 15m | -90.13% | — | 2,729.00 | 90.95% | Rechazada: ninguna de sus celdas pasó todos los controles. | `73f003cb00c546c4` |
| London open fade | SOLUSDT 5m | -42.21% | — | 315.00 | 42.58% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0a9e5e4a7e25b684` |
| MFI divergence | SUIUSDT 30m | -96.97% | — | 1,631.00 | 97.65% | Rechazada: ninguna de sus celdas pasó todos los controles. | `44c32189aef31031` |
| Asian range breakout | BTCUSDT 1h | -14.49% | — | 258.00 | 31.80% | Rechazada: ninguna de sus celdas pasó todos los controles. | `05d888c6df13ffdf` |
| ORB 13:30 | ETHUSDT 15m | -53.72% | — | 531.00 | 54.06% | Rechazada: ninguna de sus celdas pasó todos los controles. | `076ad8bd474e946e` |
| volume breakout + BTC filter | SOLUSDT+BTCUSDT 5m | -95.96% | — | 2,877.00 | 96.10% | Rechazada: ninguna de sus celdas pasó todos los controles. | `c64fa245c9a5d5a7` |
| 52-bar high, long-only | HYPEUSDT 1h | 20.56% | — | 169.00 | 45.03% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2f8c28d0cdc329bf` |
| NR7 contraction | SUIUSDT 15m | -65.33% | — | 820.00 | 66.31% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6c9b3643ea2469e2` |
| squeeze release | JUPUSDT 1h | 7.17% | — | 114.00 | 18.67% | Rechazada: ninguna de sus celdas pasó todos los controles. | `8995c6db53ed9425` |
| 20-day high, Chandelier | BTCUSDT 1d | 12.35% | — | 13.00 | 36.53% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 13 operaciones. | `a9003311251ef79b` |
| momentum ignition | ETHUSDT 5m | 53.18% | — | 266.00 | 12.80% | Rechazada: ninguna de sus celdas pasó todos los controles. | `45ca1c5757341ad0` |
| VWAP breakout | SOLUSDT 30m | -10.01% | — | 354.00 | 27.77% | Rechazada: ninguna de sus celdas pasó todos los controles. | `9cbf5900f6574b65` |
| EMA 9/21 + VWAP | BTCUSDT 1m | -98.04% | — | 3,607.00 | 98.04% | Rechazada: ninguna de sus celdas pasó todos los controles. | `68946433d7c9b946` |
| RSI 50 cross | SOLUSDT 3m | -99.91% | — | 6,492.00 | 99.91% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5a44bbd82e7ab2d6` |
| micro mean reversion | HYPEUSDT 1m | -100.00% | — | 45,751.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `25669cc517e05bf0` |
| Supertrend 10/2 + 1H filter | SUIUSDT 5m | -99.62% | — | 4,359.00 | 99.65% | Rechazada: ninguna de sus celdas pasó todos los controles. | `250e534246ea2940` |
| micro breakout | JUPUSDT 1m | -100.00% | — | 45,290.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0b8d1313d1451bff` |
| VWAP wick bounce | BTCUSDT 3m | -100.00% | — | 11,141.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `338670fb5c339aeb` |
| StochRSI cross | ETHUSDT 5m | -97.06% | — | 3,272.00 | 97.06% | Rechazada: ninguna de sus celdas pasó todos los controles. | `003100115bfa0ef1` |
| CVD proxy | SOLUSDT 1m | -100.00% | — | 290,139.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `27c3aaf8062cd8b0` |
| ATR envelope fade | HYPEUSDT 3m | -99.95% | — | 7,393.00 | 99.95% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3cb8abe293396e44` |
| session open momentum | BTCUSDT 15m | -45.72% | — | 768.00 | 53.10% | Rechazada: ninguna de sus celdas pasó todos los controles. | `246796204c46da21` |
| overnight range breakout | ETHUSDT 30m | -22.03% | — | 42.00 | 31.25% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7a4eafb90dd8a3e1` |
| session extreme fade | SOLUSDT 15m | -45.62% | — | 177.00 | 49.56% | Rechazada: ninguna de sus celdas pasó todos los controles. | `41f1705cdace611b` |
| weekend gap fade | SUIUSDT 1h | 11.98% | — | 76.00 | 22.63% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0dce64b53b22b009` |
| VWAP band mode switch | JUPUSDT 15m | -100.00% | — | 22,939.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `865a7b20d9592b0c` |
| trend pullback | SPCX 15m | -55.85% | — | 375.00 | 64.46% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2376cf90859b2538` |
| momentum + OBV | BTCUSDT 30m | -80.92% | — | 1,804.00 | 82.32% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5e7be87d70c15bf9` |
| Ichimoku + Kumo twist | ETHUSDT 1h | -42.61% | — | 188.00 | 46.93% | Rechazada: ninguna de sus celdas pasó todos los controles. | `49fba4ca5ef20ec1` |
| MTF confluence | SOLUSDT 15m | -99.86% | — | 7,033.00 | 99.86% | Rechazada: ninguna de sus celdas pasó todos los controles. | `29efbee27fe03581` |
| Parabolic SAR trend | SOLUSDT 1h | -12.98% | 0.96 | 360.00 | 42.93% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.96 (objetivo >1.2). | `6e2c370ad9a43c21` |
| VWAP bounce | SPCX 5m | -85.39% | — | 1,273.00 | 85.98% | Rechazada: ninguna de sus celdas pasó todos los controles. | `214ca21817e6718b` |
| stochastic reversion | SPCX 1m | -63.23% | — | 1,491.00 | 78.72% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7e7eee147093a60d` |
| Keltner breakout, S/R | HYPEUSDT 1m | -100.00% | — | 172,204.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `819c9580c85842a8` |
| VWAP bounce | BTCUSDT 15m | -99.88% | — | 5,776.00 | 99.88% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3a50d1b7216e889d` |
| RSI extremes | ETHUSDT 1m | -100.00% | — | 41,005.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `c3a87f2efe46ad75` |
| DI cross, ADX>25 | SOLUSDT 1m | -100.00% | — | 10,005.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `60a2a9de7ad41206` |
| PSAR reversal | SUIUSDT 1m | -100.00% | — | 85,775.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `00e0f70ad390778e` |
| Bollinger breakout | HYPEUSDT 1m | -100.00% | — | 16,379.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `30657f6a3476fec1` |
| Bollinger breakout | SOLUSDT 3m | -100.00% | — | 16,656.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `51e757c144076762` |
| EMA 9/21 cross | SPCX 15m | -49.97% | — | 487.00 | 55.39% | Rechazada: ninguna de sus celdas pasó todos los controles. | `78a4dfd001a6cbf7` |
| POC bounce | ETHUSDT 30m | -65.76% | — | 1,295.00 | 69.22% | Rechazada: ninguna de sus celdas pasó todos los controles. | `40a62312ccfcdf98` |
| Bollinger breakout | BTCUSDT 3m | -100.00% | — | 18,561.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4e77a1be6108f0af` |
| stochastic cross | JUPUSDT 15m | -99.99% | — | 8,346.00 | 99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `70f97efc14907117` |
| DI cross, ADX>25 | SOLUSDT 1m | -100.00% | — | 12,595.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7889b45cf034d8de` |
| Supertrend | ETHUSDT 30m | -81.46% | — | 1,419.00 | 81.73% | Rechazada: ninguna de sus celdas pasó todos los controles. | `59b53b133165e34d` |
| Ichimoku breakout | SOLUSDT 1m | -100.00% | — | 80,855.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2e3a0d4c99c37991` |
| Keltner breakout, S/R | HYPEUSDT 30m | -100.00% | — | 4,155.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `adcd4918c94a19f7` |
| POC bounce | JUPUSDT 3m | -100.00% | — | 16,868.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `c43c7ed28bbe520e` |
| stochastic cross | ETHUSDT 5m | -100.00% | — | 26,831.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `814d633c450ef69f` |
| Bollinger breakout, S/R | BTCUSDT 3m | -100.00% | — | 38,724.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ccc1bfa3d1d0b408` |
| POC bounce | SPCX 30m | -67.33% | — | 330.00 | 67.91% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0d27aaf1353a9c48` |
| POC bounce | ETHUSDT 3m | -99.98% | — | 7,431.00 | 99.98% | Rechazada: ninguna de sus celdas pasó todos los controles. | `579745d9b4468c8b` |
| Ichimoku, S/R | JUPUSDT 15m | -100.00% | — | 18,799.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `380d53e834b0ba86` |
| Ichimoku breakout | HYPEUSDT 15m | -100.00% | — | 8,942.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1956a6b98deef8af` |
| DI cross, ADX>25 | JUPUSDT 30m | -52.80% | — | 377.00 | 68.75% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0280329207f4d3d9` |
| Ichimoku breakout | BTCUSDT 1m | -100.00% | — | 365,975.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `f5148447ac6bc001` |
| MACD histogram, S/R | SOLUSDT 15m | -99.91% | — | 4,652.00 | 99.91% | Rechazada: ninguna de sus celdas pasó todos los controles. | `c9b25dac593875b1` |
| VWAP bounce | ETHUSDT 1m | -100.00% | — | 28,535.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4e9e7e4aa9610f0e` |
| Bollinger breakout, S/R | SUIUSDT 1m | -100.00% | — | 119,388.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `a03d86ba7c0b7f7b` |
| VWAP bounce | JUPUSDT 30m | -99.99% | — | 7,701.00 | 99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6d76955e0ecf5f01` |
| Keltner breakout | SOLUSDT 30m | -99.76% | — | 4,222.00 | 99.77% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4ce424a180ab9670` |
| POC bounce | HYPEUSDT 5m | -100.00% | — | 12,024.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `014d9cfc30683cac` |
| EMA 9/21 cross | JUPUSDT 1m | -100.00% | — | 48,405.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `301fd77e3e52dff9` |
| DI cross, ADX>25 | SUIUSDT 30m | -47.86% | — | 478.00 | 47.86% | Rechazada: ninguna de sus celdas pasó todos los controles. | `15f1c7c79b461dbd` |
| PSAR reversal | ETHUSDT 3m | -100.00% | — | 22,698.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5dca2a61088fc8de` |
| PSAR reversal | SOLUSDT 15m | -99.84% | — | 5,860.00 | 99.84% | Rechazada: ninguna de sus celdas pasó todos los controles. | `14e7e6dd14206d6f` |
| VWAP bounce | JUPUSDT 1m | -100.00% | — | 22,995.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `239f08656f6149f4` |
| Supertrend | SOLUSDT 3m | -100.00% | — | 16,007.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4e49116a1483759e` |
| DI cross, ADX>25 | BTCUSDT 5m | -86.81% | — | 1,930.00 | 87.63% | Rechazada: ninguna de sus celdas pasó todos los controles. | `bbc8e2c8e336b609` |
| POC bounce | ETHUSDT 15m | -99.80% | — | 5,591.00 | 99.80% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1325025ba31b7ce8` |
| Bollinger breakout | SUIUSDT 3m | -100.00% | — | 23,730.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `b56d86b8b123fab4` |
| stochastic cross, S/R | SOLUSDT 15m | -100.00% | — | 10,928.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2eb5711049ca4fa5` |
| RSI-2 snap-back | SUIUSDT 1h | -7.92% | 0.93 | 134.00 | 29.60% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.93 (objetivo >1.2). | `80e8e4eab0cc90c8` |
| EMA 9/21 cross, EMA200 filter | BTCUSDT 1m | -100.00% | 0.04 | 26,029.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.04 (objetivo >1.2). | `c511476869a19407` |
| daily-VWAP pullback | ETHUSDT 5m | -99.98% | 0.51 | 6,147.00 | 99.98% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.51 (objetivo >1.2). | `61dcfd98afb6db8e` |
| RSI(2) mean reversion | SOLUSDT 1m | -100.00% | 0.12 | 54,708.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.12 (objetivo >1.2). | `2981e2a8fd579f43` |
| Bollinger squeeze breakout | HYPEUSDT 5m | -97.51% | 0.64 | 1,944.00 | 97.63% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.64 (objetivo >1.2). | `e694afa7a928495d` |
| Donchian 20 + volume | SUIUSDT 3m | -100.00% | 0.58 | 16,459.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `4149b92e3d838e8a` |
| StochRSI pullback | JUPUSDT 5m | -100.00% | 0.77 | 7,100.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.77 (objetivo >1.2). | `8fce3d5fee0bb443` |
| NY-open range breakout | BTCUSDT 5m | -69.43% | 0.56 | 722.00 | 70.02% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.56 (objetivo >1.2). | `6031daf0766848bb` |
| MACD zero-cross + ADX | ETHUSDT 1m | -100.00% | 0.10 | 44,716.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.10 (objetivo >1.2). | `85c005ff28968d7e` |
| Supertrend + 1h EMA50 slope | SOLUSDT 5m | -99.89% | 0.73 | 4,324.00 | 99.89% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.73 (objetivo >1.2). | `d6801d06e5155c64` |
| Bollinger range fade, ADX<18 | BTCUSDT 1m | -99.83% | 0.08 | 4,518.00 | 99.83% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.08 (objetivo >1.2). | `db8ebc131d05f660` |
| momentum ignition continuation | HYPEUSDT 1m | -100.00% | 0.29 | 7,373.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.29 (objetivo >1.2). | `21c1e477f9e6c349` |
| VWAP deviation fade | SUIUSDT 5m | -100.00% | 0.14 | 12,684.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.15 (objetivo >1.2). | `4d370e11fe7f532d` |
| EMA ribbon + RSI(7) | JUPUSDT 3m | -100.00% | 0.63 | 13,238.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.63 (objetivo >1.2). | `074d282d7cadaff6` |
| EMA 20 pullback | SPXUSDT 5m | -95.81% | 0.58 | 2,008.00 | 95.82% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `53ce51b561957871` |
| ETH/BTC z-score pair | ETHUSDT+BTCUSDT 15m | -78.11% | 0.55 | 1,137.00 | 78.67% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.55 (objetivo >1.2). | `684df1405e68bfaf` |
| SOL/ETH Bollinger pair | SOLUSDT+ETHUSDT 15m | -92.30% | 0.54 | 1,803.00 | 92.39% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `989d38ba2631f78e` |
| Keltner breakout | BTCUSDT 3m | -100.00% | 0.61 | 8,747.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.61 (objetivo >1.2). | `98a9b4664a15fef7` |
| liquidity sweep reversal | ETHUSDT 1m | -100.00% | 0.27 | 18,087.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.27 (objetivo >1.2). | `f5fe3b4e4d4c4adc` |
| Heikin-Ashi flip | SOLUSDT 3m | -100.00% | 0.53 | 26,328.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.53 (objetivo >1.2). | `beb15589cdb2277b` |
| CCI pullback | HYPEUSDT 15m | -69.62% | 0.88 | 1,067.00 | 75.85% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.88 (objetivo >1.2). | `69254b303da0d346` |
| conviction candle through EMA20 | SUIUSDT 1m | -100.00% | 0.30 | 120,659.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.30 (objetivo >1.2). | `1c63d931583b8f13` |
| NR4 inside-bar breakout | BTCUSDT 5m | -99.98% | 0.40 | 6,032.00 | 99.98% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.40 (objetivo >1.2). | `763cca187478544f` |
| Bollinger mean reversion | SPXUSDT 1m | -99.99% | 0.56 | 7,193.00 | 99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.56 (objetivo >1.2). | `9ab5abaa4b0c0aa5` |
| SOL/ETH ratio reversion | SOLUSDT+ETHUSDT 1h | -48.31% | 0.49 | 579.00 | 48.78% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.49 (objetivo >1.2). | `47f3502da45d49ba` |
| SUI/SOL momentum spread | SUIUSDT+SOLUSDT 4h | -25.40% | 0.61 | 124.00 | 31.43% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.61 (objetivo >1.2). | `2d7f1354e2c16696` |
| Stochastic RSI reversion | HYPEUSDT 30m | -90.74% | 0.84 | 1,589.00 | 92.73% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.84 (objetivo >1.2). | `52173caff5e3c7dd` |
| Sunday-to-Monday reversion | ETHUSDT 1h | 37.53% | 1.45 | — | -20.05% | KILLED (screen 2026-10-29) | `7045caa816d5517e` |
| Supertrend scalp | BTCUSDT 5m | -99.99% | 0.51 | 5,314.00 | 99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `300741d18994eca6` |
| Turtle 20-day breakout | BTCUSDT 1d | -25.02% | 0.12 | 17.00 | 29.86% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.12 (objetivo >1.2), solo 17 operaciones. | `60858e48900501b7` |
| VWAP deviation reversion | SOLUSDT 15m | -99.98% | 0.60 | 6,200.00 | 99.98% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.60 (objetivo >1.2). | `3d977bd5fdb24204` |
| VWAP pullback scalp | BTCUSDT 1m | -100.00% | 0.00 | 10,856.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `4940b7bfcf0f2740` |
| Williams %R extreme | BTCUSDT 30m | -31.79% | 0.57 | 287.00 | 32.11% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.57 (objetivo >1.2). | `c786105cca43aba6` |
| daily pivot R1/S1 | JUPUSDT 1h | -74.94% | 0.85 | 641.00 | 79.91% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.85 (objetivo >1.2). | `a7b7ba83f9ebab7d` |
| daily-level bounce | SOLUSDT 1h | -1.51% | 0.99 | 114.00 | 33.09% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.99 (objetivo >1.2). | `93e523512bba996c` |
| dual EMA 21/55 trend | ETHUSDT 4h | -2.39% | 0.98 | 45.00 | 38.76% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.98 (objetivo >1.2). | `2741a7d46b9482f1` |
| funding-reset scalp | HYPEUSDT 30m | -81.01% | 0.53 | 575.00 | 81.22% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.53 (objetivo >1.2). | `c5bbd786f7a5bcc3` |
| funding-spread pair | ETHUSDT+SOLUSDT 1h | -57.05% | 0.65 | 525.00 | 58.57% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.65 (objetivo >1.2). | `27fe648e240640b8` |
| inside-bar breakout | SUIUSDT 1h | -73.31% | 0.63 | 576.00 | 76.66% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.63 (objetivo >1.2). | `bf2dd8b4ead06be4` |
| intraday trend-day pullback | SUIUSDT 15m | -56.71% | 0.95 | 2,313.00 | 88.16% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.95 (objetivo >1.2). | `961a4618185a5149` |
| liquidity grab of the 24h low | JUPUSDT 1h | -97.66% | 0.79 | 1,272.00 | 97.91% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.79 (objetivo >1.2). | `64a2b41447e941a1` |
| liquidity-sweep reversal | SUIUSDT 1m | -100.00% | 0.38 | 37,821.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.38 (objetivo >1.2). | `382c10ae5019c465` |
| opening-range breakout | ETHUSDT 15m | -53.71% | 0.81 | 706.00 | 57.78% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.81 (objetivo >1.2). | `7af150b557ad20c2` |
| order-imbalance scalp | ETHUSDT 1m | -100.00% | 0.00 | 6,454.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0b14dc76e9ea13bd` |
| range-break failure fade | BTCUSDT 1h | -71.37% | 0.70 | 852.00 | 71.37% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.70 (objetivo >1.2). | `51a594e473e77acd` |
| tick-rule momentum scalp | JUPUSDT 1m | -100.00% | 0.01 | 5,037.00 | 100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.01 (objetivo >1.2). | `6c0abd480bab5b7d` |
| time-series momentum 90d | ETHUSDT 4h | 10.56% | 1.15 | 21.00 | 41.85% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.15 (objetivo >1.2), solo 21 operaciones. | `2b26abb1dd31c997` |
| volatility-regime breakout | HYPEUSDT 4h | -15.68% | 0.81 | 26.00 | 55.31% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.81 (objetivo >1.2), solo 26 operaciones. | `6eceffc8cd9db585` |
| weekend-gap fade | 1000PEPEUSDT 1d | 53.63% | 1.76 | 34.00 | 29.17% | Rechazada: ninguna de sus celdas pasó todos los controles. | `3586a215c95d6d87` |
| weekend-gap fade | BTCUSDT 1h | 26.68% | 1.30 | 60.00 | 30.16% | Rechazada: ninguna de sus celdas pasó todos los controles. | `815a32fa4a737378` |
| weekend-gap fade | SPCXUSDT 1d | 10.89% | 1.98 | 11.00 | 7.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 11 operaciones. | `d00c72b58dc3b80e` |
| weekend-gap fade | NVDAUSDT 1d | -7.55% | 0.59 | 10.00 | 14.65% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.59 (objetivo >1.2), solo 10 operaciones. | `393b1cea0eed70b2` |
| weekend-gap fade | SUIUSDT 1d | -13.88% | 0.79 | 37.00 | 42.30% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.79 (objetivo >1.2). | `4c96f51b5922e22c` |
| weekend-gap fade | BTCUSDT 1d | -19.09% | 0.44 | 25.00 | 23.62% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.44 (objetivo >1.2), solo 25 operaciones. | `391364ae50d1e789` |
| weekend-gap fade | XRPUSDT 1d | -21.37% | 0.65 | 29.00 | 29.77% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.65 (objetivo >1.2), solo 29 operaciones. | `4fb38bf8a47fa642` |
| weekend-gap fade | ETHUSDT 1d | -26.12% | 0.37 | 18.00 | 33.42% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.37 (objetivo >1.2), solo 18 operaciones. | `feab73d0dd930c5d` |
| weekend-gap fade | JUPUSDT 1d | -26.89% | 0.76 | 34.00 | 47.91% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.76 (objetivo >1.2). | `8cd88065bc7dd49f` |
| weekend-gap fade | HYPEUSDT 1d | -26.94% | 0.64 | 29.00 | 41.95% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.64 (objetivo >1.2), solo 29 operaciones. | `1bde38c70f8f5b4c` |
| weekend-gap fade | SOLUSDT 1d | -30.32% | 0.54 | 34.00 | 30.76% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `f1f89505011e4bbe` |
| weekend-gap fade | ARBUSDT 1d | -34.41% | 0.57 | 32.00 | 44.12% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.57 (objetivo >1.2). | `1f43030f517d71d5` |
| z-score reversion | BTCUSDT 1h | -72.79% | 0.80 | 1,226.00 | 74.58% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.80 (objetivo >1.2). | `9d328a0fb82c55b2` |

## Familia: pack_S01-S10_taker_flow

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| S01 Taker-Flow Drift Bands | SUIUSDT 1h | 27.68% | 1.14 | 292.00 | -13.22% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5228fb785c9a334e` |
| S01 Taker-Flow Drift Bands | QQQ 1d | 24.44% | 1.43 | 81.00 | -6.13% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ac49d9c266a49e83` |
| S01 Taker-Flow Drift Bands | XRPUSDT 1h | 21.08% | 1.12 | 278.00 | -16.55% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6e6a14675e66d42b` |
| S01 Taker-Flow Drift Bands | SPY 1d | 11.58% | 1.24 | 70.00 | -11.90% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7f204f1a85300b6a` |
| S01 Taker-Flow Drift Bands | BTCUSDT 1h | -1.60% | 0.99 | 325.00 | -19.45% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2d4b2a301d098ef6` |
| S01 Taker-Flow Drift Bands | HYPEUSDT 1h | -19.04% | 0.86 | 223.00 | -30.81% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5d377f62df2be150` |
| S01 Taker-Flow Drift Bands | ETHUSDT 1h | -20.41% | 0.90 | 314.00 | -32.98% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `82e522ce0d3b6bfd` |
| S01 Taker-Flow Drift Bands | ARBUSDT 1h | -20.85% | 0.89 | 302.00 | -22.95% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10eba614697a8f9c` |
| S01 Taker-Flow Drift Bands | SOLUSDT 1h | -34.43% | 0.82 | 342.00 | -40.18% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `30cf4a07c3814ec6` |
| S01 Taker-Flow Drift Bands | JUPUSDT 1h | -36.97% | 0.80 | 305.00 | -42.67% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `de5e832e962d8d9f` |
| S01 Taker-Flow Drift Bands | JUPUSDT 15m | -74.68% | 0.90 | 1,489.00 | -79.87% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6f6268b058c7ae16` |
| S01 Taker-Flow Drift Bands | SUIUSDT 15m | -81.68% | 0.87 | 1,420.00 | -88.63% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `37aaf1d3abdad552` |
| S01 Taker-Flow Drift Bands | HYPEUSDT 15m | -83.75% | 0.79 | 1,100.00 | -85.36% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5b493f43c891073d` |
| S01 Taker-Flow Drift Bands | SOLUSDT 15m | -91.15% | 0.85 | 1,571.00 | -92.25% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b6dc3abb12963368` |
| S01 Taker-Flow Drift Bands | XRPUSDT 15m | -92.41% | 0.82 | 1,389.00 | -93.86% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2477e973a25e9f52` |
| S01 Taker-Flow Drift Bands | ETHUSDT 15m | -95.33% | 0.78 | 1,546.00 | -95.53% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `08a4f5bf32043d15` |
| S01 Taker-Flow Drift Bands | BTCUSDT 15m | -99.36% | 0.72 | 1,580.00 | -99.38% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `42d90e8afc9b7eca` |
| S01 Taker-Flow Drift Bands | HYPEUSDT 5m | -99.99% | 0.72 | 3,396.00 | -99.99% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `27eed74ea2276ce1` |
| S01 Taker-Flow Drift Bands | JUPUSDT 5m | -100.00% | 0.81 | 4,582.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `4e6904a6677fd614` |
| S01 Taker-Flow Drift Bands | SUIUSDT 5m | -100.00% | 0.78 | 4,665.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b5e67a9b389575a` |
| S01 Taker-Flow Drift Bands | XRPUSDT 5m | -100.00% | 0.71 | 4,666.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `c9ddbff5134e423a` |
| S01 Taker-Flow Drift Bands | SOLUSDT 5m | -100.00% | 0.63 | 4,920.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `29a2e5f494b11a14` |
| S01 Taker-Flow Drift Bands | ETHUSDT 5m | -100.00% | 0.58 | 4,958.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0ab1f2287ee827bb` |
| S01 Taker-Flow Drift Bands | BTCUSDT 5m | -100.00% | 0.48 | 5,094.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `1def6ae7c9a51486` |
| S01 Taker-Flow Drift Bands | BTCUSDT 1m | -100.00% | 0.14 | 29,603.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `301f3e5ecc565769` |
| S01 Taker-Flow Drift Bands | HYPEUSDT 1m | -100.00% | 0.45 | 17,187.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `34d744e451449b2d` |
| S01 Taker-Flow Drift Bands | JUPUSDT 1m | -100.00% | 0.56 | 24,696.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `47ec6dfbdad8396c` |
| S01 Taker-Flow Drift Bands | SOLUSDT 1m | -100.00% | 0.41 | 25,876.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `734d9552bb5d95b2` |
| S01 Taker-Flow Drift Bands | SUIUSDT 1m | -100.00% | 0.49 | 24,590.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `8c1c907276b87991` |
| S01 Taker-Flow Drift Bands | XRPUSDT 1m | -100.00% | 0.29 | 25,573.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9ced74c7386c9cd2` |
| S01 Taker-Flow Drift Bands | ETHUSDT 1m | -100.00% | 0.21 | 26,829.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9e74aa54973135ab` |
| S02 Donchian + Flow Breakout | XRPUSDT 1h | 245.11% | 1.78 | 225.00 | -20.99% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6e6a14675e66d42b` |
| S02 Donchian + Flow Breakout | ARBUSDT 1h | 57.17% | 1.32 | 226.00 | -18.88% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10eba614697a8f9c` |
| S02 Donchian + Flow Breakout | ETHUSDT 1h | 51.48% | 1.27 | 249.00 | -22.36% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `82e522ce0d3b6bfd` |
| S02 Donchian + Flow Breakout | SUIUSDT 1h | 49.92% | 1.27 | 240.00 | -21.67% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5228fb785c9a334e` |
| S02 Donchian + Flow Breakout | SOLUSDT 1h | 29.53% | 1.15 | 269.00 | -23.90% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `30cf4a07c3814ec6` |
| S02 Donchian + Flow Breakout | JUPUSDT 1h | 28.00% | 1.18 | 237.00 | -17.04% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b1e2730fa8c12b8` |
| S02 Donchian + Flow Breakout | QQQ 1d | 25.40% | 2.20 | 39.00 | -9.76% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ac49d9c266a49e83` |
| S02 Donchian + Flow Breakout | BTCUSDT 1h | 21.70% | 1.12 | 249.00 | -27.68% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2d4b2a301d098ef6` |
| S02 Donchian + Flow Breakout | HYPEUSDT 1h | 21.11% | 1.20 | 177.00 | -15.75% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5d377f62df2be150` |
| S02 Donchian + Flow Breakout | SPY 1d | 6.24% | 1.22 | 47.00 | -13.39% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7f204f1a85300b6a` |
| S02 Donchian + Flow Breakout | XRPUSDT 15m | 3.43% | 1.01 | 654.00 | -55.72% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2477e973a25e9f52` |
| S02 Donchian + Flow Breakout | SUIUSDT 15m | -18.47% | 0.96 | 672.00 | -58.83% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `37aaf1d3abdad552` |
| S02 Donchian + Flow Breakout | SOLUSDT 15m | -25.45% | 0.94 | 677.00 | -49.21% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b6dc3abb12963368` |
| S02 Donchian + Flow Breakout | HYPEUSDT 15m | -31.03% | 0.88 | 480.00 | -42.34% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5b493f43c891073d` |
| S02 Donchian + Flow Breakout | ETHUSDT 15m | -31.40% | 0.94 | 641.00 | -54.08% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `08a4f5bf32043d15` |
| S02 Donchian + Flow Breakout | JUPUSDT 15m | -56.18% | 0.86 | 671.00 | -72.38% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6f6268b058c7ae16` |
| S02 Donchian + Flow Breakout | BTCUSDT 15m | -76.57% | 0.71 | 711.00 | -77.68% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `42d90e8afc9b7eca` |
| S02 Donchian + Flow Breakout | HYPEUSDT 5m | -98.04% | 0.64 | 1,313.00 | -98.21% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `27eed74ea2276ce1` |
| S02 Donchian + Flow Breakout | SUIUSDT 5m | -98.63% | 0.79 | 1,838.00 | -99.06% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b5e67a9b389575a` |
| S02 Donchian + Flow Breakout | JUPUSDT 5m | -98.64% | 0.75 | 1,779.00 | -98.80% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `4e6904a6677fd614` |
| S02 Donchian + Flow Breakout | SOLUSDT 5m | -99.04% | 0.75 | 1,850.00 | -99.19% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `29a2e5f494b11a14` |
| S02 Donchian + Flow Breakout | XRPUSDT 5m | -99.33% | 0.73 | 1,791.00 | -99.38% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `c9ddbff5134e423a` |
| S02 Donchian + Flow Breakout | ETHUSDT 5m | -99.66% | 0.65 | 1,825.00 | -99.67% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0ab1f2287ee827bb` |
| S02 Donchian + Flow Breakout | BTCUSDT 5m | -99.99% | 0.45 | 2,018.00 | -99.99% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `1def6ae7c9a51486` |
| S02 Donchian + Flow Breakout | HYPEUSDT 1m | -100.00% | 0.48 | 6,436.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `34d744e451449b2d` |
| S02 Donchian + Flow Breakout | JUPUSDT 1m | -100.00% | 0.62 | 8,532.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `47ec6dfbdad8396c` |
| S02 Donchian + Flow Breakout | SUIUSDT 1m | -100.00% | 0.59 | 9,130.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `8c1c907276b87991` |
| S02 Donchian + Flow Breakout | BTCUSDT 1m | -100.00% | 0.27 | 11,529.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `301f3e5ecc565769` |
| S02 Donchian + Flow Breakout | SOLUSDT 1m | -100.00% | 0.48 | 9,585.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `734d9552bb5d95b2` |
| S02 Donchian + Flow Breakout | XRPUSDT 1m | -100.00% | 0.61 | 9,390.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9ced74c7386c9cd2` |
| S02 Donchian + Flow Breakout | ETHUSDT 1m | -100.00% | 0.37 | 10,006.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9e74aa54973135ab` |
| S03 Squeeze Release | XRPUSDT 1h | 56.91% | 1.37 | 196.00 | -9.40% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6e6a14675e66d42b` |
| S03 Squeeze Release | SOLUSDT 1h | 18.58% | 1.17 | 170.00 | -9.84% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `30cf4a07c3814ec6` |
| S03 Squeeze Release | ARBUSDT 1h | 16.32% | 1.13 | 172.00 | -16.54% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10eba614697a8f9c` |
| S03 Squeeze Release | HYPEUSDT 1h | 13.89% | 1.18 | 111.00 | -15.46% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5d377f62df2be150` |
| S03 Squeeze Release | ETHUSDT 1h | 12.67% | 1.10 | 211.00 | -21.45% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `82e522ce0d3b6bfd` |
| S03 Squeeze Release | JUPUSDT 1h | 7.27% | 1.06 | 169.00 | -16.02% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b1e2730fa8c12b8` |
| S03 Squeeze Release | SUIUSDT 1h | -3.77% | 0.97 | 202.00 | -19.03% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5228fb785c9a334e` |
| S03 Squeeze Release | BTCUSDT 1h | -26.53% | 0.78 | 192.00 | -39.83% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2d4b2a301d098ef6` |
| S03 Squeeze Release | HYPEUSDT 15m | -41.82% | 0.84 | 462.00 | -50.70% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5b493f43c891073d` |
| S03 Squeeze Release | JUPUSDT 15m | -48.71% | 0.85 | 656.00 | -55.45% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6f6268b058c7ae16` |
| S03 Squeeze Release | SUIUSDT 15m | -76.22% | 0.73 | 728.00 | -79.15% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `37aaf1d3abdad552` |
| S03 Squeeze Release | XRPUSDT 15m | -85.12% | 0.69 | 756.00 | -85.36% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2477e973a25e9f52` |
| S03 Squeeze Release | ETHUSDT 15m | -86.39% | 0.77 | 907.00 | -87.03% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `08a4f5bf32043d15` |
| S03 Squeeze Release | SOLUSDT 15m | -87.52% | 0.65 | 814.00 | -88.44% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b6dc3abb12963368` |
| S03 Squeeze Release | BTCUSDT 15m | -94.66% | 0.57 | 765.00 | -95.03% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `42d90e8afc9b7eca` |
| S03 Squeeze Release | HYPEUSDT 5m | -97.09% | 0.69 | 1,082.00 | -97.14% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `27eed74ea2276ce1` |
| S03 Squeeze Release | JUPUSDT 5m | -98.27% | 0.74 | 1,615.00 | -98.60% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `4e6904a6677fd614` |
| S03 Squeeze Release | XRPUSDT 5m | -99.80% | 0.58 | 1,755.00 | -99.80% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `c9ddbff5134e423a` |
| S03 Squeeze Release | SUIUSDT 5m | -99.81% | 0.65 | 1,915.00 | -99.82% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b5e67a9b389575a` |
| S03 Squeeze Release | BTCUSDT 5m | -99.84% | 0.45 | 1,535.00 | -99.84% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `1def6ae7c9a51486` |
| S03 Squeeze Release | SOLUSDT 5m | -99.89% | 0.63 | 1,934.00 | -99.90% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `29a2e5f494b11a14` |
| S03 Squeeze Release | ETHUSDT 5m | -99.95% | 0.59 | 2,105.00 | -99.95% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0ab1f2287ee827bb` |
| S03 Squeeze Release | BTCUSDT 1m | -100.00% | 0.22 | 2,813.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `301f3e5ecc565769` |
| S03 Squeeze Release | HYPEUSDT 1m | -100.00% | 0.44 | 3,779.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `34d744e451449b2d` |
| S03 Squeeze Release | JUPUSDT 1m | -100.00% | 0.56 | 4,969.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `47ec6dfbdad8396c` |
| S03 Squeeze Release | ETHUSDT 1m | -100.00% | 0.31 | 5,009.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9e74aa54973135ab` |
| S03 Squeeze Release | XRPUSDT 1m | -100.00% | 0.41 | 5,561.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9ced74c7386c9cd2` |
| S03 Squeeze Release | SUIUSDT 1m | -100.00% | 0.52 | 6,025.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `8c1c907276b87991` |
| S03 Squeeze Release | SOLUSDT 1m | -100.00% | 0.42 | 6,177.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `734d9552bb5d95b2` |
| S04 VWAP Fade (range regime only) | ARBUSDT 1h | 5.47% | 1.05 | 189.00 | -21.43% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10eba614697a8f9c` |
| S04 VWAP Fade (range regime only) | ETHUSDT 1h | 4.14% | 1.05 | 169.00 | -13.12% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `82e522ce0d3b6bfd` |
| S04 VWAP Fade (range regime only) | HYPEUSDT 1h | 0.62% | 1.01 | 129.00 | -9.23% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5d377f62df2be150` |
| S04 VWAP Fade (range regime only) | SOLUSDT 1h | -0.90% | 0.99 | 198.00 | -15.35% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `30cf4a07c3814ec6` |
| S04 VWAP Fade (range regime only) | QQQ 1d | -6.43% | 0.83 | 57.00 | -14.04% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ac49d9c266a49e83` |
| S04 VWAP Fade (range regime only) | BTCUSDT 1h | -9.86% | 0.89 | 177.00 | -19.06% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2d4b2a301d098ef6` |
| S04 VWAP Fade (range regime only) | SPY 1d | -13.10% | 0.62 | 50.00 | -16.07% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7f204f1a85300b6a` |
| S04 VWAP Fade (range regime only) | HYPEUSDT 15m | -14.69% | 0.96 | 641.00 | -34.47% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `ff5e05876de4f879` |
| S04 VWAP Fade (range regime only) | SUIUSDT 1h | -16.63% | 0.81 | 179.00 | -24.93% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5228fb785c9a334e` |
| S04 VWAP Fade (range regime only) | JUPUSDT 1h | -24.21% | 0.75 | 189.00 | -27.85% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `de5e832e962d8d9f` |
| S04 VWAP Fade (range regime only) | XRPUSDT 1h | -25.24% | 0.71 | 177.00 | -29.91% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6e6a14675e66d42b` |
| S04 VWAP Fade (range regime only) | SOLUSDT 15m | -62.61% | 0.80 | 847.00 | -62.82% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b6dc3abb12963368` |
| S04 VWAP Fade (range regime only) | SUIUSDT 15m | -64.38% | 0.82 | 852.00 | -70.58% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `37aaf1d3abdad552` |
| S04 VWAP Fade (range regime only) | ETHUSDT 15m | -70.61% | 0.75 | 809.00 | -71.38% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `08a4f5bf32043d15` |
| S04 VWAP Fade (range regime only) | JUPUSDT 15m | -71.05% | 0.73 | 862.00 | -72.22% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6f6268b058c7ae16` |
| S04 VWAP Fade (range regime only) | XRPUSDT 15m | -85.91% | 0.65 | 885.00 | -86.23% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2477e973a25e9f52` |
| S04 VWAP Fade (range regime only) | BTCUSDT 15m | -86.70% | 0.63 | 850.00 | -86.79% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `42d90e8afc9b7eca` |
| S04 VWAP Fade (range regime only) | HYPEUSDT 5m | -93.16% | 0.82 | 1,820.00 | -94.10% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `27eed74ea2276ce1` |
| S04 VWAP Fade (range regime only) | SUIUSDT 5m | -95.37% | 0.84 | 2,691.00 | -95.90% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b5e67a9b389575a` |
| S04 VWAP Fade (range regime only) | JUPUSDT 5m | -95.84% | 0.81 | 2,676.00 | -96.34% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `4e6904a6677fd614` |
| S04 VWAP Fade (range regime only) | SOLUSDT 5m | -99.25% | 0.75 | 2,683.00 | -99.27% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `29a2e5f494b11a14` |
| S04 VWAP Fade (range regime only) | XRPUSDT 5m | -99.73% | 0.72 | 2,690.00 | -99.75% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `c9ddbff5134e423a` |
| S04 VWAP Fade (range regime only) | ETHUSDT 5m | -99.75% | 0.61 | 2,554.00 | -99.76% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0ab1f2287ee827bb` |
| S04 VWAP Fade (range regime only) | BTCUSDT 5m | -99.94% | 0.61 | 2,663.00 | -99.94% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `1def6ae7c9a51486` |
| S04 VWAP Fade (range regime only) | HYPEUSDT 1m | -100.00% | 0.69 | 8,914.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `34d744e451449b2d` |
| S04 VWAP Fade (range regime only) | BTCUSDT 1m | -100.00% | 0.25 | 14,187.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `301f3e5ecc565769` |
| S04 VWAP Fade (range regime only) | JUPUSDT 1m | -100.00% | 0.55 | 13,719.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `47ec6dfbdad8396c` |
| S04 VWAP Fade (range regime only) | SOLUSDT 1m | -100.00% | 0.52 | 13,340.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `734d9552bb5d95b2` |
| S04 VWAP Fade (range regime only) | SUIUSDT 1m | -100.00% | 0.60 | 12,949.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `8c1c907276b87991` |
| S04 VWAP Fade (range regime only) | XRPUSDT 1m | -100.00% | 0.47 | 13,378.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9ced74c7386c9cd2` |
| S04 VWAP Fade (range regime only) | ETHUSDT 1m | -100.00% | 0.38 | 13,279.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9e74aa54973135ab` |
| S05 HTF Trend Pullback (RSI-2) | SPY 1d | 22.18% | 1.78 | 103.00 | -4.73% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7f204f1a85300b6a` |
| S05 HTF Trend Pullback (RSI-2) | QQQ 1d | 11.86% | 1.43 | 99.00 | -3.68% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ac49d9c266a49e83` |
| S05 HTF Trend Pullback (RSI-2) | XRPUSDT 1h | 10.63% | 1.07 | 593.00 | -9.13% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6e6a14675e66d42b` |
| S05 HTF Trend Pullback (RSI-2) | SUIUSDT 1h | 5.22% | 1.03 | 600.00 | -15.25% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5228fb785c9a334e` |
| S05 HTF Trend Pullback (RSI-2) | SOLUSDT 1h | 3.65% | 1.02 | 637.00 | -12.88% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `30cf4a07c3814ec6` |
| S05 HTF Trend Pullback (RSI-2) | HYPEUSDT 1d | 3.52% | 8.77 | 10.00 | -0.93% | Rechazada: ninguna de sus celdas pasó todos los controles. | `a06ea5a8ef03e373` |
| S05 HTF Trend Pullback (RSI-2) | ETHUSDT 1h | 3.03% | 1.02 | 591.00 | -11.79% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `82e522ce0d3b6bfd` |
| S05 HTF Trend Pullback (RSI-2) | BTCUSDT 1d | 1.10% | 2.08 | 10.00 | -1.00% | Rechazada: ninguna de sus celdas pasó todos los controles. | `774d76a4d1bfb0cc` |
| S05 HTF Trend Pullback (RSI-2) | ARBUSDT 1d | -1.47% | 0.51 | 10.00 | -2.58% | Rechazada: ninguna de sus celdas pasó todos los controles. | `9935f847764ca31f` |
| S05 HTF Trend Pullback (RSI-2) | HYPEUSDT 1h | -4.19% | 0.96 | 417.00 | -17.69% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5d377f62df2be150` |
| S05 HTF Trend Pullback (RSI-2) | ARBUSDT 1h | -16.12% | 0.89 | 616.00 | -21.36% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10eba614697a8f9c` |
| S05 HTF Trend Pullback (RSI-2) | JUPUSDT 1h | -24.76% | 0.84 | 594.00 | -32.22% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b1e2730fa8c12b8` |
| S05 HTF Trend Pullback (RSI-2) | HYPEUSDT 15m | -36.50% | 0.87 | 1,305.00 | -39.66% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5b493f43c891073d` |
| S05 HTF Trend Pullback (RSI-2) | BTCUSDT 1h | -44.17% | 0.67 | 597.00 | -45.43% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2d35be46c23947b6` |
| S05 HTF Trend Pullback (RSI-2) | JUPUSDT 15m | -73.21% | 0.77 | 1,998.00 | -73.81% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6f6268b058c7ae16` |
| S05 HTF Trend Pullback (RSI-2) | SUIUSDT 15m | -78.72% | 0.74 | 1,917.00 | -78.98% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `37aaf1d3abdad552` |
| S05 HTF Trend Pullback (RSI-2) | SOLUSDT 15m | -88.58% | 0.69 | 1,990.00 | -88.84% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b6dc3abb12963368` |
| S05 HTF Trend Pullback (RSI-2) | XRPUSDT 15m | -91.74% | 0.65 | 1,874.00 | -91.85% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2477e973a25e9f52` |
| S05 HTF Trend Pullback (RSI-2) | ETHUSDT 15m | -95.37% | 0.54 | 1,858.00 | -95.40% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `08a4f5bf32043d15` |
| S05 HTF Trend Pullback (RSI-2) | BTCUSDT 15m | -98.61% | 0.42 | 1,955.00 | -98.63% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `42d90e8afc9b7eca` |
| S05 HTF Trend Pullback (RSI-2) | HYPEUSDT 5m | -99.29% | 0.59 | 3,031.00 | -99.34% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `27eed74ea2276ce1` |
| S05 HTF Trend Pullback (RSI-2) | JUPUSDT 5m | -99.91% | 0.55 | 4,470.00 | -99.92% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `4e6904a6677fd614` |
| S05 HTF Trend Pullback (RSI-2) | SUIUSDT 5m | -99.95% | 0.58 | 4,395.00 | -99.95% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b5e67a9b389575a` |
| S05 HTF Trend Pullback (RSI-2) | SOLUSDT 5m | -100.00% | 0.43 | 4,479.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `29a2e5f494b11a14` |
| S05 HTF Trend Pullback (RSI-2) | XRPUSDT 5m | -100.00% | 0.43 | 4,391.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `c9ddbff5134e423a` |
| S05 HTF Trend Pullback (RSI-2) | ETHUSDT 5m | -100.00% | 0.33 | 4,408.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0ab1f2287ee827bb` |
| S05 HTF Trend Pullback (RSI-2) | BTCUSDT 5m | -100.00% | 0.22 | 4,471.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `1def6ae7c9a51486` |
| S05 HTF Trend Pullback (RSI-2) | BTCUSDT 1m | -100.00% | 0.02 | 19,539.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `301f3e5ecc565769` |
| S05 HTF Trend Pullback (RSI-2) | HYPEUSDT 1m | -100.00% | 0.39 | 13,164.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `34d744e451449b2d` |
| S05 HTF Trend Pullback (RSI-2) | JUPUSDT 1m | -100.00% | 0.30 | 18,998.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `47ec6dfbdad8396c` |
| S05 HTF Trend Pullback (RSI-2) | SOLUSDT 1m | -100.00% | 0.12 | 18,450.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `734d9552bb5d95b2` |
| S05 HTF Trend Pullback (RSI-2) | SUIUSDT 1m | -100.00% | 0.21 | 18,707.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `8c1c907276b87991` |
| S05 HTF Trend Pullback (RSI-2) | XRPUSDT 1m | -100.00% | 0.07 | 18,709.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9ced74c7386c9cd2` |
| S05 HTF Trend Pullback (RSI-2) | ETHUSDT 1m | -100.00% | 0.04 | 18,630.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9e74aa54973135ab` |
| S06 Session Range Breakout (UTC) | XRPUSDT 1h | 26.40% | 1.09 | 533.00 | -18.23% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6e6a14675e66d42b` |
| S06 Session Range Breakout (UTC) | SOLUSDT 1h | 18.54% | 1.07 | 583.00 | -15.75% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `30cf4a07c3814ec6` |
| S06 Session Range Breakout (UTC) | ETHUSDT 1h | 11.94% | 1.05 | 586.00 | -17.66% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `82e522ce0d3b6bfd` |
| S06 Session Range Breakout (UTC) | SUIUSDT 1h | 11.46% | 1.05 | 534.00 | -19.40% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5228fb785c9a334e` |
| S06 Session Range Breakout (UTC) | HYPEUSDT 1h | -20.49% | 0.86 | 401.00 | -22.97% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5d377f62df2be150` |
| S06 Session Range Breakout (UTC) | ARBUSDT 1h | -33.84% | 0.86 | 508.00 | -46.91% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10eba614697a8f9c` |
| S06 Session Range Breakout (UTC) | JUPUSDT 1h | -36.02% | 0.83 | 530.00 | -40.63% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b1e2730fa8c12b8` |
| S06 Session Range Breakout (UTC) | SUIUSDT 15m | -36.74% | 0.91 | 696.00 | -49.06% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `37aaf1d3abdad552` |
| S06 Session Range Breakout (UTC) | HYPEUSDT 15m | -52.84% | 0.78 | 500.00 | -59.63% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `ff5e05876de4f879` |
| S06 Session Range Breakout (UTC) | BTCUSDT 1h | -63.87% | 0.72 | 603.00 | -65.63% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2d4b2a301d098ef6` |
| S06 Session Range Breakout (UTC) | HYPEUSDT 5m | -73.06% | 0.68 | 553.00 | -75.06% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `27eed74ea2276ce1` |
| S06 Session Range Breakout (UTC) | SOLUSDT 15m | -75.47% | 0.76 | 730.00 | -76.04% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b6dc3abb12963368` |
| S06 Session Range Breakout (UTC) | XRPUSDT 15m | -78.78% | 0.73 | 693.00 | -80.50% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2477e973a25e9f52` |
| S06 Session Range Breakout (UTC) | HYPEUSDT 1m | -79.26% | 0.64 | 572.00 | -79.38% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `34d744e451449b2d` |
| S06 Session Range Breakout (UTC) | JUPUSDT 15m | -82.20% | 0.71 | 684.00 | -82.87% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6f6268b058c7ae16` |
| S06 Session Range Breakout (UTC) | ETHUSDT 15m | -85.76% | 0.65 | 717.00 | -85.93% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `08a4f5bf32043d15` |
| S06 Session Range Breakout (UTC) | SUIUSDT 5m | -87.24% | 0.72 | 773.00 | -88.89% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b5e67a9b389575a` |
| S06 Session Range Breakout (UTC) | BTCUSDT 15m | -89.53% | 0.61 | 743.00 | -90.19% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `42d90e8afc9b7eca` |
| S06 Session Range Breakout (UTC) | JUPUSDT 5m | -92.29% | 0.70 | 755.00 | -92.84% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `4e6904a6677fd614` |
| S06 Session Range Breakout (UTC) | SOLUSDT 5m | -93.01% | 0.62 | 793.00 | -93.17% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `29a2e5f494b11a14` |
| S06 Session Range Breakout (UTC) | XRPUSDT 5m | -93.34% | 0.61 | 768.00 | -93.50% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `c9ddbff5134e423a` |
| S06 Session Range Breakout (UTC) | SUIUSDT 1m | -93.42% | 0.60 | 814.00 | -93.44% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `8c1c907276b87991` |
| S06 Session Range Breakout (UTC) | XRPUSDT 1m | -94.74% | 0.51 | 818.00 | -94.74% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9ced74c7386c9cd2` |
| S06 Session Range Breakout (UTC) | ETHUSDT 5m | -95.49% | 0.49 | 782.00 | -95.62% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0ab1f2287ee827bb` |
| S06 Session Range Breakout (UTC) | ETHUSDT 1m | -95.69% | 0.42 | 825.00 | -95.72% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9e74aa54973135ab` |
| S06 Session Range Breakout (UTC) | JUPUSDT 1m | -96.11% | 0.58 | 803.00 | -96.19% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `47ec6dfbdad8396c` |
| S06 Session Range Breakout (UTC) | BTCUSDT 5m | -96.20% | 0.46 | 815.00 | -96.36% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `1def6ae7c9a51486` |
| S06 Session Range Breakout (UTC) | SOLUSDT 1m | -96.21% | 0.46 | 839.00 | -96.28% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `734d9552bb5d95b2` |
| S06 Session Range Breakout (UTC) | BTCUSDT 1m | -96.62% | 0.27 | 843.00 | -96.65% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `301f3e5ecc565769` |
| S07 Funding Extreme Fade | HYPEUSDT 15m | 23.81% | 1.31 | 115.00 | -13.33% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5b493f43c891073d` |
| S07 Funding Extreme Fade | SOLUSDT 1h | 9.53% | 1.60 | 27.00 | -7.78% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0c8732e7a5562c2e` |
| S07 Funding Extreme Fade | ETHUSDT 1h | 4.60% | 1.23 | 34.00 | -4.98% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b1a2c9c0e325a6c9` |
| S07 Funding Extreme Fade | SUIUSDT 1h | 2.27% | 1.08 | 40.00 | -9.07% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `595b81ffc1f6877c` |
| S07 Funding Extreme Fade | ARBUSDT 1h | -3.70% | 0.85 | 35.00 | -10.92% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10eba614697a8f9c` |
| S07 Funding Extreme Fade | ETHUSDT 15m | -4.06% | 0.95 | 116.00 | -20.47% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `08a4f5bf32043d15` |
| S07 Funding Extreme Fade | HYPEUSDT 1h | -8.16% | 0.69 | 38.00 | -14.60% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9a2c952d550ad410` |
| S07 Funding Extreme Fade | JUPUSDT 1h | -12.12% | 0.55 | 35.00 | -15.63% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10f3696f3f726a90` |
| S07 Funding Extreme Fade | BTCUSDT 1h | -13.52% | 0.61 | 48.00 | -17.43% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2d4b2a301d098ef6` |
| S07 Funding Extreme Fade | HYPEUSDT 5m | -14.21% | 0.93 | 291.00 | -35.14% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `27eed74ea2276ce1` |
| S07 Funding Extreme Fade | SOLUSDT 15m | -14.21% | 0.81 | 101.00 | -23.99% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b6dc3abb12963368` |
| S07 Funding Extreme Fade | XRPUSDT 1h | -14.42% | 0.53 | 42.00 | -15.80% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `207ef84dfbf98ea3` |
| S07 Funding Extreme Fade | XRPUSDT 15m | -21.43% | 0.72 | 116.00 | -23.60% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2477e973a25e9f52` |
| S07 Funding Extreme Fade | SUIUSDT 5m | -22.06% | 0.88 | 261.00 | -34.76% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b5e67a9b389575a` |
| S07 Funding Extreme Fade | SUIUSDT 15m | -23.16% | 0.69 | 106.00 | -28.35% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `37aaf1d3abdad552` |
| S07 Funding Extreme Fade | SOLUSDT 5m | -44.72% | 0.71 | 252.00 | -48.89% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `29a2e5f494b11a14` |
| S07 Funding Extreme Fade | XRPUSDT 5m | -46.86% | 0.73 | 282.00 | -50.17% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `c9ddbff5134e423a` |
| S07 Funding Extreme Fade | BTCUSDT 15m | -51.54% | 0.42 | 137.00 | -53.62% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `42d90e8afc9b7eca` |
| S07 Funding Extreme Fade | ETHUSDT 5m | -56.99% | 0.71 | 298.00 | -62.17% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0ab1f2287ee827bb` |
| S07 Funding Extreme Fade | BTCUSDT 5m | -83.92% | 0.46 | 395.00 | -84.43% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `1def6ae7c9a51486` |
| S07 Funding Extreme Fade | HYPEUSDT 1m | -98.49% | 0.69 | 1,428.00 | -98.56% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `34d744e451449b2d` |
| S07 Funding Extreme Fade | SOLUSDT 1m | -98.70% | 0.58 | 1,258.00 | -98.71% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `734d9552bb5d95b2` |
| S07 Funding Extreme Fade | SUIUSDT 1m | -98.73% | 0.56 | 1,303.00 | -98.78% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `8c1c907276b87991` |
| S07 Funding Extreme Fade | XRPUSDT 1m | -99.27% | 0.58 | 1,469.00 | -99.31% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9ced74c7386c9cd2` |
| S07 Funding Extreme Fade | ETHUSDT 1m | -99.77% | 0.48 | 1,594.00 | -99.77% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9e74aa54973135ab` |
| S07 Funding Extreme Fade | BTCUSDT 1m | -99.98% | 0.33 | 2,133.00 | -99.98% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `301f3e5ecc565769` |
| S09 Liquidity Sweep Reversal | ARBUSDT 1h | 26.92% | 1.19 | 214.00 | -11.89% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10eba614697a8f9c` |
| S09 Liquidity Sweep Reversal | SUIUSDT 1h | 18.52% | 1.14 | 210.00 | -9.91% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5228fb785c9a334e` |
| S09 Liquidity Sweep Reversal | QQQ 1d | 1.25% | 1.14 | 13.00 | -5.20% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ac49d9c266a49e83` |
| S09 Liquidity Sweep Reversal | XRPUSDT 1h | -14.13% | 0.89 | 217.00 | -20.65% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6e6a14675e66d42b` |
| S09 Liquidity Sweep Reversal | ETHUSDT 1h | -20.03% | 0.84 | 227.00 | -28.67% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `82e522ce0d3b6bfd` |
| S09 Liquidity Sweep Reversal | SOLUSDT 1h | -21.92% | 0.82 | 225.00 | -34.02% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `30cf4a07c3814ec6` |
| S09 Liquidity Sweep Reversal | JUPUSDT 1h | -36.00% | 0.70 | 217.00 | -41.76% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `de5e832e962d8d9f` |
| S09 Liquidity Sweep Reversal | HYPEUSDT 1h | -41.22% | 0.55 | 157.00 | -45.80% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5d377f62df2be150` |
| S09 Liquidity Sweep Reversal | BTCUSDT 1h | -43.09% | 0.67 | 233.00 | -44.93% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2d35be46c23947b6` |
| S09 Liquidity Sweep Reversal | HYPEUSDT 15m | -57.49% | 0.79 | 551.00 | -58.93% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `ff5e05876de4f879` |
| S09 Liquidity Sweep Reversal | SUIUSDT 15m | -61.89% | 0.84 | 855.00 | -67.41% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `37aaf1d3abdad552` |
| S09 Liquidity Sweep Reversal | JUPUSDT 15m | -73.83% | 0.78 | 794.00 | -74.33% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6f6268b058c7ae16` |
| S09 Liquidity Sweep Reversal | SOLUSDT 15m | -93.53% | 0.62 | 939.00 | -93.67% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b6dc3abb12963368` |
| S09 Liquidity Sweep Reversal | BTCUSDT 15m | -95.80% | 0.49 | 871.00 | -95.81% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `42d90e8afc9b7eca` |
| S09 Liquidity Sweep Reversal | XRPUSDT 15m | -96.19% | 0.63 | 947.00 | -96.24% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2477e973a25e9f52` |
| S09 Liquidity Sweep Reversal | ETHUSDT 15m | -96.79% | 0.50 | 944.00 | -96.85% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `08a4f5bf32043d15` |
| S09 Liquidity Sweep Reversal | HYPEUSDT 5m | -98.97% | 0.58 | 1,454.00 | -98.99% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `27eed74ea2276ce1` |
| S09 Liquidity Sweep Reversal | JUPUSDT 5m | -99.81% | 0.63 | 2,022.00 | -99.82% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `4e6904a6677fd614` |
| S09 Liquidity Sweep Reversal | SUIUSDT 5m | -99.96% | 0.65 | 2,406.00 | -99.96% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b5e67a9b389575a` |
| S09 Liquidity Sweep Reversal | XRPUSDT 5m | -99.98% | 0.69 | 2,568.00 | -99.98% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `c9ddbff5134e423a` |
| S09 Liquidity Sweep Reversal | ETHUSDT 5m | -99.99% | 0.54 | 2,616.00 | -99.99% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0ab1f2287ee827bb` |
| S09 Liquidity Sweep Reversal | SOLUSDT 5m | -99.99% | 0.64 | 2,600.00 | -99.99% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `29a2e5f494b11a14` |
| S09 Liquidity Sweep Reversal | BTCUSDT 5m | -99.99% | 0.45 | 2,399.00 | -99.99% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `1def6ae7c9a51486` |
| S09 Liquidity Sweep Reversal | HYPEUSDT 1m | -100.00% | 0.41 | 6,144.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `34d744e451449b2d` |
| S09 Liquidity Sweep Reversal | JUPUSDT 1m | -100.00% | 0.43 | 7,478.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `47ec6dfbdad8396c` |
| S09 Liquidity Sweep Reversal | SUIUSDT 1m | -100.00% | 0.48 | 9,647.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `8c1c907276b87991` |
| S09 Liquidity Sweep Reversal | BTCUSDT 1m | -100.00% | 0.17 | 9,593.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `301f3e5ecc565769` |
| S09 Liquidity Sweep Reversal | SOLUSDT 1m | -100.00% | 0.29 | 10,412.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `734d9552bb5d95b2` |
| S09 Liquidity Sweep Reversal | XRPUSDT 1m | -100.00% | 0.37 | 10,483.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9ced74c7386c9cd2` |
| S09 Liquidity Sweep Reversal | ETHUSDT 1m | -100.00% | 0.26 | 10,940.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9e74aa54973135ab` |
| S10 Vol-Targeted Time-Series Momentum | XRPUSDT 1h | 201.23% | 1.88 | 173.00 | -18.68% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6e6a14675e66d42b` |
| S10 Vol-Targeted Time-Series Momentum | SOLUSDT 1h | 86.25% | 1.73 | 176.00 | -20.43% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `30cf4a07c3814ec6` |
| S10 Vol-Targeted Time-Series Momentum | ETHUSDT 1h | 38.20% | 1.33 | 181.00 | -13.98% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `82e522ce0d3b6bfd` |
| S10 Vol-Targeted Time-Series Momentum | JUPUSDT 15m | 37.08% | 1.06 | 681.00 | -31.27% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `6f6268b058c7ae16` |
| S10 Vol-Targeted Time-Series Momentum | QQQ 1d | 21.57% | 6.37 | 10.00 | -6.67% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ac49d9c266a49e83` |
| S10 Vol-Targeted Time-Series Momentum | SUIUSDT 1h | 19.11% | 1.20 | 167.00 | -20.05% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5228fb785c9a334e` |
| S10 Vol-Targeted Time-Series Momentum | XRPUSDT 15m | 16.55% | 1.03 | 721.00 | -50.47% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2477e973a25e9f52` |
| S10 Vol-Targeted Time-Series Momentum | SPY 1d | 15.78% | 2.94 | 14.00 | -8.76% | Rechazada: ninguna de sus celdas pasó todos los controles. | `7f204f1a85300b6a` |
| S10 Vol-Targeted Time-Series Momentum | SOLUSDT 15m | 15.14% | 1.03 | 709.00 | -42.98% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `b6dc3abb12963368` |
| S10 Vol-Targeted Time-Series Momentum | HYPEUSDT 1h | 13.59% | 1.19 | 121.00 | -19.92% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5d377f62df2be150` |
| S10 Vol-Targeted Time-Series Momentum | ARBUSDT 1h | 11.91% | 1.11 | 172.00 | -17.41% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `10eba614697a8f9c` |
| S10 Vol-Targeted Time-Series Momentum | BTCUSDT 1h | 6.19% | 1.06 | 177.00 | -17.51% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `2d35be46c23947b6` |
| S10 Vol-Targeted Time-Series Momentum | SUIUSDT 15m | 3.13% | 1.01 | 720.00 | -53.45% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `37aaf1d3abdad552` |
| S10 Vol-Targeted Time-Series Momentum | ETHUSDT 15m | -13.88% | 0.97 | 751.00 | -43.41% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `08a4f5bf32043d15` |
| S10 Vol-Targeted Time-Series Momentum | JUPUSDT 1h | -22.54% | 0.75 | 174.00 | -31.68% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b1e2730fa8c12b8` |
| S10 Vol-Targeted Time-Series Momentum | HYPEUSDT 15m | -29.01% | 0.89 | 481.00 | -44.42% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `5b493f43c891073d` |
| S10 Vol-Targeted Time-Series Momentum | BTCUSDT 15m | -44.45% | 0.91 | 753.00 | -63.88% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `42d90e8afc9b7eca` |
| S10 Vol-Targeted Time-Series Momentum | JUPUSDT 5m | -73.21% | 0.88 | 2,104.00 | -84.12% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `4e6904a6677fd614` |
| S10 Vol-Targeted Time-Series Momentum | XRPUSDT 5m | -82.80% | 0.92 | 2,172.00 | -93.34% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `c9ddbff5134e423a` |
| S10 Vol-Targeted Time-Series Momentum | HYPEUSDT 5m | -87.42% | 0.74 | 1,452.00 | -88.76% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `27eed74ea2276ce1` |
| S10 Vol-Targeted Time-Series Momentum | SUIUSDT 5m | -93.24% | 0.89 | 2,213.00 | -95.11% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0b5e67a9b389575a` |
| S10 Vol-Targeted Time-Series Momentum | SOLUSDT 5m | -94.83% | 0.83 | 2,182.00 | -96.20% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `29a2e5f494b11a14` |
| S10 Vol-Targeted Time-Series Momentum | ETHUSDT 5m | -98.42% | 0.81 | 2,310.00 | -98.47% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `0ab1f2287ee827bb` |
| S10 Vol-Targeted Time-Series Momentum | BTCUSDT 5m | -99.89% | 0.67 | 2,385.00 | -99.90% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `1def6ae7c9a51486` |
| S10 Vol-Targeted Time-Series Momentum | HYPEUSDT 1m | -100.00% | 0.68 | 7,820.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `34d744e451449b2d` |
| S10 Vol-Targeted Time-Series Momentum | JUPUSDT 1m | -100.00% | 0.69 | 11,331.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `47ec6dfbdad8396c` |
| S10 Vol-Targeted Time-Series Momentum | BTCUSDT 1m | -100.00% | 0.23 | 13,817.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `301f3e5ecc565769` |
| S10 Vol-Targeted Time-Series Momentum | SOLUSDT 1m | -100.00% | 0.45 | 11,744.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `734d9552bb5d95b2` |
| S10 Vol-Targeted Time-Series Momentum | SUIUSDT 1m | -100.00% | 0.73 | 11,814.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `8c1c907276b87991` |
| S10 Vol-Targeted Time-Series Momentum | XRPUSDT 1m | -100.00% | 0.56 | 12,065.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9ced74c7386c9cd2` |
| S10 Vol-Targeted Time-Series Momentum | ETHUSDT 1m | -100.00% | 0.37 | 12,782.00 | -100.00% | KILLED (<1h por costos; 1h cae por concentracion con funding cobrado) | `9e74aa54973135ab` |

## Familia: pack20

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| 01_liq_fvg | SOLUSDT 15m | 29.67% | 1.33 | 61.00 | -13.77% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `280e88028bd44e31` |
| 01_liq_fvg | XRPUSDT 1h | 25.50% | 1.09 | 172.00 | -29.66% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.09 (objetivo >1.2). | `52677740cad35881` |
| 01_liq_fvg | ETHUSDT 1h | 18.29% | 1.74 | 22.00 | -6.60% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 22 operaciones. | `b53e09eca6c7f39f` |
| 01_liq_fvg | SOLUSDT 1h | 4.33% | 1.05 | 36.00 | -35.94% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.05 (objetivo >1.2). | `ddb39cfadb02ce59` |
| 01_liq_fvg | BTCUSDT 15m | -3.52% | 0.89 | 40.00 | -15.11% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2). | `e3090b19ffd21369` |
| 01_liq_fvg | BTCUSDT 1h | -5.53% | 0.78 | 20.00 | -17.11% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2), solo 20 operaciones. | `1531e20d46b7a317` |
| 01_liq_fvg | ETHUSDT 15m | -15.63% | 0.48 | 20.00 | -22.45% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.48 (objetivo >1.2), solo 20 operaciones. | `079d8bd95f2efc64` |
| 01_liq_fvg | XRPUSDT 15m | -25.12% | 0.47 | 48.00 | -27.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.47 (objetivo >1.2). | `64d773454c617148` |
| 02_order_block | XRPUSDT 1h | 27.77% | 1.01 | 1,062.00 | -81.13% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.01 (objetivo >1.2). | `ac61810d94b4b3e1` |
| 02_order_block | SOLUSDT 1h | -85.95% | 0.94 | 1,070.00 | -90.82% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.94 (objetivo >1.2). | `461121aac27e958b` |
| 02_order_block | SOLUSDT 15m | -90.97% | 0.96 | 3,977.00 | -94.88% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.96 (objetivo >1.2). | `4546f7beb12740a5` |
| 02_order_block | BTCUSDT 1h | -91.24% | 0.90 | 1,137.00 | -94.19% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.90 (objetivo >1.2). | `f4d9930eb62bc489` |
| 02_order_block | ETHUSDT 1h | -93.49% | 0.83 | 1,106.00 | -94.68% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.83 (objetivo >1.2). | `2a60e3bbc21c9988` |
| 02_order_block | ETHUSDT 15m | -96.49% | 0.94 | 4,419.00 | -98.37% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.94 (objetivo >1.2). | `9617e247dbe3596c` |
| 02_order_block | BTCUSDT 15m | -99.06% | 0.91 | 4,555.00 | -99.21% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `f6e6bddba855a231` |
| 02_order_block | XRPUSDT 15m | -99.80% | 0.89 | 4,239.00 | -99.85% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2). | `270b54e3328f1a5b` |
| 03_breaker_block | SOLUSDT 1h | -97.78% | 0.91 | 2,970.00 | -99.22% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `0134f607450be5a9` |
| 03_breaker_block | ETHUSDT 1h | -98.90% | 0.86 | 3,089.00 | -99.26% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.86 (objetivo >1.2). | `d3db5012edcf3c4b` |
| 03_breaker_block | BTCUSDT 1h | -98.91% | 0.78 | 3,123.00 | -98.94% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.78 (objetivo >1.2). | `cd6ee5f71198232c` |
| 03_breaker_block | XRPUSDT 1h | -99.06% | 0.82 | 3,035.00 | -99.14% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.82 (objetivo >1.2). | `946e581803e1d74d` |
| 03_breaker_block | SOLUSDT 15m | -100.00% | 0.90 | 11,802.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.90 (objetivo >1.2). | `d3ec9d168a4cd14b` |
| 03_breaker_block | XRPUSDT 15m | -100.00% | 0.77 | 13,386.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `cde23907d8fbd5a7` |
| 03_breaker_block | ETHUSDT 15m | -100.00% | 0.75 | 13,232.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.75 (objetivo >1.2). | `a0650a78e56a6487` |
| 03_breaker_block | BTCUSDT 15m | -100.00% | 0.64 | 13,445.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.64 (objetivo >1.2). | `f05bbb3b7e0c20a7` |
| 04_pdh_sweep | ETHUSDT 15m | -79.44% | 0.97 | 3,135.00 | -92.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.97 (objetivo >1.2). | `0d42eef92b4d8e32` |
| 04_pdh_sweep | ETHUSDT 1h | -96.22% | 0.79 | 1,813.00 | -96.88% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `1b895b621636bb5c` |
| 04_pdh_sweep | BTCUSDT 1h | -97.10% | 0.81 | 1,855.00 | -97.75% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.81 (objetivo >1.2). | `7aaca0437d645db5` |
| 04_pdh_sweep | BTCUSDT 15m | -98.67% | 0.82 | 3,324.00 | -98.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.82 (objetivo >1.2). | `adce4e5de5e663c4` |
| 04_pdh_sweep | XRPUSDT 1h | -99.52% | 0.77 | 1,727.00 | -99.61% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `93249160bac33b32` |
| 04_pdh_sweep | SOLUSDT 1h | -99.88% | 0.75 | 1,775.00 | -99.90% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.75 (objetivo >1.2). | `7e370b07f6528c72` |
| 04_pdh_sweep | XRPUSDT 15m | -99.91% | 0.79 | 3,258.00 | -99.92% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `36e75753e7e5642e` |
| 04_pdh_sweep | SOLUSDT 15m | -99.96% | 0.79 | 3,214.00 | -99.97% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `e2c9bff5811a70c1` |
| 05_asian_sweep | SOLUSDT 1h | -93.25% | 0.86 | 1,377.00 | -95.25% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.86 (objetivo >1.2). | `65fd8a716acd4823` |
| 05_asian_sweep | ETHUSDT 1h | -94.08% | 0.78 | 1,428.00 | -94.43% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.78 (objetivo >1.2). | `e5c37de18dd02a25` |
| 05_asian_sweep | SOLUSDT 15m | -94.89% | 0.87 | 2,047.00 | -96.51% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `0aaa569e5d24e23a` |
| 05_asian_sweep | XRPUSDT 1h | -96.24% | 0.70 | 1,441.00 | -96.79% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `29da1a8c3cf5b315` |
| 05_asian_sweep | BTCUSDT 1h | -96.38% | 0.56 | 1,575.00 | -96.56% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.56 (objetivo >1.2). | `708641423afe06e9` |
| 05_asian_sweep | ETHUSDT 15m | -96.81% | 0.71 | 2,110.00 | -96.93% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.71 (objetivo >1.2). | `58f2bc671f8bec24` |
| 05_asian_sweep | XRPUSDT 15m | -98.00% | 0.68 | 2,172.00 | -98.29% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.68 (objetivo >1.2). | `529b4d49b708cff5` |
| 05_asian_sweep | BTCUSDT 15m | -98.11% | 0.55 | 2,342.00 | -98.14% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.55 (objetivo >1.2). | `86ec6aba1cf683ed` |
| 06_ema_pullback | BTCUSDT 1h | 13.51% | 1.01 | 1,070.00 | -48.23% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.01 (objetivo >1.2). | `5e9fca474627e82d` |
| 06_ema_pullback | ETHUSDT 1h | -51.11% | 0.95 | 1,062.00 | -72.56% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.95 (objetivo >1.2). | `414b8ca1310fa479` |
| 06_ema_pullback | SOLUSDT 1h | -61.18% | 0.93 | 936.00 | -74.07% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.93 (objetivo >1.2). | `28e28b634abf8183` |
| 06_ema_pullback | XRPUSDT 1h | -74.22% | 0.92 | 1,094.00 | -81.23% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.92 (objetivo >1.2). | `7c375764799c8527` |
| 06_ema_pullback | SOLUSDT 15m | -98.00% | 0.96 | 4,006.00 | -99.39% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.96 (objetivo >1.2). | `f0c030322ac92b20` |
| 06_ema_pullback | ETHUSDT 15m | -99.13% | 0.84 | 4,428.00 | -99.22% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.84 (objetivo >1.2). | `eaea84b56d43d33d` |
| 06_ema_pullback | XRPUSDT 15m | -99.44% | 0.86 | 4,695.00 | -99.50% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.86 (objetivo >1.2). | `bd0dfa20ca6deff6` |
| 06_ema_pullback | BTCUSDT 15m | -99.56% | 0.68 | 4,604.00 | -99.57% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.68 (objetivo >1.2). | `4689b10c06c90dc3` |
| 07_adx_di_trend | ETHUSDT 1h | -81.83% | 0.92 | 1,517.00 | -91.57% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.92 (objetivo >1.2). | `02552a673cacdc71` |
| 07_adx_di_trend | BTCUSDT 1h | -82.94% | 0.87 | 1,606.00 | -88.23% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `913f39c159503a79` |
| 07_adx_di_trend | XRPUSDT 1h | -98.26% | 0.78 | 1,373.00 | -98.34% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.78 (objetivo >1.2). | `5cae09d0fc530f25` |
| 07_adx_di_trend | SOLUSDT 15m | -99.68% | 0.88 | 4,972.00 | -99.84% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.88 (objetivo >1.2). | `ba2050460f75b672` |
| 07_adx_di_trend | SOLUSDT 1h | -99.71% | 0.78 | 1,386.00 | -99.81% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.78 (objetivo >1.2). | `617ed42aa0980acd` |
| 07_adx_di_trend | BTCUSDT 15m | -99.89% | 0.79 | 5,615.00 | -99.90% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `d24b1a4922704c9e` |
| 07_adx_di_trend | ETHUSDT 15m | -99.96% | 0.67 | 5,560.00 | -99.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.67 (objetivo >1.2). | `fcb6f971fe0a2669` |
| 07_adx_di_trend | XRPUSDT 15m | -100.00% | 0.68 | 5,146.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.68 (objetivo >1.2). | `57bf025db84040e5` |
| 08_donchian_turtle | ETHUSDT 1h | -45.31% | 0.98 | 1,559.00 | -83.44% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.98 (objetivo >1.2). | `9921dd925f262c74` |
| 08_donchian_turtle | BTCUSDT 1h | -66.66% | 0.96 | 1,602.00 | -88.71% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.96 (objetivo >1.2). | `5330a894a50d1f7a` |
| 08_donchian_turtle | XRPUSDT 1h | -93.39% | 0.90 | 1,523.00 | -97.11% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.90 (objetivo >1.2). | `cf90910d2a12e06d` |
| 08_donchian_turtle | SOLUSDT 1h | -94.45% | 0.88 | 1,486.00 | -95.67% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.88 (objetivo >1.2). | `c6f7d35df638f7eb` |
| 08_donchian_turtle | SOLUSDT 15m | -99.96% | 0.89 | 5,993.00 | -99.97% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2). | `3d9571a10aa9c624` |
| 08_donchian_turtle | ETHUSDT 15m | -99.99% | 0.70 | 6,582.00 | -99.99% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `3e66c4303304bc54` |
| 08_donchian_turtle | BTCUSDT 15m | -99.99% | 0.82 | 6,840.00 | -99.99% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.82 (objetivo >1.2). | `64b7d043b4e45b2c` |
| 08_donchian_turtle | XRPUSDT 15m | -100.00% | 0.62 | 6,629.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.62 (objetivo >1.2). | `7e4580ddd4e5ad7b` |
| 09_macd_momentum | SOLUSDT 1h | -6.86% | 1.00 | 2,554.00 | -85.57% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.00 (objetivo >1.2). | `5ace3bfa0286fe88` |
| 09_macd_momentum | ETHUSDT 1h | -54.83% | 0.98 | 2,921.00 | -75.48% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.98 (objetivo >1.2). | `5c61546e40ee84aa` |
| 09_macd_momentum | BTCUSDT 1h | -70.08% | 0.97 | 2,958.00 | -89.68% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.97 (objetivo >1.2). | `9f2a75aed71e7c1b` |
| 09_macd_momentum | XRPUSDT 1h | -80.97% | 0.97 | 2,983.00 | -92.66% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.97 (objetivo >1.2). | `1e7322b01550a519` |
| 09_macd_momentum | SOLUSDT 15m | -100.00% | 0.95 | 10,674.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.95 (objetivo >1.2). | `d0e18ec3dd990d35` |
| 09_macd_momentum | BTCUSDT 15m | -100.00% | 0.83 | 12,383.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.83 (objetivo >1.2). | `673f32e45a5948f0` |
| 09_macd_momentum | ETHUSDT 15m | -100.00% | 0.81 | 12,141.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.81 (objetivo >1.2). | `696202bca5d3f73a` |
| 09_macd_momentum | XRPUSDT 15m | -100.00% | 0.76 | 12,350.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.76 (objetivo >1.2). | `086141f5b1017973` |
| 10_rsi2_connors | SOLUSDT 1h | 64.32% | 1.01 | 2,374.00 | -69.29% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.01 (objetivo >1.2). | `aa6c9d276a9a0c03` |
| 10_rsi2_connors | XRPUSDT 1h | -52.46% | 0.97 | 2,568.00 | -78.56% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.97 (objetivo >1.2). | `c096c32622c34efc` |
| 10_rsi2_connors | ETHUSDT 1h | -88.36% | 0.89 | 2,598.00 | -89.28% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2). | `dfa4ced33145d340` |
| 10_rsi2_connors | BTCUSDT 1h | -92.34% | 0.87 | 2,721.00 | -93.72% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `96f3938c67386cf4` |
| 10_rsi2_connors | XRPUSDT 15m | -99.96% | 0.88 | 10,410.00 | -99.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.88 (objetivo >1.2). | `7e05a722158c1314` |
| 10_rsi2_connors | SOLUSDT 15m | -99.97% | 0.83 | 9,512.00 | -99.97% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.83 (objetivo >1.2). | `faf3a776205c0662` |
| 10_rsi2_connors | BTCUSDT 15m | -99.98% | 0.77 | 10,600.00 | -99.98% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `1d2ee23c5610e7c5` |
| 10_rsi2_connors | ETHUSDT 15m | -99.99% | 0.84 | 10,325.00 | -99.99% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.84 (objetivo >1.2). | `d79ef72fdb93e2f2` |
| 11_bb_mean_revert | BTCUSDT 1h | -98.30% | 0.82 | 3,492.00 | -98.53% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.82 (objetivo >1.2). | `d4eb828360b15852` |
| 11_bb_mean_revert | SOLUSDT 1h | -98.89% | 0.94 | 2,960.00 | -99.71% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.94 (objetivo >1.2). | `2ccd2a8923bc0ab4` |
| 11_bb_mean_revert | XRPUSDT 1h | -99.58% | 0.88 | 3,286.00 | -99.80% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `125ab92e14003448` |
| 11_bb_mean_revert | ETHUSDT 1h | -99.65% | 0.76 | 3,344.00 | -99.66% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.76 (objetivo >1.2). | `3e1db71ba75c6aba` |
| 11_bb_mean_revert | XRPUSDT 15m | -100.00% | 0.79 | 12,850.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `77283dfe0726bebb` |
| 11_bb_mean_revert | SOLUSDT 15m | -100.00% | 0.85 | 11,692.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.85 (objetivo >1.2). | `e75883623ecc476f` |
| 11_bb_mean_revert | BTCUSDT 15m | -100.00% | 0.58 | 13,587.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.58 (objetivo >1.2). | `939c1815ec6714e8` |
| 11_bb_mean_revert | ETHUSDT 15m | -100.00% | 0.76 | 13,371.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.76 (objetivo >1.2). | `5e00b32a890a36be` |
| 12_zscore_fade | ETHUSDT 1h | -82.48% | 0.82 | 1,076.00 | -91.39% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.82 (objetivo >1.2). | `89b9229415c78cdf` |
| 12_zscore_fade | XRPUSDT 1h | -85.86% | 0.88 | 1,107.00 | -91.85% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `a065707546396595` |
| 12_zscore_fade | BTCUSDT 1h | -85.92% | 0.81 | 1,084.00 | -86.61% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.81 (objetivo >1.2). | `5d61effb0242ab0e` |
| 12_zscore_fade | SOLUSDT 1h | -99.64% | 0.80 | 960.00 | -99.78% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `f62c7d5aafb6930f` |
| 12_zscore_fade | BTCUSDT 15m | -99.70% | 0.73 | 4,705.00 | -99.70% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.73 (objetivo >1.2). | `8079d7108a75a917` |
| 12_zscore_fade | ETHUSDT 15m | -99.83% | 0.80 | 4,561.00 | -99.84% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.80 (objetivo >1.2). | `66f19c293e1f0954` |
| 12_zscore_fade | SOLUSDT 15m | -99.90% | 0.93 | 3,957.00 | -99.95% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.93 (objetivo >1.2). | `36c1914c7c52d88e` |
| 12_zscore_fade | XRPUSDT 15m | -99.96% | 0.74 | 4,536.00 | -99.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.74 (objetivo >1.2). | `6a9cc56ba6777b84` |
| 13_vwap_fade | SOLUSDT 15m | 420,868.95% | 1.08 | 17,914.00 | -76.34% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.08 (objetivo >1.2). | `a476deaab7cb77bc` |
| 13_vwap_fade | XRPUSDT 15m | 25.62% | 1.00 | 18,320.00 | -93.33% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.00 (objetivo >1.2). | `310b62e31caa2c3d` |
| 13_vwap_fade | ETHUSDT 15m | -82.26% | 0.99 | 20,181.00 | -96.47% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.99 (objetivo >1.2). | `8f439fcd474da502` |
| 13_vwap_fade | SOLUSDT 1h | -98.05% | 0.95 | 3,555.00 | -99.24% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.95 (objetivo >1.2). | `a3cd5e64b1daa808` |
| 13_vwap_fade | XRPUSDT 1h | -99.65% | 0.66 | 3,566.00 | -99.67% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.66 (objetivo >1.2). | `023b03a90cb3aa05` |
| 13_vwap_fade | BTCUSDT 1h | -99.91% | 0.58 | 4,154.00 | -99.91% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.58 (objetivo >1.2). | `4a55b273375ff591` |
| 13_vwap_fade | ETHUSDT 1h | -99.96% | 0.54 | 4,093.00 | -99.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.54 (objetivo >1.2). | `4a8cd4cfb151696e` |
| 13_vwap_fade | BTCUSDT 15m | -99.96% | 0.86 | 20,217.00 | -99.97% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.86 (objetivo >1.2). | `afb3031d5e261d63` |
| 14_ou_stationary_fade | XRPUSDT 1h | -72.77% | 0.91 | 791.00 | -79.03% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `f18122f1b1fd2f43` |
| 14_ou_stationary_fade | BTCUSDT 1h | -91.50% | 0.75 | 791.00 | -91.91% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.75 (objetivo >1.2). | `38f72f2a85da4233` |
| 14_ou_stationary_fade | ETHUSDT 1h | -91.69% | 0.77 | 790.00 | -94.58% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `d82abb7fff172a9d` |
| 14_ou_stationary_fade | XRPUSDT 15m | -96.53% | 0.91 | 3,300.00 | -96.68% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `40bf851a03dc5229` |
| 14_ou_stationary_fade | SOLUSDT 1h | -98.90% | 0.62 | 718.00 | -99.04% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.62 (objetivo >1.2). | `8fd71461b1ea5198` |
| 14_ou_stationary_fade | SOLUSDT 15m | -99.83% | 0.92 | 2,959.00 | -99.92% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.92 (objetivo >1.2). | `fe588401976bce7b` |
| 14_ou_stationary_fade | ETHUSDT 15m | -99.86% | 0.70 | 3,408.00 | -99.87% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `01ad652e6c9623e4` |
| 14_ou_stationary_fade | BTCUSDT 15m | -99.88% | 0.65 | 3,500.00 | -99.88% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.65 (objetivo >1.2). | `153bc5b455301c29` |
| 15_squeeze_rank_breakout | SOLUSDT 1h | 89.98% | 1.08 | 684.00 | -33.71% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.08 (objetivo >1.2). | `22e79f14c85cf270` |
| 15_squeeze_rank_breakout | XRPUSDT 1h | -30.67% | 0.94 | 661.00 | -39.60% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.94 (objetivo >1.2). | `d2167d697439c667` |
| 15_squeeze_rank_breakout | ETHUSDT 1h | -53.65% | 0.91 | 723.00 | -74.63% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `1ede87f668fb58bb` |
| 15_squeeze_rank_breakout | BTCUSDT 1h | -71.79% | 0.76 | 702.00 | -74.10% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.76 (objetivo >1.2). | `5730f39ae7258e0e` |
| 15_squeeze_rank_breakout | SOLUSDT 15m | -96.62% | 0.93 | 2,953.00 | -98.50% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.93 (objetivo >1.2). | `79b411f3b092e683` |
| 15_squeeze_rank_breakout | ETHUSDT 15m | -99.07% | 0.71 | 3,166.00 | -99.10% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.71 (objetivo >1.2). | `37865a539103dfe9` |
| 15_squeeze_rank_breakout | BTCUSDT 15m | -99.27% | 0.56 | 3,205.00 | -99.27% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.56 (objetivo >1.2). | `76cc31598a052638` |
| 15_squeeze_rank_breakout | XRPUSDT 15m | -99.75% | 0.64 | 3,110.00 | -99.75% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.64 (objetivo >1.2). | `e0a0ae1a07f56a05` |
| 16_ttm_squeeze | XRPUSDT 1h | 488.30% | 1.05 | 3,396.00 | -74.33% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.05 (objetivo >1.2). | `9406b8db586b5a2e` |
| 16_ttm_squeeze | SOLUSDT 1h | -11.18% | 0.99 | 2,443.00 | -67.73% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.00 (objetivo >1.2). | `c1f4091c72dc2e6f` |
| 16_ttm_squeeze | ETHUSDT 1d | -11.26% | 0.81 | 21.00 | -20.97% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.80 (objetivo >1.2), solo 21 operaciones. | `cfd438edc535bbb6` |
| 16_ttm_squeeze | BTCUSDT 1d | -14.74% | 0.55 | 17.00 | -19.20% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.54 (objetivo >1.2), solo 17 operaciones. | `e4d91ece5266a40d` |
| 16_ttm_squeeze | XRPUSDT 1d | -15.29% | 0.49 | 13.00 | -21.84% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.49 (objetivo >1.2), solo 13 operaciones. | `59096d3e022a64dd` |
| 16_ttm_squeeze | 1000PEPEUSDT 1d | -21.13% | 0.61 | 13.00 | -40.41% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.61 (objetivo >1.2), solo 13 operaciones. | `6b201bf3ac5c4078` |
| 16_ttm_squeeze | JUPUSDT 1d | -22.34% | 0.55 | 10.00 | -39.61% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.55 (objetivo >1.2), solo 10 operaciones. | `750dbc5217ab242a` |
| 16_ttm_squeeze | SUIUSDT 1d | -27.90% | 0.32 | 12.00 | -27.90% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.32 (objetivo >1.2), solo 12 operaciones. | `0ce59401c8d0efbf` |
| 16_ttm_squeeze | SOLUSDT 1d | -28.36% | 0.14 | 13.00 | -28.36% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.14 (objetivo >1.2), solo 13 operaciones. | `aad2259e13128112` |
| 16_ttm_squeeze | ETHUSDT 1h | -72.83% | 0.95 | 3,376.00 | -87.53% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.95 (objetivo >1.2). | `e4576cb4d02a2c5e` |
| 16_ttm_squeeze | BTCUSDT 1h | -92.38% | 0.93 | 3,776.00 | -96.88% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.93 (objetivo >1.2). | `abd52f5ed04b1347` |
| 16_ttm_squeeze | SOLUSDT 15m | -100.00% | 0.96 | 10,173.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.96 (objetivo >1.2). | `e798bd564a3358b9` |
| 16_ttm_squeeze | XRPUSDT 15m | -100.00% | 0.83 | 12,470.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.83 (objetivo >1.2). | `8ae9ab1385b77d02` |
| 16_ttm_squeeze | BTCUSDT 15m | -100.00% | 0.77 | 13,651.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `3c115437fcbfe91c` |
| 16_ttm_squeeze | ETHUSDT 15m | -100.00% | 0.75 | 13,369.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.75 (objetivo >1.2). | `ad6d785e8434324c` |
| 17_atr_vol_breakout | ETHUSDT 1h | 882.14% | 1.59 | 388.00 | -25.14% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `0ca2a5d7e3b371ce` |
| 17_atr_vol_breakout | XRPUSDT 1h | 331.12% | 1.21 | 361.00 | -61.22% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `0d78d36f19b8f49f` |
| 17_atr_vol_breakout | BTCUSDT 1h | 33.91% | 1.06 | 434.00 | -44.77% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.06 (objetivo >1.2). | `6aa3e550b74655a9` |
| 17_atr_vol_breakout | SOLUSDT 1h | -70.29% | 0.77 | 374.00 | -83.19% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `2f34c2bd38e00c7e` |
| 17_atr_vol_breakout | BTCUSDT 15m | -75.00% | 0.91 | 1,830.00 | -87.17% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `3b0a621b534ee533` |
| 17_atr_vol_breakout | ETHUSDT 15m | -85.07% | 0.79 | 1,801.00 | -89.47% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `96c722d4fdb1d41b` |
| 17_atr_vol_breakout | XRPUSDT 15m | -95.21% | 0.77 | 1,683.00 | -95.50% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `1a0295f3d2777123` |
| 17_atr_vol_breakout | SOLUSDT 15m | -99.48% | 0.55 | 1,663.00 | -99.51% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.55 (objetivo >1.2). | `0e73c72daf6d6a7c` |
| 18_logreg_walkforward | SOLUSDT 1h | -64.90% | 0.99 | 4,520.00 | -96.75% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.99 (objetivo >1.2). | `189104d2e1548020` |
| 18_logreg_walkforward | XRPUSDT 1h | -98.64% | 0.93 | 6,121.00 | -99.17% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.92 (objetivo >1.2). | `8a67e318f11d0ac3` |
| 18_logreg_walkforward | ETHUSDT 1h | -99.61% | 0.92 | 5,897.00 | -99.76% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.92 (objetivo >1.2). | `e1c32cd24c8263dd` |
| 18_logreg_walkforward | BTCUSDT 1h | -99.72% | 0.83 | 5,993.00 | -99.74% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.83 (objetivo >1.2). | `a98e57aeeaa064ec` |
| 18_logreg_walkforward | SOLUSDT 15m | -100.00% | 0.95 | 19,244.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.95 (objetivo >1.2). | `13075ac72ab7151f` |
| 18_logreg_walkforward | XRPUSDT 15m | -100.00% | 0.73 | 24,289.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.73 (objetivo >1.2). | `d48e33958b2701c1` |
| 18_logreg_walkforward | BTCUSDT 15m | -100.00% | 0.58 | 25,547.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.58 (objetivo >1.2). | `bcc30f16b4413039` |
| 18_logreg_walkforward | ETHUSDT 15m | -100.00% | 0.73 | 25,251.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.73 (objetivo >1.2). | `35727285a64b477c` |
| 19_hmm_regime_switch | XRPUSDT 1h | -93.31% | 0.82 | 1,611.00 | -97.59% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.82 (objetivo >1.2). | `47a854728af43a8a` |
| 19_hmm_regime_switch | BTCUSDT 1h | -95.29% | 0.81 | 1,527.00 | -95.99% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.81 (objetivo >1.2). | `a7184c485efebda7` |
| 19_hmm_regime_switch | SOLUSDT 1h | -98.48% | 0.86 | 1,379.00 | -99.50% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.86 (objetivo >1.2). | `94f2c064054e9eea` |
| 19_hmm_regime_switch | ETHUSDT 1h | -99.40% | 0.68 | 1,611.00 | -99.53% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.68 (objetivo >1.2). | `34d7ff575cc0ab81` |
| 19_hmm_regime_switch | BTCUSDT 15m | -99.95% | 0.89 | 6,989.00 | -99.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2). | `ccd8559d3f8fb7a1` |
| 19_hmm_regime_switch | XRPUSDT 15m | -99.98% | 0.83 | 6,325.00 | -99.99% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.83 (objetivo >1.2). | `f3012b492829ddae` |
| 19_hmm_regime_switch | SOLUSDT 15m | -100.00% | 0.89 | 5,773.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2). | `b7bab11d144e5ffd` |
| 19_hmm_regime_switch | ETHUSDT 15m | -100.00% | 0.80 | 6,575.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.80 (objetivo >1.2). | `5e77554d8041196b` |
| 20_gbm_walkforward | XRPUSDT 1h | -100.00% | 0.88 | 10,909.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.88 (objetivo >1.2). | `0f58309a53fa3e7c` |
| 20_gbm_walkforward | SOLUSDT 1h | -100.00% | 0.96 | 9,699.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.96 (objetivo >1.2). | `4fd912b238550e7d` |
| 20_gbm_walkforward | ETHUSDT 1h | -100.00% | 0.86 | 11,214.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.86 (objetivo >1.2). | `c3f037db357b25e0` |
| 20_gbm_walkforward | BTCUSDT 1h | -100.00% | 0.84 | 11,737.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.84 (objetivo >1.2). | `ebc8d7fa18816237` |
| 20_gbm_walkforward | BTCUSDT 15m | -100.00% | 0.53 | 47,393.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.53 (objetivo >1.2). | `727738e1695fa5b7` |
| 20_gbm_walkforward | SOLUSDT 15m | -100.00% | 0.83 | 39,857.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.83 (objetivo >1.2). | `a7ebd850eea78d74` |
| 20_gbm_walkforward | ETHUSDT 15m | -100.00% | 0.72 | 45,780.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.72 (objetivo >1.2). | `a8a95b7fd6d2f34a` |

## Familia: scalp_ma_suite

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| bb_squeeze_break | SOLUSDT 1m | -65.10% | 0.59 | 286.00 | -67.31% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.59 (objetivo >1.2). | `4e45cab873586fc4` |
| bb_squeeze_break | SUIUSDT 1m | -98.54% | 0.51 | 1,004.00 | -98.59% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.51 (objetivo >1.2). | `0a606d54dd17a507` |
| bb_squeeze_break | HYPEUSDT 1m | -99.71% | 0.54 | 1,311.00 | -99.71% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `1f65518595a6505a` |
| bb_squeeze_break | HYPEUSDT 5m | -100.00% | 0.61 | 3,410.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.61 (objetivo >1.2). | `2416e7b3bea28931` |
| bb_squeeze_break | SUIUSDT 5m | -100.00% | 0.62 | 8,146.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.62 (objetivo >1.2). | `0d16384e65e06908` |
| bb_squeeze_break | SOLUSDT 5m | -100.00% | 0.87 | 13,731.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.87 (objetivo >1.2). | `1cc6dfd6d252dccb` |
| dema10_30_rsi | SOLUSDT 1m | -93.60% | 0.49 | 660.00 | -93.76% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.49 (objetivo >1.2). | `4f286f00f7e14a76` |
| dema10_30_rsi | SUIUSDT 1m | -99.91% | 0.60 | 1,953.00 | -99.92% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.60 (objetivo >1.2). | `7f68ccafa22a3c41` |
| dema10_30_rsi | HYPEUSDT 1m | -99.99% | 0.59 | 2,530.00 | -99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.60 (objetivo >1.2). | `ba9ea8820d13c1e3` |
| dema10_30_rsi | HYPEUSDT 5m | -100.00% | 0.68 | 6,225.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.68 (objetivo >1.2). | `380f87898fea666c` |
| dema10_30_rsi | SUIUSDT 5m | -100.00% | 0.71 | 15,068.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.71 (objetivo >1.2). | `17dabb375e699c21` |
| dema10_30_rsi | SOLUSDT 5m | -100.00% | 0.87 | 24,567.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.87 (objetivo >1.2). | `29cfe69f7ffd21e5` |
| donchian20_adx | SOLUSDT 1m | -97.76% | 0.50 | 898.00 | -97.79% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `22d9fc72682f610e` |
| donchian20_adx | SUIUSDT 1m | -99.99% | 0.54 | 2,431.00 | -99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `49357cf670df4709` |
| donchian20_adx | HYPEUSDT 1m | -100.00% | 0.47 | 3,009.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.47 (objetivo >1.2). | `182501dd18c148ac` |
| donchian20_adx | HYPEUSDT 5m | -100.00% | 0.66 | 6,257.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.66 (objetivo >1.2). | `2fed46a3a3d29df2` |
| donchian20_adx | SUIUSDT 5m | -100.00% | 0.68 | 14,369.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.68 (objetivo >1.2). | `9b1251522354781f` |
| donchian20_adx | SOLUSDT 5m | -100.00% | 0.86 | 24,708.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.86 (objetivo >1.2). | `13958e16af9cc07a` |
| ema20_wick_pullback | SOLUSDT 1m | -97.22% | 0.55 | 869.00 | -97.37% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.55 (objetivo >1.2). | `abce86298d090831` |
| ema20_wick_pullback | SUIUSDT 1m | -100.00% | 0.53 | 2,493.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.53 (objetivo >1.2). | `40e9ae05b218c6b9` |
| ema20_wick_pullback | HYPEUSDT 1m | -100.00% | 0.58 | 3,150.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `19217b383a99d321` |
| ema20_wick_pullback | HYPEUSDT 5m | -100.00% | 0.68 | 7,411.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.68 (objetivo >1.2). | `076efb89b64fd92a` |
| ema20_wick_pullback | SOLUSDT 5m | -100.00% | 0.81 | 29,095.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.81 (objetivo >1.2). | `0d810380f4d3610d` |
| ema20_wick_pullback | SUIUSDT 5m | -100.00% | 0.70 | 17,393.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.70 (objetivo >1.2). | `2b17dabbcb3e0b97` |
| ema5_13_x_ema50 | SOLUSDT 1m | -95.79% | 0.52 | 704.00 | -95.88% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.52 (objetivo >1.2). | `3a850412dfd1dde1` |
| ema5_13_x_ema50 | SUIUSDT 1m | -99.98% | 0.60 | 2,166.00 | -99.98% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.60 (objetivo >1.2). | `7cfbc5464482538e` |
| ema5_13_x_ema50 | HYPEUSDT 1m | -100.00% | 0.63 | 2,741.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.63 (objetivo >1.2). | `5dfe33c8e1f37b22` |
| ema5_13_x_ema50 | HYPEUSDT 5m | -100.00% | 0.74 | 6,785.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.74 (objetivo >1.2). | `1d90c028b4f14721` |
| ema5_13_x_ema50 | SOLUSDT 5m | -100.00% | 0.85 | 27,612.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.85 (objetivo >1.2). | `02b9558516640e3f` |
| ema5_13_x_ema50 | SUIUSDT 5m | -100.00% | 0.67 | 16,765.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.67 (objetivo >1.2). | `0a76f637a00c3f72` |
| ema8_21_adx | SOLUSDT 1m | -84.99% | 0.50 | 417.00 | -85.06% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `a2e8dc5d12c52bf5` |
| ema8_21_adx | SUIUSDT 1m | -97.72% | 0.54 | 1,048.00 | -97.82% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `3185199a92d8857f` |
| ema8_21_adx | HYPEUSDT 1m | -98.76% | 0.61 | 1,236.00 | -98.83% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.61 (objetivo >1.2). | `a4aa41e96d0f1f52` |
| ema8_21_adx | HYPEUSDT 5m | -99.92% | 0.70 | 2,630.00 | -99.92% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.70 (objetivo >1.2). | `5abd77ba4efcafc5` |
| ema8_21_adx | SUIUSDT 5m | -100.00% | 0.72 | 6,834.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.72 (objetivo >1.2). | `9bac83fd29aa20ce` |
| ema8_21_adx | SOLUSDT 5m | -100.00% | 0.83 | 12,055.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.83 (objetivo >1.2). | `0c1f2ea6a2a29edf` |
| ema_ribbon_pullback | SOLUSDT 1m | -96.24% | 0.52 | 763.00 | -96.24% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.52 (objetivo >1.2). | `054b8adec42bf12f` |
| ema_ribbon_pullback | SUIUSDT 1m | -99.95% | 0.59 | 2,067.00 | -99.95% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.59 (objetivo >1.2). | `0bc1cbb744b52624` |
| ema_ribbon_pullback | HYPEUSDT 1m | -100.00% | 0.50 | 2,599.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `5fe7e8d151c5bf60` |
| ema_ribbon_pullback | HYPEUSDT 5m | -100.00% | 0.66 | 5,953.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.66 (objetivo >1.2). | `015ea2435d8041eb` |
| ema_ribbon_pullback | SUIUSDT 5m | -100.00% | 0.63 | 14,168.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.63 (objetivo >1.2). | `2a94e3842c46fb35` |
| ema_ribbon_pullback | SOLUSDT 5m | -100.00% | 0.85 | 23,921.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.85 (objetivo >1.2). | `022b89d74ae68e90` |
| hma16_turn_hma55 | SOLUSDT 1m | -93.16% | 0.50 | 723.00 | -93.23% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `6c990ece04ed9dd0` |
| hma16_turn_hma55 | SUIUSDT 1m | -99.97% | 0.54 | 2,096.00 | -99.97% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `5347e1f5995ac08d` |
| hma16_turn_hma55 | HYPEUSDT 1m | -100.00% | 0.48 | 2,624.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.48 (objetivo >1.2). | `1c45fca524c37640` |
| hma16_turn_hma55 | HYPEUSDT 5m | -100.00% | 0.59 | 6,072.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.59 (objetivo >1.2). | `d5c40dc86d533c75` |
| hma16_turn_hma55 | SUIUSDT 5m | -100.00% | 0.65 | 14,836.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.65 (objetivo >1.2). | `2255211eef5de1fe` |
| hma16_turn_hma55 | SOLUSDT 5m | -100.00% | 0.76 | 25,121.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.76 (objetivo >1.2). | `3dc8130fffafea18` |
| hma9_21_cross | SOLUSDT 1m | -99.99% | 0.44 | 2,485.00 | -99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.44 (objetivo >1.2). | `45cad897ccc88719` |
| hma9_21_cross | SUIUSDT 1m | -100.00% | 0.50 | 6,828.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `7bdde55391006794` |
| hma9_21_cross | HYPEUSDT 1m | -100.00% | 0.46 | 8,476.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.46 (objetivo >1.2). | `8903efebd5d56a4a` |
| hma9_21_cross | HYPEUSDT 5m | -100.00% | 0.57 | 19,641.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.57 (objetivo >1.2). | `082db9edbeb36fa8` |
| hma9_21_cross | SOLUSDT 5m | -100.00% | 0.69 | 80,038.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.69 (objetivo >1.2). | `0d3419f10c45ce5d` |
| hma9_21_cross | SUIUSDT 5m | -100.00% | 0.64 | 47,547.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.64 (objetivo >1.2). | `dd0307f895b8cfaf` |
| kama10_er | SOLUSDT 1m | -92.11% | 0.47 | 583.00 | -92.24% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.47 (objetivo >1.2). | `18fa49a498a87f8a` |
| kama10_er | SUIUSDT 1m | -99.67% | 0.58 | 1,520.00 | -99.67% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.59 (objetivo >1.2). | `a7fe04bc8bdf0f4c` |
| kama10_er | HYPEUSDT 1m | -99.93% | 0.56 | 1,775.00 | -99.93% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.56 (objetivo >1.2). | `963600704a023584` |
| kama10_er | HYPEUSDT 5m | -100.00% | 0.65 | 3,936.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.65 (objetivo >1.2). | `494a425405e39706` |
| kama10_er | SUIUSDT 5m | -100.00% | 0.60 | 9,666.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.60 (objetivo >1.2). | `a6873286f870f436` |
| kama10_er | SOLUSDT 5m | -100.00% | 0.80 | 16,411.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.79 (objetivo >1.2). | `2d9af55d76da711f` |
| keltner_break_hma | SOLUSDT 1m | -97.61% | 0.53 | 899.00 | -97.67% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.53 (objetivo >1.2). | `83456e721669aaa2` |
| keltner_break_hma | SUIUSDT 1m | -100.00% | 0.58 | 2,634.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `632ac2b7c67337fc` |
| keltner_break_hma | HYPEUSDT 1m | -100.00% | 0.51 | 3,285.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `aaaf02aaf16a91d9` |
| keltner_break_hma | HYPEUSDT 5m | -100.00% | 0.58 | 7,303.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `bdee9538df5d21a4` |
| keltner_break_hma | SUIUSDT 5m | -100.00% | 0.66 | 16,773.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.66 (objetivo >1.2). | `e68e288c3f805e82` |
| keltner_break_hma | SOLUSDT 5m | -100.00% | 0.94 | 27,882.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.94 (objetivo >1.2). | `0e65bca180992c19` |
| macd_6_19_5_ema100 | SOLUSDT 1m | -97.54% | 0.51 | 988.00 | -97.62% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.51 (objetivo >1.2). | `6491fc9ab794844c` |
| macd_6_19_5_ema100 | SUIUSDT 1m | -100.00% | 0.64 | 2,924.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.64 (objetivo >1.2). | `8071ec0787ba34eb` |
| macd_6_19_5_ema100 | HYPEUSDT 1m | -100.00% | 0.54 | 3,750.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `1ea6791016a1ec0a` |
| macd_6_19_5_ema100 | HYPEUSDT 5m | -100.00% | 0.61 | 8,685.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.61 (objetivo >1.2). | `38fa004115081c5f` |
| macd_6_19_5_ema100 | SOLUSDT 5m | -100.00% | 0.85 | 34,658.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.85 (objetivo >1.2). | `4d088e7f7d7fe9f7` |
| macd_6_19_5_ema100 | SUIUSDT 5m | -100.00% | 0.69 | 20,679.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.69 (objetivo >1.2). | `4e8d03212cae9cda` |
| rsi7_meanrev_ema200 | SOLUSDT 1m | -4.53% | 0.43 | 16.00 | -7.97% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.43 (objetivo >1.2), solo 16 operaciones. | `94bf64ef6f3a2c16` |
| rsi7_meanrev_ema200 | HYPEUSDT 1m | -14.91% | 0.57 | 84.00 | -18.02% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.57 (objetivo >1.2). | `6021d949744eb7cb` |
| rsi7_meanrev_ema200 | SUIUSDT 1m | -19.29% | 0.51 | 87.00 | -20.12% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.51 (objetivo >1.2). | `3d4e10dbd765b6b5` |
| rsi7_meanrev_ema200 | HYPEUSDT 5m | -68.51% | 0.67 | 805.00 | -69.42% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.67 (objetivo >1.2). | `a46018634795a114` |
| rsi7_meanrev_ema200 | SUIUSDT 5m | -96.70% | 0.65 | 2,168.00 | -96.73% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.65 (objetivo >1.2). | `56eb4b3e4664d78a` |
| rsi7_meanrev_ema200 | SOLUSDT 5m | -99.10% | 0.70 | 3,471.00 | -99.15% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.70 (objetivo >1.2). | `2c7966b39b4df0b7` |
| stochrsi_hma34 | SOLUSDT 1m | -49.35% | 0.57 | 191.00 | -53.22% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.57 (objetivo >1.2). | `01092070e97c61b2` |
| stochrsi_hma34 | SUIUSDT 1m | -88.04% | 0.54 | 514.00 | -88.48% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `803e916bf43167f2` |
| stochrsi_hma34 | HYPEUSDT 1m | -90.14% | 0.57 | 591.00 | -90.24% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.57 (objetivo >1.2). | `8c845106f1e7d890` |
| stochrsi_hma34 | HYPEUSDT 5m | -96.10% | 0.66 | 1,160.00 | -96.17% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.66 (objetivo >1.2). | `68f870d5208addd4` |
| stochrsi_hma34 | SUIUSDT 5m | -99.88% | 0.69 | 2,853.00 | -99.88% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.69 (objetivo >1.2). | `c3478b8711fc24a5` |
| stochrsi_hma34 | SOLUSDT 5m | -100.00% | 0.83 | 5,013.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.83 (objetivo >1.2). | `58f80a4e5fc13634` |
| supertrend_10_2_ema200 | SOLUSDT 1m | -87.85% | 0.43 | 431.00 | -88.08% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.43 (objetivo >1.2). | `a4b29ac3a374ad62` |
| supertrend_10_2_ema200 | SUIUSDT 1m | -98.48% | 0.61 | 1,229.00 | -98.50% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.61 (objetivo >1.2). | `d0854870992def38` |
| supertrend_10_2_ema200 | HYPEUSDT 1m | -99.77% | 0.58 | 1,557.00 | -99.78% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `04e5b7ecd459c372` |
| supertrend_10_2_ema200 | HYPEUSDT 5m | -99.99% | 0.69 | 3,633.00 | -99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.69 (objetivo >1.2). | `79f722d6fed9b9dd` |
| supertrend_10_2_ema200 | SUIUSDT 5m | -100.00% | 0.64 | 8,583.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.64 (objetivo >1.2). | `a4b7a61221ca785e` |
| supertrend_10_2_ema200 | SOLUSDT 5m | -100.00% | 0.85 | 13,726.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.85 (objetivo >1.2). | `0c1cde06b960faf5` |
| tema20_turn_ema100 | SOLUSDT 1m | -99.90% | 0.40 | 1,680.00 | -99.90% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.40 (objetivo >1.2). | `ea92a8b653526184` |
| tema20_turn_ema100 | SUIUSDT 1m | -100.00% | 0.49 | 4,702.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.49 (objetivo >1.2). | `d9f6408e817e20ee` |
| tema20_turn_ema100 | HYPEUSDT 1m | -100.00% | 0.43 | 5,971.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.43 (objetivo >1.2). | `2a19d2711c7fffb4` |
| tema20_turn_ema100 | HYPEUSDT 5m | -100.00% | 0.52 | 14,078.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.52 (objetivo >1.2). | `8f7e465d90c63a69` |
| tema20_turn_ema100 | SUIUSDT 5m | -100.00% | 0.61 | 34,333.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.61 (objetivo >1.2). | `4e325773d65d3824` |
| tema20_turn_ema100 | SOLUSDT 5m | -100.00% | 0.75 | 57,719.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.75 (objetivo >1.2). | `5b17642c00317494` |
| tema9_21_cross | SOLUSDT 1m | -99.94% | 0.51 | 1,926.00 | -99.94% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.51 (objetivo >1.2). | `05fa7a3989f6e844` |
| tema9_21_cross | SUIUSDT 1m | -100.00% | 0.48 | 5,261.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.48 (objetivo >1.2). | `0320565f0f9b86df` |
| tema9_21_cross | HYPEUSDT 1m | -100.00% | 0.49 | 6,512.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.49 (objetivo >1.2). | `10bd79866b03f1d3` |
| tema9_21_cross | SOLUSDT 5m | -100.00% | 0.78 | 61,951.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.78 (objetivo >1.2). | `076d8e8eaab73699` |
| tema9_21_cross | HYPEUSDT 5m | -100.00% | 0.58 | 15,408.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.59 (objetivo >1.2). | `7c872faadbee2818` |
| tema9_21_cross | SUIUSDT 5m | -100.00% | 0.68 | 37,008.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.68 (objetivo >1.2). | `a4c1beac8158c47e` |
| vol_spike_tema_momo | SOLUSDT 1m | -97.40% | 0.60 | 865.00 | -97.48% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.60 (objetivo >1.2). | `b014f299156b3cea` |
| vol_spike_tema_momo | SUIUSDT 1m | -99.98% | 0.56 | 2,399.00 | -99.98% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.56 (objetivo >1.2). | `060b1ce79f03bda6` |
| vol_spike_tema_momo | HYPEUSDT 1m | -100.00% | 0.53 | 2,949.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.52 (objetivo >1.2). | `f2b82f9ae337de28` |
| vol_spike_tema_momo | HYPEUSDT 5m | -100.00% | 0.56 | 6,407.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.56 (objetivo >1.2). | `c0f2f503771f5342` |
| vol_spike_tema_momo | SUIUSDT 5m | -100.00% | 0.67 | 14,776.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.67 (objetivo >1.2). | `56f27f47c2bf23a9` |
| vol_spike_tema_momo | SOLUSDT 5m | -100.00% | 0.91 | 23,982.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.91 (objetivo >1.2). | `4f499932e092eeaf` |
| vwap_cross_ema21 | SOLUSDT 1m | -77.02% | 0.32 | 264.00 | -77.89% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.32 (objetivo >1.2). | `9d713c890c02f0e4` |
| vwap_cross_ema21 | SUIUSDT 1m | -90.15% | 0.57 | 716.00 | -90.43% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.57 (objetivo >1.2). | `091f86efeb056385` |
| vwap_cross_ema21 | HYPEUSDT 1m | -97.97% | 0.41 | 916.00 | -98.06% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.40 (objetivo >1.2). | `9637183d5838200d` |
| vwap_cross_ema21 | HYPEUSDT 5m | -100.00% | 0.58 | 4,547.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `4268f82200bae444` |
| vwap_cross_ema21 | SUIUSDT 5m | -100.00% | 0.61 | 10,809.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.61 (objetivo >1.2). | `1af74240318b5024` |
| vwap_cross_ema21 | SOLUSDT 5m | -100.00% | 0.72 | 17,892.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.72 (objetivo >1.2). | `d16c347b28da89a3` |
| zlema12_26_cross | SOLUSDT 1m | -99.91% | 0.52 | 1,847.00 | -99.91% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.52 (objetivo >1.2). | `5181634e74960031` |
| zlema12_26_cross | SUIUSDT 1m | -100.00% | 0.49 | 5,089.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.49 (objetivo >1.2). | `2b424a4a5687913e` |
| zlema12_26_cross | HYPEUSDT 1m | -100.00% | 0.50 | 6,361.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `7ec7fb470b016170` |
| zlema12_26_cross | HYPEUSDT 5m | -100.00% | 0.65 | 14,882.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.65 (objetivo >1.2). | `10d3c9c6319f7903` |
| zlema12_26_cross | SOLUSDT 5m | -100.00% | 0.74 | 60,333.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.74 (objetivo >1.2). | `7ecb0bf005feb9ab` |
| zlema12_26_cross | SUIUSDT 5m | -100.00% | 0.69 | 35,948.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.69 (objetivo >1.2). | `b70f75eca03f8abf` |

## Familia: quantpack_v3

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| Donchian-120 slow trend, 4h pooled | A01 1h | 97.28% | 1.34 | 983.00 | -11.72% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: estabilidad por meses, no depender de pocas operaciones. | `d71fb7532b0c8353` |
| Donchian-168/72 1h pooled (168-bar breakout rewrite) | A02 1h | 1,071.28% | 1.23 | 2,246.00 | -33.49% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, drawdown y apalancamiento seguros. | `c8eaa1e898cda431` |
| Turtle 55/20 daily | A03 1h | 750.23% | 6.12 | 238.00 | -59.63% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: muestra suficiente, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar, drawdown y apalancamiento seguros. | `d08e6675ecd96ca8` |
| Donchian-48 + volume thrust, HTF-slope aligned | A04 1h | 18.86% | 0.93 | 8,159.00 | -64.98% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `432c6715c72b400a` |
| Donchian-48 with 1d trend and BTC regime | A05 1h | 84.83% | 1.00 | 5,401.00 | -33.76% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `0aea801799b0972a` |
| Cross-asset confirmed Donchian-36 (BTC and ETH bullish) | A06 1h | -37.54% | 0.97 | 4,941.00 | -62.11% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `8e5506c0e1f8ad35` |
| Box breakout-48, structural stop, fixed 2R | A07 1h | 72.70% | 0.98 | 10,092.00 | -43.05% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `9cebf5083fe37886` |
| Breakout then retest continuation | A08 1h | -88.96% | 0.89 | 6,590.00 | -90.69% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `796cd4d357552308` |
| Keltner burst with efficiency gate | A09 1h | -14.73% | 0.90 | 4,683.00 | -69.89% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `259bcc7e57a87fce` |
| t-stat trend 4h (hysteresis) | A10 1h | 422.32% | 1.49 | 1,683.00 | -25.87% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: estabilidad por meses, no depender de pocas operaciones, drawdown y apalancamiento seguros. | `4db3893ae61d0949` |
| t-stat trend daily | A11 1h | 77.71% | 4.78 | 248.00 | -37.24% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `7cfeecc9431ce734` |
| EMA20/100 pullback reclaim, 1h | A12 1h | -85.03% | 0.93 | 7,217.00 | -91.75% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `bce24d51740a965e` |
| EMA21/89 pullback reclaim, 4h | A13 1h | 5.49% | 0.93 | 2,278.00 | -44.47% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `4f17fce86b7cce1a` |
| Heikin-Ashi flat-bottom x3, 4h | A14 1h | 15.97% | 0.96 | 3,565.00 | -29.71% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `4e566a2b21bb19b5` |
| Bear-regime short breakouts, 4h | A15 1h | 19.04% | 1.05 | 619.00 | -10.48% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `66695e8ded510e74` |
| Keltner burst 4h, funding-gated | A16 1h | 41.04% | 1.12 | 580.00 | -6.56% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `89c09e27045fd954` |
| Daily EMA10/50 pullback | A17 1h | 34.41% | 1.24 | 374.00 | -16.93% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `86715d762462b9dc` |
| High-threshold t-stat 1h, low turnover | A18 1h | 1,079.21% | 1.35 | 1,969.00 | -30.64% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: no depender de pocas operaciones, drawdown y apalancamiento seguros. | `9977e8f223fc25df` |
| XS momentum, MP-18 lineage (beta-neutral, inverse-vol) | B01 1h | 19.40% | 1.13 | 308.00 | -63.35% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `bc1b6c1519c5f623` |
| XS risk-adjusted momentum, 4h | B02 1h | 15,166.91% | 2.07 | 357.00 | -44.55% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: estabilidad por meses, drawdown y apalancamiento seguros. | `fb4fce0693649545` |
| XS 30-day momentum skip-1d, daily | B03 1h | 451.40% | 1.51 | 357.00 | -36.97% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: no depender de pocas operaciones, no ser el mejor de muchos intentos al azar, drawdown y apalancamiento seguros. | `93b1177b20d2d68e` |
| XS residual momentum (BTC-beta removed) | B04 1h | 596.03% | 1.59 | 344.00 | -36.54% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: no depender de pocas operaciones, drawdown y apalancamiento seguros. | `6952536218b3431a` |
| XS proximity to 90-day high | B05 1h | -13.45% | 1.09 | 350.00 | -76.48% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `169f2cec881b1b9a` |
| BAB-style low-beta minus high-beta (beta-neutral) | B06 1h | 4,182.60% | 2.31 | 348.00 | -37.27% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: alfa frente al mercado (buy & hold), drawdown y apalancamiento seguros. | `af6250ee8148c14a` |
| XS lottery (MAX) effect | B07 1h | -92.63% | 0.73 | 358.00 | -94.31% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `ad9512bf82e8f566` |
| XS funding carry gated by momentum | B08 1h | 1,757.67% | 1.53 | 348.00 | -67.34% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: estabilidad por meses, no depender de pocas operaciones, no ser el mejor de muchos intentos al azar, drawdown y apalancamiento seguros. | `250cbc13c3957609` |
| Volume-conditioned short-term reversal | B09 1h | -99.02% | 0.52 | 361.00 | -99.22% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `7507cbfb66a3256c` |
| TSMOM daily, vol-targeted (40% per asset) | B10 1h | 152.76% | 1.30 | 360.00 | -38.12% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar, drawdown y apalancamiento seguros. | `0b21168703fd3511` |
| TSMOM 168h vol-targeted, BTC/ETH/SOL | B11 1h | 302.03% | 1.35 | 372.00 | -32.63% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: estabilidad por meses, no depender de pocas operaciones, no ser el mejor de muchos intentos al azar, drawdown y apalancamiento seguros. | `5db78ddc0afa9355` |
| ATR-expansion Donchian-96, rank-gated | C01 1h | -25.91% | 0.89 | 4,462.00 | -48.30% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `0589b10ebcdefea3` |
| RV-regime cross + Donchian-30, 1h | C02 1h | -9.94% | 0.99 | 1,151.00 | -32.51% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `327787e032fe6e11` |
| RV-regime cross + Donchian-20, 4h | C03 1h | 71.08% | 1.24 | 642.00 | -7.95% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, estabilidad por meses, no depender de pocas operaciones, no ser el mejor de muchos intentos al azar. | `713b2902771261e5` |
| TTM squeeze release, 1h | C04 1h | 199.45% | 1.08 | 4,751.00 | -34.93% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `d06a14dfbb27ff5a` |
| BB-width decile squeeze, 4h | C05 1h | 57.15% | 1.13 | 1,624.00 | -19.40% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `1c4c2f0f72a24742` |
| Squeeze rank-breakout with EMA exit, 1h | C06 1h | 12.14% | 1.01 | 6,060.00 | -70.59% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `52ac6ce9a5ddbe73` |
| Compression box inside prior range, 1h | C07 1h | -69.91% | 0.90 | 7,071.00 | -74.13% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `ab3888c1ad7fb159` |
| ATR compression -> expansion bar, 1h | C08 1h | -59.61% | 0.97 | 3,404.00 | -72.19% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `e06260eb585f336d` |
| Compression box, 4h | C09 1h | -4.63% | 0.91 | 1,997.00 | -27.21% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `27f71a7e7913d0fb` |
| Vol-managed BTC beta with 200-day filter | C10 1h | 225.93% | 1.44 | 233.00 | -34.33% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: consistencia fuera de muestra, no depender de pocas operaciones, alfa frente al mercado (buy & hold), drawdown y apalancamiento seguros. | `2e8fbd5b3fa6a73b` |
| Vol-managed majors basket | C11 1h | 414.12% | 1.70 | 278.00 | -23.97% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: estabilidad por meses, alfa frente al mercado (buy & hold), drawdown y apalancamiento seguros. | `76abf8c69046e0ab` |
| Range-expansion bar with 10-bar break | C12 1h | -81.11% | 0.87 | 10,220.00 | -85.81% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `87c85f779aa4f408` |
| XS vol-expansion (vol-trend) factor | C13 1h | -40.10% | 1.02 | 357.00 | -69.08% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `c5db02283ad82992` |
| Daily macro squeeze release | C14 1h | 10.27% | 1.07 | 158.00 | -21.04% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `e72eccdfaac04f05` |
| CHoCH retest with ATR-percentile band, 1h pooled | D01 1h | -59.95% | 0.95 | 3,347.00 | -64.13% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `364885bb898c9216` |
| CHoCH retest, 4h pooled | D02 1h | 8.16% | 0.96 | 879.00 | -25.71% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `1401ff1d7bc3649e` |
| CHoCH retest with volume and ER bounds | D03 1h | -15.37% | 0.92 | 1,642.00 | -38.96% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `cc1d0959a3817d4e` |
| Bullish CHoCH retest, long-only, BTC bull regime | D04 1h | -74.14% | 0.94 | 2,231.00 | -74.42% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `b5137334061371a1` |
| Break of structure continuation (BOS), 1h | D05 1h | -46.35% | 0.89 | 3,683.00 | -60.38% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `98d5b2e4fb6efb06` |
| Fib pullback inside last leg (38-62%), 1h | D06 1h | -80.79% | 0.85 | 7,296.00 | -81.58% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `46207fd8f469cdb4` |
| MTF-aligned BOS (1h trigger, 4h slope, 1d BTC) | D07 1h | -31.15% | 0.96 | 2,447.00 | -45.91% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `56c4b3abeb9f46b6` |
| Sweep + FVG retrace, HTF-level, 1h | D08 1h | -31.22% | 1.05 | 1,411.00 | -54.76% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `ae89897e9b8a4bec` |
| Sweep + FVG retrace, 15m (cost-gate test) | D09 1h | -61.37% | 0.79 | 1,637.00 | -62.83% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `124bd0759e3e96ee` |
| FVG retrace, 4h with 1d trend | D10 1h | -18.71% | 0.97 | 2,537.00 | -43.48% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `abc5605f9367ad15` |
| Order-block retest, 1h | D11 1h | -55.86% | 0.95 | 2,083.00 | -66.93% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `25a2771dd6a468df` |
| Order-block retest, 4h | D12 1h | 18.27% | 1.09 | 1,039.00 | -29.10% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `2bdb9e90e42a0d2c` |
| Displacement + midpoint hold + consolidation break, 1h | D13 1h | 102.65% | 1.07 | 3,297.00 | -27.19% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `1fa56e1a7499bd51` |
| Displacement + midpoint hold, 4h | D14 1h | 39.73% | 1.05 | 1,616.00 | -31.08% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `dc11bfd13549a1b9` |
| BOS continuation 4h, BTC-regime aligned | D15 1h | 31.66% | 1.27 | 777.00 | -9.36% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: muestra suficiente, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `8ef65ce2a6394035` |
| CHoCH retest, daily majors | D16 1h | -1.53% | 0.98 | 228.00 | -17.14% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `8e878aecc13cf938` |
| Order-block retest, funding-gated | D17 1h | -23.83% | 1.06 | 906.00 | -39.44% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `acdc5d8071de3a80` |
| Displacement hold, long-only in BTC bull regime | D18 1h | 52.32% | 1.27 | 1,475.00 | -23.40% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: muestra suficiente, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar, drawdown y apalancamiento seguros. | `9a3f464854107ca4` |
| Two-touch range sweep, 1h | E01 1h | -70.70% | 0.92 | 2,605.00 | -74.37% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `badfaf36cf7377ba` |
| Failed breakout reversal, 1h | E02 1h | -99.89% | 0.90 | 17,685.00 | -99.92% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `2685ac8ba7ce80e9` |
| Zone rejection (two close pivots + wick), 1h | E03 1h | -98.83% | 0.85 | 6,109.00 | -99.05% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `77f1e72c6662c51b` |
| Prior-day high/low sweep in the London/US window | E04 1h | -99.73% | 0.84 | 9,743.00 | -99.76% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `665d104c9881a42a` |
| Wick sweep, 4h | E05 1h | -45.49% | 0.86 | 1,548.00 | -50.07% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `4b599e88af486083` |
| Failed breakout reversal, 4h majors | E06 1h | -19.82% | 1.06 | 2,077.00 | -39.23% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `87d74891c75e1049` |
| Wick sweep confirmed by taker flow | E07 1h | -10.57% | 0.86 | 198.00 | -13.54% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `91b03a8fd2b6c970` |
| VWAP z-fade in low-efficiency regimes, 1h | F01 1h | -7.20% | 0.94 | 443.00 | -10.10% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `049239993f564df1` |
| EMA50 z-fade, 4h | F02 1h | -41.03% | 0.86 | 1,315.00 | -43.49% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `851f20b35b739ad5` |
| VWAP z-fade, funding-aware | F03 1h | -6.18% | 0.72 | 208.00 | -7.84% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `ba6ccd7e33329894` |
| RSI-2 / EMA200 snap-back, daily | F04 1h | -10.67% | 1.09 | 740.00 | -18.30% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `7d0ce28b0bc12a71` |
| RSI-3 snap-back, 4h | F05 1h | -27.86% | 0.95 | 3,175.00 | -35.98% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `bc75b7ba48302ddb` |
| RSI-14 30/70 in range regimes, 1h | F06 1h | 2.79% | 1.35 | 63.00 | -2.96% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `16bfcf520854cf91` |
| Streak exhaustion fade, 1h | F07 1h | -99.54% | 0.79 | 6,234.00 | -99.57% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `3ab66ae30182c1b5` |
| Streak exhaustion fade, 4h | F08 1h | -94.41% | 0.80 | 3,993.00 | -95.19% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `059a830ea2ba831a` |
| Pairs spread (6 pairs), 1h | F09 1h | -82.65% | 0.60 | 333.00 | -83.36% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `6d8303b6f08d58da` |
| Pairs spread (6 pairs), 4h | F10 1h | -73.31% | 0.69 | 286.00 | -77.40% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `1a470db10febc1c4` |
| Range-midpoint fade at ER<0.25, 1h | F11 1h | -22.51% | 1.08 | 2,014.00 | -43.08% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `8f7fe54aa5e7c87e` |
| EMA20 z-fade with rejection, 1h | F12 1h | -50.02% | 0.85 | 2,058.00 | -53.48% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `6e8b716a46fc49c7` |
| Streak exhaustion fade, daily | F13 1h | -22.13% | 0.85 | 515.00 | -36.15% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `d701ae4a3444c812` |
| Pairs spread (6 pairs), daily | F14 1h | -53.72% | 0.70 | 238.00 | -63.09% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `bfb4bcc834e909cb` |
| Capitulation fade (volume climax), 1h | F15 1h | -4.64% | 1.12 | 337.00 | -8.42% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `2a67556a302524d5` |
| Funding-extreme fade with rollover, 1h | G01 1h | 1.58% | 1.27 | 607.00 | -8.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: muestra suficiente, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `96b1c8a9370806df` |
| Funding-extreme fade, 4h | G02 1h | -13.53% | 0.53 | 163.00 | -13.64% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `e9619030fbbc495d` |
| Taker-flow drift bands, 1h | G03 1h | 4.90% | 0.98 | 2,073.00 | -50.54% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `495a8361b6af7c2a` |
| Donchian-48 with taker-flow confirmation | G04 1h | -9.00% | 0.94 | 1,395.00 | -34.80% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `11f0198e5ab4eca2` |
| Price/CVD divergence, 1h | G05 1h | -89.51% | 0.82 | 2,607.00 | -89.51% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `2ae2f4492250de01` |
| Price/CVD divergence, 4h | G06 1h | -91.35% | 0.81 | 2,865.00 | -92.17% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `3812853cdde75643` |
| BTC->alt lead-lag, 1h | G08 1h | -55.77% | 0.87 | 8,805.00 | -65.40% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `6f7181562b38de94` |
| BTC->alt lead-lag, 4h | G09 1h | 17.00% | 0.99 | 2,478.00 | -20.62% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `8feab261601c3c7f` |
| XS taker-flow rank, 4h | G10 1h | 110.26% | 1.24 | 358.00 | -48.68% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `778a61eb811007f9` |
| XS volume-surprise (attention) rank, daily | G11 1h | 51.50% | 1.19 | 358.00 | -63.33% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar, drawdown y apalancamiento seguros. | `a688f22b7bed8160` |
| Taker-flow drift, 4h | G12 1h | 69.28% | 1.27 | 1,355.00 | -10.22% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: no depender de pocas operaciones. | `c1039466beb24de8` |
| Weekend move fade (Sun 22:00 UTC) | H01 1h | -38.26% | 0.68 | 432.00 | -45.49% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `ab057b7b4aa2c0e9` |
| Sunday-night reversal, long-only | H02 1h | -7.99% | 0.85 | 262.00 | -25.10% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), muestra suficiente, consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold). | `523445dfafde9ace` |
| US cash-open impulse follow | H03 1h | -80.89% | 0.82 | 10,178.00 | -88.84% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `120a24ba26792967` |
| Turn-of-month long bias | H04 1h | 0.99% | 1.20 | 525.00 | -44.96% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `f5da71775a22cb5b` |
| UTC-daily-open drift follow | H05 1h | -58.80% | 0.93 | 6,427.00 | -64.81% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: significancia estadística (bootstrap), consistencia fuera de muestra, estabilidad por meses, no depender de pocas operaciones, alfa frente al mercado (buy & hold), no ser el mejor de muchos intentos al azar. | `210629270d2d515b` |

## Familia: trend_ema_crossover

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| ema921 | SOLUSDT 1h | 62.47% | 1.05 | 2,376.00 | -25.59% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.05 (objetivo >1.2). | `92673dd0f4212d57` |
| ema921 | ZECUSDT 1h | 33.06% | 1.26 | 393.00 | -7.28% | Rechazada: ninguna de sus celdas pasó todos los controles. | `d620f41a9ece082a` |
| ema921 | LABUSDT 1h | 28.44% | 1.27 | 345.00 | -14.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0fdc5964fede7b90` |
| ema921 | AKEUSDT 1h | 22.40% | 1.16 | 425.00 | -9.52% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.16 (objetivo >1.2). | `703f43e89a7a0be7` |
| ema921 | SIRENUSDT 1h | 20.27% | 1.15 | 417.00 | -14.95% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.15 (objetivo >1.2). | `d938efb4402efe22` |
| ema921 | NVDAUSDT 1h | 7.36% | 1.15 | 134.00 | -13.89% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.15 (objetivo >1.2). | `5e3f98cc35604871` |
| ema921 | SUIUSDT 1d | 4.38% | 2.40 | 12.00 | -2.61% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 12 operaciones. | `a8a31a4ce31e225a` |
| ema921 | HYPEUSDT 1h | 2.58% | 1.02 | 555.00 | -22.73% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.02 (objetivo >1.2). | `d8f164c4e72c1e24` |
| ema921 | BTCUSDT 1d | 1.78% | 1.78 | 10.00 | -1.54% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 10 operaciones. | `d056f6a53bcba1f5` |
| ema921 | SOLUSDT 1d | 0.33% | 1.13 | 10.00 | -2.18% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.13 (objetivo >1.2), solo 10 operaciones. | `da457e2254f0ae5e` |
| ema921 | JUPUSDT 1d | -1.08% | 0.43 | 10.00 | -1.71% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.43 (objetivo >1.2), solo 10 operaciones. | `2e6cdd29c49a40f9` |
| ema921 | HYPEUSDT 1d | -1.21% | 0.76 | 15.00 | -4.55% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.76 (objetivo >1.2), solo 15 operaciones. | `8597368be2bd48bc` |
| ema921 | XPLUSDT 1h | -1.59% | 0.99 | 432.00 | -10.69% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.99 (objetivo >1.2). | `f3a864d3d0772360` |
| ema921 | PUMPUSDT 1h | -1.86% | 0.98 | 427.00 | -15.24% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.98 (objetivo >1.2). | `ed7c7aaaee3063c4` |
| ema921 | ARBUSDT 1d | -1.88% | 0.48 | 10.00 | -3.66% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.48 (objetivo >1.2), solo 10 operaciones. | `568594626978297f` |
| ema921 | BEATUSDT 1h | -2.67% | 0.97 | 337.00 | -16.10% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.97 (objetivo >1.2). | `957dd790def2547f` |
| ema921 | RIVERUSDT 1h | -2.82% | 0.97 | 380.00 | -13.01% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.97 (objetivo >1.2). | `7f09e2a4d2d31731` |
| ema921 | XRPUSDT 1d | -3.02% | 0.33 | 14.00 | -3.70% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.33 (objetivo >1.2), solo 14 operaciones. | `df2da63773fd4cab` |
| ema921 | WLDUSDT 1h | -3.72% | 0.97 | 415.00 | -15.93% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.97 (objetivo >1.2). | `edc4028f677cc7a5` |
| ema921 | TUTUSDT 1h | -6.07% | 0.95 | 466.00 | -26.24% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.95 (objetivo >1.2). | `5d559a1f99a2edd7` |
| ema921 | NEARUSDT 1h | -6.99% | 0.99 | 2,388.00 | -43.13% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.99 (objetivo >1.2). | `fda8a5fbb6ace66b` |
| ema921 | BANKUSDT 1h | -9.39% | 0.92 | 417.00 | -19.96% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.92 (objetivo >1.2). | `debb3a0345d00e5f` |
| ema921 | RAVEUSDT 1h | -10.07% | 0.90 | 326.00 | -16.55% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.90 (objetivo >1.2). | `2de94f25bcfe657c` |
| ema921 | JUPUSDT 1h | -11.90% | 0.95 | 760.00 | -24.60% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.95 (objetivo >1.2). | `28b98ee7f4506976` |
| ema921 | SPCXUSDT 1h | -13.77% | 0.74 | 149.00 | -19.13% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.74 (objetivo >1.2). | `50f2ceec710bc42e` |
| ema921 | 1000PEPEUSDT 1h | -18.11% | 0.62 | 151.00 | -19.69% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.62 (objetivo >1.2). | `62fc20a4a1f349fd` |
| ema921 | CYSUSDT 1h | -18.56% | 0.79 | 321.00 | -29.92% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.78 (objetivo >1.2). | `787fed7882ce463c` |
| ema921 | TAOUSDT 1h | -18.76% | 0.86 | 459.00 | -27.28% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.86 (objetivo >1.2). | `045acad62d05ae25` |
| ema921 | COAIUSDT 1h | -20.55% | 0.83 | 450.00 | -31.81% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.83 (objetivo >1.2). | `8934c93625fa9780` |
| ema921 | ENAUSDT 1h | -25.84% | 0.80 | 440.00 | -28.59% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.80 (objetivo >1.2). | `5b2cf0c299c2e9e2` |
| ema921 | AVAXUSDT 1h | -27.04% | 0.96 | 2,391.00 | -36.98% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.96 (objetivo >1.2). | `24b242051b5957a7` |
| ema921 | UNIUSDT 1h | -28.02% | 0.79 | 471.00 | -29.41% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.79 (objetivo >1.2). | `e821c8c2332662e3` |
| ema921 | PIPPINUSDT 1h | -28.40% | 0.80 | 486.00 | -31.20% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.80 (objetivo >1.2). | `9f6ca83515f5481f` |
| ema921 | ADAUSDT 1h | -28.85% | 0.96 | 2,683.00 | -48.01% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.97 (objetivo >1.2). | `7cbee52726126fab` |
| ema921 | ASTERUSDT 1h | -30.23% | 0.75 | 443.00 | -37.89% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.75 (objetivo >1.2). | `a8637bec7f091819` |
| ema921 | BEATUSDT 15m | -33.18% | 0.91 | 1,439.00 | -42.54% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.91 (objetivo >1.2). | `a7a4ff52f3eb6631` |
| ema921 | RAVEUSDT 15m | -33.33% | 0.92 | 1,266.00 | -49.75% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.92 (objetivo >1.2). | `baaacf9639ef37fd` |
| ema921 | SPXUSDT 1h | -36.84% | 0.81 | 736.00 | -44.71% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.81 (objetivo >1.2). | `5cd6fb59724ab581` |
| ema921 | ARBUSDT 1h | -38.36% | 0.84 | 820.00 | -42.71% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.84 (objetivo >1.2). | `c5fd2fe692693968` |
| ema921 | LABUSDT 15m | -39.02% | 0.90 | 1,566.00 | -42.80% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.90 (objetivo >1.2). | `2ce76842682d6121` |
| ema921 | SUIUSDT 1h | -39.99% | 0.88 | 1,430.00 | -47.33% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.88 (objetivo >1.2). | `d63e923238e37fa3` |
| ema921 | LINKUSDT 1h | -46.59% | 0.93 | 2,613.00 | -56.51% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.93 (objetivo >1.2). | `e27446c19ccc2a97` |
| ema921 | CYSUSDT 15m | -47.11% | 0.87 | 1,336.00 | -54.32% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.87 (objetivo >1.2). | `48456cf42441ea3b` |
| ema921 | RIVERUSDT 15m | -49.78% | 0.88 | 1,552.00 | -62.11% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.88 (objetivo >1.2). | `1ea79d4e0299dfde` |
| ema921 | ZECUSDT 15m | -50.77% | 0.89 | 1,748.00 | -60.90% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.89 (objetivo >1.2). | `c80d6a7e61d8edfa` |
| ema921 | 1000PEPEUSDT 15m | -56.06% | 0.61 | 625.00 | -57.20% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.61 (objetivo >1.2). | `f72e4a01cb0e5c36` |
| ema921 | AKEUSDT 15m | -66.46% | 0.82 | 1,670.00 | -68.83% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.82 (objetivo >1.2). | `db5df30052668135` |
| ema921 | XPLUSDT 15m | -66.84% | 0.83 | 1,799.00 | -69.18% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.83 (objetivo >1.2). | `93f405a49b06a15e` |
| ema921 | WLDUSDT 15m | -68.97% | 0.82 | 1,765.00 | -72.89% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.82 (objetivo >1.2). | `19b7153f1747af8b` |
| ema921 | XRPUSDT 1h | -70.45% | 0.87 | 2,773.00 | -72.59% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.87 (objetivo >1.2). | `b1f26549049a3e42` |
| ema921 | DOGEUSDT 1h | -70.86% | 0.84 | 2,530.00 | -73.78% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.84 (objetivo >1.2). | `114955485dc85c43` |
| ema921 | BNBUSDT 1h | -72.73% | 0.89 | 2,750.00 | -77.02% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.89 (objetivo >1.2). | `fcb6d90b325bc19c` |
| ema921 | PIPPINUSDT 15m | -73.15% | 0.79 | 1,834.00 | -74.19% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.79 (objetivo >1.2). | `3c1a91e90b53d4df` |
| ema921 | PUMPUSDT 15m | -73.16% | 0.81 | 1,806.00 | -75.47% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.81 (objetivo >1.2). | `d1f3698c3c22f018` |
| ema921 | NVDAUSDT 15m | -75.52% | 0.47 | 580.00 | -76.86% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.47 (objetivo >1.2). | `038d536e63fd7345` |
| ema921 | TAOUSDT 15m | -75.65% | 0.79 | 1,855.00 | -76.01% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.79 (objetivo >1.2). | `8aecfc074930dd64` |
| ema921 | ETHUSDT 1h | -76.34% | 0.86 | 2,782.00 | -78.11% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.86 (objetivo >1.2). | `364d8f4e136b9768` |
| ema921 | SPCXUSDT 15m | -76.55% | 0.49 | 647.00 | -78.11% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.49 (objetivo >1.2). | `d951ff1f11b14448` |
| ema921 | UNIUSDT 15m | -77.09% | 0.80 | 1,842.00 | -78.08% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.80 (objetivo >1.2). | `8220ed5a138a1046` |
| ema921 | BANKUSDT 15m | -78.27% | 0.80 | 1,857.00 | -80.57% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.80 (objetivo >1.2). | `944d391b2c251be0` |
| ema921 | BTCUSDT 1h | -78.42% | 0.89 | 2,812.00 | -86.20% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.89 (objetivo >1.2). | `61da2863c36f44da` |
| ema921 | TUTUSDT 15m | -80.78% | 0.72 | 1,819.00 | -81.55% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.72 (objetivo >1.2). | `9fa80150d55e1235` |
| ema921 | NEARUSDT 15m | -83.94% | 0.76 | 1,833.00 | -85.39% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.76 (objetivo >1.2). | `d9ac6e6c9c846596` |
| ema921 | SIRENUSDT 15m | -85.46% | 0.71 | 1,893.00 | -87.05% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.71 (objetivo >1.2). | `57fffa3693f80ff0` |
| ema921 | COAIUSDT 15m | -85.85% | 0.73 | 1,773.00 | -86.55% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.73 (objetivo >1.2). | `5fc4ea98d21c911c` |
| ema921 | DOGEUSDT 15m | -86.85% | 0.74 | 1,777.00 | -88.31% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.74 (objetivo >1.2). | `bf81d6695295ee5f` |
| ema921 | AVAXUSDT 15m | -86.90% | 0.70 | 1,815.00 | -87.50% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.70 (objetivo >1.2). | `c64f79068659b9eb` |
| ema921 | ENAUSDT 15m | -87.72% | 0.70 | 1,813.00 | -88.25% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.70 (objetivo >1.2). | `49a9bb2523da7bf8` |
| ema921 | ADAUSDT 15m | -88.18% | 0.69 | 1,772.00 | -89.16% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.69 (objetivo >1.2). | `554f60e8b075c3f6` |
| ema921 | ARBUSDT 15m | -88.30% | 0.83 | 3,160.00 | -90.42% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.83 (objetivo >1.2). | `da0c387b3e8aaf3e` |
| ema921 | HYPEUSDT 15m | -90.87% | 0.75 | 2,423.00 | -91.27% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.75 (objetivo >1.2). | `d24de547e99c92cb` |
| ema921 | ASTERUSDT 15m | -93.59% | 0.72 | 1,804.00 | -94.43% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.72 (objetivo >1.2). | `e8d8a9c180d17f0f` |
| ema921 | JUPUSDT 15m | -93.95% | 0.79 | 3,423.00 | -94.55% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.79 (objetivo >1.2). | `6411822f01aa9023` |
| ema921 | BNBUSDT 15m | -96.33% | 0.59 | 1,794.00 | -96.39% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.59 (objetivo >1.2). | `54b9700825f630a4` |
| ema921 | SPCXUSDT 5m | -98.09% | 0.56 | 1,708.00 | -98.13% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.56 (objetivo >1.2). | `07054c31ab45418c` |
| ema921 | SUIUSDT 15m | -99.00% | 0.79 | 5,795.00 | -99.12% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.79 (objetivo >1.2). | `da34c25b87197226` |
| ema921 | SOLUSDT 15m | -99.71% | 0.95 | 9,905.00 | -99.90% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.95 (objetivo >1.2). | `abc036cc36e2849c` |
| ema921 | NVDAUSDT 5m | -99.76% | 0.36 | 1,649.00 | -99.77% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.36 (objetivo >1.2). | `457797799495720c` |
| ema921 | HYPEUSDT 5m | -99.99% | 0.68 | 7,067.00 | -99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.67 (objetivo >1.2). | `3f9053506bcf41fc` |
| ema921 | ARBUSDT 5m | -100.00% | 0.75 | 9,800.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.75 (objetivo >1.2). | `936be43e12f25203` |
| ema921 | ETHUSDT 15m | -100.00% | 0.74 | 11,442.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.74 (objetivo >1.2). | `841d1221a1ffa2da` |
| ema921 | XRPUSDT 15m | -100.00% | 0.71 | 11,731.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.71 (objetivo >1.2). | `5f0167b975200f58` |
| ema921 | JUPUSDT 5m | -100.00% | 0.64 | 10,456.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.64 (objetivo >1.2). | `3271a038629bcbde` |
| ema921 | SPXUSDT 1m | -100.00% | 0.40 | 6,678.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.40 (objetivo >1.2). | `67d8a9a9cd843510` |
| ema921 | XRPUSDT 5m | -100.00% | 0.55 | 10,055.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.55 (objetivo >1.2). | `66e4530c48e7cbfa` |
| ema921 | BTCUSDT 15m | -100.00% | 0.58 | 12,094.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `751142bbca14b719` |
| ema921 | SUIUSDT 5m | -100.00% | 0.62 | 17,738.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.62 (objetivo >1.2). | `f229e38172af126a` |
| ema921 | SUIUSDT 1m | -100.00% | 0.50 | 83,549.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `074681259ad52e96` |
| ema921 | ETHUSDT 1m | -100.00% | 0.13 | 83,475.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.13 (objetivo >1.2). | `1e231a62c3ecc4d9` |
| ema921 | BTCUSDT 1m | -100.00% | 0.18 | 72,606.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.18 (objetivo >1.2). | `8cd6ca5328988edd` |
| ema921 | XRPUSDT 1m | -100.00% | 0.33 | 87,686.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.33 (objetivo >1.2). | `905d15d469657ad8` |
| ema921 | HYPEUSDT 1m | -100.00% | 0.50 | 32,404.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `955401ac81ce2851` |
| ema921 | ETHUSDT 5m | -100.00% | 0.50 | 35,549.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `a4ccb127357511e9` |
| ema921 | SOLUSDT 5m | -100.00% | 0.91 | 30,627.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.91 (objetivo >1.2). | `bca8d364dc1b0f9f` |
| ema921 | SOLUSDT 1m | -100.00% | 0.46 | 92,126.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.46 (objetivo >1.2). | `c5bf4c8cd53fd2a0` |
| ema921 | JUPUSDT 1m | -100.00% | 0.49 | 49,268.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.49 (objetivo >1.2). | `dd6d4f82228c96cb` |
| ema921 | BTCUSDT 5m | -100.00% | 0.34 | 36,098.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.34 (objetivo >1.2). | `f3fbdd30c6bde749` |

## Familia: p100screen

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| id=1 | SOLUSDT 1h | -9.76% | 0.88 | 123.00 | -25.54% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.88 (objetivo >1.2). | `3cc228209a901bfb` |
| id=10 | HYPEUSDT 15m | -6.49% | 0.90 | 213.00 | -12.58% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.90 (objetivo >1.2). | `07360ec7efda6377` |
| id=11 | SUIUSDT 1h | -2.77% | 0.90 | 79.00 | -9.02% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.90 (objetivo >1.2). | `ac308664a6ce72ae` |
| id=12 | JUPUSDT 15m | -27.27% | 0.55 | 99.00 | -27.81% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.55 (objetivo >1.2). | `758edbd80068342b` |
| id=13 | BTCUSDT 5m | -97.58% | 0.52 | 664.00 | -97.66% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.52 (objetivo >1.2). | `a91497cd1a9619ce` |
| id=14 | ETHUSDT 1h | -17.63% | 0.72 | 106.00 | -22.50% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.72 (objetivo >1.2). | `f0616e29a9cec7f4` |
| id=15 | SOLUSDT 15m | -91.74% | 0.72 | 1,143.00 | -92.28% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.72 (objetivo >1.2). | `939072b175a4e69b` |
| id=16 | HYPEUSDT 5m | -57.43% | 0.89 | 759.00 | -69.65% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2). | `1aec8d2f9648b8b5` |
| id=17 | SUIUSDT 5m | -88.06% | 0.61 | 561.00 | -89.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.61 (objetivo >1.2). | `e0a4ec926a73a1d2` |
| id=18 | JUPUSDT 5m | -99.98% | 0.59 | 2,143.00 | -99.98% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.60 (objetivo >1.2). | `ceefff19696975b9` |
| id=19 | BTCUSDT 15m | -100.00% | 0.21 | 9,478.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.21 (objetivo >1.2). | `10ef0d4c954012ff` |
| id=2 | BTCUSDT 15m | -91.89% | 0.62 | 814.00 | -92.21% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.62 (objetivo >1.2). | `9a40ec2494739476` |
| id=20 | ETHUSDT 5m | -99.87% | 0.60 | 1,677.00 | -99.88% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.60 (objetivo >1.2). | `8e92f0dd46b332f2` |
| id=21 | SOLUSDT 1h | -0.34% | 0.99 | 27.00 | -7.31% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.99 (objetivo >1.2), solo 27 operaciones. | `d11e79a2cdd2c7e2` |
| id=22 | HYPEUSDT 1h | 3.41% | 1.37 | 28.00 | -2.71% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 28 operaciones. | `d3a2405f5205ff5c` |
| id=23 | SUIUSDT 15m | 247.69% | 6.36 | 69.00 | -83.47% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `cdf4e9f92a88d7a9` |
| id=24 | JUPUSDT 1h | -10.00% | 0.88 | 174.00 | -15.38% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.88 (objetivo >1.2). | `5624786013632f4c` |
| id=25 | BTCUSDT 1h | -31.11% | 0.59 | 208.00 | -31.98% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.59 (objetivo >1.2). | `ecac97f17347958f` |
| id=26 | ETHUSDT 1h | 319.09% | 1.26 | 942.00 | -29.81% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `1ac7e39f8d9adde6` |
| id=27 | SOLUSDT 15m | -100.00% | 0.16 | 2,220.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.16 (objetivo >1.2). | `867e639a1322ed51` |
| id=28 | BTCUSDT 1h | 73.28% | 1.34 | 366.00 | -22.59% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `5ff1cd1d65891dfd` |
| id=29 | HYPEUSDT 15m | 53.91% | 2.90 | 36.00 | -35.31% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `fc9d430e717879c5` |
| id=3 | ETHUSDT 5m | -100.00% | 0.29 | 2,548.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.29 (objetivo >1.2). | `1a6c9b56b97e42fb` |
| id=30 | SUIUSDT 1h | -5.87% | 0.90 | 108.00 | -18.79% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.90 (objetivo >1.2). | `2b2c0a5873cd4795` |
| id=31 | JUPUSDT 15m | -42.59% | 0.23 | 59.00 | -69.54% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.23 (objetivo >1.2). | `4707dfb2b01b960f` |
| id=32 | ETHUSDT 5m | -100.00% | 0.46 | 5,163.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.46 (objetivo >1.2). | `e01474bdd0a1be6c` |
| id=33 | BTCUSDT 15m | -96.36% | 0.55 | 1,211.00 | -96.43% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.55 (objetivo >1.2). | `4ea8cdf12b687bf0` |
| id=34 | SOLUSDT 1h | 118.68% | 1.08 | 1,561.00 | -36.80% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.08 (objetivo >1.2). | `75a0f540815c83a9` |
| id=35 | HYPEUSDT 1h | 10.51% | 2.18 | 13.00 | -9.50% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 13 operaciones. | `950fb36afb86612c` |
| id=36 | SUIUSDT 5m | -97.56% | 0.69 | 2,295.00 | -97.80% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.69 (objetivo >1.2). | `77fcd240f332eb8e` |
| id=37 | JUPUSDT 1h | -27.07% | 0.91 | 805.00 | -35.49% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `ef2c3da68f47ee5f` |
| id=38 | BTCUSDT 5m | -100.00% | 0.26 | 1,951.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.26 (objetivo >1.2). | `1a69191bebd1ec8d` |
| id=39 | ETHUSDT 15m | -91.49% | 0.64 | 1,019.00 | -92.27% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.64 (objetivo >1.2). | `7c1395dad24f3fd1` |
| id=4 | HYPEUSDT 1h | -1.12% | 0.99 | 127.00 | -8.86% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.99 (objetivo >1.2). | `81452f6f11963744` |
| id=40 | SOLUSDT 5m | -100.00% | 0.65 | 5,739.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.65 (objetivo >1.2). | `aa8ae6e0dd6d7c60` |
| id=41 | HYPEUSDT 5m | 47.56% | 2.02 | 63.00 | -52.14% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `f345468589eeeddf` |
| id=42 | SUIUSDT 15m | -99.65% | 0.48 | 3,335.00 | -99.65% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.48 (objetivo >1.2). | `91b2a31d0556b537` |
| id=43 | JUPUSDT 5m | -100.00% | 0.27 | 3,005.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.27 (objetivo >1.2). | `399d0f16683d5274` |
| id=44 | BTCUSDT 1h | 253.78% | 2.29 | 136.00 | -16.56% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `fb21e28ee052a60d` |
| id=45 | ETHUSDT 1h | 264.49% | 1.27 | 622.00 | -40.93% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `46a49c2b9d936fdb` |
| id=46 | SOLUSDT 15m | -9.40% | 0.00 | 10.00 | -9.40% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 10 operaciones. | `cb10462d025e7f33` |
| id=47 | BTCUSDT 5m | -99.98% | 0.60 | 1,627.00 | -99.98% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.60 (objetivo >1.2). | `4fef58ba9498015d` |
| id=48 | HYPEUSDT 15m | -86.74% | 0.74 | 1,661.00 | -88.92% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.74 (objetivo >1.2). | `b1a0d4255a2200b9` |
| id=49 | SUIUSDT 1h | -13.70% | 0.00 | 14.00 | -14.47% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 14 operaciones. | `d675459012989a35` |
| id=5 | SUIUSDT 15m | -91.55% | 0.73 | 1,297.00 | -92.32% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.73 (objetivo >1.2). | `4bf8b432025a19e6` |
| id=50 | JUPUSDT 15m | -100.00% | 0.47 | 7,260.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.47 (objetivo >1.2). | `c9311d8dd7d4c485` |
| id=51 | ETHUSDT 5m | -99.99% | 0.47 | 2,022.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.47 (objetivo >1.2). | `bc87de7b4c9c8cf3` |
| id=52 | BTCUSDT 15m | 393.33% | 1.13 | 877.00 | -58.62% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.13 (objetivo >1.2). | `3535d48e6aa464e6` |
| id=53 | SOLUSDT 5m | -96.30% | 0.54 | 711.00 | -96.35% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.54 (objetivo >1.2). | `a53e5fd8df72a13d` |
| id=54 | HYPEUSDT 5m | -39.37% | 0.33 | 83.00 | -61.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.33 (objetivo >1.2). | `8527f419b9093c12` |
| id=55 | SUIUSDT 15m | -23.26% | 0.94 | 503.00 | -59.77% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.94 (objetivo >1.2). | `b56aedda8198c0db` |
| id=56 | JUPUSDT 1h | 1.02% | 1.04 | 19.00 | -19.87% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.04 (objetivo >1.2), solo 19 operaciones. | `dbf07043fcf53bb7` |
| id=57 | ETHUSDT 15m | 1,653.51% | 275.94 | 11.00 | -105.45% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 11 operaciones. | `122ab52094ab2798` |
| id=59 | SOLUSDT 1h | -18.75% | 0.31 | 30.00 | -27.14% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.31 (objetivo >1.2). | `9a549a354e01e216` |
| id=6 | JUPUSDT 1h | -14.81% | 0.82 | 249.00 | -17.95% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.82 (objetivo >1.2). | `373c436ae3ae4f99` |
| id=60 | HYPEUSDT 1h | 23.10% | 1.35 | 141.00 | -13.21% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `e3771ef33c43f477` |
| id=61 | SUIUSDT 5m | -89.37% | 0.40 | 354.00 | -89.52% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.40 (objetivo >1.2). | `d77ea050b996ff85` |
| id=62 | JUPUSDT 5m | -99.78% | 0.45 | 1,117.00 | -99.78% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.45 (objetivo >1.2). | `f0b5fcd711bc50c8` |
| id=63 | BTCUSDT 15m | 102.21% | 6.77 | 32.00 | -67.73% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `40f113d0ac541cd4` |
| id=64 | ETHUSDT 1h | 28.87% | 1.85 | 42.00 | -24.75% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `89e16b84484306d4` |
| id=65 | SOLUSDT 15m | -44.10% | 0.40 | 291.00 | -44.11% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.40 (objetivo >1.2). | `99e1801ffc9bbfeb` |
| id=66 | BTCUSDT 15m | -93.35% | 0.47 | 600.00 | -93.82% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.47 (objetivo >1.2). | `eae7e0b3126a7340` |
| id=67 | ETHUSDT 15m | -100.00% | 0.27 | 5,381.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.26 (objetivo >1.2). | `4b2b56b79eb912bf` |
| id=68 | SOLUSDT 1h | 55.03% | 1.32 | 263.00 | -24.81% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `92a8c3fc84a2efaa` |
| id=69 | HYPEUSDT 15m | -0.59% | 0.98 | 61.00 | -13.08% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.98 (objetivo >1.2). | `02a334d34caf0421` |
| id=7 | BTCUSDT 1h | -20.54% | 0.61 | 138.00 | -20.67% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.61 (objetivo >1.2). | `bfcd3b12a2403f3c` |
| id=70 | SUIUSDT 15m | -75.13% | 0.59 | 536.00 | -75.43% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.59 (objetivo >1.2). | `2a8b3f0c62224300` |
| id=71 | JUPUSDT 1h | 2.01% | 1.06 | 43.00 | -15.62% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.06 (objetivo >1.2). | `6c530d1bbca5d0a0` |
| id=72 | BTCUSDT 1h | 32.78% | 1.15 | 317.00 | -21.20% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.15 (objetivo >1.2). | `5cb9aff4d869d615` |
| id=73 | ETHUSDT 1h | 36.15% | 1.47 | 106.00 | -14.84% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `a33800aa4dae0f35` |
| id=74 | SOLUSDT 15m | -49.98% | 0.66 | 373.00 | -52.70% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.66 (objetivo >1.2). | `d96ba952a4682d88` |
| id=76 | SUIUSDT 5m | -1.43% | 0.89 | 23.00 | -5.95% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2), solo 23 operaciones. | `5d3d133372166af2` |
| id=78 | BTCUSDT 5m | -100.00% | 0.48 | 39,181.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.48 (objetivo >1.2). | `a13bd78a892a7c71` |
| id=79 | ETHUSDT 5m | -100.00% | 0.41 | 2,355.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.41 (objetivo >1.2). | `dca37a942efb0e3f` |
| id=8 | ETHUSDT 15m | -91.76% | 0.65 | 1,034.00 | -92.06% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.65 (objetivo >1.2). | `d626f511c0de527a` |
| id=80 | SOLUSDT 5m | -77.85% | 0.46 | 361.00 | -79.36% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.46 (objetivo >1.2). | `40839e8fb189420e` |
| id=81 | SOLUSDT 1h | 6,440.56% | 0.27 | 215.00 | -11.89% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.27 (objetivo >1.2). | `34c24f1a3799d8ba` |
| id=82 | BTCUSDT 1h | 2.41e+58% (valor degenerado: no citar) | 0.40 | 517.00 | -2.90e+09% (valor degenerado: no citar) | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.40 (objetivo >1.2). | `075a0832f8e4ba29` |
| id=83 | BASKET6 1h | 32.44% | 1.38 | 53.00 | -20.40% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `af7b2f27256a274c` |
| id=84 | BASKET6 1h | -59.56% | 0.77 | 463.00 | -62.53% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `4d6a6796cf29fa86` |
| id=85 | HYPEUSDT 1h | 401.15% | 2.92 | 383.00 | -9.36% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `4a449a7d405fbfce` |
| id=86 | SUIUSDT 1h | -0.52% | 0.76 | 145.00 | -0.86% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.75 (objetivo >1.2). | `138634ea347404f9` |
| id=87 | BASKET6 1h | -44.43% | 0.47 | 53.00 | -58.39% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.47 (objetivo >1.2). | `33fc545969e480bd` |
| id=88 | BTCUSDT 1h | -12.91% | 1.66 | 368.00 | -20.73% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `02381b748dee9ec8` |
| id=89 | ETHUSDT 15m | 1.48e+30% (valor degenerado: no citar) | 0.09 | 598.00 | -109,006.50% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.09 (objetivo >1.2). | `e08d9a41af3f4240` |
| id=9 | SOLUSDT 5m | -99.98% | 0.60 | 2,036.00 | -99.98% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.60 (objetivo >1.2). | `561f30aa6474f8f3` |
| id=90 | BASKET6 1h | 32.08% | 1.12 | 124.00 | -39.80% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.12 (objetivo >1.2). | `190fd660905bc971` |

## Familia: deepseek_ds1-ds5

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| ds1 | XRPUSDT 1h | 411.76% | 1.28 | 2,030.00 | -29.83% | Re-medida a costes de la casa; ver el número delante. | `11432b7a35eb6fbe` |
| ds1 | SOLUSDT 1h | 333.70% | 1.30 | 1,765.00 | -19.14% | Re-medida a costes de la casa; ver el número delante. | `4f0256716eb571e9` |
| ds1 | ETHUSDT 1h | 302.36% | 1.22 | 2,041.00 | -22.10% | Re-medida a costes de la casa; ver el número delante. | `37916f001a9642ff` |
| ds1 | AVAXUSDT 1h | 291.72% | 1.28 | 1,833.00 | -25.90% | Re-medida a costes de la casa; ver el número delante. | `753e1c61919bcf56` |
| ds1 | LINKUSDT 1h | 291.27% | 1.28 | 2,001.00 | -18.22% | Re-medida a costes de la casa; ver el número delante. | `afa8324fb46f8ff4` |
| ds1 | BTCUSDT 1h | 251.26% | 1.19 | 2,156.00 | -24.68% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.19 (objetivo >1.2). | `ba388d5123c2b42b` |
| ds1 | BNBUSDT 1h | 248.78% | 1.21 | 2,031.00 | -20.88% | Re-medida a costes de la casa; ver el número delante. | `f68de1cf973c8037` |
| ds1 | DOGEUSDT 1h | 223.71% | 1.19 | 1,983.00 | -28.76% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.19 (objetivo >1.2). | `26249a763343bca4` |
| ds1 | NEARUSDT 1h | 210.06% | 1.23 | 1,864.00 | -15.57% | Re-medida a costes de la casa; ver el número delante. | `60563ed6cd83912f` |
| ds1 | ADAUSDT 1h | 137.84% | 1.14 | 2,190.00 | -23.76% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.14 (objetivo >1.2). | `bfede167bb6e26bc` |
| ds1 | SUIUSDT 1h | 87.49% | 1.25 | 1,046.00 | -20.39% | Re-medida a costes de la casa; ver el número delante. | `c4102617ba6dd349` |
| ds1 | HYPEUSDT 1h | 16.81% | 1.15 | 441.00 | -18.95% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.15 (objetivo >1.2). | `4cfb64639359ba34` |
| ds1 | SPXUSDT 1h | 12.87% | 1.10 | 500.00 | -17.52% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.10 (objetivo >1.2). | `dc9d4cdab4c59815` |
| ds2 | SUIUSDT 1h | 10.54% | 1.02 | 725.00 | -37.22% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 1.02 (objetivo >1.2). | `dd870096ddf9dd22` |
| ds2 | SPXUSDT 1h | -13.53% | 0.96 | 412.00 | -57.58% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.96 (objetivo >1.2). | `5dd301c6d5331c4b` |
| ds2 | ETHUSDT 1h | -14.72% | 0.97 | 1,377.00 | -41.19% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.97 (objetivo >1.2). | `5de10d4c335d5d07` |
| ds2 | BNBUSDT 1h | -19.35% | 0.96 | 1,412.00 | -52.95% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.97 (objetivo >1.2). | `90ba7ad0c68906c1` |
| ds2 | DOGEUSDT 1h | -24.42% | 0.96 | 1,069.00 | -65.73% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.96 (objetivo >1.2). | `4d494de14888b1d3` |
| ds2 | ADAUSDT 1h | -32.33% | 0.94 | 1,371.00 | -64.64% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.94 (objetivo >1.2). | `fb897b2a57dfa74f` |
| ds2 | HYPEUSDT 1h | -32.88% | 0.79 | 351.00 | -35.59% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.79 (objetivo >1.2). | `2e83a311f83c9180` |
| ds2 | BTCUSDT 1h | -38.98% | 0.89 | 1,324.00 | -45.58% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.89 (objetivo >1.2). | `80e7e377ae87c4bd` |
| ds2 | LINKUSDT 1h | -47.44% | 0.91 | 1,462.00 | -64.29% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.90 (objetivo >1.2). | `27bd4f99529e53d5` |
| ds2 | XRPUSDT 1h | -54.31% | 0.85 | 1,138.00 | -79.92% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.85 (objetivo >1.2). | `21ae77d3513516b4` |
| ds2 | AVAXUSDT 1h | -63.23% | 0.86 | 1,368.00 | -76.18% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.86 (objetivo >1.2). | `58baf5d2d46b23fb` |
| ds2 | NEARUSDT 1h | -71.73% | 0.84 | 1,353.00 | -77.70% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.84 (objetivo >1.2). | `c556b4e395c0545e` |
| ds2 | SOLUSDT 1h | -77.08% | 0.82 | 1,363.00 | -82.15% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.82 (objetivo >1.2). | `5c359379b06a41d1` |
| ds3 | SOLUSDT 1h | 8,483.28% | 1.17 | 286.00 | -67.29% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.17 (objetivo >1.2). | `85401329ff6193c9` |
| ds3 | DOGEUSDT 1h | 971.37% | 1.07 | 296.00 | -76.85% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.07 (objetivo >1.2). | `ed387f4ba682f64b` |
| ds3 | ADAUSDT 1h | 375.83% | 1.04 | 314.00 | -82.43% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.04 (objetivo >1.2). | `1f809d76773c08ce` |
| ds3 | ETHUSDT 1h | 228.71% | 1.07 | 318.00 | -78.82% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.07 (objetivo >1.2). | `783e8e3b0b57670a` |
| ds3 | AVAXUSDT 1h | 193.07% | 1.01 | 300.00 | -95.88% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.01 (objetivo >1.2). | `ecf8f6a13d502014` |
| ds3 | BNBUSDT 1h | 91.61% | 1.04 | 320.00 | -72.43% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.04 (objetivo >1.2). | `621aad7cc886dd58` |
| ds3 | NEARUSDT 1h | 13.34% | 1.01 | 282.00 | -91.90% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 1.01 (objetivo >1.2). | `2a900e46df06499a` |
| ds3 | SUIUSDT 1h | 9.63% | 1.00 | 166.00 | -88.75% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 1.00 (objetivo >1.2). | `ff892226786f9b99` |
| ds3 | BTCUSDT 1h | -33.10% | 0.95 | 346.00 | -68.88% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.95 (objetivo >1.2). | `fc40ff7b4d4d9c7f` |
| ds3 | XRPUSDT 1h | -37.07% | 0.98 | 310.00 | -91.21% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.98 (objetivo >1.2). | `439b38a9a9a2609e` |
| ds3 | HYPEUSDT 1h | -39.18% | 0.73 | 69.00 | -73.30% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.73 (objetivo >1.2). | `d3e4e7ba3a379096` |
| ds3 | LINKUSDT 1h | -84.45% | 0.92 | 336.00 | -97.94% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.92 (objetivo >1.2). | `c368685dd81cb7f7` |
| ds3 | SPXUSDT 1h | -95.27% | 0.33 | 98.00 | -97.12% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.33 (objetivo >1.2). | `dd1e158a5b503d1c` |
| ds4 | PORTFOLIO 1h | 5.68% | 1.08 | 202.00 | -72.61% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 1.08 (objetivo >1.2). | `6a8b1adbc1447e81` |
| ds5 | LINKUSDT 1h | 55.00% | 1.11 | 1,241.00 | -62.82% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.11 (objetivo >1.2). | `365bef751f370f6c` |
| ds5 | ETHUSDT 1h | 39.92% | 1.07 | 1,454.00 | -33.11% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.07 (objetivo >1.2). | `7e171a9b30d1b41c` |
| ds5 | SUIUSDT 1h | 34.37% | 1.09 | 648.00 | -50.07% | Re-medida a costes de la casa; ver el número delante. Falló: factor de beneficio 1.09 (objetivo >1.2). | `7b6eb3ffd11c7b9f` |
| ds5 | BTCUSDT 1h | 1.34% | 1.00 | 1,568.00 | -44.41% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 1.00 (objetivo >1.2). | `3ace6215bbd666f3` |
| ds5 | BNBUSDT 1h | -4.30% | 0.99 | 1,355.00 | -35.01% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.99 (objetivo >1.2). | `f9b16b6a52d55e03` |
| ds5 | HYPEUSDT 1h | -18.46% | 0.84 | 244.00 | -22.33% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.84 (objetivo >1.2). | `4c3a6941ed5759b1` |
| ds5 | SPXUSDT 1h | -25.10% | 0.93 | 340.00 | -57.13% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.93 (objetivo >1.2). | `4abca197e4a0443c` |
| ds5 | DOGEUSDT 1h | -28.53% | 0.94 | 1,183.00 | -71.21% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.94 (objetivo >1.2). | `961ef9b0a3e251cd` |
| ds5 | AVAXUSDT 1h | -32.47% | 0.91 | 1,012.00 | -65.86% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.91 (objetivo >1.2). | `4f4160d7b52a04a4` |
| ds5 | SOLUSDT 1h | -41.98% | 0.91 | 1,185.00 | -57.01% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.91 (objetivo >1.2). | `bd348d97235bb48a` |
| ds5 | ADAUSDT 1h | -50.51% | 0.87 | 1,276.00 | -74.37% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.87 (objetivo >1.2). | `9fb04cb4cd712466` |
| ds5 | NEARUSDT 1h | -63.26% | 0.86 | 1,116.00 | -75.42% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.86 (objetivo >1.2). | `12d65f65333e8b98` |
| ds5 | XRPUSDT 1h | -85.23% | 0.65 | 1,304.00 | -88.90% | SIN MEDIR A COSTOS REPO (preset author = costo cero) Falló: factor de beneficio 0.65 (objetivo >1.2). | `91db3aa70062a247` |

## Familia: tspider_store

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| tspider | TSLA 30m | 2,753.92% | 1.33 | 379.00 | -41.30% | Rechazada: ninguna de sus celdas pasó todos los controles. | `99034c939e45b2ae` |
| tspider | TSLA 1d | 2,615.00% | 1.59 | 63.00 | -52.54% | Rechazada: ninguna de sus celdas pasó todos los controles. | `d61fced997dd126e` |
| tspider | TSLA 65m | 1,527.38% | 1.19 | 549.00 | -40.38% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.19 (objetivo >1.2). | `d3a61d23c0b8dea9` |
| tspider | NVDA 30m | 1,499.74% | 1.22 | 666.00 | -37.60% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ca692ca95d9b7e70` |
| tspider | NVDA 60m | 775.47% | 1.14 | 1,008.00 | -48.36% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.13 (objetivo >1.2). | `f922691257842861` |
| tspider | FIX 1d | 743.05% | 2.57 | 30.00 | -44.40% | Rechazada: ninguna de sus celdas pasó todos los controles. | `44c5ead1279f8ff4` |
| tspider | AAPL 1d | 738.11% | 2.56 | 51.00 | -23.69% | Rechazada: ninguna de sus celdas pasó todos los controles. | `c819a681a5e0e990` |
| tspider | SHOP 60m | 699.78% | 1.33 | 61.00 | -47.66% | Rechazada: ninguna de sus celdas pasó todos los controles. | `fd8f35bb91bb85a1` |
| tspider | AAPL 120m | 621.71% | 5.35 | 22.00 | -34.98% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 22 operaciones. | `6d13ff5edef91396` |
| tspider | TECL 65m | 580.76% | 2.16 | 110.00 | -30.13% | Rechazada: ninguna de sus celdas pasó todos los controles. | `cdc3a68cf971ecb2` |
| tspider | AAPL 15m | 509.32% | 1.41 | 291.00 | -29.34% | Rechazada: ninguna de sus celdas pasó todos los controles. | `6aff7b71ece2bf50` |
| tspider | COST 1d | 437.19% | 2.80 | 95.00 | -18.65% | Rechazada: ninguna de sus celdas pasó todos los controles. | `d8939cf789ce5ec5` |
| tspider | AAPL 240m | 401.76% | 1.61 | 241.00 | -17.84% | Rechazada: ninguna de sus celdas pasó todos los controles. | `b68bab2880fe8009` |
| tspider | CMG 30m | 387.33% | 1.26 | 846.00 | -35.57% | Rechazada: ninguna de sus celdas pasó todos los controles. | `f8c40a70a047ec58` |
| tspider | GOOG 120m | 387.14% | 1.47 | 323.00 | -41.65% | Rechazada: ninguna de sus celdas pasó todos los controles. | `bc95c7656517fdeb` |
| tspider | QQQ 1w | 372.65% | 9.59 | 11.00 | -31.07% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 11 operaciones. | `d52aa37e377d79f3` |
| tspider | SPY 1M | 266.12% | 14.20 | 10.00 | -19.70% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 10 operaciones. | `24f45ecf4501781a` |
| tspider | AMD 60m | 254.38% | 1.38 | 130.00 | -33.96% | Rechazada: ninguna de sus celdas pasó todos los controles. | `2347d10b8748aa91` |
| tspider | SPY 60m | 210.31% | 1.69 | 187.00 | -21.34% | Rechazada: ninguna de sus celdas pasó todos los controles. | `aedc6e565fe717ef` |
| tspider | QQQ 30m | 208.95% | 1.34 | 496.00 | -24.37% | Rechazada: ninguna de sus celdas pasó todos los controles. | `faa6ae6c582a98cc` |
| tspider | VOO 1w | 190.16% | 6.73 | 20.00 | -21.58% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 20 operaciones. | `01e5a9fb6a64e749` |
| tspider | CVX 1d | 176.25% | 1.58 | 123.00 | -25.65% | Rechazada: ninguna de sus celdas pasó todos los controles. | `c9ee32d521a4aef5` |
| tspider | QQQ 60m | 168.97% | 1.20 | 694.00 | -23.62% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.20 (objetivo >1.2). | `42ed649e33c11367` |
| tspider | AAPL 30m | 161.71% | 1.17 | 749.00 | -25.84% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.17 (objetivo >1.2). | `5d37f8a7e3c0cc42` |
| tspider | QQQ 15m | 148.91% | 1.31 | 759.00 | -15.74% | Rechazada: ninguna de sus celdas pasó todos los controles. | `5cc17eefb938a6eb` |
| tspider | SPY 1d | 148.17% | 3.36 | 95.00 | -30.69% | Rechazada: ninguna de sus celdas pasó todos los controles. | `648e95ba077fd969` |
| tspider | QQQ 1d | 140.11% | 1.88 | 61.00 | -21.99% | Rechazada: ninguna de sus celdas pasó todos los controles. | `0819cb39fa0c55e5` |
| tspider | TQQQ 240m | 123.91% | 1.24 | 85.00 | -41.45% | Rechazada: ninguna de sus celdas pasó todos los controles. | `b27abecfdd037706` |
| tspider | F 15m | 121.83% | 1.20 | 1,303.00 | -15.18% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.20 (objetivo >1.2). | `585a3d42db3f7237` |
| tspider | SPY 65m | 115.13% | 1.47 | 193.00 | -12.41% | Rechazada: ninguna de sus celdas pasó todos los controles. | `ba252d5c6903577d` |
| tspider | GOOG 30m | 96.28% | 1.07 | 840.00 | -44.91% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.07 (objetivo >1.2). | `cc5e642073a84b93` |
| tspider | FANG 1d | 85.44% | 1.21 | 85.00 | -41.30% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1c064a2a142ab46b` |
| tspider | HOOD 15m | 73.28% | 1.07 | 513.00 | -40.73% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.07 (objetivo >1.2). | `2ab4570c52fb3e70` |
| tspider | DIA 60m | 68.39% | 1.33 | 290.00 | -15.35% | Rechazada: ninguna de sus celdas pasó todos los controles. | `e7404b261aa842bb` |
| tspider | JPM 65m | 46.85% | 1.11 | 656.00 | -28.82% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.11 (objetivo >1.2). | `8771152c18ae7698` |
| tspider | BWET 60m | 46.57% | 1.58 | 35.00 | -15.58% | Rechazada: ninguna de sus celdas pasó todos los controles. | `57f0471b8d8df2f6` |
| tspider | CRWV 65m | 31.50% | 1.34 | 21.00 | -31.44% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 21 operaciones. | `6ba094fd423b1c72` |
| tspider | META 1d | 30.21% | 1.09 | 82.00 | -70.30% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.09 (objetivo >1.2). | `0620df2c4ffbda5e` |
| tspider | AMZN 60m | 30.13% | 1.10 | 233.00 | -60.61% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.10 (objetivo >1.2). | `c08185639baeee7b` |
| tspider | SBUX 1d | 22.73% | 1.18 | 43.00 | -46.10% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.18 (objetivo >1.2). | `b9032d5308773bbb` |
| tspider | XLE 5m | 22.16% | 1.03 | 4,438.00 | -25.35% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.03 (objetivo >1.2). | `0406c2a1637742ee` |
| tspider | DIA 15m | 17.00% | 1.03 | 3,413.00 | -27.14% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.03 (objetivo >1.2). | `7de832077f7486d1` |
| tspider | SQ 30m | 8.47% | 1.02 | 325.00 | -59.32% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.02 (objetivo >1.2). | `26404de5e8b5fee1` |
| tspider | BTCUSDT 1d | -1.49% | 1.00 | 14.00 | -22.01% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.00 (objetivo >1.2), solo 14 operaciones. | `71d24e760d4654a8` |
| tspider | SPY 5m | -5.58% | 0.98 | 1,312.00 | -12.95% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.98 (objetivo >1.2). | `6c0fefba687131bd` |
| tspider | MSFT 65m | -7.07% | 0.97 | 299.00 | -37.86% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.97 (objetivo >1.2). | `e76b79fb4d44e790` |
| tspider | BABA 60m | -13.56% | 0.52 | 26.00 | -15.82% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.52 (objetivo >1.2), solo 26 operaciones. | `79d4e4f6ca97a915` |
| tspider | TSLA 60m | -14.02% | 0.95 | 105.00 | -56.62% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.95 (objetivo >1.2). | `bc88be4020610683` |
| tspider | SPY 15m | -16.20% | 0.97 | 4,326.00 | -28.35% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.97 (objetivo >1.2). | `326c148e1e9c4dee` |
| tspider | ADBE 15m | -22.30% | 0.97 | 1,151.00 | -66.69% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.97 (objetivo >1.2). | `96a9b34143867643` |
| tspider | CRM 5m | -48.07% | 0.96 | 6,260.00 | -76.60% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.96 (objetivo >1.2). | `2cc89f5c0f19744e` |

## Familia: qwen50

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| id=100 | SPCXUSDT 5m | -21.07% | 0.30 | 75.00 | -21.58% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.30 (objetivo >1.2). | `863d8609f330009b` |
| id=51 | BTCUSDT 5m | -100.00% | 0.45 | 59,697.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.45 (objetivo >1.2). | `0f8459473ebcc974` |
| id=52 | BTCUSDT 15m | -98.92% | 0.88 | 7,015.00 | -99.03% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.88 (objetivo >1.2). | `af68531998ec9524` |
| id=53 | BTCUSDT 1m | -100.00% | 0.02 | 60,019.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.02 (objetivo >1.2). | `2057a9d82a532477` |
| id=54 | BTCUSDT 3m | -100.00% | 0.23 | 14,736.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.23 (objetivo >1.2). | `450377a1bd60dce5` |
| id=55 | BTCUSDT 30m | -92.99% | 0.78 | 4,528.00 | -93.18% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.78 (objetivo >1.2). | `63c1f0c2ef837ee8` |
| id=56 | BTCUSDT 5m | -99.94% | 0.73 | 5,554.00 | -99.94% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.73 (objetivo >1.2). | `5aa775374d8fd28e` |
| id=57 | BTCUSDT 15m | -96.93% | 0.84 | 5,159.00 | -97.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.84 (objetivo >1.2). | `5b4435f7fe35d222` |
| id=58 | BTCUSDT 15m | -97.42% | 0.75 | 2,878.00 | -97.48% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.75 (objetivo >1.2). | `0f6a307212feb9f6` |
| id=59 | ETHUSDT 5m | -100.00% | 0.64 | 37,385.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.64 (objetivo >1.2). | `5d57d49b2e217b3e` |
| id=60 | ETHUSDT 3m | -65.85% | 0.54 | 469.00 | -66.86% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.54 (objetivo >1.2). | `7d7d83c786846f54` |
| id=61 | ETHUSDT 15m | -46.19% | 0.87 | 1,584.00 | -52.70% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `70444d8385d85830` |
| id=62 | ETHUSDT 5m | -100.00% | 0.58 | 58,865.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.58 (objetivo >1.2). | `023c4487298b7e90` |
| id=63 | ETHUSDT 1m | -100.00% | 0.03 | 66,818.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.03 (objetivo >1.2). | `2860bffc6cada37b` |
| id=64 | ETHUSDT 30m | -65.56% | 0.93 | 4,301.00 | -69.19% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.93 (objetivo >1.2). | `38f204fc2b6215dc` |
| id=65 | ETHUSDT 15m | -31.62% | 0.43 | 138.00 | -36.74% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.43 (objetivo >1.2). | `836c79b29a9ac4bc` |
| id=66 | SOLUSDT 5m | -100.00% | 0.90 | 20,687.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.90 (objetivo >1.2). | `1d001ccb1e012d05` |
| id=67 | SOLUSDT 15m | -81.23% | 0.89 | 4,415.00 | -83.80% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2). | `970202ce140f2ced` |
| id=68 | SOLUSDT 1m | -100.00% | 0.25 | 27,413.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.25 (objetivo >1.2). | `76bfaa00b89c60c0` |
| id=69 | SOLUSDT 3m | -100.00% | 0.66 | 10,236.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.66 (objetivo >1.2). | `488f78102dd33a64` |
| id=70 | SOLUSDT 5m | -99.09% | 0.77 | 3,601.00 | -99.13% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `125a8d2017875279` |
| id=71 | SOLUSDT 15m | -2.11% | 0.99 | 885.00 | -11.28% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.99 (objetivo >1.2). | `02efeba9885a819e` |
| id=73 | HYPEUSDT 15m | -24.36% | 0.85 | 580.00 | -27.25% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.85 (objetivo >1.2). | `1c19c706e03b69fe` |
| id=74 | HYPEUSDT 3m | -100.00% | 0.52 | 6,556.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.52 (objetivo >1.2). | `78d73952faa6eb33` |
| id=75 | HYPEUSDT 5m | -89.62% | 0.63 | 1,434.00 | -90.21% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.63 (objetivo >1.2). | `5e0bb911f1644b1b` |
| id=76 | HYPEUSDT 1m | -43.64% | 0.88 | 889.00 | -57.91% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.88 (objetivo >1.2). | `ab052cfa6b0fd47a` |
| id=77 | HYPEUSDT 15m | -43.46% | 0.79 | 994.00 | -45.28% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.78 (objetivo >1.2). | `2ab694045826a252` |
| id=78 | HYPEUSDT 30m | -72.82% | 0.70 | 1,094.00 | -73.65% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `30abb7290606791d` |
| id=79 | SUIUSDT 5m | -100.00% | 0.71 | 8,535.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.71 (objetivo >1.2). | `46af970e4762b82e` |
| id=80 | SUIUSDT 1m | -100.00% | 0.38 | 99,019.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.38 (objetivo >1.2). | `440ffeab2862d62e` |
| id=81 | SUIUSDT 15m | -90.47% | 0.77 | 2,378.00 | -90.94% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `2dd69b2a7f13cc53` |
| id=83 | SUIUSDT 30m | -25.17% | 0.84 | 533.00 | -26.59% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.84 (objetivo >1.2). | `544a12f9ab608952` |
| id=84 | SUIUSDT 3m | -100.00% | 0.47 | 5,067.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.47 (objetivo >1.2). | `912116b8ab111933` |
| id=85 | JUPUSDT 15m | -32.03% | 0.95 | 2,108.00 | -45.70% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.95 (objetivo >1.2). | `7e1ec3aad6f61000` |
| id=86 | JUPUSDT 1m | -100.00% | 0.21 | 29,685.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.21 (objetivo >1.2). | `16e84ae63b49189d` |
| id=87 | JUPUSDT 5m | -100.00% | 0.75 | 11,318.00 | -100.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.75 (objetivo >1.2). | `3dc2413f266c794e` |
| id=88 | JUPUSDT 15m | -79.66% | 0.69 | 1,727.00 | -80.08% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.69 (objetivo >1.2). | `354975f053a539f1` |
| id=89 | JUPUSDT 30m | -55.57% | 0.81 | 1,696.00 | -57.23% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.81 (objetivo >1.2). | `99b8535f730b5229` |
| id=90 | JUPUSDT 5m | -36.98% | 0.82 | 832.00 | -37.69% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.82 (objetivo >1.2). | `810ab2441c4cd5d4` |
| id=91 | NVDAUSDT 5m | -31.26% | 0.54 | 162.00 | -33.82% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.54 (objetivo >1.2). | `6006646e589c8a9b` |
| id=92 | NVDAUSDT 5m | -76.24% | 0.35 | 380.00 | -76.31% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.35 (objetivo >1.2). | `16fd88a2019ea3f6` |
| id=94 | NVDAUSDT 15m | -10.48% | 0.56 | 75.00 | -12.84% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.56 (objetivo >1.2). | `349e4066eda71242` |
| id=95 | NVDAUSDT 15m | -17.47% | 0.24 | 56.00 | -19.18% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.24 (objetivo >1.2). | `a9cacb5dc49e3bdb` |
| id=96 | SPCXUSDT 15m | -16.92% | 0.59 | 117.00 | -17.18% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.60 (objetivo >1.2). | `6f30fce78a26f918` |
| id=97 | SPCXUSDT 5m | -13.85% | 0.77 | 203.00 | -14.90% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `643bea5d8dd96dad` |
| id=99 | SPCXUSDT 30m | -8.12% | 0.31 | 42.00 | -9.62% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.31 (objetivo >1.2). | `92e03e27d80a59a9` |

## Familia: deepseek_ds6-ds10

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| ds6 | HYPEUSDT 1h | -30.16% | 0.62 | 168.00 | -31.23% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.62 (objetivo >1.2). | `96664c3f70a5206a` |
| ds6 | SPXUSDT 1h | -33.35% | 0.81 | 212.00 | -44.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.81 (objetivo >1.2). | `b5beb1b7f6a4f086` |
| ds6 | SUIUSDT 1h | -57.22% | 0.66 | 393.00 | -59.50% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.66 (objetivo >1.2). | `d1da40a20f4aeaa2` |
| ds6 | DOGEUSDT 1h | -76.20% | 0.63 | 648.00 | -77.29% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.63 (objetivo >1.2). | `a1656c996bc20423` |
| ds6 | AVAXUSDT 1h | -82.48% | 0.69 | 655.00 | -86.70% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.69 (objetivo >1.2). | `88e438bd901c6377` |
| ds6 | NEARUSDT 1h | -83.36% | 0.65 | 714.00 | -85.75% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.65 (objetivo >1.2). | `6283feea158ba8fb` |
| ds6 | XRPUSDT 1h | -83.67% | 0.52 | 704.00 | -83.67% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.52 (objetivo >1.2). | `76af36f653015376` |
| ds6 | BTCUSDT 1h | -86.33% | 0.39 | 772.00 | -86.42% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.39 (objetivo >1.2). | `8ac4b0d47a9ab218` |
| ds6 | SOLUSDT 1h | -86.38% | 0.50 | 623.00 | -86.42% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.50 (objetivo >1.2). | `e917dd60fa38a494` |
| ds6 | ADAUSDT 1h | -89.48% | 0.46 | 697.00 | -89.73% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.46 (objetivo >1.2). | `e303e9f913f9ac34` |
| ds6 | ETHUSDT 1h | -89.68% | 0.39 | 708.00 | -89.80% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.39 (objetivo >1.2). | `05cff542c0f0064e` |
| ds6 | BNBUSDT 1h | -90.36% | 0.31 | 659.00 | -90.44% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.31 (objetivo >1.2). | `0921926cba254297` |
| ds6 | LINKUSDT 1h | -91.14% | 0.49 | 717.00 | -91.16% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.49 (objetivo >1.2). | `ddf34f6fde856d40` |
| ds7 | SOLUSDT 1h | 1,469.22% | 1.23 | 1,111.00 | -33.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `1cefcebb085c9ff7` |
| ds7 | NEARUSDT 1h | 1,123.27% | 1.21 | 1,024.00 | -42.58% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `13d765e0040aac5a` |
| ds7 | DOGEUSDT 1h | 869.64% | 1.22 | 892.00 | -38.87% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `66ce9aeb25348c43` |
| ds7 | SPXUSDT 1h | 178.13% | 1.32 | 296.00 | -36.45% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `4033d47849c78897` |
| ds7 | SUIUSDT 1h | -17.61% | 0.96 | 474.00 | -62.73% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.96 (objetivo >1.2). | `253c4211be5684cf` |
| ds7 | ADAUSDT 1h | -25.09% | 0.96 | 1,081.00 | -47.29% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.96 (objetivo >1.2). | `2e7b513e56bae8d9` |
| ds7 | HYPEUSDT 1h | -27.14% | 0.80 | 234.00 | -36.55% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.80 (objetivo >1.2). | `b852eb4fb2f1501f` |
| ds7 | AVAXUSDT 1h | -31.65% | 0.98 | 946.00 | -85.81% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.98 (objetivo >1.2). | `5b4b9ecba4bf8833` |
| ds7 | LINKUSDT 1h | -53.56% | 0.93 | 1,173.00 | -80.25% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.93 (objetivo >1.2). | `686beb73e0fe2fcc` |
| ds7 | XRPUSDT 1h | -64.65% | 0.87 | 1,067.00 | -75.46% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `a997c21e68d16aea` |
| ds7 | BNBUSDT 1h | -65.73% | 0.88 | 1,277.00 | -79.18% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.88 (objetivo >1.2). | `068738bad1d7bb57` |
| ds7 | BTCUSDT 1h | -84.90% | 0.71 | 1,300.00 | -85.10% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.71 (objetivo >1.2). | `af15eaa4067d9bbb` |
| ds7 | ETHUSDT 1h | -88.07% | 0.80 | 1,232.00 | -91.07% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.80 (objetivo >1.2). | `2505de48ce3af35a` |
| ds8 | PAIRS_BTC_ETH 1h | -59.47% | 0.97 | 10,590.00 | -77.39% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.97 (objetivo >1.2). | `bccaa612918c561b` |
| ds9 | HYPEUSDT 1h | -58.19% | 0.79 | 616.00 | -65.48% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `810e8328d4f95c49` |
| ds9 | SPXUSDT 1h | -69.54% | 0.85 | 820.00 | -71.39% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.85 (objetivo >1.2). | `711f5bfe353cceeb` |
| ds9 | SUIUSDT 1h | -97.62% | 0.77 | 1,609.00 | -97.71% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `f93a18ba85ea5b9d` |
| ds9 | AVAXUSDT 1h | -98.32% | 0.91 | 2,852.00 | -99.05% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `801803b176683d77` |
| ds9 | DOGEUSDT 1h | -99.33% | 0.77 | 2,990.00 | -99.53% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `ceaa506a554bbdd1` |
| ds9 | XRPUSDT 1h | -99.63% | 0.83 | 3,205.00 | -99.67% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.83 (objetivo >1.2). | `3dc4af02c24e31a5` |
| ds9 | SOLUSDT 1h | -99.63% | 0.77 | 2,880.00 | -99.68% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.77 (objetivo >1.2). | `330ad867bd1f8d9f` |
| ds9 | NEARUSDT 1h | -99.71% | 0.85 | 2,732.00 | -99.78% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.85 (objetivo >1.2). | `d8291de31a75dc21` |
| ds9 | ADAUSDT 1h | -99.72% | 0.84 | 3,096.00 | -99.80% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.84 (objetivo >1.2). | `82578e4048eb888e` |
| ds9 | BNBUSDT 1h | -99.78% | 0.70 | 3,136.00 | -99.78% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `28903bf4e45815d7` |
| ds9 | LINKUSDT 1h | -99.82% | 0.81 | 3,115.00 | -99.82% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.81 (objetivo >1.2). | `c3c4224788c9727f` |
| ds9 | ETHUSDT 1h | -99.92% | 0.67 | 3,258.00 | -99.92% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.67 (objetivo >1.2). | `30bcb3b2ee975302` |
| ds9 | BTCUSDT 1h | -99.96% | 0.45 | 3,395.00 | -99.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.45 (objetivo >1.2). | `1acd0fd6bf204925` |

## Familia: trend_hma_ao_adx

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| fingrad | ETHUSDT 1h | 151.27% | 1.45 | 788.00 | 13.42% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: no bate a buy & hold. | `35be1d630baab789` |
| fingrad | NEARUSDT 1h | 42.57% | 1.20 | 736.00 | 13.80% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 1.20 (objetivo >1.2), no bate a buy & hold. | `ce1c43e3325ae204` |
| fingrad | SUIUSDT 1h | 37.13% | 1.40 | 431.00 | 6.52% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) | `d8e06facc430aa52` |
| fingrad | HYPEUSDT 1h | 9.72% | 1.33 | 148.00 | 4.21% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: no bate a buy & hold. | `7a0ee282a6c7369d` |
| fingrad | AVAXUSDT 1h | 4.28% | 1.02 | 764.00 | 18.07% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 1.02 (objetivo >1.2), no bate a buy & hold. | `d3f416558ec09e59` |
| fingrad | ADAUSDT 1h | 1.85% | 1.01 | 785.00 | 23.44% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 1.01 (objetivo >1.2), no bate a buy & hold. | `371521fb4642449c` |
| fingrad | DOGEUSDT 1h | -2.23% | 0.99 | 708.00 | 26.65% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.99 (objetivo >1.2), no bate a buy & hold. | `444e3e2600ee6c50` |
| fingrad | SUIUSDT 5m | -7.33% | 0.67 | 71.00 | 13.31% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.67 (objetivo >1.2), no bate a buy & hold. | `2b0fb9b8b7605425` |
| fingrad | SOLUSDT 5m | -7.40% | 0.69 | 61.00 | 17.14% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.69 (objetivo >1.2), no bate a buy & hold. | `d0e33b7a3423368f` |
| fingrad | BTCUSDT 5m | -9.12% | 0.14 | 25.00 | 10.60% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.14 (objetivo >1.2), no bate a buy & hold, solo 25 operaciones. | `a8418b0cb30f88d7` |
| fingrad | SPXUSDT 1h | -9.88% | 0.84 | 226.00 | 18.74% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.84 (objetivo >1.2). | `d4558eb5be021fa6` |
| fingrad | XRPUSDT 1h | -10.72% | 0.90 | 512.00 | 15.77% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.90 (objetivo >1.2), no bate a buy & hold. | `ec2f265c20361cfd` |
| fingrad | ETHUSDT 5m | -12.44% | 0.19 | 41.00 | 12.82% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.19 (objetivo >1.2), no bate a buy & hold. | `683d8ddf656bbb16` |
| fingrad | SOLUSDT 1h | -14.21% | 0.88 | 559.00 | 19.84% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.88 (objetivo >1.2), no bate a buy & hold. | `407a2588ab7a8404` |
| fingrad | HYPEUSDT 5m | -14.68% | 0.34 | 70.00 | 15.88% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.34 (objetivo >1.2), no bate a buy & hold. | `88533946bad45866` |
| fingrad | BNBUSDT 1h | -16.91% | 0.88 | 583.00 | 24.22% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.88 (objetivo >1.2), no bate a buy & hold. | `902a2f886b8f8a31` |
| fingrad | BTCUSDT 1h | -20.95% | 0.91 | 803.00 | 42.12% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.91 (objetivo >1.2), no bate a buy & hold. | `3da3a1a758cdd47b` |
| fingrad | LINKUSDT 1h | -21.93% | 0.81 | 578.00 | 23.16% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.80 (objetivo >1.2), no bate a buy & hold. | `6fd245c24170ff8e` |
| fingrad | HYPEUSDT 15m | -48.74% | 0.64 | 706.00 | 49.61% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.64 (objetivo >1.2), no bate a buy & hold. | `2453c8e79fbe39cb` |
| fingrad | SUIUSDT 15m | -85.88% | 0.52 | 1,636.00 | 87.83% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.52 (objetivo >1.2), no bate a buy & hold. | `1014adf3849c4198` |
| fingrad | SOLUSDT 15m | -88.55% | 0.79 | 2,944.00 | 89.57% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.79 (objetivo >1.2), no bate a buy & hold. | `23f80b1aa54ed56d` |
| fingrad | ETHUSDT 15m | -93.23% | 0.77 | 3,077.00 | 93.56% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.76 (objetivo >1.2), no bate a buy & hold. | `154d9e7001611836` |
| fingrad | BTCUSDT 15m | -97.26% | 0.61 | 2,867.00 | 97.39% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.61 (objetivo >1.2), no bate a buy & hold. | `207748f0bc66f314` |
| fingrad | XRPUSDT 15m | -97.66% | 0.60 | 3,155.00 | 97.70% | KILLED (y sin funding en perps: SUI 17.3%->1.6% con funding) Falló: factor de beneficio 0.60 (objetivo >1.2), no bate a buy & hold. | `c7ad26c152e51f5c` |
| hmaaoadx | HYPEUSDT 1h | -2.63% | 0.93 | 166.00 | -9.60% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.93 (objetivo >1.2). | `1ad620e45d05f27b` |
| hmaaoadx | SUIUSDT 1h | -4.30% | 0.96 | 433.00 | -11.47% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.96 (objetivo >1.2). | `a57889fda85981d3` |
| hmaaoadx | SPXUSDT 1h | -13.47% | 0.78 | 255.00 | -19.57% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.78 (objetivo >1.2). | `98cb16430b8ec720` |
| hmaaoadx | AVAXUSDT 1h | -22.97% | 0.87 | 787.00 | -27.75% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `1d2762499a8ab429` |
| hmaaoadx | ETHUSDT 1h | -32.30% | 0.85 | 886.00 | -45.25% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.85 (objetivo >1.2). | `72e0613bfc121cf6` |
| hmaaoadx | NEARUSDT 1h | -34.78% | 0.80 | 811.00 | -38.85% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `23fefd761dbdbed7` |
| hmaaoadx | DOGEUSDT 1h | -47.92% | 0.71 | 787.00 | -50.67% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.71 (objetivo >1.2). | `8818f81e243f086b` |
| hmaaoadx | ADAUSDT 1h | -48.35% | 0.70 | 854.00 | -51.95% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `2c39ad6ee53a29d3` |
| hmaaoadx | LINKUSDT 1h | -51.58% | 0.70 | 899.00 | -52.68% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `39ed1a63df3467e5` |
| hmaaoadx | XRPUSDT 1h | -59.97% | 0.66 | 854.00 | -61.01% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.66 (objetivo >1.2). | `a54be9c72cefc23b` |
| hmaaoadx | SOLUSDT 1h | -60.27% | 0.61 | 835.00 | -60.90% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.61 (objetivo >1.2). | `5666e45fecdc714a` |
| hmaaoadx | BTCUSDT 1h | -69.67% | 0.67 | 924.00 | -75.89% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.67 (objetivo >1.2). | `f844336f4f6d3440` |
| hmaaoadx | BNBUSDT 1h | -69.98% | 0.62 | 918.00 | -70.22% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.62 (objetivo >1.2). | `22a8d44e90047e9e` |

## Familia: strategies_101_150

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| id=101 | BTCUSDT 5m | -100.00% | 0.14 | 5,207.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.14 (objetivo >1.2). | `79d8c7eba5b6f36c` |
| id=102 | BTCUSDT 15m | -94.76% | 0.51 | 981.00 | -94.81% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2). | `45353c6485b9baaf` |
| id=103 | BTCUSDT 1m | -100.00% | 0.02 | 2,307.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.02 (objetivo >1.2). | `42b2cec19670028f` |
| id=104 | BTCUSDT 5m | -2.74% | 0.51 | 36.00 | -4.10% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.51 (objetivo >1.2). | `45377cf8d76cf870` |
| id=105 | BTCUSDT 15m | -100.00% | 0.42 | 5,813.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.42 (objetivo >1.2). | `68b9f8db34841219` |
| id=106 | BTCUSDT 3m | -92.21% | 0.15 | 401.00 | -92.41% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.15 (objetivo >1.2). | `1d9c8193435ba9ae` |
| id=107 | BTCUSDT 5m | -99.99% | 0.17 | 1,789.00 | -99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.17 (objetivo >1.2). | `68f47d4b5e0f37d0` |
| id=108 | BTCUSDT 3m | -100.00% | 0.04 | 2,375.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.04 (objetivo >1.2). | `7c28664df39c6858` |
| id=109 | ETHUSDT 1m | -17.21% | 0.35 | 64.00 | -18.42% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.35 (objetivo >1.2). | `4432dede2f8f32e6` |
| id=110 | ETHUSDT 3m | -100.00% | 0.21 | 2,319.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.21 (objetivo >1.2). | `3f87ccbe8bc94ec9` |
| id=112 | ETHUSDT 15m | -99.36% | 0.00 | 688.00 | -99.36% | Rechazada: ninguna de sus celdas pasó todos los controles. | `103c77e39a3a0749` |
| id=115 | ETHUSDT 15m | -99.67% | 0.69 | 3,394.00 | -99.67% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.69 (objetivo >1.2). | `09db212c3fa7b950` |
| id=116 | SOLUSDT 5m | -100.00% | 0.78 | 8,502.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.78 (objetivo >1.2). | `38a90613e50e8800` |
| id=117 | SOLUSDT 15m | -100.00% | 0.28 | 5,146.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.28 (objetivo >1.2). | `c7b48df5c9af2381` |
| id=118 | SOLUSDT 3m | -99.37% | 0.15 | 2,516.00 | -99.37% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.15 (objetivo >1.2). | `1e13fba43c681530` |
| id=119 | SOLUSDT 1m | -34.66% | 0.20 | 92.00 | -34.86% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.20 (objetivo >1.2). | `045288fbe3452bb6` |
| id=120 | SOLUSDT 5m | -99.99% | 0.55 | 2,821.00 | -99.99% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.55 (objetivo >1.2). | `ba0f14004fbc8c60` |
| id=121 | SOLUSDT 15m | -32.36% | 0.68 | 282.00 | -33.60% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.68 (objetivo >1.2). | `3d91371a976554bc` |
| id=122 | SOLUSDT 3m | -90.61% | 0.25 | 608.00 | -90.61% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.25 (objetivo >1.2). | `0217abd952ba9480` |
| id=123 | HYPEUSDT 5m | -96.01% | 0.56 | 1,600.00 | -96.04% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.56 (objetivo >1.2). | `94404876a41b736c` |
| id=124 | HYPEUSDT 15m | -70.34% | 0.35 | 387.00 | -71.19% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.35 (objetivo >1.2). | `05fdfbecff714281` |
| id=125 | HYPEUSDT 3m | -71.07% | 0.37 | 363.00 | -71.10% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.37 (objetivo >1.2). | `11300f7761e46158` |
| id=126 | HYPEUSDT 1m | -99.97% | 0.07 | 1,516.00 | -99.97% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.07 (objetivo >1.2). | `518149ffff5b9bff` |
| id=127 | HYPEUSDT 15m | -92.02% | 0.58 | 1,260.00 | -92.11% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `523248abcc3bf4ef` |
| id=129 | SUIUSDT 1m | -100.00% | 0.33 | 2,157.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.33 (objetivo >1.2). | `28d5c8a39aa1a958` |
| id=130 | SUIUSDT 3m | -96.95% | 0.25 | 805.00 | -96.95% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.25 (objetivo >1.2). | `c254e5b7b6c57bcd` |
| id=131 | SUIUSDT 5m | -99.68% | 0.55 | 2,819.00 | -99.68% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `0acb2b9fd49dd1e4` |
| id=133 | SUIUSDT dbars | -24.54% | 0.78 | 297.00 | -30.39% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.78 (objetivo >1.2). | `15cf65551999667d` |
| id=134 | SUIUSDT renko | 227.38% | 1.02 | 6,089.00 | -75.93% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.02 (objetivo >1.2). | `1d6f571e60870ccb` |
| id=135 | JUPUSDT range | -99.51% | 0.52 | 3,447.00 | -99.52% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.52 (objetivo >1.2). | `151761273aa0140a` |
| id=138 | JUPUSDT 15m | -12.65% | 0.87 | 297.00 | -16.48% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.87 (objetivo >1.2). | `33524fc6a2712752` |
| id=139 | JUPUSDT 3m | -99.97% | 0.52 | 3,014.00 | -99.97% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.52 (objetivo >1.2). | `659b5fe9c4f617d4` |
| id=140 | JUPUSDT 5m | -88.43% | 0.54 | 909.00 | -88.68% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2). | `828aa491492a52ab` |
| id=141 | NVDAUSDT 5m | -22.62% | 0.57 | 252.00 | -25.96% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2). | `48808bd57038c001` |
| id=144 | NVDAUSDT 5m | -32.97% | 0.06 | 67.00 | -32.97% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.06 (objetivo >1.2). | `46d1df678d923890` |
| id=150 | SPCXUSDT 5m | -9.09% | 0.00 | 17.00 | -9.09% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 17 operaciones. | `1fa4a9eaaef8dfd1` |

## Familia: qs096

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| qs096 | ETHUSDT 1h | 55.17% | 1.69 | 150.00 | -11.24% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `edc5ba169c45a95d` |
| qs096 | HYPEUSDT 1h | 32.87% | 2.61 | 68.00 | -10.97% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `5cdb10b47424023f` |
| qs096 | DOGEUSDT 1h | 31.16% | 1.32 | 241.00 | -13.95% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `1b36fe43e7cee680` |
| qs096 | SUIUSDT 1h | 29.82% | 1.50 | 148.00 | -13.45% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `11de44fd24c5ecac` |
| qs096 | SOLUSDT 1h | 27.23% | 1.27 | 269.00 | -11.79% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `2b7bc76f88084065` |
| qs096 | XRPUSDT 1h | 24.74% | 1.27 | 286.00 | -16.72% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `c4ad405b3c428ce5` |
| qs096 | NEARUSDT 1h | 20.69% | 1.17 | 279.00 | -13.31% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.17 (objetivo >1.2). | `da9f1b3771077f89` |
| qs096 | SPCXUSDT 1h | 14.78% | 3.03 | 15.00 | -7.76% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 15 operaciones. | `0a01daba59fc6683` |
| qs096 | NVDAUSDT 1h | 9.88% | 2.61 | 16.00 | -3.64% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 16 operaciones. | `c5d7c8d3ad8af6ac` |
| qs096 | SOLUSDC 1h | 8.93% | 2.09 | 23.00 | -7.12% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 23 operaciones. | `35efe836d646675d` |
| qs096 | SOLUSDT 15m | 8.82% | 1.03 | 1,183.00 | -18.86% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.03 (objetivo >1.2). | `b55f4301053944a2` |
| qs096 | AVAXUSDT 1h | 4.51% | 1.05 | 255.00 | -14.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.05 (objetivo >1.2). | `c29b5798f9f69df7` |
| qs096 | NVDAUSDT 15m | 4.36% | 1.12 | 85.00 | -14.95% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.12 (objetivo >1.2). | `9a869c49aaa083d6` |
| qs096 | LINKUSDT 1h | 1.87% | 1.02 | 291.00 | -18.68% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.02 (objetivo >1.2). | `b29f619911482c3c` |
| qs096 | QQQ 1d | 1.72% | 1.47 | 10.00 | -2.68% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 10 operaciones. | `519f853fc53f4904` |
| qs096 | ADAUSDT 1h | -4.56% | 0.94 | 274.00 | -17.91% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.94 (objetivo >1.2). | `7f37fc425ee7d5f0` |
| qs096 | SOLUSDT 5m | -5.62% | 0.57 | 33.00 | -7.37% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.57 (objetivo >1.2). | `7551f99611d9d726` |
| qs096 | SPY 1d | -6.92% | 0.17 | 17.00 | -8.27% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.17 (objetivo >1.2), solo 17 operaciones. | `fc95155b303cb1b8` |
| qs096 | BTCUSDT 1h | -7.72% | 0.87 | 145.00 | -16.20% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `047ef2f8614a37ca` |
| qs096 | ETHUSDT 5m | -10.35% | 0.33 | 34.00 | -12.73% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.33 (objetivo >1.2). | `3a943270bf65e5ec` |
| qs096 | ARBUSDT 15m | -11.13% | 0.89 | 373.00 | -22.33% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.89 (objetivo >1.2). | `ff432d2629e1024a` |
| qs096 | SUIUSDT 5m | -11.17% | 0.19 | 34.00 | -12.81% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.19 (objetivo >1.2). | `0b572cdf8ab1ed10` |
| qs096 | SPXUSDT 1h | -11.74% | 0.70 | 106.00 | -15.37% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `6afc11a593c025d5` |
| qs096 | SPCXUSDT 15m | -12.18% | 0.71 | 93.00 | -22.10% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.71 (objetivo >1.2). | `999b7292cf3623be` |
| qs096 | JUPUSDT 5m | -13.00% | 0.91 | 510.00 | -25.03% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `23da5d4b40a3ddc9` |
| qs096 | JUPUSDT 1h | -13.76% | 0.42 | 70.00 | -18.21% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.42 (objetivo >1.2). | `f35297aca084093e` |
| qs096 | ARBUSDT 1h | -14.05% | 0.42 | 67.00 | -14.37% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.42 (objetivo >1.2). | `b656de4f0c03f518` |
| qs096 | BTCUSDT 5m | -14.28% | 0.16 | 38.00 | -14.63% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.16 (objetivo >1.2). | `9fa6c0a8a3eb5bb0` |
| qs096 | HYPEUSDT 5m | -16.08% | 0.23 | 47.00 | -16.08% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.23 (objetivo >1.2). | `3bec7a6761b21ff9` |
| qs096 | SUIUSDT 15m | -19.68% | 0.64 | 170.00 | -25.12% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.64 (objetivo >1.2). | `3ec0d54f11504814` |
| qs096 | BNBUSDT 1h | -20.70% | 0.70 | 298.00 | -25.01% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `2770b4aba1ec4c1d` |
| qs096 | JUPUSDT 15m | -22.78% | 0.64 | 245.00 | -25.03% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.64 (objetivo >1.2). | `16969105cfd00966` |
| qs096 | HYPEUSDT 15m | -24.20% | 0.53 | 240.00 | -25.05% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.53 (objetivo >1.2). | `a88f971ee1527420` |
| qs096 | ETHUSDT 15m | -24.33% | 0.49 | 235.00 | -25.02% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.49 (objetivo >1.2). | `198362ff2c2e25d3` |
| qs096 | BTCUSDT 15m | -24.84% | 0.36 | 139.00 | -25.05% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.36 (objetivo >1.2). | `42ad81c44e9c9d0c` |

## Familia: sax_scalper

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| sax | SUIUSDT 5m | -23.82% | 0.77 | 450.00 | -27.58% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.77 (objetivo >1.2). | `fe4f9f4e595208e4` |
| sax | BTCUSDT 5m | -30.19% | 0.44 | 484.00 | -30.31% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.44 (objetivo >1.2). | `3de0e534a3ceb8f3` |
| sax | ETHUSDT 5m | -30.66% | 0.52 | 471.00 | -31.10% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.52 (objetivo >1.2). | `16f784cf6b44d577` |
| sax | AVAXUSDT 1h | -32.31% | 0.98 | 3,120.00 | -55.46% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.98 (objetivo >1.2). | `4e09efe2c3d70396` |
| sax | HYPEUSDT 5m | -37.79% | 0.64 | 523.00 | -40.34% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.63 (objetivo >1.2). | `6fe4d1655f41a2f3` |
| sax | SOLUSDT 5m | -37.84% | 0.54 | 500.00 | -38.84% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.54 (objetivo >1.2). | `f214c67ab0a0fc01` |
| sax | SPXUSDT 1h | -49.40% | 0.91 | 843.00 | -60.56% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.91 (objetivo >1.2). | `e20a0831d386796c` |
| sax | HYPEUSDT 1h | -67.51% | 0.77 | 703.00 | -70.25% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.77 (objetivo >1.2). | `476b96648254e371` |
| sax | SUIUSDT 1h | -74.85% | 0.88 | 1,593.00 | -78.37% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.88 (objetivo >1.2). | `74e83f78c45d35ed` |
| sax | NEARUSDT 1h | -77.90% | 0.95 | 2,939.00 | -84.90% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.95 (objetivo >1.2). | `181cc07917f16b3c` |
| sax | SOLUSDT 1h | -82.23% | 0.94 | 3,181.00 | -85.88% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.94 (objetivo >1.2). | `1d95815493a2ec34` |
| sax | ETHUSDT 1h | -87.15% | 0.90 | 3,131.00 | -87.61% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.90 (objetivo >1.2). | `2380397d4236b845` |
| sax | LINKUSDT 1h | -90.13% | 0.89 | 3,392.00 | -90.57% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.89 (objetivo >1.2). | `6edff58ca1e32e5f` |
| sax | ADAUSDT 1h | -91.08% | 0.87 | 3,110.00 | -92.36% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.87 (objetivo >1.2). | `0cc8a39759e404e5` |
| sax | DOGEUSDT 1h | -91.43% | 0.75 | 2,733.00 | -91.86% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.75 (objetivo >1.2). | `3906967986cd22fa` |
| sax | XRPUSDT 1h | -94.41% | 0.78 | 2,888.00 | -95.19% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.78 (objetivo >1.2). | `5b75ec0806377dd4` |
| sax | BNBUSDT 1h | -94.58% | 0.87 | 3,371.00 | -95.25% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.87 (objetivo >1.2). | `79ae65432fcc6fba` |
| sax | BTCUSDT 1h | -95.97% | 0.78 | 3,120.00 | -96.03% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.78 (objetivo >1.2). | `0ab745961ebf2ab7` |
| sax | HYPEUSDT 15m | -96.47% | 0.74 | 2,990.00 | -96.64% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.74 (objetivo >1.2). | `2ffb44e0ee59f3a4` |
| sax | SUIUSDT 15m | -99.54% | 0.84 | 6,692.00 | -99.56% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.84 (objetivo >1.2). | `9d66ec99712d1b16` |
| sax | SPXUSDT 1m | -99.76% | 0.43 | 7,900.00 | -99.76% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.43 (objetivo >1.2). | `5f3fa0b72c7203b7` |
| sax | SOLUSDT 15m | -99.99% | 0.90 | 12,691.00 | -99.99% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.90 (objetivo >1.2). | `26caa8c5e4563a18` |
| sax | XRPUSDT 15m | -100.00% | 0.74 | 12,602.00 | -100.00% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.74 (objetivo >1.2). | `3638c5f2a9983f93` |
| sax | ETHUSDT 15m | -100.00% | 0.76 | 13,822.00 | -100.00% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.76 (objetivo >1.2). | `560796b79a44a16d` |
| sax | BTCUSDT 15m | -100.00% | 0.64 | 13,962.00 | -100.00% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.64 (objetivo >1.2). | `082285e2fb7d7eb5` |
| sax | HYPEUSDT 1m | -100.00% | 0.54 | 41,250.00 | -100.00% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.54 (objetivo >1.2). | `27cc889e145d2d02` |
| sax | SOLUSDT 1m | -100.00% | 0.54 | 125,195.00 | -100.00% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.54 (objetivo >1.2). | `7feaf8c656199759` |
| sax | XRPUSDT 1m | -100.00% | 0.28 | 115,438.00 | -100.00% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.28 (objetivo >1.2). | `a7d7b519079f0329` |
| sax | SUIUSDT 1m | -100.00% | 0.46 | 104,596.00 | -100.00% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.46 (objetivo >1.2). | `e3c238f2557273ff` |
| sax | BTCUSDT 1m | -100.00% | 0.10 | 130,090.00 | -100.00% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.10 (objetivo >1.2). | `f14141bbce08dcb7` |
| sax | ETHUSDT 1m | -100.00% | 0.12 | 128,389.00 | -100.00% | No ejecutable: el motor desapareció del disco (artefacto huérfano). Falló: factor de beneficio 0.12 (objetivo >1.2). | `f6e9f18184ce7740` |

## Familia: smc_composite

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| smqe | SOLUSDT 1h | 21.40% | 1.65 | 84.00 | 6.02% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: no bate a buy & hold. | `0d1c4cf446c06ae7` |
| smqe | SUIUSDT 1h | 16.06% | 1.83 | 49.00 | 5.08% | Frágil / suspendida: el resultado no resiste el escrutinio. | `9d7ad0db1d295b42` |
| smqe | BNBUSDT 1h | 6.12% | 1.14 | 86.00 | 7.29% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 1.14 (objetivo >1.2), no bate a buy & hold. | `70ff57384af3d7fe` |
| smqe | ETHUSDT 1h | 5.97% | 1.37 | 40.00 | 4.67% | Frágil / suspendida: el resultado no resiste el escrutinio. | `97a5b202c9083168` |
| smqe | HYPEUSDT 1h | 4.16% | 1.69 | 15.00 | 3.13% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: no bate a buy & hold, solo 15 operaciones. | `409f70ef1c686662` |
| smqe | JUPUSDT 1h | 2.20% | 1.20 | 24.00 | 4.96% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: solo 24 operaciones. | `d0e871302d647849` |
| smqe | JUPUSDT 5m | 1.54% | 1.02 | 130.00 | 14.42% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 1.02 (objetivo >1.2). | `d5e4420c0f2fb12e` |
| smqe | XRPUSDT 1h | 1.50% | 1.04 | 100.00 | 12.19% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 1.04 (objetivo >1.2), no bate a buy & hold. | `12cac307d46702ba` |
| smqe | AVAXUSDT 1h | -1.33% | 0.97 | 91.00 | 12.58% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.97 (objetivo >1.2), no bate a buy & hold. | `d4e020ead976a627` |
| smqe | ADAUSDT 1h | -2.63% | 0.88 | 42.00 | 7.16% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.88 (objetivo >1.2). | `4085c06e69fe8351` |
| smqe | HYPEUSDT 15m | -3.26% | 0.92 | 76.00 | 11.34% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.92 (objetivo >1.2), no bate a buy & hold. | `36862310e24b319c` |
| smqe | SPXUSDT 1h | -4.23% | 0.62 | 21.00 | 4.66% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.62 (objetivo >1.2), solo 21 operaciones. | `50e947ec96e952f7` |
| smqe | DOGEUSDT 1h | -6.77% | 0.64 | 37.00 | 9.57% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.64 (objetivo >1.2). | `e086b95d285b32fe` |
| smqe | NEARUSDT 1h | -7.79% | 0.69 | 45.00 | 8.24% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.69 (objetivo >1.2), no bate a buy & hold. | `8e3535be0e16fc7e` |
| smqe | SUIUSDT 15m | -8.13% | 0.93 | 222.00 | 21.14% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.93 (objetivo >1.2). | `76853eeb7af4b544` |
| smqe | BTCUSDT 1h | -8.53% | 0.61 | 38.00 | 11.93% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.61 (objetivo >1.2), no bate a buy & hold. | `4f0b8f193070ec05` |
| smqe | LINKUSDT 1h | -12.30% | 0.46 | 41.00 | 13.72% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.46 (objetivo >1.2). | `8110fc841638b620` |
| smqe | JUPUSDT 15m | -16.82% | 0.69 | 102.00 | 23.73% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.69 (objetivo >1.2). | `2d49a851a590446d` |
| smqe | XRPUSDT 15m | -20.11% | 0.76 | 152.00 | 26.61% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.76 (objetivo >1.2), no bate a buy & hold. | `aeb6dcec82fbcb01` |
| smqe | HYPEUSDT 5m | -20.36% | 0.71 | 112.00 | 23.30% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.71 (objetivo >1.2), no bate a buy & hold. | `ae7b79caeda1606b` |
| smqe | SUIUSDT 5m | -22.55% | 0.73 | 156.00 | 28.69% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.73 (objetivo >1.2). | `d0f0aea1ecbd94e0` |
| smqe | XRPUSDT 5m | -25.38% | 0.71 | 159.00 | 26.79% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.71 (objetivo >1.2), no bate a buy & hold. | `eaa5b8be2df1ca88` |
| smqe | ETHUSDT 15m | -26.76% | 0.66 | 143.00 | 28.24% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.66 (objetivo >1.2), no bate a buy & hold. | `24358f4a3e55aba4` |
| smqe | BTCUSDT 5m | -27.47% | 0.42 | 91.00 | 30.47% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.42 (objetivo >1.2), no bate a buy & hold. | `0e9a3f7f70efb2f0` |
| smqe | BTCUSDT 15m | -27.68% | 0.45 | 85.00 | 30.05% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.45 (objetivo >1.2), no bate a buy & hold. | `835423f266c53de1` |
| smqe | SOLUSDT 15m | -27.98% | 0.76 | 247.00 | 30.04% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.76 (objetivo >1.2), no bate a buy & hold. | `28eb57a6b5b54e2a` |
| smqe | ETHUSDT 5m | -29.02% | 0.66 | 155.00 | 30.16% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.65 (objetivo >1.2), no bate a buy & hold. | `a52735f88dd0dbbf` |
| smqe | SOLUSDT 5m | -30.35% | 0.51 | 103.00 | 30.34% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.51 (objetivo >1.2). | `89f0bbaef14cbf2a` |

## Familia: minimax_multi_pair

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| Supertrend Flip (ATR-Based Trend Flip) | MP-STRAT-21 1h | -100.00% | 0.75 | 14,916.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.75 (objetivo >1.2), no bate a buy & hold. | `07a2ac70a501915c` |
| Chande Momentum Oscillator (CMO-14) Cross | MP-STRAT-22 1h | -100.00% | 0.65 | 12,260.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.65 (objetivo >1.2), no bate a buy & hold. | `25afe9a12bc2398b` |
| Aroon(25) Trend-Strength Crossover | MP-STRAT-23 1h | -100.00% | 0.62 | 7,936.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.62 (objetivo >1.2), no bate a buy & hold. | `e5e82b0940816e42` |
| Linear-Regression-Slope Cross-Sectional Ranking | MP-STRAT-24 1h | -62.10% | 0.69 | 869.00 | -68.49% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.70 (objetivo >1.2), no bate a buy & hold. | `ddd32c82043831e3` |
| Volume-Weighted MA(20) vs EMA(50) Trend | MP-STRAT-25 1h | -100.00% | 0.68 | 7,410.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.68 (objetivo >1.2), no bate a buy & hold. | `39722b250998270a` |
| Triangular Residual Reversion (ETH-Hedged Alt Basket) | MP-STRAT-26 1h | -73.41% | 0.54 | 1,591.00 | -73.86% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.54 (objetivo >1.2), no bate a buy & hold, contabilidad de cash rota en cortos. | `79770dd58abda564` |
| Percentile-Rank Decile Reversal (24h) | MP-STRAT-27 1h | -100.00% | 0.82 | 11,576.00 | -100.00% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.82 (objetivo >1.2), no bate a buy & hold. | `038f236a48e250ca` |
| RSI(14) Classic 30/70 Reference Baseline | MP-STRAT-28 1h | -99.57% | 0.63 | 3,193.00 | -99.60% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.63 (objetivo >1.2), no bate a buy & hold. | `e45572318166fdf3` |
| Basket-Residual Long-Only Reversion (OLS) | MP-STRAT-29 1h | 540.98% | 1.12 | 1,918.00 | -41.72% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.12 (objetivo >1.2), no bate a buy & hold. | `9765f573f1f7da00` |
| Correlation-Hedged Spread (SOL vs AVAX Residual) | MP-STRAT-30 1h | -74.76% | 0.66 | 1,932.00 | -76.54% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.66 (objetivo >1.2), no bate a buy & hold, contabilidad de cash rota en cortos. | `1f6ce6623a49e47f` |
| Chandelier Exit (22-Bar High - 3xATR) | MP-STRAT-31 1h | -95.77% | 0.89 | 3,562.00 | -97.51% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.89 (objetivo >1.2), no bate a buy & hold. | `c04c3ed4120761da` |
| Historical-Volatility Ratio Expansion (HV30/HV50) | MP-STRAT-32 1h | -98.09% | 0.70 | 3,132.00 | -98.16% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.70 (objetivo >1.2), no bate a buy & hold. | `9fb0c6a7c2755e6c` |
| Narrow Range 7 (NR7) Breakout | MP-STRAT-33 1h | -99.84% | 0.66 | 3,427.00 | -99.85% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.66 (objetivo >1.2), no bate a buy & hold. | `d1e28035ea5cda70` |
| Volume-Surge Momentum Breakout (2x Avg) | MP-STRAT-34 1h | -99.91% | 0.63 | 3,644.00 | -99.92% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.63 (objetivo >1.2), no bate a buy & hold. | `5174068c78c04e05` |
| Linear Regression Channel Breakout (48, +/-2 sigma) | MP-STRAT-35 1h | -99.94% | 0.66 | 4,091.00 | -99.94% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.66 (objetivo >1.2), no bate a buy & hold. | `4b92e2b2020ef15d` |
| Inverse-Vol Weighting with 48h Momentum Gate | MP-STRAT-36 1h | -50.59% | 0.74 | 911.00 | -63.96% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.74 (objetivo >1.2), no bate a buy & hold. | `dd9a57073e153575` |
| Rolling-Sharpe(168) Ranking Rotation | MP-STRAT-37 1h | -77.09% | 0.49 | 634.00 | -77.46% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.50 (objetivo >1.2), no bate a buy & hold. | `3c66ac7592e16a6e` |
| Inverse-Drawdown Defensive Rotation | MP-STRAT-38 1h | -69.45% | 0.53 | 667.00 | -72.11% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.53 (objetivo >1.2), no bate a buy & hold. | `d423919a6549cb55` |
| Correlation-Avoidance Momentum Rotation | MP-STRAT-39 1h | -70.12% | 0.58 | 633.00 | -71.95% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2), no bate a buy & hold. | `22b0896ddb656408` |
| Portfolio Volatility Targeting (Exposure Scaling) | MP-STRAT-40 1h | -72.41% | 0.58 | 834.00 | -73.30% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.58 (objetivo >1.2), no bate a buy & hold. | `0d12e599317b9458` |

## Familia: ffs

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| ffs | HYPEUSDT 5m | -5.07% | 0.85 | 44.00 | -8.24% | KILLED (window-pick) Falló: factor de beneficio 0.85 (objetivo >1.2). | `e21714e6018337ae` |
| ffs | HYPEUSDT 1h | -11.23% | 0.69 | 52.00 | -13.77% | KILLED (window-pick) Falló: factor de beneficio 0.69 (objetivo >1.2). | `c75ddd77dcff297e` |
| ffs | HYPEUSDT 15m | -11.46% | 1.00 | 305.00 | -27.69% | KILLED (window-pick) Falló: factor de beneficio 1.01 (objetivo >1.2). | `7a0dcdd7a146e941` |
| ffs | SUIUSDT 1h | -26.37% | 0.79 | 184.00 | -34.74% | KILLED (window-pick) Falló: factor de beneficio 0.79 (objetivo >1.2). | `59260cd720354f39` |
| ffs | SPXUSDT 1h | -30.33% | 0.55 | 104.00 | -35.75% | KILLED (window-pick) Falló: factor de beneficio 0.55 (objetivo >1.2). | `6916073f822ec7df` |
| ffs | ADAUSDT 1h | -35.63% | 0.85 | 389.00 | -40.57% | KILLED (window-pick) Falló: factor de beneficio 0.85 (objetivo >1.2). | `f98aed64127f130e` |
| ffs | LINKUSDT 1h | -35.91% | 0.83 | 328.00 | -37.90% | KILLED (window-pick) Falló: factor de beneficio 0.83 (objetivo >1.2). | `413474ab8e691aee` |
| ffs | SOLUSDT 1h | -37.31% | 0.80 | 348.00 | -42.42% | KILLED (window-pick) Falló: factor de beneficio 0.80 (objetivo >1.2). | `e85aa74274cd3f1e` |
| ffs | ETHUSDT 1h | -39.32% | 0.83 | 396.00 | -44.47% | KILLED (window-pick) Falló: factor de beneficio 0.83 (objetivo >1.2). | `dbd9b70e75cd84da` |
| ffs | AVAXUSDT 1h | -46.52% | 0.71 | 306.00 | -49.64% | KILLED (window-pick) Falló: factor de beneficio 0.71 (objetivo >1.2). | `cb7d8733cfbd8e46` |
| ffs | BNBUSDT 1h | -47.72% | 0.78 | 374.00 | -50.34% | KILLED (window-pick) Falló: factor de beneficio 0.77 (objetivo >1.2). | `b155825805413aa5` |
| ffs | SUIUSDT 15m | -54.38% | 0.90 | 784.00 | -62.71% | KILLED (window-pick) Falló: factor de beneficio 0.90 (objetivo >1.2). | `c70a28983cdcdd4a` |
| ffs | NEARUSDT 1h | -55.52% | 0.67 | 324.00 | -58.35% | KILLED (window-pick) Falló: factor de beneficio 0.67 (objetivo >1.2). | `3001e53cce8648a4` |
| ffs | BTCUSDT 1h | -56.28% | 0.72 | 414.00 | -57.50% | KILLED (window-pick) Falló: factor de beneficio 0.72 (objetivo >1.2). | `26f3bbd0c2251cfc` |
| ffs | XRPUSDT 1h | -58.36% | 0.69 | 393.00 | -59.74% | KILLED (window-pick) Falló: factor de beneficio 0.69 (objetivo >1.2). | `92a5bd883fec3e1f` |
| ffs | DOGEUSDT 1h | -61.58% | 0.63 | 373.00 | -64.37% | KILLED (window-pick) Falló: factor de beneficio 0.63 (objetivo >1.2). | `a9f6a20c8bdf14d6` |
| ffs | SOLUSDT 15m | -72.33% | 0.85 | 1,336.00 | -74.43% | KILLED (window-pick) Falló: factor de beneficio 0.85 (objetivo >1.2). | `dadfd123db4f8448` |
| ffs | XRPUSDT 15m | -84.17% | 0.84 | 1,386.00 | -84.36% | KILLED (window-pick) Falló: factor de beneficio 0.84 (objetivo >1.2). | `1855e3a9ca59da0b` |
| ffs | BTCUSDT 15m | -89.49% | 0.77 | 1,585.00 | -89.77% | KILLED (window-pick) Falló: factor de beneficio 0.77 (objetivo >1.2). | `8401f883c2690b1b` |
| ffs | ETHUSDT 15m | -90.39% | 0.77 | 1,590.00 | -91.31% | KILLED (window-pick) Falló: factor de beneficio 0.77 (objetivo >1.2). | `d0c8668b1a74f804` |

## Familia: pivot_box_breakout

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| botstrat | XRPUSDT 15m | 54.30% | 1.42 | 583.00 | -24.30% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `4c6b3e46b4ab1533` |
| botstrat | AVAXUSDT 1h | 52.14% | 1.53 | 147.00 | -20.73% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `d669e0c0ba73f283` |
| botstrat | BNBUSDT 1h | 52.01% | 1.86 | 150.00 | -16.40% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `d4811a881d4f0aae` |
| botstrat | SPXUSDT 1h | 39.05% | 3.11 | 31.00 | -4.13% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `69c9ed8891988006` |
| botstrat | SOLUSDT 1h | 38.98% | 1.46 | 134.00 | -9.78% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `7a080ed866c97b16` |
| botstrat | ETHUSDT 15m | 33.61% | 1.24 | 606.00 | -8.34% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `118526bf08e1de28` |
| botstrat | ETHUSDT 1h | 28.58% | 1.48 | 135.00 | -8.53% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `aa84bbc564f36008` |
| botstrat | BTCUSDT 1h | 21.44% | 1.44 | 156.00 | -4.65% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `ced9488099cac1ed` |
| botstrat | NEARUSDT 1h | 9.55% | 1.14 | 143.00 | -12.86% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.14 (objetivo >1.2). | `9e6e85ff95700ef5` |
| botstrat | BTCUSDT 15m | 7.85% | 1.08 | 641.00 | -19.23% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.08 (objetivo >1.2). | `962abff991a2470d` |
| botstrat | XRPUSDT 1h | 7.32% | 1.14 | 166.00 | -23.28% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.14 (objetivo >1.2). | `f063bb055aa6daaa` |
| botstrat | SUIUSDT 15m | 5.45% | 1.07 | 314.00 | -17.13% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.07 (objetivo >1.2). | `ea69e381a1138c25` |
| botstrat | SOLUSDT 15m | 4.89% | 1.05 | 536.00 | -18.19% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.05 (objetivo >1.2). | `fbc666a39ec615e6` |
| botstrat | DOGEUSDT 1h | -2.18% | 1.02 | 135.00 | -20.69% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.02 (objetivo >1.2). | `75c101d35f97fce0` |
| botstrat | HYPEUSDT 15m | -3.01% | 0.92 | 130.00 | -6.30% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.92 (objetivo >1.2). | `e3dcfdb0a898c6ea` |
| botstrat | SUIUSDT 1h | -6.76% | 0.87 | 65.00 | -14.02% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.87 (objetivo >1.2). | `1bf2aff96c74fa93` |
| botstrat | HYPEUSDT 1h | -7.72% | 0.54 | 29.00 | -8.68% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.54 (objetivo >1.2), solo 29 operaciones. | `00f61536cddb22a3` |
| botstrat | LINKUSDT 1h | -7.75% | 0.93 | 160.00 | -27.95% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.93 (objetivo >1.2). | `9118223dee1efba7` |
| botstrat | ADAUSDT 1h | -21.11% | 0.81 | 163.00 | -32.87% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.81 (objetivo >1.2). | `3395d8614f6f060d` |

## Familia: vwap_cvd_divergence

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| cvrmd | SOLUSDT 1h | 22.16% | 1.57 | 84.00 | -5.55% | Frágil / suspendida: el resultado no resiste el escrutinio. | `73010b20871fce71` |
| cvrmd | SUIUSDT 1h | 18.59% | 1.89 | 50.00 | -4.88% | Frágil / suspendida: el resultado no resiste el escrutinio. | `abb85af41ab820b5` |
| cvrmd | BNBUSDT 1h | 8.92% | 1.22 | 85.00 | -6.71% | Frágil / suspendida: el resultado no resiste el escrutinio. | `1e6d5ad221e0b6eb` |
| cvrmd | HYPEUSDT 1h | 4.22% | 1.73 | 15.00 | -3.08% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: solo 15 operaciones. | `6727aeb50edb9bea` |
| cvrmd | XRPUSDT 1h | 2.62% | 1.06 | 99.00 | -11.77% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 1.06 (objetivo >1.2). | `45ccfbbb288a7ea7` |
| cvrmd | AVAXUSDT 1h | 0.50% | 1.02 | 90.00 | -12.38% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 1.02 (objetivo >1.2). | `c86439c3c5534fac` |
| cvrmd | ETHUSDT 1h | 0.47% | 1.02 | 94.00 | -14.35% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 1.02 (objetivo >1.2). | `60a7947b051101c1` |
| cvrmd | HYPEUSDT 15m | -0.19% | 1.00 | 73.00 | -10.17% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 1.00 (objetivo >1.2). | `c899ab864bda4c18` |
| cvrmd | SUIUSDT 15m | -2.96% | 0.98 | 221.00 | -19.24% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.99 (objetivo >1.2). | `49f69acae3c5a42f` |
| cvrmd | SPXUSDT 1h | -4.12% | 0.65 | 21.00 | -4.56% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.65 (objetivo >1.2), solo 21 operaciones. | `aa84ff4de9e1dbd9` |
| cvrmd | NEARUSDT 1h | -6.45% | 0.86 | 81.00 | -8.97% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.86 (objetivo >1.2). | `2a295b1756338181` |
| cvrmd | ADAUSDT 1h | -6.65% | 0.87 | 89.00 | -14.29% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.87 (objetivo >1.2). | `431127ec50f96e16` |
| cvrmd | LINKUSDT 1h | -13.02% | 0.76 | 97.00 | -17.54% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.76 (objetivo >1.2). | `f483544f77f343d0` |
| cvrmd | BTCUSDT 1h | -13.54% | 0.74 | 94.00 | -18.37% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.74 (objetivo >1.2). | `991949ff7ed940fe` |
| cvrmd | DOGEUSDT 1h | -14.14% | 0.65 | 73.00 | -17.78% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.65 (objetivo >1.2). | `3f8c5dd54278825c` |
| cvrmd | XRPUSDT 15m | -26.75% | 0.86 | 343.00 | -31.42% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.86 (objetivo >1.2). | `2438df16b5088ee8` |
| cvrmd | SOLUSDT 15m | -40.26% | 0.77 | 341.00 | -43.37% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.77 (objetivo >1.2). | `d72c3cf61c7f4e85` |
| cvrmd | ETHUSDT 15m | -48.82% | 0.73 | 384.00 | -51.00% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.73 (objetivo >1.2). | `ce36ef3b97778d5d` |
| cvrmd | BTCUSDT 15m | -65.61% | 0.60 | 398.00 | -66.05% | Frágil / suspendida: el resultado no resiste el escrutinio. Falló: factor de beneficio 0.60 (objetivo >1.2). | `826345c6710870f5` |

## Familia: cien

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| id=11 | BTCUSDT 1h | -79.13% | 0.62 | 611.00 | -80.26% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.62 (objetivo >1.2). | `fa731bf9edfab615` |
| id=12 | ETHUSDT 1h | -67.09% | 0.78 | 660.00 | -68.34% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.78 (objetivo >1.2). | `9aa8fa09685aa5fc` |
| id=13 | SOLUSDT 1h | -94.71% | 0.74 | 1,480.00 | -95.84% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.74 (objetivo >1.2). | `05ffda4a157f02ea` |
| id=15 | SUIUSDT 1h | -9.73% | 1.00 | 123.00 | -14.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.00 (objetivo >1.2). | `097890ec766df229` |
| id=17 | ARBUSDT 15m | -96.01% | 0.63 | 3,410.00 | -96.30% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.63 (objetivo >1.2). | `6a42fda9e8858d0d` |
| id=2 | ETHUSDT 4h | 71.55% | 1.19 | 1,905.00 | -17.33% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.19 (objetivo >1.2). | `b4df74e9d51b6b8c` |
| id=3 | SOLUSDT 1d | 5.86% | 4.40 | 11.00 | -2.60% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 11 operaciones. | `1b0691b940662427` |
| id=4 | XRPUSDT 1h | -99.96% | 0.66 | 2,846.00 | -99.96% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.66 (objetivo >1.2). | `bcc61b72e4f1dda4` |
| id=41 | BTCUSDT 1h | -85.35% | 0.52 | 2,342.00 | -85.53% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.52 (objetivo >1.2). | `478fa71886cadf22` |
| id=46 | SUIUSDT 1h | 39.38% | 1.12 | 586.00 | -29.80% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.12 (objetivo >1.2). | `7d3fd97807724819` |
| id=5 | BNBUSDT 1d | 9.43% | 4.33 | 16.00 | -6.36% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: solo 16 operaciones. | `0c7c4876c8b8aeb7` |
| id=71 | BTCUSDT 1h | -99.51% | 0.60 | 3,357.00 | -99.52% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.60 (objetivo >1.2). | `ff6127ca54348757` |
| id=84 | XRPUSDT 1h | -65.17% | 0.92 | 466.00 | -78.30% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.92 (objetivo >1.2). | `d61c6b69493f23b8` |
| id=89 | BTCUSDT 4h | 125.06% | 1.29 | 232.00 | -32.40% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `a97efa474437e952` |

## Familia: scalp_wave

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| scalpwave | QQQ 1d | 8.35% | 1.93 | 17.00 | -66.61% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: solo 17 operaciones. | `032c0fe2d4dfce9e` |
| scalpwave | SPY 1d | -2.74% | 0.81 | 21.00 | -68.12% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.81 (objetivo >1.2), solo 21 operaciones. | `37b7af84e45bb772` |
| scalpwave | BTCUSDT 1m | -71.66% | 0.73 | 1,139.00 | -90.66% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.73 (objetivo >1.2). | `796579b77d6df8c0` |
| scalpwave | SOLUSDT 1m | -88.26% | 0.72 | 1,871.00 | -96.23% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.72 (objetivo >1.2). | `628e8d2fdd6fcbb9` |
| scalpwave | SUIUSDT 1m | -93.20% | 0.75 | 2,548.00 | -97.89% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.75 (objetivo >1.2). | `28735e7746de83ac` |
| scalpwave | HYPEUSDT 15m | -96.36% | 0.82 | 2,589.00 | -99.00% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.82 (objetivo >1.2). | `17e31ae19837a1ec` |
| scalpwave | HYPEUSDT 1m | -97.95% | 0.70 | 2,804.00 | -99.34% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.70 (objetivo >1.2). | `772e4214494ba358` |
| scalpwave | HYPEUSDT 5m | -99.41% | 0.73 | 4,352.00 | -99.81% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.73 (objetivo >1.2). | `5a84a94cb0db4941` |
| scalpwave | SUIUSDT 15m | -99.73% | 0.86 | 5,627.00 | -99.93% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.86 (objetivo >1.2). | `2d4064eeea7e9785` |
| scalpwave | SUIUSDT 5m | -100.00% | 0.81 | 8,705.00 | -100.00% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.81 (objetivo >1.2). | `fd8301a9c82108cd` |
| scalpwave | BTCUSDT 15m | -100.00% | 0.73 | 10,940.00 | -100.00% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.73 (objetivo >1.2). | `33298ec622bfbd25` |
| scalpwave | SOLUSDT 15m | -100.00% | 0.82 | 10,477.00 | -100.00% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.82 (objetivo >1.2). | `b99fd9a5ef57871c` |
| scalpwave | BTCUSDT 5m | -100.00% | 0.66 | 15,512.00 | -100.00% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.66 (objetivo >1.2). | `e5e63789aa7b881b` |
| scalpwave | SOLUSDT 5m | -100.00% | 0.78 | 16,008.00 | -100.00% | KILLED (todas las celdas pierden a coste repo Y a coste cero: la senal es antipredictiva) Falló: factor de beneficio 0.78 (objetivo >1.2). | `a3ba999fbaa607f5` |

## Familia: trend_ema_adx

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| emaadx | LINKUSDT 1h | 168.68% | 1.14 | 226.00 | 34.69% | KILLED Falló: no bate a buy & hold. | `d91d4860ad35c60d` |
| emaadx | ETHUSDT 1h | 89.29% | 1.11 | 288.00 | 32.19% | KILLED Falló: no bate a buy & hold. | `1dd3ec2f1f5c1200` |
| emaadx | HYPEUSDT 1h | -1.20% | 0.98 | 33.00 | 29.78% | KILLED Falló: no bate a buy & hold. | `b301ee09abb758d6` |
| emaadx | NEARUSDT 1h | -6.69% | 0.99 | 207.00 | 49.43% | KILLED Falló: no bate a buy & hold. | `7d13b9d8f0bce6a4` |
| emaadx | AVAXUSDT 1h | -9.61% | 0.98 | 213.00 | 44.28% | KILLED Falló: no bate a buy & hold. | `8af35224ae3770d5` |
| emaadx | SUIUSDT 1h | -16.49% | 0.91 | 104.00 | 45.61% | KILLED | `1367b3a30728f9be` |
| emaadx | ADAUSDT 1h | -19.93% | 0.95 | 247.00 | 57.02% | KILLED Falló: no bate a buy & hold. | `6250f711eafd3696` |
| emaadx | BNBUSDT 1h | -23.79% | 0.92 | 245.00 | 60.83% | KILLED Falló: no bate a buy & hold. | `19873d70ce87189b` |
| emaadx | XRPUSDT 1h | -29.58% | 0.96 | 270.00 | 67.93% | KILLED Falló: no bate a buy & hold. | `f49cb9cb80c36ac3` |
| emaadx | SOLUSDT 1h | -53.15% | 0.82 | 233.00 | 77.80% | KILLED Falló: no bate a buy & hold. | `77dfda43aca269c7` |
| emaadx | SPXUSDT 1h | -56.80% | 0.68 | 58.00 | 64.86% | KILLED Falló: no bate a buy & hold. | `7f4ef32199ee451b` |
| emaadx | BTCUSDT 1h | -67.44% | 0.80 | 312.00 | 74.04% | KILLED Falló: no bate a buy & hold. | `041e85cf248622b1` |
| emaadx | DOGEUSDT 1h | -79.41% | 0.70 | 228.00 | 80.04% | KILLED Falló: no bate a buy & hold. | `b041915046dd6473` |

## Familia: qs097

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| card=BTCUSDT | BTCUSDT 1h | -9.22% | 0.90 | 332.00 | -16.73% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.90 (objetivo >1.2). | `2053d078008e9ba3` |
| card=BTCUSDT | BTCUSDT 15m | -23.83% | 0.61 | 167.00 | -25.05% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.61 (objetivo >1.2). | `7bfdf5fec22dc920` |
| card=ETHUSDT | ETHUSDT 1h | 25.99% | 1.23 | 306.00 | -16.03% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `c07e26b442263679` |
| card=ETHUSDT | ETHUSDT 15m | -22.85% | 0.79 | 353.00 | -25.02% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.79 (objetivo >1.2). | `9f388abb917f9538` |
| card=HYPEUSDT | HYPEUSDT 1h | 10.55% | 1.18 | 162.00 | -12.03% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.18 (objetivo >1.2). | `6f5ec1d20c40a815` |
| card=HYPEUSDT | HYPEUSDT 15m | -21.58% | 0.68 | 240.00 | -25.10% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.68 (objetivo >1.2). | `29e0c4dfb1e15619` |
| card=JUPUSDT | JUPUSDT 1h | -6.98% | 0.85 | 158.00 | -16.31% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.85 (objetivo >1.2). | `58d3c47abbc41ee5` |
| card=JUPUSDT | JUPUSDT 15m | -22.69% | 0.69 | 268.00 | -25.04% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.69 (objetivo >1.2). | `3a9dfc9747761b52` |
| card=SOLUSDT | SOLUSDT 1h | -6.08% | 0.92 | 181.00 | -18.63% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.92 (objetivo >1.2). | `a0e52120fc8bb050` |
| card=SOLUSDT | SOLUSDT 15m | -15.80% | 0.90 | 445.00 | -25.03% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.90 (objetivo >1.2). | `d5be17501172e803` |
| card=SUIUSDT | SUIUSDT 1h | 26.08% | 1.19 | 295.00 | -16.23% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.19 (objetivo >1.2). | `69d9e9bb940152d6` |
| card=SUIUSDT | SUIUSDT 15m | -23.71% | 0.70 | 335.00 | -25.05% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.70 (objetivo >1.2). | `3d5e11570a5b19d5` |

## Familia: trend_hma_simple

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| card=1000PEPEUSDT | 1000PEPEUSDT 1h | -12.14% | 0.91 | 123.00 | 43.14% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.91 (objetivo >1.2). | `78a537a28461a8b1` |
| card=ARBUSDT | ARBUSDT 1h | -28.53% | 0.73 | 114.00 | 37.65% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.73 (objetivo >1.2). | `ad4b85891b38412e` |
| card=BTCUSDT | BTCUSDT 1h | 5.10% | 1.08 | 112.00 | 19.16% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.08 (objetivo >1.2). | `a65edc089583d7ba` |
| card=ETHUSDT | ETHUSDT 1h | 48.33% | 1.01 | 2,298.00 | 69.28% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.01 (objetivo >1.2). | `13330a919c10aa61` |
| card=HYPEUSDT | HYPEUSDT 1h | 58.64% | 1.38 | 113.00 | 27.05% | Rechazada: ninguna de sus celdas pasó todos los controles. | `42112ba7c8fb645a` |
| card=JUPUSDT | JUPUSDT 1h | 28.86% | 1.21 | 111.00 | 25.23% | Rechazada: ninguna de sus celdas pasó todos los controles. | `1a6bb9db8dd667cf` |
| card=NVDAUSDT | NVDAUSDT 1h | -2.62% | 0.96 | 125.00 | 23.44% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.96 (objetivo >1.2). | `ccf61acf9dc2f912` |
| card=SOLUSDT | SOLUSDT 1h | 119.15% | 1.01 | 2,011.00 | 78.93% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.01 (objetivo >1.2). | `11e4de79af6387e7` |
| card=SPCXUSDT | SPCXUSDT 1h | -25.55% | 0.77 | 120.00 | 41.92% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.76 (objetivo >1.2). | `671cf42e5afe8d9a` |
| card=SUIUSDT | SUIUSDT 1h | -4.07% | 0.96 | 113.00 | 39.63% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.96 (objetivo >1.2). | `5dee529d084895d9` |
| card=XRPUSDT | XRPUSDT 1h | 19.63% | 1.23 | 104.00 | 15.87% | Rechazada: ninguna de sus celdas pasó todos los controles. | `210cbba80b469256` |

## Familia: llm_pack_shortlist

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| 168-bar breakout | BTCUSDT 1h | 367.97% | 2.54 | 161.00 | -21.40% | Candidata: pasa filtros, pero falta confirmación en datos futuros. | `62468f4aaf6ede7a` |
| Donchian breakout | BTCUSDT 1h | 113.71% | 1.37 | 430.00 | -21.39% | Candidata: pasa filtros, pero falta confirmación en datos futuros. | `758e39eb9d13681a` |
| Donchian chandelier | JUPUSDT 1h | -1.56% | 1.01 | 299.00 | -17.05% | KILLED (gate completo) | `0a50a498888f4e76` |
| EMA cross | ETHUSDT 1h | 444.70% | 1.36 | 1,134.00 | -29.13% | KILLED (OOS PF bajo el gate) | `4605b2b4d2607fc0` |
| Hour-of-day filter | JUPUSDT 1h | 15.82% | 1.26 | 97.00 | -15.31% | KILLED (concentracion) | `19e3ac2f0e90cad2` |
| Keltner con RSI | HYPEUSDT 1h | 40.31% | 1.60 | 128.00 | -9.87% | KILLED (concentracion) | `41826481d4dfbdeb` |
| Price-funding divergence | SUIUSDT 1h | 21.00% | 1.25 | 153.00 | -12.01% | KILLED (OOS PF bajo el gate) | `2238dab3387fa706` |
| Range expansion | SOLUSDT 1h | 40.94% | 1.25 | 533.00 | -17.25% | KILLED (OOS PF bajo el gate) | `14bf1f0ec9b63682` |
| Regression slope | SOLUSDT 1h | 354.99% | 1.26 | 1,096.00 | -26.50% | KILLED (OOS PF bajo el gate) | `805f2d1edbbd61fc` |
| Sunday-to-Monday reversion | ETHUSDT 1h | 37.53% | 1.45 | 128.00 | -20.05% | KILLED (concentracion) | `04c2ae793f3fcb97` |

## Familia: qwen_cards

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| CARD1 | CARD1 1h | 15.39% | 1.02 | — | 58.22% | Rechazada antes de correr: el pack no era portable. Falló: factor de beneficio 1.02 (objetivo >1.2). | `0f23886c0607a21a` |
| CARD10 | CARD10 1h | 0.50% | 1.00 | — | 53.62% | Rechazada antes de correr: el pack no era portable. Falló: factor de beneficio 1.00 (objetivo >1.2). | `1261a609ec97809c` |
| CARD2 | CARD2 1h | 63.01% | 1.09 | — | 37.58% | Rechazada antes de correr: el pack no era portable. Falló: factor de beneficio 1.09 (objetivo >1.2). | `76955428d8de4012` |
| CARD3 | CARD3 1h | 112.74% | 1.74 | — | 24.79% | Rechazada antes de correr: el pack no era portable. | `beec2fbb495b611b` |
| CARD4 | CARD4 1h | -18.94% | 0.96 | — | 102.75% | Rechazada antes de correr: el pack no era portable. Falló: factor de beneficio 0.96 (objetivo >1.2). | `f8afa8673577bf59` |
| CARD9 | CARD9 1h | -93.70% | 0.53 | — | 118.83% | Rechazada antes de correr: el pack no era portable. Falló: factor de beneficio 0.53 (objetivo >1.2). | `abea6c8039307385` |

## Familia: htffvg

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| card=BTCUSDT | BTCUSDT 15m | -39.00% | 0.91 | 616.00 | -50.00% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.91 (objetivo >1.2). | `5e2e3e1ef9a7a9e4` |
| card=ETHUSDT | ETHUSDT 15m | 12.31% | 1.02 | 630.00 | -34.36% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.02 (objetivo >1.2). | `96cffffa95971b6c` |
| card=HYPEUSDT | HYPEUSDT 15m | 2.12% | 1.01 | 204.00 | -15.59% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.01 (objetivo >1.2). | `f955da402137a517` |
| card=JUPUSDT | JUPUSDT 15m | 0.97% | 1.01 | 239.00 | -16.84% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.01 (objetivo >1.2). | `9088049ac73854f7` |
| card=SOLUSDT | SOLUSDT 15m | -11.30% | 0.99 | 898.00 | -57.90% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.99 (objetivo >1.2). | `fd9ff01e8a1ed64e` |
| card=SUIUSDT | SUIUSDT 15m | -33.87% | 0.83 | 290.00 | -40.75% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.83 (objetivo >1.2). | `25fe2506aa724b78` |

## Familia: smqe11

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| smqe11 | SUIUSDT 1h | 15.06% | 1.66 | 53.00 | 5.52% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `4f94171ebf5f3ae7` |
| smqe11 | SOLUSDT 1h | 14.99% | 1.42 | 84.00 | 7.99% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `2bdc4afdf0d51f93` |
| smqe11 | XRPUSDT 1h | 0.90% | 1.02 | 102.00 | 12.91% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.02 (objetivo >1.2). | `97ae6b95c151a649` |
| smqe11 | ETHUSDT 1h | -2.11% | 0.95 | 94.00 | 15.56% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.95 (objetivo >1.2). | `b21cd3f646b96d1b` |
| smqe11 | BTCUSDT 1h | -16.59% | 0.69 | 98.00 | 20.63% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.69 (objetivo >1.2). | `c4849cd3e89641e2` |

## Familia: fvg_system

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| BTCCOARSE | BTCCOARSE 15m | -0.90% | 1.26 | 28.00 | -2.73% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 28 operaciones. | `7924a180df2bbb96` |
| BTCFINE | BTCFINE 15m | -0.59% | 1.33 | 28.00 | -2.91% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: solo 28 operaciones. | `7dfd3c4de2f6765e` |
| BTCNOSESS | BTCNOSESS 15m | -19.29% | 0.73 | 126.00 | -20.03% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.74 (objetivo >1.2). | `bc3d3dc1af3fcd47` |
| ETHFINE | ETHFINE 15m | -3.73% | 0.86 | 34.00 | -5.35% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.86 (objetivo >1.2). | `fdf4391a289b3fd6` |

## Familia: grid_neutral

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| XRP delta-neutral grid v1 (10k, 0.25x/lvl) | XRPUSDT 15m | 1,598.19% | 1.50 | 5,888.00 | 10.18% | KILLED (resolucion 1m: PF 0.93 vs 1.30 en el OOS 2023+; sonda _xrp_1m_resolution.py) | `295c21687960fadd` |
| XRP delta-neutral grid v2 (25 USDT x 10x) | XRPUSDT 15m | 9.39e+06% (valor degenerado: no citar) | 1.31 | 5,975.00 | 43.42% | KILLED (resolucion 1m: PF 0.93 vs 1.30 en el OOS 2023+; sonda _xrp_1m_resolution.py) | `fe5c359a22c8dffe` |
| xrpneutral1m | XRPUSDT 15m | -74.20% | 0.93 | 3,018.00 | 81.46% | KILLED (el mismo libro resuelto en 1m cae bajo PF 1 en el OOS; artefacto 18d686932bf06f78) Falló: factor de beneficio 0.93 (objetivo >1.2). | `18d686932bf06f78` |

## Familia: prespecified_candidates

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| cand7 | BASKET5 1h | 9.40% | 1.17 | 90.00 | 17.97% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.17 (objetivo >1.2). | `1db9ee78678fd8fe` |
| cand7 | SOLUSDT 1h | 2.92% | 1.58 | 33.00 | 1.75% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `d58e61d3ec1d702c` |
| cand7 | ETHUSDT 1h | -4.87% | 0.37 | 38.00 | 5.25% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 0.37 (objetivo >1.2). | `7f09a78aede368e6` |

## Familia: xs_factor

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| AUTOCORR | AUTOCORR 1h | -89.73% | 0.82 | 420.00 | -90.74% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.82 (objetivo >1.2). | `78599c8a2cdd0982` |
| LOWVOL | LOWVOL 1h | -45.94% | 1.15 | 65.00 | -84.41% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.15 (objetivo >1.2). | `5c5cbbe6443fb391` |
| SKEW | SKEW 1h | -26.09% | 1.04 | 209.00 | -100.25% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.04 (objetivo >1.2). | `e16e629bed05c39f` |

## Familia: trend_magic_cci_atr

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| trendmagic | BTCUSDT 1h | -51.25% | 1.02 | 1,850.00 | -87.10% | KILLED (PF ~1.0-1.03 en BTC 1h, ETH 1h, SOL 1h; pierde a B&H por ordenes de magnitud; DD -87% a -97%; 20/20 tests sintet Falló: factor de beneficio 1.02 (objetivo >1.2). | `085e536ae4030ac6` |
| trendmagic | ETHUSDT 1h | -83.65% | 1.01 | 1,884.00 | -96.83% | KILLED (PF ~1.0-1.03 en BTC 1h, ETH 1h, SOL 1h; pierde a B&H por ordenes de magnitud; DD -87% a -97%; 20/20 tests sintet Falló: factor de beneficio 1.01 (objetivo >1.2). | `4fb6caeedeb2172f` |
| trendmagic | SOLUSDT 1h | -90.28% | 1.03 | 1,632.00 | -93.86% | KILLED (PF ~1.0-1.03 en BTC 1h, ETH 1h, SOL 1h; pierde a B&H por ordenes de magnitud; DD -87% a -97%; 20/20 tests sintet Falló: factor de beneficio 1.03 (objetivo >1.2). | `ab2fca42179d99c9` |

## Familia: xs_relative_value

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| DDRELAY | DDRELAY 1h | -27.31% | 0.84 | 61.00 | -34.13% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.84 (objetivo >1.2). | `05f467361fa13783` |
| VOLCOMP | VOLCOMP 1h | -23.37% | 1.03 | 239.00 | -82.56% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 1.03 (objetivo >1.2). | `bbd4ed10c0aa6f43` |

## Familia: smcrot

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| smcrot | BTCUSDT 1h | 2,888.85% | 1.00 | 1,291.00 | -87.59% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `fe5a56729494fc4a` |

## Familia: portfolio_momentum

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| Pure Equal Weight Momentum | PORTFOLIO 1h | 1,230.74% | 1.13 | 317.00 | -79.79% | KILLED (concentracion: top-5 > 100% del PnL) Falló: factor de beneficio 1.13 (objetivo >1.2). | `4219f0cd0da94225` |

## Familia: ml4tfund

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| ml4tfund | PERP19 8h | 109.55% | 1.06 | 13,134.00 | -36.77% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. Falló: factor de beneficio 1.06 (objetivo >1.2). | `f0e225b94e3cf2df` |

## Familia: ewexh

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| ewexh | BTCUSDT 1h | 76.24% | 1.02 | 25,212.00 | -70.35% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `96aed6736762e30d` |

## Familia: rsi_mean_reversion

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| rsimr | SOLUSDC 1h | 11.49% | 1.32 | 60.00 | -14.03% | NO PASA (mitades inestables) Falló: no bate a buy & hold. | `112aff3a78f78d28` |

## Familia: ml_cross_sectional

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| xsml | XSML8 1h | -5.07% | 0.93 | 371.00 | -14.84% | KILLED (PF ex-cost 0.897 OOS con 1116 trades; el control SIN costes es marginalmente POSITIVO: kill por coste de giro; 1 Falló: factor de beneficio 0.93 (objetivo >1.2). | `ca7c886dea55eba4` |

## Familia: xs_funding_filter

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| FUNDGATE | FUNDGATE 1h | -18.32% | 0.92 | 57.00 | -43.84% | Rechazada: ninguna de sus celdas pasó todos los controles. Falló: factor de beneficio 0.92 (objetivo >1.2). | `f8c556f2a7d194c3` |

## Familia: capfloor

| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |
|---|---|---:|---:|---:|---:|---|---|
| capfloor | BTCUSDT 1h | -95.10% | 0.85 | 2,526.00 | -95.10% | Sin veredicto: solo se midió; no se aplicó la batería de aprobación. | `7307a53a5c0fea78` |

