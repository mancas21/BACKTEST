# Indie live-flow feed

Publica en vivo, para el indicador Indie `TPO and Footprint Confluence`, los
datos de flujo que el workspace de TakeProfit no expone como fuente Indie:

`tape_delta_10s`, `tape_rate`, `book_imbalance_pct`, `bid_wall_px/vol`,
`ask_wall_px/vol`, `funding_rate`.

## Arquitectura

- **Origen (desde 2026-12-12):** streams WebSocket de Binance Futures
  (`<symbol>@trade`, `@bookTicker`, `@depth20@100ms` vía endpoint combinado
  `fstream.../stream?streams=`) — la REST de futuros devuelve **HTTP 451**
  desde el egress GCP (us-central1) y los streams `markPrice` no entregan
  datos ahí. El `funding_rate` se toma de **OKX público** como proxy declarado
  (tasa del período vigente; no es la de Binance). Sin claves, sin cuenta,
  sin órdenes. La versión REST original quedó en el historial de git.
- **Servidor:** `feed_ws_server.py` en la VPS, `127.0.0.1:8788`, WebSocket.
  Publica un registro cada 5 s, mantiene un buffer de 1.000 para replay y
  responde `replay_done` a los tres tipos de petición del protocolo.
- **Túnel:** `cloudflared tunnel --url http://127.0.0.1:8788` (Cloudflare
  Tunnel). SSE quedó descartado: el túnel hacía buffering (HTTP 200, 0 bytes).
- **Indie:** `sources.DataFeed('wss://…/feed?symbol=JUPUSDT', stale_after=timedelta(seconds=30))`
  + `request_series[FlowRecord]`. El parámetro `symbol` es obligatorio: un
  `DataFeed` no conoce el instrumento del chart y, sin él, el indicador sobre JUP
  leía flujo de XRPUSDT (bug detectado y corregido en v4). Sin `time_frame`: los
  registros son eventos point-in-time. `.get(0, FlowRecord(...))` cubre el warm-up.

`feed_server.py` es la variante SSE, conservada como referencia del protocolo;
no está desplegada.

## Estado operativo (2026-12-12) — MIGRADO A GCP

- El feed ya no corre en el Lightsail `vps-japan` (inalcanzable desde el
  2026-12-10; su limpieza quedó aplazada por el usuario). Desde el 2026-12-12
  corre en la **VM GCP del motor** (`instance-20261208-182832`, us-central1-c):
  código en `/opt/indie-feed/feed_ws_server.py`, units versionadas en
  `feed/indie-feed.service` + `feed/indie-tunnel.service`, `FEED_SYMBOLS` con
  los 12 pares del scanner, techos de memoria 192M/128M.
- Verificado de extremo a extremo el 2026-12-12: loopback y URL pública por
  túnel devuelven `record`/`heartbeat` correctos para SOLUSDT y JUPUSDT
  (cinta, muros, imbalance y funding OKX presentes).
- Hostname del quick tunnel vigente al desplegar:
  `relief-pay-rim-march.trycloudflare.com` (rota si el túnel reinicia; ver
  Limitación abajo). El indicador debe apuntar a
  `wss://<hostname>/feed?symbol=` + símbolo.
- Indicadores: **TPO and Footprint Confluence Multi** (`platform_uid=MHA2Rsh9HcFbrz8a67mY8`,
  **v5** panel principal: TPO + footprint POC + muros (en `nan` sin record
  real, para que los ceros históricos no estiren el eje); la columna de footprint
  delta saturaba el panel de precio) + compañero **Flow Delta Subpane**
  (`platform_uid=lyazRLf1Z9MqikF3MHSvD`, v1, sub-panel propio: cinta 10s,
  imbalance % y columnas de footprint delta). Ambos con la URL del feed en GCP
  y compile + `runtime_quick` OK. Exponen `@param.str('symbol', ...)`
  y construye la URL del feed con `'.../feed?symbol=' + symbol`. Compila y pasa
  `runtime_quick` (9 líneas + 1 columna).
- **Indie no expone el instrumento del chart**: `Context` solo da OHLCV, tiempo,
  índices y `chart` de dibujo; no hay `self.symbol`/`ticker`. Por tanto el feed
  NO puede ligarse automáticamente al par abierto. El parámetro **Flow symbol** debe
  ponerse a mano al cambiar de gráfico; es la única forma honesta con la API
  actual. Las copias ligadas (JUP `3xmrqIhgdpTttkoNlobq-` v4, SUI
  `zLDFCjvdb6JWqtGY1_PNj` v1) quedan como histórico, no se usan.
- Un feed con parámetro distinto al del chart produce flujo del par equivocado:
  declararlo y descartar esas líneas, nunca imputarlas al gráfico.

**Limitación importante:** un *quick tunnel* cambia de hostname al reiniciar.
Si `indie-tunnel.service` se reinicia, hay que leer el nuevo `https://*.trycloudflare.com`
del log del VM (`/home/Lenovo/indie_tunnel.log`) y actualizar la URL en el
script. Para URL estable har falta un túnel nombrado con token de cuenta
Cloudflare y un dominio enrutado; no se ha configurado para no meter
credenciales en el chat.
