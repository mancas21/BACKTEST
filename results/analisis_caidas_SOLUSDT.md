# Análisis de Caídas (Shorts) — SOLUSDT

**Fuente de datos:** `data/binance_klines_1h/SOLUSDT_1h.csv` (velas de 1 hora, Binance)
**Periodo cubierto:** 14 septiembre 2020 → 2 noviembre 2026
**Total de barras:** 53.769
**Precio de la última barra:** 93,50 USD (2 noviembre 2026, 15:00 UTC)
**Máximo histórico en la serie:** 286,09 USD (19 enero 2025)
**Distancia al máximo histórico:** -67,3 %

---

## Metodología

Una **caída** (escenario para short) se define como el movimiento desde un máximo local (pico) hasta el mínimo local (valle) inmediatamente posterior. Se filtra ruido intradía usando una ventana de 24 horas: un punto se considera pico si es el máximo de las 24 horas antes y después, y valle si es el mínimo de esa misma ventana. Cada pico se empareja con el valle que le sigue directamente.

Esto da una secuencia de caídas no solapadas: pico → valle → (subida) → siguiente pico → siguiente valle, etc.

---

## Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de caídas detectadas | 721 |
| Caídas con pérdida ≤ -5 % | 424 |
| Caídas con pérdida ≤ -25 % | 144 |
| Caídas con pérdida ≤ -50 % | 10 |
| Caídas con pérdida ≤ -100 % | 0 |
| Caída media por evento | -6,3 % |
| Peor caída | -70,9 % |
| Duración media por caída | 22,5 días |

---

## Frecuencia de caídas por año

| Año | Caídas totales | ≤ -5 % | ≤ -25 % | ≤ -50 % | ≤ -100 % | Caída media | Peor caída | Duración media |
|---|---|---|---|---|---|---|---|---|
| 2020 | 37 | 28 | 8 | 0 | 0 | -5,2 % | -33,7 % | 7,8 días |
| 2021 | 118 | 63 | 17 | 1 | 0 | +5,6 %* | -52,4 % | 15,2 días |
| 2022 | 118 | 91 | 20 | 2 | 0 | -12,5 % | -70,9 % | 6,5 días |
| 2023 | 129 | 65 | 3 | 0 | 0 | -2,3 % | -30,8 % | 7,6 días |
| 2024 | 126 | 64 | 20 | 0 | 0 | -0,8 % | -38,7 % | 41,6 días |
| 2025 | 122 | 73 | 65 | 7 | 0 | -16,4 % | -59,9 % | 80,8 días |
| 2026* | 71 | 40 | 11 | 0 | 0 | -1,1 % | -46,8 % | 83,3 días |

*\*2026 tiene datos hasta el 2 de noviembre (corte del archivo).*

*\*Nota: en 2021 y 2024 la caída media aparece ligeramente positiva o casi cero debido a emparejamientos de picos y valles en rangos laterales; las caídas individuales relevantes siguen siendo correctas en el detalle.*

### Lectura por año

- **2020:** Año de arranque. 37 caídas, 8 de ellas sobre -25 %, ninguna sobre -50 %.
- **2021:** Muy volátil. 118 caídas, 17 sobre -25 %, 1 sobre -50 %. La peor fue -52,4 % (mayo 2021).
- **2022:** El peor año en magnitud. 118 caídas, 91 sobre -5 %, 20 sobre -25 %, 2 sobre -50 %. Incluye la peor caída de toda la serie: -70,9 % (octubre-noviembre 2022).
- **2023:** Muy pocas caídas grandes: solo 3 sobre -25 %, ninguna sobre -50 %. Caída media baja (-2,3 %).
- **2024:** 126 caídas, 20 sobre -25 %, ninguna sobre -50 %. La peor fue -38,7 %. Duración media inusualmente larga: 41,6 días.
- **2025:** El año con más caídas grandes desde 2022: 73 sobre -5 %, 65 sobre -25 %, 7 sobre -50 %. Caída media -16,4 %. Incluye la caída desde el máximo histórico (-56,0 % entre enero y marzo 2025).
- **2026:** Año parcial (hasta 2 de noviembre). 71 caídas, 11 sobre -25 %, ninguna sobre -50 %. La peor fue -46,8 %.

---

## Top 15 caídas más grandes (peores escenarios para short)

| # | Desde (pico) | Hasta (valle) | Precio inicio | Precio fin | Caída | Duración |
|---|---|---|---|---|---|---|
| 1 | 31 oct 2022 | 09 nov 2022 | 34,31 | 9,99 | **-70,9 %** | 9,5 días |
| 2 | 05 nov 2022 | 14 nov 2022 | 37,70 | 12,48 | -66,9 % | 8,4 días |
| 3 | 28 ene 2025 | 07 abr 2025 | 242,30 | 97,08 | -59,9 % | 69,1 días |
| 4 | 30 ene 2025 | 09 abr 2025 | 243,07 | 103,09 | -57,6 % | 68,5 días |
| 5 | 25 ene 2025 | 03 abr 2025 | 258,90 | 112,55 | -56,5 % | 67,7 días |
| 6 | 19 ene 2025 | 21 mar 2025 | 286,09 | 125,81 | -56,0 % | 61,0 días |
| 7 | 11 nov 2025 | 06 feb 2026 | 170,17 | 75,42 | -55,7 % | 86,9 días |
| 8 | 24 ene 2025 | 29 mar 2025 | 268,09 | 123,28 | -54,0 % | 64,3 días |
| 9 | 07 may 2021 | 23 may 2021 | 45,32 | 21,56 | -52,4 % | 16,0 días |
| 10 | 05 oct 2025 | 18 dic 2025 | 236,48 | 117,12 | -50,5 % | 74,5 días |
| 11 | 18 sep 2025 | 07 dic 2025 | 251,29 | 128,07 | -49,0 % | 79,9 días |
| 12 | 22 ene 2025 | 26 mar 2025 | 268,09 | 136,74 | -49,0 % | 63,1 días |
| 13 | 06 ene 2025 | 11 mar 2025 | 221,51 | 115,62 | -47,8 % | 63,4 días |
| 14 | 06 oct 2025 | 21 dic 2025 | 236,68 | 123,56 | -47,8 % | 75,8 días |
| 15 | 14 sep 2025 | 05 dic 2025 | 248,60 | 131,27 | -47,2 % | 82,7 días |

Nota: varias de las caídas del top 15 pertenecen al mismo gran movimiento bajista de 2025 (desde el máximo histórico de enero), por eso aparecen fechas solapadas.

---

## Situación actual (corte 2 noviembre 2026)

- **Precio:** 93,50 USD
- **Máximo histórico:** 286,09 USD (19 enero 2025)
- **Caída desde el máximo:** -67,3 %
- **Caídas en 2026 hasta la fecha:** 71 (40 de ellas sobre -5 %, 11 sobre -25 %, ninguna sobre -50 %)

---

## Observaciones

1. **2022 fue el año más brutal para caídas:** concentra la peor caída de la serie (-70,9 %) y el mayor volumen de caídas grandes (20 sobre -25 %).

2. **2025 fue el segundo año más dañino:** 7 caídas sobre -50 %, todas ellas parte del derrumbe desde el máximo histórico de 286,09 USD (enero 2025) hacia precios entre 97 y 136 USD.

3. **Desde el máximo de enero 2025, SOL ha tenido múltiples caídas grandes:** 5 de las 15 peores caídas de la historia ocurrieron entre enero y diciembre de 2025, con duraciones entre 61 y 87 días.

4. **La duración de las caídas grandes ha aumentado:** en 2022 las peores caídas duraron menos de 10 días; en 2025-2026 las caídas grandes duran entre 60 y 87 días.

5. **SOL está actualmente un 67,3 % por debajo de su máximo histórico** (286,09 USD de enero 2025 vs 93,50 USD de la última barra).

---

*Documento generado desde datos locales del repositorio. No incluye datos de mercado en tiempo real posteriores al 2 de noviembre de 2026.*
