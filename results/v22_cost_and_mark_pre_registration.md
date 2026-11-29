# Pre-registro v2.2 — calibración de coste de stop y mark price

- **Fecha:** 2026-11-29 (UTC)
- **Commit de pre-registro:** `0bf84de`
- **Estado:** PRE-REGISTRADO, antes de cualquier corrida de calibración bajo esta política.
- **Alcance:** sustituir `slip_stop_mult=3.0` (PLACEHOLDER) por el valor medido, y
  permitir que G9 use `mark_mae` y `mmr` por tier. No cambia los 11 bps RT de gate
  ni el resolvedor por símbolo.

## 1. Especificación (congelada antes de ver resultados)

- **Población:** siete símbolos con klines públicos (BTC, ETH, SOL, XRP, SUI, HYPE)
  + el peor 48h propio de cada símbolo.
- **Windows de stress fijos:** mayo 2021, colapso 2022-05→07, cascada 2025-10-09→13
  (`GATES_AND_RULES.md`, audit F5 de `STRATEGY_GENERATOR_PROMPT_v2_audit...`).
- ** Proxy:** stop situado en el extremo de la barra anterior; se cuenta solo si
  el siguiente open lo atraviesa. 1m desde 2023-01-01, 1h para 2021/2022
  (el vault 1m no cubre esos años).
- **Denominador:** `base_slip_bps = 0.5`, que es lo que el multiplicador escala en
  `size_aware_cost_ret` / `cost_bps`. **No** el spread cotizado.
- **Estimador:** por símbolo, `max(p95_gap_bps de sus windows) / 0.5`; agregado =
  p75 de esos ratios.

## 2. Grid (congelado)

| Parámetro | Valores |
|---|---|
| símbolos | BTC, ETH, SOL, XRP, SUI, HYPE |
| tf | 1m (2023+) / 1h (2021/22) |
| cuantiles | p50, p95, p99, max |
| agregación | mediana, p75 de los ratios por símbolo |
| regla de decisión | `slip_stop_mult = p75`, redondeado a 2 decimales |

## 3. Gates y decisión (congelados)

- Si el valor medido queda en `[2.0, 5.0]`, sustituye el placeholder.
- Si sale de ese rango, **no se aplica**: se publica el informe y se abre revisión.
- El coste RT de gate sigue siendo `max(11 bps, RT medido por símbolo)`; este
  cambio solo afecta al multiplicador de salidas por stop.
- `mmr` por tier: tabla conservadora declarada, escalada por notional de la
  posición; si el engine no declara notional, se usa `mmr=0.005` como hoy.
- `mark_mae`: solo se usa si el artefacto trae mark-price klines del símbolo;
  en caso contrario G9 mantiene MAE de último precio y lo declara.

## 4. Holdout bloqueado

- **Holdout:** la cascada de 2025-10-10/11 se mantiene como ventana de validación
  final: se mide, pero **no se usa para elegir** el multiplicador (la elección es
  p75 de todos los símbolos). Una sola consulta, registrada aquí.
- Cualquier consulta posterior al holdout se cuenta en este archivo.

## 5. Resultado (se rellena DESPUÉS de la corrida)

- Artefacto de calibración: `results/stop_slip_calibration_2026-11-29.json`
- n = 889 observaciones de gap; gap p95 = 0,883 bps; p99 = 1,367 bps.
- Ratios por símbolo: mediana 1,88 · p75 **3,09** → dentro de `[2,5]`.
- **Decisión:** `slip_stop_mult = 3.09`. Placeholder 3,0 queda confirmado y
  sustituido por valor medido.
- Consultas al holdout: 1 (la de esta corrida).

## 6. Re-calibración de la batería

Tras este cambio (y el de mark/mmr) la política v2.2 queda congelada. Solo
entonces se re-correrá el nulo y la curva `power_by_t` bajo esa política final.
Los veredictos del corpus no se re-evalúan retroactivamente.
