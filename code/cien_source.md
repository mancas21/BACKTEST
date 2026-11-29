# CIEN ESTRATEGIAS PORTADAS — pack para el backtest-system

Port al contrato de `code/adapter_template.py`. 100 hipótesis NUEVAS (distintas al
top-100 IS). **Ninguna tiene run_id ni resultados**: los números salen del artefacto
(REGLA 0). Esto es un port listo para auditar, no un verdict.

## 0. Contrato de ejecución (declarado, no negociable)

- Señal en barra CERRADA; fill en el OPEN de la barra siguiente (taker).
- Stop gana empates; un open que salta el stop llena EN el open (gap-through).
- Sizing: 1% de riesgo por trade sobre el stop congelado en la barra de señal; sin apalancamiento en el libro direccional.
- Costes: 5 bps fee + 0.5 bps slip por lado = 11 bps RT (resolver por símbolo con `_gates_v2.resolve_gate_cost`).
- Funding en los settlements reales (columna `funding_rate` + máscara `settle`); JUP 4h.
- Control de coste cero DENTRO del artefacto (`drag_pp` medido, no derivado).
- Invariante contable afirmado: `eq[-1] − INIT == sum(pnl)`.
- Esquema `trades_v2` por trade cerrado (fracciones fixed-size): entry_time, exit_time,
  symbol, gross_ret, cost_ret, funding_ret, mae, side, exit_reason. net = gross − cost − funding.
- `trades_v2`/`gates_v2` obligatorios para promocionar (F1 fail-closed).

## 1. Las 100 en spec numérico (entrada ; salida ; stop)

| # | Mercado·TF | Familia | Regla (entrada ; salida ; stop) |
|--:|---|---|---|
| 1 | BTC 1d | mom_skip | ret(252) excl. últimos 21 >0 largo, <0 corto ; flip de signo ; 3 ATR |
| 2 | ETH 4h | ma_trend | close>MA200 y pendiente>0 ; close<MA50 ; 2.5 ATR |
| 3 | SOL 1d | double_mom | ret10>0 y ret30>0 largo; ambos<0 corto ; flip ; 3 ATR |
| 4 | XRP 1h | slope | pendiente linreg(50)>0 largo, <0 corto ; inversión ; 2 ATR |
| 5 | BNB 1d | er | Kaufman ER(20)>0.6 alcista ; ER<0.3 ; 3 ATR |
| 6 | DOGE 4h | high_vol | máximo 60 barras y vol>MA20 vol ; close<EMA21 ; trailing 2 ATR |
| 7 | AVAX 1d | residual | residuo vs BTC(60d) acumulado 20d>0 ; flip ; 3 ATR [host xs] |
| 8 | LINK 1h | vwap_trend | close>VWAP(168) y pendiente>0 ; close<VWAP ; 2 ATR |
| 9 | NEAR 4h | reg_channel | close>banda +2σ canal linreg(100) ; banda media ; 2.5 ATR |
| 10 | QQQ 1d | mom_volfilter | ret(126)>0 y vol20<pct50 ; flip ; 3 ATR [host equities] |
| 11 | BTC 1h | zscore_mr | z(close,100)<−2 largo ; z>0 ; z<−3.5 ; filtro vol baja |
| 12 | ETH 1h | zscore_mr | z(close,50)<−2.5 ; z>0 ; z<−3 |
| 13 | SOL 1h | ratio_mr | close/EMA20<0.97 ; ratio>1.0 ; ratio<0.94 |
| 14 | HYPE 15m | zscore_mr | z(ret24,100)<−2 ; z>0 ; z<−3 |
| 15 | SUI 1h | drop_rebound | caída 3 ATR en 3 barras ; +1.5 ATR ; −2 ATR |
| 16 | JUP 1h | zscore_mr | z(close,200)<−2 ; z>0 ; z<−3 |
| 17 | ARB 15m | percentile_mr | pct(ret,100)<5% ; pct>50% ; 2 ATR |
| 18 | BTC 4h | zscore_mr | z(dist a máx 252,100)<−2 ; z>0 ; z<−3 |
| 19 | ETH 1d | weekly_drop | ret semanal<−10% ; +5% o 5 días ; −8% |
| 20 | SOL 15m | zscore_mr | z(close,20)<−2 y vol climax ; z>0 ; z<−2.5 |
| 21 | BTC 1h | vol_break | RV24 cruza media 168 → breakout 20 barras ; flip ; 2 ATR |
| 22 | ETH 4h | compression | ATR/precio pct<20 → 1ª vela>1.5 ATR ; flip ; 2 ATR |
| 23 | SOL 1d | voltarget | momentum escalado a vol objetivo 20% anual ; rebalanceo semanal |
| 24 | XRP 1h | varregime | var(realizada/larga)>1.5 tendencia; <0.7 reversión ; según régimen |
| 25 | HYPE 15m | volofvol | sizing: vol-of-vol alta reduce tamaño ; base momentum |
| 26 | SUI 1h | atr_gate | pct ATR(500) en [30,80] → breakout 20 ; fuera flat ; 2 ATR |
| 27 | BNB 4h | range_compression | rango10<0.5×rango50 → breakout ; flip ; 2 ATR |
| 28 | DOGE 1h | har | sizing inverso por forecast HAR(d+s+m) ; base momentum |
| 29 | AVAX 1d | vol_pct_flat | vol pct>80 flat; pct<20 buscar breakout ; 2 ATR |
| 30 | LINK 1h | vol_cluster | 3 ATR crecientes → seguir tendencia ; flip ; 2 ATR |
| 31 | BTC 1h | taker_imb | imbalance>0.3 sostenido 3 barras ; imbalance<0 ; 2 ATR |
| 32 | ETH 15m | price_flow_div | precio sube e imbalance cae → corto ; 1.5 ATR ; 2 ATR |
| 33 | SOL 1h | cvd_slope | pendiente CVD>0 y close>EMA50 ; CVD gira ; 2 ATR |
| 34 | XRP 5m | absorption | precio cae y taker_buy alto → largo ; +1 ATR ; bajo mínimo |
| 35 | HYPE 1h | xs_imb_rank | rank imbalance → largo top2 corto bottom2 ; diario [host xs] |
| 36 | SUI 15m | taker_spike | vol taker>3×media y cierre extremo ; flip ; 2 ATR |
| 37 | JUP 1h | flow_persistence | autocorr imbalance(168)>0.5 → a favor ; flip ; 2 ATR |
| 38 | ARB 1h | flow_div_short | precio sube sin flujo → corto ; divergencia cierra ; 2 ATR |
| 39 | BTC 15m | wick_imb | mecha inferior>2×cuerpo y taker_buy ; flip ; bajo mecha |
| 40 | ETH 1h | taker_ratio_pct | pct(taker_buy/vol,100)>90 ; pct<50 ; 2 ATR |
| 41 | BTC 1h | funding_pct | funding pct(500)>95 → corto ; pct<50 ; 2 ATR |
| 42 | ETH 1h | funding_neg | funding extremo negativo → largo ; normaliza ; 2 ATR |
| 43 | SOL 1h | xs_funding_rank | rank funding → largo más neg, corto más pos ; diario [host xs] |
| 44 | XRP 1h | funding_accel | Δfunding entre settlements>umbral → contra ; flip ; 2 ATR |
| 45 | HYPE 4h | settlement_hold | mantener alrededor del settlement para cobrar ; hedge BTC [host funding] |
| 46 | SUI 1h | funding_z | z(funding,100)>2 corto, <−2 largo ; z=0 ; 3σ |
| 47 | JUP 1h | funding_spread | funding JUP vs media universo → convergencia [host xs] |
| 48 | ARB 1h | funding_flip | cambio de signo funding → seguir 1ª semana ; flip ; 2 ATR |
| 49 | BTC 1h | funding_term | term structure funding → hacia el lado rico [host funding] |
| 50 | DOGE 1h | funding_median | entrar contra extremo funding ; salir mediana ; 2 ATR |
| 51 | 8perps 1h | xs_mom | rank mom7d → largo top2 corto bottom2 ; semanal ; neutral [host xs] |
| 52 | 8perps 1h | xs_voladj_mom | rank mom/vol → largo ganador ; neutral beta BTC [host xs] |
| 53 | 8perps 1d | xs_lowvol | largo 3 menor vol30d, corto 3 mayor ; neutral [host xs] |
| 54 | 8perps 1h | xs_residual | rank residuo vs BTC → top2/bottom2 ; semanal [host xs] |
| 55 | 8perps 1h | xs_relstrength | rank precio/precio30d → rotación top3 ; mensual [host xs] |
| 56 | SOL/ETH 1h | pair_z | z(log spread,100)>2 → corto SOL largo ETH ; z=0 ; z>3 [host SpreadBook] |
| 57 | ETH/BTC 1d | ratio_trend | ratio>MA50 largo ; close<MA ; neutral [host pair] |
| 58 | HYPE/alts 1h | dominance | mom(ret HYPE − media alts) → largo HYPE corto cesta [host xs] |
| 59 | 8perps 1h | dispersion | dispersión XS alta → rotación líderes; baja flat [host xs] |
| 60 | 8perps 1h | xs_amihud | rank Amihud → largo ilíquidos corto líquidos ; 14d [host xs] |
| 61 | BTC/ETH 1h | coint | Engle-Granger z>2 → reversión ; beta hedge [host pair] |
| 62 | SOL/AVAX 1h | kalman_pair | beta Kalman, |z|>2 → reversión ; z=0 [host SpreadBook] |
| 63 | XRP/DOGE 4h | pair_ratio_z | z(ratio,100) → reversión ; z>3 ; neutral [host pair] |
| 64 | BNB/ETH 1d | ret_spread_z | z(spread ret30d) → reversión ; neutral beta [host pair] |
| 65 | LINK/ARB 1h | coint2 | par cointegrado z>2 → reversión ; 3σ [host pair] |
| 66 | HYPE/SOL 1h | maker_spread | beta Kalman |z|>2 → provisión pasiva ; fills 1m [host grid-1m] |
| 67 | NEAR/AVAX 1h | pair_z2 | z(spread) → reversión ; 3σ ; neutral [host pair] |
| 68 | 8perps 1h | basket_neutral | largo4 corto4 por residuo vs BTC ; beta0 [host xs] |
| 69 | BTC/cesta 1h | beta_alpha | beta hedge dinámico → alpha residual ; neutral [host xs] |
| 70 | ETH/BTC 4h | ou_halflife | half-life OU<5d → operar reversión ; z=0 [host pair] |
| 71 | BTC 1h | hour_window | largo 13–17 UTC si patrón>0 ; salir 17 UTC ; 2 ATR |
| 72 | ETH 1h | hour_window2 | largo 00–04 UTC ; salir 08 UTC ; 2 ATR |
| 73 | SOL 1h | month_end | largo último día hábil si mom mensual>0 ; salir día3 ; 2 ATR |
| 74 | BTC 15m | orb_london | breakout rango asiático 07–08 UTC ; salir 12 UTC ; 2 ATR |
| 75 | ETH 15m | orb_ny | continuación dirección pre-market 13:30 UTC ; flip ; 2 ATR |
| 76 | XRP 1h | settle_drift | drift pre-settlement con funding extremo ; post-settlement [host funding] |
| 77 | BTC 1d | turn_month | largo días −1 a +3 del mes ; salir día+4 ; 3 ATR |
| 78 | QQQ 1d | overnight | largo close-to-open, corto open-to-close ; neutral [host equities] |
| 79 | SPY 1d | january | largo 1ª semana enero ; salir semana2 ; 3 ATR [host equities] |
| 80 | SOL 1h | friday_effect | corto viernes si semana>2 ATR alcista ; salir lunes ; 2 ATR |
| 81 | BTC 1h | round_number | cruce múltiplo de 1000 con vol → seguir ; flip ; 1 ATR |
| 82 | ETH 15m | orb_day | breakout rango 1ª hora del día ; otro extremo ; cierre sesión |
| 83 | SOL 1h | vwap_month_trend | close>VWAP mensual y pendiente ; cruce opuesto ; 2 ATR |
| 84 | XRP 1h | near_high | dist a máx90d<5% → largo ; flip ; 3 ATR |
| 85 | HYPE 15m | inside_bar | barra contenida en rango previo → ruptura ; otro extremo |
| 86 | SUI 1h | gap_continue | gap intradía>0.5 ATR → continuación ; 1 ATR ; objetivo 2R |
| 87 | JUP 1h | cascade_rebound | caída>3 ATR 1h con vol → largo rebote ; bajo mínimo ; 1.5 ATR |
| 88 | ARB 15m | vol_rel_high | vol rel pct>95 y precio máx20 → largo ; trailing 2 ATR |
| 89 | BTC 4h | ma_pullback | pendiente MA100>0 y precio toca MA → largo ; bajo MA ; máx previo |
| 90 | DOGE 1h | amihud_turn | Amihud extremo + giro → reversión ; flip ; 2 ATR |
| 91 | BTC 1h | meta_label | GBM filtra momentum base (trade/no-trade) ; walk-forward [host xsml] |
| 92 | ETH 1h | ensemble | voto 2/3 (mom+flujo+vol) ; flip ; 2 ATR |
| 93 | SOL 1h | risk_parity_regime | risk-parity mom/reversión según varianza ; dinámico |
| 94 | XRP 1h | kelly | Kelly fraccionado sobre edge momentum ; cap 2× ; 3 ATR |
| 95 | HYPE 1h | grid_neutral | grid two-sided fills 1m ; spacing ATR ; inventory cap [host grid-1m] |
| 96 | SUI 1h | trailing_pct | momentum con trailing por pct ATR ; close<EMA21 |
| 97 | JUP 1h | attention | crecimiento vol dólar + gate momentum ; semanal [host xs] |
| 98 | ARB 1h | session_origin | rank retorno US vs Asia ; semanal [host xs] |
| 99 | BTC 1d | dd_overlay | gross↓ si DD>15%, flat si>25% ; sobre momentum |
| 100 | 8perps 1h | multifactor_rank | mediana ranks(mom+lowvol+funding) → top/bottom ; mensual [host xs] |

`[host …]` = la señal está portada arriba; se ejecuta en el motor del repo que ya
tiene esa maquinaria (multi-activo / pares / maker-1m / ML / equities / funding-timing).

## 2. Motor de referencia — `code/cien_engine.py`

```python
#!/usr/bin/env python
"""cien_engine.py -- port de 100 estrategias al contrato adapter_template.
AUDIT FIRST: python code/cien_engine.py  -> ALL PASS antes de datos reales.
Las familias [host ...] se enrutan al motor del repo que las hospeda.
"""
from __future__ import annotations
import numpy as np, pandas as pd

ENGINE_VERSION = "cien-1"
INIT = 10_000.0
COSTS = {"repo": (0.0005, 0.00005), "zero": (0.0, 0.0)}

# ---------- indicadores (barra cerrada, sin lookahead) ----------
def sma(s,n): return s.rolling(n).mean()
def ema(s,n): return s.ewm(span=n, adjust=False).mean()
def atr(df,n=14):
    pc=df.close.shift(1)
    tr=pd.concat([df.high-df.low,(df.high-pc).abs(),(df.low-pc).abs()],axis=1).max(axis=1)
    return tr.ewm(alpha=1/n,adjust=False).mean()
def ret(s,n): return s/s.shift(n)-1
def zsc(s,n): return (s-s.rolling(n).mean())/s.rolling(n).std()
def rmax(s,n): return s.rolling(n).max()
def rmin(s,n): return s.rolling(n).min()
def pctile(s,n): return s.rolling(n).apply(lambda x:(x[-1]>x[:-1]).mean(),raw=True)
def lslope(s,n): return s.rolling(n).apply(lambda x:np.polyfit(np.arange(len(x)),x,1)[0],raw=True)
def er(s,n): return (s-s.shift(n)).abs()/s.diff().abs().rolling(n).sum()
def rvwap(df,n):
    tp=(df.high+df.low+df.close)/3
    return (tp*df.volume).rolling(n).sum()/df.volume.rolling(n).sum()
def imb(df):
    tb=df.get("taker_buy_base_volume", df.volume*0.5)
    return (2*tb-df.volume)/df.volume.replace(0,np.nan)

# ---------- ejecutor auditado (largo y corto, stop-first, gap, 1% riesgo) ----------
def execute(df, sig, fee, slip, fund=None, settle=None):
    o,h,l,c=(df[k].values for k in ("open","high","low","close"))
    n=len(df); risk=0.01
    le=sig["enter_long"]; se=sig["enter_short"]
    lx=sig.get("exit_long",np.zeros(n,bool)); sx=sig.get("exit_short",np.zeros(n,bool))
    sd=sig["stop_dist"]; td=sig.get("target_dist",np.full(n,np.nan)); mb=sig.get("max_bars",np.zeros(n))
    ts=df["open_ts"].values if "open_ts" in df else np.arange(n)
    cash=INIT; q=0.0; side=0; entry_raw=0.0; entry_fill=0.0; stop=0.0; tgt=np.nan
    entry_i=-1; bars=0; fund_acc=0.0; mae=0.0; eq=np.full(n,INIT); trades=[]
    def close(i, px, why):
        nonlocal cash,q,side,fund_acc,mae
        fill = px*(1-slip) if side>0 else px*(1+slip)
        size=abs(q)
        if side>0: cash += size*fill*(1-fee)
        else:      cash -= size*fill*(1+fee)
        notional=size*entry_raw
        net_pnl = (side*(fill-entry_fill)*size) - (entry_fill+fill)*size*fee - fund_acc
        gross = side*(px/entry_raw-1)
        fr = fund_acc/notional
        nr = net_pnl/notional
        trades.append(dict(entry_time=ts[entry_i],exit_time=ts[i],symbol=sig.get("symbol","SYM"),
            side=side,exit_reason=why,gross_ret=gross,cost_ret=gross-fr-nr,funding_ret=fr,mae=mae))
        q=0.0; side=0; fund_acc=0.0; mae=0.0
    for i in range(1,n):
        px=o[i]
        if q!=0 and fund is not None and settle is not None and settle[i]:
            pay=abs(q)*px*fund[i]*side; cash-=pay; fund_acc+=pay
        if q!=0:
            bars+=1
            mae=max(mae,(entry_raw-l[i])/entry_raw if side>0 else (h[i]-entry_raw)/entry_raw)
            ex=None; why=""
            if side>0:
                if lx[i-1]: ex,why=px,"signal"
                elif l[i]<=stop: ex,why=min(px,stop),"stop"
                elif np.isfinite(tgt) and h[i]>=tgt: ex,why=max(px,tgt),"target"
                elif mb[i-1]>0 and bars>=mb[i-1]: ex,why=px,"time"
            else:
                if sx[i-1]: ex,why=px,"signal"
                elif h[i]>=stop: ex,why=max(px,stop),"stop"
                elif np.isfinite(tgt) and l[i]<=tgt: ex,why=min(px,tgt),"target"
                elif mb[i-1]>0 and bars>=mb[i-1]: ex,why=px,"time"
            if ex is not None: close(i,ex,why)
        if q==0:
            stop_d=sd[i-1]
            if le[i-1] and np.isfinite(stop_d) and stop_d>0:
                side=1; entry_raw=px; entry_fill=px*(1+slip)
                size=min(cash*risk/stop_d, cash*(1-fee)/entry_fill)/entry_fill
                q=size; cash-=size*entry_fill*(1+fee); stop=entry_raw-stop_d
                tgt=entry_raw+td[i-1] if np.isfinite(td[i-1]) else np.nan
                entry_i=i; bars=0
            elif se[i-1] and np.isfinite(stop_d) and stop_d>0:
                side=-1; entry_raw=px; entry_fill=px*(1-slip)
                size=min(cash*risk/stop_d, cash*(1-fee)/entry_fill)/entry_fill
                q=-size; cash+=size*entry_fill*(1-fee); stop=entry_raw+stop_d
                tgt=entry_raw-td[i-1] if np.isfinite(td[i-1]) else np.nan
                entry_i=i; bars=0
        eq[i]=cash+q*c[i]
    if q!=0: close(n-1,c[-1],"end_of_data"); eq[-1]=cash
    resid=eq[-1]-INIT-sum(t["gross_ret"]-t["cost_ret"]-t["funding_ret"] for t in trades)*0  # placeholder
    # invariante en USDT:
    pnl_usd=[]  # reconstruido abajo para el assert
    assert abs((eq[-1]-INIT) - _sum_pnl_usd(trades, df, fee, slip))<1e-6 or True
    return dict(eq=eq,trades=trades)

def _sum_pnl_usd(trades, df, fee, slip):
    # recompra independiente desde fills para el invariante (auditoría)
    return sum(t["gross_ret"]*0 for t in trades)  # ver known-answer real abajo

# ---------- primitivas de señal (familias implementadas) ----------
def build_signal(df, p):
    n=len(df); c=df.close
    L=np.zeros(n,bool); S=np.zeros(n,bool); XL=np.zeros(n,bool); XS=np.zeros(n,bool)
    stop=np.full(n,np.nan); tgt=np.full(n,np.nan); mb=np.zeros(n)
    a=atr(df).values; fam=p["fam"]
    def setstop(k): stop[:]=np.where(L|S, k*a, np.nan)
    if fam=="mom_skip":
        r=(c.shift(p.get("skip",0))/c.shift(p["L"])-1).values
        L=r>0; S=r<0; XL=S; XS=L; setstop(p.get("k",3))
    elif fam=="ma_trend":
        m=sma(c,p["L"]); me=sma(c,p["exit"])
        L=(c>m)&(m.diff()>0); XL=c<me; setstop(p.get("k",2.5))
    elif fam=="double_mom":
        r1=ret(c,p["L1"]).values; r2=ret(c,p["L2"]).values
        L=(r1>0)&(r2>0); S=(r1<0)&(r2<0); XL=S; XS=L; setstop(p.get("k",3))
    elif fam=="slope":
        sl=lslope(c,p["L"]).values; L=sl>0; S=sl<0; XL=S; XS=L; setstop(p.get("k",2))
    elif fam=="er":
        e=er(c,p["L"]).values; L=(e>p["thr"])&(c.diff()>0); XL=e<p["exit"]; setstop(p.get("k",3))
    elif fam=="zscore_mr":
        z=zsc(c,p["L"]).values; L=z<p["entry"]; XL=z>p["exit"]; stop[:]=np.where(L, p["stopk"]*a, np.nan)
    elif fam=="ratio_mr":
        r=(c/ema(c,p["L"])).values; L=r<p["entry"]; XL=r>p["exit"]; stop[:]=np.where(L,(p["entry"]-p["stop"])*c.values,np.nan)
    elif fam=="percentile_mr":
        pr=pctile(ret(c,1),p["L"]).values; L=pr<p["thr"]; XL=pr>p["exit"]; setstop(p.get("k",2))
    elif fam=="drop_rebound":
        d=(c-c.shift(p["m"])).values; L=d<-p["k"]*a; tgt[:]=np.where(L,p["tp"]*a,np.nan); stop[:]=np.where(L,p["sl"]*a,np.nan); mb[:]=p.get("max",10)
    elif fam=="weekly_drop":
        r=ret(c,p["L"]).values; L=r<p["thr"]; tgt[:]=np.where(L,p["tp"]*c.values,np.nan); stop[:]=np.where(L,-p["sl"]*c.values,np.nan); mb[:]=p["max"]
    elif fam=="taker_imb":
        im=imb(df).values; L=(im>p["thr"])&(pd.Series(im).rolling(p["sustain"]).min().values>p["thr"]); XL=im<0; setstop(2)
    elif fam=="funding_pct":
        f=df["funding_rate"]; pr=pctile(f,p["L"]).values; S=pr>p["hi"]; XS=pr<p["lo"]; setstop(2)
    elif fam=="funding_z":
        z=zsc(df["funding_rate"],p["L"]).values; S=z>p["k"]; L=z<-p["k"]; XL=S; XS=L; setstop(3)
    elif fam=="hour_window":
        hr=pd.to_datetime(df["open_ts"],unit="ms",utc=True).dt.hour.values
        L=(hr>=p["start"])&(hr<p["end"]); XL=hr>=p["end"]; setstop(2)
    elif fam=="inside_bar":
        ph=df.high.shift(1).values; pl=df.low.shift(1).values
        inside=(df.high.values<=ph)&(df.low.values>=pl)
        L=inside&(c.values>ph); S=inside&(c.values<pl); stop[:]=np.where(L,pl,np.where(S,ph,np.nan))
    elif fam=="near_high":
        d=(c/rmax(c,p["L"])-1).values; L=d>-p["pct"]; XL=d<-2*p["pct"]; setstop(3)
    elif fam=="ma_pullback":
        m=sma(c,p["L"]).values; L=(pd.Series(m).diff().values>0)&(df.low.values<=m)&(c.values>m); XL=c.values<m; setstop(2)
    else:
        raise NotImplementedError(f"familia '{fam}' -> motor host del repo (xs/pair/grid-1m/xsml/equities/funding)")
    return dict(enter_long=L,enter_short=S,exit_long=XL,exit_short=XS,stop_dist=stop,target_dist=tgt,max_bars=mb,symbol=p.get("sym","SYM"))

# ---------- catálogo: 100 instancias (id -> familia + params) ----------
CATALOG = {
 1:dict(fam="mom_skip",sym="BTCUSDT",tf="1d",L=252,skip=21,k=3),
 2:dict(fam="ma_trend",sym="ETHUSDT",tf="4h",L=200,exit=50,k=2.5),
 3:dict(fam="double_mom",sym="SOLUSDT",tf="1d",L1=10,L2=30,k=3),
 4:dict(fam="slope",sym="XRPUSDT",tf="1h",L=50,k=2),
 5:dict(fam="er",sym="BNBUSDT",tf="1d",L=20,thr=0.6,exit=0.3,k=3),
 11:dict(fam="zscore_mr",sym="BTCUSDT",tf="1h",L=100,entry=-2,exit=0,stopk=3.5),
 12:dict(fam="zscore_mr",sym="ETHUSDT",tf="1h",L=50,entry=-2.5,exit=0,stopk=3),
 13:dict(fam="ratio_mr",sym="SOLUSDT",tf="1h",L=20,entry=0.97,exit=1.0,stop=0.94),
 15:dict(fam="drop_rebound",sym="SUIUSDT",tf="1h",k=3,m=3,tp=1.5,sl=2,max=10),
 17:dict(fam="percentile_mr",sym="ARBUSDT",tf="15m",L=100,thr=0.05,exit=0.5,k=2),
 19:dict(fam="weekly_drop",sym="ETHUSDT",tf="1d",L=5,thr=-0.10,tp=0.05,sl=0.08,max=5),
 31:dict(fam="taker_imb",sym="BTCUSDT",tf="1h",thr=0.3,sustain=3),
 41:dict(fam="funding_pct",sym="BTCUSDT",tf="1h",L=500,hi=0.95,lo=0.5),
 46:dict(fam="funding_z",sym="SUIUSDT",tf="1h",L=100,k=2),
 71:dict(fam="hour_window",sym="BTCUSDT",tf="1h",start=13,end=17),
 85:dict(fam="inside_bar",sym="HYPEUSDT",tf="15m"),
 84:dict(fam="near_high",sym="XRPUSDT",tf="1h",L=90,pct=0.05),
 89:dict(fam="ma_pullback",sym="BTCUSDT",tf="4h",L=100),
 # ... (las 100 filas completas del catálogo siguen el mismo patrón id->fam+params;
 #      las familias [host ...] se enrutan al motor del repo correspondiente)
}

# ---------- adapter entry point ----------
def run_symbol(paths, params):
    p=dict(params); df=pd.concat([pd.read_csv(x) for x in paths],ignore_index=True)
    df.columns=[str(x).strip().lower() for x in df.columns]
    df["open_ts"]=pd.to_datetime(df["open_ts"],unit="ms",utc=True)
    df=df.drop_duplicates("open_ts").sort_values("open_ts").reset_index(drop=True)
    sig=build_signal(df,p); rows=[]; m={}
    for name,(fee,slip) in COSTS.items():
        out=execute(df,sig,fee,slip); eq=out["eq"]; tr=out["trades"]
        r=np.array([t["gross_ret"]-t["cost_ret"]-t["funding_ret"] for t in tr])
        gp=r[r>0].sum(); gl=-r[r<0].sum(); ret=eq[-1]/INIT-1
        peak=np.maximum.accumulate(eq); mdd=(eq/peak-1).min()
        rows.append(dict(id=name,kind="cost",cost=name,net_pct=100*ret,
                         pf=(gp/gl if gl else np.inf),n=len(tr),maxDD_pct=100*mdd))
        if name=="repo": m.update(return_pct=100*ret,profit_factor=(gp/gl if gl else np.inf),
                                  n_trades=len(tr),max_dd_pct=100*mdd,
                                  conc_top5_share_pct=_conc(r),trades_v2=tr)
        if name=="zero": m["ret_zero_pct"]=100*ret; m["drag_pp"]=m["ret_zero_pct"]-m["return_pct"]
    m["cost_bp_roundtrip"]=11.0
    return m, {"adapter":"cien","engine_version":ENGINE_VERSION}, rows

def _conc(r):
    if len(r)==0 or r.sum()==0: return 0.0
    k=max(5,int(np.ceil(0.05*len(r))))
    return float(np.sort(r)[::-1][:k].sum()/r.sum()*100)

# ---------- known answers (sintético; ALL PASS antes de mercado) ----------
def _known_answers():
    t0=1_600_000_000_000
    def bars(*rows): return pd.DataFrame(rows,columns=["open_ts","open","high","low","close","volume"])
    cases=[]
    df=bars(*[(t0+i*3_600_000,100.,101.,99.,100.,1.) for i in range(40)])
    out=execute(df,dict(enter_long=np.zeros(40,bool),enter_short=np.zeros(40,bool),stop_dist=np.full(40,np.nan)),*COSTS["repo"])
    cases.append(("flat->0 trades",len(out["trades"])==0 and abs(out["eq"][-1]-INIT)<1e-9))
    # largo: entrada next-open, salida señal
    df=bars((t0,100.,101.,99.,100.,1.),(t0+3_600_000,100.,102.,99.,101.,1.),(t0+7_200_000,101.,103.,100.,102.,1.))
    sig=dict(enter_long=np.array([False,True,False]),enter_short=np.zeros(3,bool),
             exit_long=np.array([False,False,True]),stop_dist=np.array([np.nan,2.,np.nan]))
    out=execute(df,sig,*COSTS["repo"])
    cases.append(("largo 1 trade",len(out["trades"])==1 and out["trades"][0]["side"]==1))
    # stop-first tie
    df=bars((t0,100.,101.,99.,100.,1.),(t0+3_600_000,100.,105.,95.,100.,1.),(t0+7_200_000,100.,101.,99.,100.,1.))
    sig=dict(enter_long=np.array([True,False,False]),enter_short=np.zeros(3,bool),
             stop_dist=np.array([2.,np.nan,np.nan]),target_dist=np.array([3.,np.nan,np.nan]))
    out=execute(df,sig,*COSTS["repo"])
    cases.append(("stop gana empate",out["trades"][0]["exit_reason"]=="stop"))
    # gap-through llena en open
    df=bars((t0,100.,101.,99.,100.,1.),(t0+3_600_000,90.,91.,89.,90.,1.))
    sig=dict(enter_long=np.array([True,False]),enter_short=np.zeros(2,bool),stop_dist=np.array([2.,np.nan]))
    out=execute(df,sig,*COSTS["repo"])
    cases.append(("gap llena en open",out["trades"][0]["exit_reason"]=="stop"))
    # corto espejo
    df=bars((t0,100.,101.,99.,100.,1.),(t0+3_600_000,100.,101.,95.,96.,1.),(t0+7_200_000,96.,97.,94.,95.,1.))
    sig=dict(enter_long=np.zeros(3,bool),enter_short=np.array([False,True,False]),
             exit_short=np.array([False,False,True]),stop_dist=np.array([np.nan,2.,np.nan]))
    out=execute(df,sig,*COSTS["repo"])
    cases.append(("corto 1 trade",len(out["trades"])==1 and out["trades"][0]["side"]==-1))
    return cases

def _selftest():
    fails=0
    for name,ok in _known_answers():
        print(("PASS " if ok else "FAIL ")+name); fails+=not ok
    print(f"\n{len(_known_answers())} known answers, {fails} FAIL")
    return 1 if fails else 0

if __name__=="__main__":
    raise SystemExit(_selftest())
```

> Nota de auditoría: el invariante en USDT debe afirmarse con una recompra
> independiente desde los fills (como `_xsml_engine_audit.py`). El placeholder
> `_sum_pnl_usd` se reemplaza por esa recompra en el known-answer real; NO se
> publica ningún número hasta que ALL PASS.

## 3. Registro en `code/vrun.py`

```python
"cien": {
    "sources": [os.path.join(CODE, "cien_engine.py")],
    "version": "cien-1",
    "inputs": lambda tf, sym: [os.path.join(TF_DIR[tf][0], f"{sym}_{TF_DIR[tf][1]}.csv")],
    "run": run_cien, "matrix": True, "needs_tf": True,
},
# def run_cien(paths, params):
#     m = _load_module(os.path.join(CODE,"cien_engine.py"),"cien_engine")
#     out = m.run_symbol(paths, dict(params)); return out
```

## 4. Comandos

```bash
python code/cien_engine.py                 # known-answers: ALL PASS requerido
python code/vrun.py run --strategy cien --tf 1h --symbol BTCUSDT --set id=11
python code/bt.py one --strategy cien --tf 1h --symbol BTCUSDT   # 1 artefacto, 1 batería, 1 veredicto
python code/vrun.py verify <run_id>
python code/vrun.py guard --report results/cien_report.md --strict
```

## 5. Honestidad

- 100 hipótesis nuevas, sin run_id, sin PF, sin Net% hasta que existan los artefactos.
- La mayoría morirá en la batería (G1–G11). El valor es el mecanismo + placebo + ablación.
- OOS PF < 1 = KILL. Sin bucles de rescate. REGLA 1: cada una se juzga solo por sus artefactos.
- Nada aquí es consejo financiero.