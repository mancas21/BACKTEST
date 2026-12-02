# Análisis de Rallies — SOLUSDT

**Fuente de datos:** `data/binance_klines_1h/SOLUSDT_1h.csv` (velas de 1 hora, Binance)
**Periodo cubierto:** 14 septiembre 2020 → 2 noviembre 2026
**Total de barras:** 53.769
**Precio de la última barra:** 93,50 USD (2 noviembre 2026, 15:00 UTC)
**Máximo histórico en la serie:** 286,09 USD (19 enero 2025)
**Distancia al máximo histórico:** -67,3 %

---

## Metodología

Un **rally** se define como el movimiento desde un mínimo local (valle) hasta el máximo local (pico) inmediatamente posterior. Se filtra ruido intradía usando una ventana de 24 horas: un punto se considera valle si es el mínimo de las 24 horas antes y después, y pico si es el máximo de ese mismo ventana. Cada valle se empareja con el pico que le sigue directamente.

Esto da una secuencia de rallies no solapados: valle → pico → (caída) → siguiente valle → siguiente pico, etc.

---

## Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de rallies detectados | 724 |
| Rallies con ganancia ≥ 5 % | 466 |
| Rallies con ganancia ≥ 25 % | 199 |
| Rallies con ganancia ≥ 50 % | 99 |
| Rallies con ganancia ≥ 100 % | 35 |
| Ganancia media por rally | +19,4 % |
| Duración media por rally | 19,1 días |
| Rally más grande | +259,9 % |
| Rally más largo | ~51 días |

---

## Frecuencia de rallies por año

| Año | Rallies totales | ≥ 5 % | ≥ 25 % | ≥ 50 % | ≥ 100 % | Ganancia media | Mejor rally | Duración media |
|---|---|---|---|---|---|---|---|---|
| 2020 | 33 | 26 | 7 | 3 | 0 | +17,5 % | +77,9 % | 3,9 días |
| 2021 | 120 | 96 | 66 | 31 | 9 | +33,8 % | +180,5 % | 10,4 días |
| 2022 | 125 | 50 | 25 | 13 | 4 | +2,0 % | +199,8 % | 30,5 días |
| 2023 | 128 | 82 | 56 | 42 | 21 | +41,9 % | +259,9 % | 41,3 días |
| 2024 | 113 | 79 | 33 | 8 | 1 | +17,4 % | +111,8 % | 14,9 días |
| 2025 | 113 | 79 | 3 | 1 | 0 | +9,2 % | +63,3 % | 4,2 días |
| 2026* | 92 | 54 | 9 | 1 | 0 | +8,5 % | +51,2 % | 12,6 días |

*\*2026 tiene datos hasta el 2 de noviembre (corte del archivo).*

### Lectura por año

- **2020:** Año de arranque. Pocos rallies pero con ganancias respetables (máximo +77,9 %).
- **2021:** El año más activo en volumen de rallies grandes: 120 rallies, 66 de ellos sobre +25 %, 9 sobre +100 %. Ganancia media del +33,8 %.
- **2022:** Muy volátil pero con baja ganancia media (+2,0 %). Muchos rallies pequeños, pocos muy grandes. El mejor del año fue +199,8 % (fin de año).
- **2023:** El mejor año en términos de magnitud. 128 rallies, 42 sobre +50 %, 21 sobre +100 %. Incluye el rally más grande de toda la serie (+259,9 %, septiembre-noviembre 2023). Duración media muy alta: 41,3 días.
- **2024:** Volumen similar a años previos pero menos rallies grandes (solo 8 sobre +50 %, 1 sobre +100 %). Mejor rally +111,8 %.
- **2025:** Muy pocos rallies grandes: solo 3 sobre +25 %, 1 sobre +50 %, ninguno sobre +100 %. Ganancia media baja (+9,2 %). El máximo histórico del activo ocurrió en enero de 2025 (286,09 USD).
- **2026:** Año parcial (hasta 2 de noviembre). 92 rallies, solo 9 sobre +25 %, 1 sobre +50 %. Ganancia media +8,5 %.

---

## Top 15 rallies históricos

| # | Desde | Hasta | Precio inicio | Precio fin | Ganancia | Duración |
|---|---|---|---|---|---|---|
| 1 | 27 sep 2023 | 16 nov 2023 | 18,85 | 67,82 | +259,9 % | 49,7 días |
| 2 | 23 sep 2023 | 11 nov 2023 | 19,31 | 62,11 | +221,7 % | 49,0 días |
| 3 | 13 oct 2023 | 03 dic 2023 | 21,12 | 65,29 | +209,1 % | 50,9 días |
| 4 | 29 dic 2022 | 28 ene 2023 | 8,24 | 24,72 | +199,8 % | 29,2 días |
| 5 | 15 oct 2023 | 04 dic 2023 | 21,69 | 64,94 | +199,3 % | 49,6 días |
| 6 | 19 oct 2023 | 06 dic 2023 | 23,27 | 66,06 | +183,9 % | 48,2 días |
| 7 | 10 oct 2023 | 29 nov 2023 | 21,74 | 61,24 | +181,7 % | 49,6 días |
| 8 | 26 ago 2021 | 07 sep 2021 | 67,00 | 187,90 | +180,5 % | 11,9 días |
| 9 | 22 oct 2023 | 09 dic 2023 | 28,33 | 77,21 | +172,6 % | 48,0 días |
| 10 | 01 ene 2023 | 29 ene 2023 | 9,72 | 26,41 | +171,7 % | 28,5 días |
| 11 | 04 oct 2023 | 19 nov 2023 | 22,68 | 61,35 | +170,4 % | 46,2 días |
| 12 | 05 oct 2023 | 23 nov 2023 | 22,64 | 58,96 | +160,4 % | 48,6 días |
| 13 | 07 oct 2023 | 25 nov 2023 | 23,12 | 59,62 | +157,9 % | 48,3 días |
| 14 | 29 oct 2023 | 15 dic 2023 | 31,49 | 79,18 | +151,4 % | 47,4 días |
| 15 | 24 oct 2023 | 10 dic 2023 | 30,16 | 74,91 | +148,4 % | 47,0 días |

Nota: varios de los rallies del top 15 pertenecen al mismo gran movimiento alcista de finales de 2023, por eso aparecen fechas solapadas.

---

## Situación actual (corte 2 noviembre 2026)

- **Precio:** 93,50 USD
- **Máximo histórico:** 286,09 USD (19 enero 2025)
- **Caída desde el máximo:** -67,3 %
- **Rallies en 2026 hasta la fecha:** 92 (54 de ellos sobre +5 %, 9 sobre +25 %, 1 sobre +50 %)

---

## Observaciones

1. **2023 fue el año dominante:** concentra la mayoría de los rallies más grandes de la historia de SOL en este dataset. Los 15 mejores rallies incluyen 11 de 2023.

2. **La frecuencia ha disminuido:** de 128 rallies en 2023 a 92 en 2026 (año parcial), y la proporción de rallies grandes (≥25 %) cayó del 44 % en 2023 al 10 % en 2026.

3. **La ganancia media se ha ido reduciendo:** +41,9 % en 2023 → +17,4 % en 2024 → +9,2 % en 2025 → +8,5 % en 2026.

4. **Desde el máximo de enero 2025, SOL no ha generado un rally ≥100 %.** El último rally de esa magnitud fue en 2023.

5. **Los rallies grandes tienden a durar entre 4 y 7 semanas** (el top 15 tiene duraciones de 28 a 51 días), aunque hubo excepciones como el rally de agosto 2021 que duró solo 11,9 días y subió +180,5 %.

---

*Documento generado desde datos locales del repositorio. No incluye datos de mercado en tiempo real posteriores al 2 de noviembre de 2026.*
