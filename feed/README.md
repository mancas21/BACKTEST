# Indie live-flow feed

Publica en vivo, para el indicador Indie `TPO and Footprint Confluence`, los
datos de flujo que el workspace de TakeProfit no expone como fuente Indie:

`tape_delta_10s`, `tape_rate`, `book_imbalance_pct`, `bid_wall_px/vol`,
`ask_wall_px/vol`, `funding_rate`.

## Arquitectura

- **Origen:** Binance USDT-M REST público (`/fapi/v1/trades`, `bookTicker`,
  `depth`, `fundingRate`). Sin claves, sin cuenta, sin órdenes.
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

## Estado operativo (2026-12-01)

- Servicios systemd en `vps-japan`: `indie-feed.service` (activo) e
  `indie-tunnel.service` (activo).
- Verificado de extremo a extremo: el cliente WebSocket recibe `record` y
  `heartbeat` con el esquema correcto.
- Indicador: `platform_uid=3xmrqIhgdpTttkoNlobq-`, **v4**, compile + runtime OK
  (9 líneas + 1 columna). v4 fija `?symbol=JUPUSDT` y la URL vigente del túnel.
  Las v1/v3 quedan en el historial.

**Limitación importante:** un *quick tunnel* cambia de hostname al reiniciar.
Si `indie-tunnel.service` se reinicia, hay que leer el nuevo `https://*.trycloudflare.com`
de `/home/ubuntu/indie_tunnel.log` y actualizar la URL en el script. Para URL
estable har falta un túnel nombrado con token de cuenta Cloudflare y un dominio
enrutado; no se ha configurado para no meter credenciales en el chat.
