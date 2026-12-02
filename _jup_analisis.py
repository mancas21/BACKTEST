import pandas as pd
import numpy as np
import json
import os

SYM = "JUPUSDT"

# ─── Cargar klines 1h ───────────────────────────────────────────────
df = pd.read_csv(f'data/binance_klines_1h/{SYM}_1h.csv')
df.columns = [c.strip().lower() for c in df.columns]
df['ts'] = pd.to_datetime(df['open_ts'], unit='ms', utc=True)
df = df.sort_values('ts').reset_index(drop=True)

close = df['close'].values
high = df['high'].values
low = df['low'].values
open_ = df['open'].values
volume = df['volume'].values
ts = df['ts'].values
n = len(close)

print(f"{SYM}: {n} barras, {df['ts'].min()} -> {df['ts'].max()}")

# ─── Indicadores técnicos ───────────────────────────────────────────

def ema(arr, period):
    return pd.Series(arr).ewm(span=period, adjust=False).mean().to_numpy()

def sma(arr, period):
    return pd.Series(arr).rolling(period).mean().to_numpy()

def rsi(arr, period=14):
    delta = np.diff(arr, prepend=arr[0])
    gain = np.where(delta > 0, delta, 0.0)
    loss = np.where(delta < 0, -delta, 0.0)
    avg_gain = pd.Series(gain).ewm(alpha=1/period, adjust=False).mean().to_numpy()
    avg_loss = pd.Series(loss).ewm(alpha=1/period, adjust=False).mean().to_numpy()
    rs = avg_gain / (avg_loss + 1e-12)
    return 100 - (100 / (1 + rs))

def macd(arr, fast=12, slow=26, signal=9):
    ema_fast = ema(arr, fast)
    ema_slow = ema(arr, slow)
    macd_line = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    hist = macd_line - signal_line
    return macd_line, signal_line, hist

def vwap_daily(df_in):
    typical = (df_in['high'] + df_in['low'] + df_in['close']) / 3.0
    df_in = df_in.copy()
    df_in['date'] = df_in['ts'].dt.date
    df_in['tpv'] = typical * df_in['volume']
    df_in['cum_tpv'] = df_in.groupby('date')['tpv'].cumsum()
    df_in['cum_vol'] = df_in.groupby('date')['volume'].cumsum()
    vwap = df_in['cum_tpv'] / (df_in['cum_vol'] + 1e-12)
    return vwap.to_numpy()

def adx(df_in, period=14):
    h = df_in['high'].to_numpy()
    l = df_in['low'].to_numpy()
    c = df_in['close'].to_numpy()

    plus_dm = np.where((h[1:] - h[:-1]) > (l[:-1] - l[1:]), np.maximum(h[1:] - h[:-1], 0), 0.0)
    minus_dm = np.where((l[:-1] - l[1:]) > (h[1:] - h[:-1]), np.maximum(l[:-1] - l[1:], 0), 0.0)
    tr1 = np.abs(h[1:] - l[1:])
    tr2 = np.abs(h[1:] - c[:-1])
    tr3 = np.abs(l[1:] - c[:-1])
    tr = np.maximum(tr1, np.maximum(tr2, tr3))

    plus_dm = np.concatenate([[0.0], plus_dm])
    minus_dm = np.concatenate([[0.0], minus_dm])
    tr = np.concatenate([[0.0], tr])

    atr = pd.Series(tr).ewm(alpha=1/period, adjust=False).mean().to_numpy()
    plus_di = 100 * (pd.Series(plus_dm).ewm(alpha=1/period, adjust=False).mean().to_numpy() / (atr + 1e-12))
    minus_di = 100 * (pd.Series(minus_dm).ewm(alpha=1/period, adjust=False).mean().to_numpy() / (atr + 1e-12))
    dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di + 1e-12)
    adx_val = pd.Series(dx).ewm(alpha=1/period, adjust=False).mean().to_numpy()
    return adx_val, plus_di, minus_di

# Calcular todos
df['ema9'] = ema(close, 9)
df['ema21'] = ema(close, 21)
df['ema50'] = ema(close, 50)
df['ema200'] = ema(close, 200)
df['sma20'] = sma(close, 20)
df['sma50'] = sma(close, 50)
df['sma200'] = sma(close, 200)
df['rsi14'] = rsi(close, 14)
macd_line, macd_signal, macd_hist = macd(close)
df['macd'] = macd_line
df['macd_signal'] = macd_signal
df['macd_hist'] = macd_hist
df['vwap'] = vwap_daily(df)
adx_val, plus_di, minus_di = adx(df, 14)
df['adx14'] = adx_val
df['plus_di14'] = plus_di
df['minus_di14'] = minus_di

# ─── Cargar funding ─────────────────────────────────────────────────
with open(f'data/binance_funding/{SYM}_funding.json', encoding='utf-8') as fh:
    raw = json.load(fh)
fund_ts = np.array([int(r["t"]) // 1000 * 1000 for r in raw], dtype=np.int64)
fund_rate = np.array([float(r["r"]) for r in raw], dtype=float)
order = np.argsort(fund_ts, kind='stable')
fund_ts = fund_ts[order]
fund_rate = fund_rate[order]

def funding_at(timestamp_ms):
    idx = np.searchsorted(fund_ts, timestamp_ms, side='right') - 1
    if idx < 0:
        return np.nan
    return fund_rate[idx]

df['funding_at'] = [funding_at(int(t)) for t in df['open_ts']]

# ─── Detectar rallyes y caídas ─────────────────────────────────────
w = 24
is_valley = np.zeros(n, bool)
is_peak = np.zeros(n, bool)
for i in range(w, n - w):
    if close[i] == close[i - w:i + w + 1].min():
        is_valley[i] = True
    if close[i] == close[i - w:i + w + 1].max():
        is_peak[i] = True

valleys = np.flatnonzero(is_valley)
peaks = np.flatnonzero(is_peak)

# Rallyes: valle -> pico siguiente
rallies = []
vi = 0
pi = 0
while vi < len(valleys) and pi < len(peaks):
    v = valleys[vi]
    while pi < len(peaks) and peaks[pi] <= v:
        pi += 1
    if pi >= len(peaks):
        break
    p = peaks[pi]
    ganancia = (close[p] / close[v] - 1) * 100
    dias = (ts[p] - ts[v]) / np.timedelta64(1, 'D')
    rallies.append(dict(v=int(v), p=int(p), inicio=pd.Timestamp(ts[v]), fin=pd.Timestamp(ts[p]),
                        precio_ini=close[v], precio_fin=close[p], ganancia_pct=ganancia, dias=dias))
    vi += 1
    pi += 1

# Caídas: pico -> valle siguiente
caidas = []
pi = 0
vi = 0
while pi < len(peaks) and vi < len(valleys):
    p = peaks[pi]
    while vi < len(valleys) and valleys[vi] <= p:
        vi += 1
    if vi >= len(valleys):
        break
    v = valleys[vi]
    caida = (close[v] / close[p] - 1) * 100
    dias = (ts[v] - ts[p]) / np.timedelta64(1, 'D')
    caidas.append(dict(p=int(p), v=int(v), inicio=pd.Timestamp(ts[p]), fin=pd.Timestamp(ts[v]),
                       precio_ini=close[p], precio_fin=close[v], caida_pct=caida, dias=dias))
    pi += 1
    vi += 1

r = pd.DataFrame(rallies)
c = pd.DataFrame(caidas)

print(f"\nRallies detectados: {len(r)}")
print(f"Caídas detectadas: {len(c)}")
print(f"Rallies >= 25%: {int((r.ganancia_pct >= 25).sum())}")
print(f"Rallies >= 50%: {int((r.ganancia_pct >= 50).sum())}")
print(f"Caídas <= -25%: {int((c.caida_pct <= -25).sum())}")
print(f"Caídas <= -50%: {int((c.caida_pct <= -50).sum())}")

# ─── Función para extraer filas ─────────────────────────────────────
def row_at(df_in, idx):
    return df_in.iloc[idx]

def build_table(movements, kind):
    """kind: 'rally' (ganancia) o 'caida' (caida)"""
    if kind == 'rally':
        movements = movements.sort_values('ganancia_pct', ascending=False)
    else:
        movements = movements.sort_values('caida_pct')  # más negativa primero
    top20 = movements.head(20).copy()
    rows = []
    for _, x in top20.iterrows():
        if kind == 'rally':
            vi_, pi_ = x['v'], x['p']
            ri = row_at(df, vi_)
            rf = row_at(df, pi_)
            col_gan = x['ganancia_pct']
        else:
            pi_, vi_ = x['p'], x['v']
            ri = row_at(df, pi_)   # inicio = pico
            rf = row_at(df, vi_)   # fin = valle
            col_gan = x['caida_pct']
        rows.append({
            'rank': len(rows) + 1,
            'inicio': ri['ts'].strftime('%Y-%m-%d %H:%M'),
            'fin': rf['ts'].strftime('%Y-%m-%d %H:%M'),
            'precio_ini': round(ri['close'], 4),
            'precio_fin': round(rf['close'], 4),
            'ganancia_pct': round(col_gan, 2),
            'dias': round(x['dias'], 1),
            'rsi_ini': round(ri['rsi14'], 1),
            'rsi_fin': round(rf['rsi14'], 1),
            'macd_hist_ini': round(ri['macd_hist'], 4),
            'macd_hist_fin': round(rf['macd_hist'], 4),
            'ema9_ini': round(ri['ema9'], 4),
            'ema9_fin': round(rf['ema9'], 4),
            'ema21_ini': round(ri['ema21'], 4),
            'ema21_fin': round(rf['ema21'], 4),
            'ema50_ini': round(ri['ema50'], 4),
            'ema50_fin': round(rf['ema50'], 4),
            'ema200_ini': round(ri['ema200'], 4),
            'ema200_fin': round(rf['ema200'], 4),
            'sma200_ini': round(ri['sma200'], 4),
            'sma200_fin': round(rf['sma200'], 4),
            'adx_ini': round(ri['adx14'], 1),
            'adx_fin': round(rf['adx14'], 1),
            'plus_di_ini': round(ri['plus_di14'], 1),
            'plus_di_fin': round(rf['plus_di14'], 1),
            'minus_di_ini': round(ri['minus_di14'], 1),
            'minus_di_fin': round(rf['minus_di14'], 1),
            'vwap_ini': round(ri['vwap'], 4),
            'vwap_fin': round(rf['vwap'], 4),
            'funding_ini': round(ri['funding_at'], 6) if pd.notna(ri['funding_at']) else None,
            'funding_fin': round(rf['funding_at'], 6) if pd.notna(rf['funding_at']) else None,
        })
    return pd.DataFrame(rows)

rally_table = build_table(r, 'rally')
caida_table = build_table(c, 'caida')

pd.set_option('display.width', 250)
pd.set_option('display.max_columns', 50)

print("\n=== TOP 20 RALLIES JUPUSDT ===")
print(rally_table.to_string(index=False))
print("\n=== TOP 20 CAÍDAS JUPUSDT ===")
print(caida_table.to_string(index=False))

# Guardar CSVs
rally_table.to_csv('results/jup_rallies_con_indicadores.csv', index=False)
caida_table.to_csv('results/jup_caidas_con_indicadores.csv', index=False)
print("\nGuardados: results/jup_rallies_con_indicadores.csv, results/jup_caidas_con_indicadores.csv")
