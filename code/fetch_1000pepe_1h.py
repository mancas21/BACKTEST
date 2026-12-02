import csv, os, time, requests

OUT = r"C:\Users\Lenovo\Documents\backtest-system\data\binance_klines_1h"
BASE = "https://fapi.binance.com"
SYM = "1000PEPEUSDT"
LIMIT = 1000

os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, f"{SYM}_1h.csv")

existing = {}
if os.path.exists(path):
    with open(path, newline="") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        for row in rdr:
            if row:
                existing[int(row[0])] = row

cursor = 0
total_new = 0
while True:
    params = {"symbol": SYM, "interval": "1h", "limit": LIMIT, "startTime": cursor}
    r = requests.get(BASE + "/fapi/v1/klines", params=params, timeout=30)
    if r.status_code != 200:
        print("HTTP", r.status_code, r.text[:200])
        break
    data = r.json()
    if not data:
        break
    for x in data:
        t = int(x[0])
        if t not in existing:
            existing[t] = [str(t), x[1], x[2], x[3], x[4], x[5]]
            total_new += 1
    cursor = int(data[-1][0]) + 3_600_000
    if len(data) < LIMIT:
        break
    time.sleep(0.12)

all_rows = [existing[t] for t in sorted(existing)]
with open(path, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["open_ts", "open", "high", "low", "close", "volume"])
    w.writerows(all_rows)

print(f"{SYM}: +{total_new} nuevas, total {len(all_rows)} barras, guardado en {path}")
