# fetch_prometheus.py
import requests
import pandas as pd
from datetime import datetime, timedelta, timezone
import re

PROM = "http://localhost:9090/api/v1/query_range"

def fetch_metric(metric, start, end, step="15s"):
    print(f"[fetch_metric] Query={metric}")
    print(f"[fetch_metric]   start={start}, end={end}, step={step}")
    params = {"query": metric, "start": start.timestamp(), "end": end.timestamp(), "step": step}
    r = requests.get(PROM, params=params)
    print(f"[fetch_metric]   HTTP {r.status_code}")
    r.raise_for_status()
    data = r.json()
    # basic sanity
    status = data.get("status")
    result_type = data.get("data", {}).get("resultType")
    print(f"[fetch_metric]   status={status}, resultType={result_type}")

    results = []
    for i, res in enumerate(data['data']['result']):
        metric_labels = res.get('metric', {})
        values = res['values']  # list of [ts, value]
        print(f"[fetch_metric]   series {i}: labels={metric_labels}, points={len(values)}")
        df = pd.DataFrame(values, columns=['ts', 'value'])
        df['ts'] = pd.to_datetime(df['ts'], unit='s', utc=True).dt.tz_convert('Europe/Paris').dt.tz_localize(None)
        for k, v in metric_labels.items():
            df[k] = v
        results.append(df)

    if results:
        df_all = pd.concat(results, ignore_index=True)
        print(f"[fetch_metric]   TOTAL points={len(df_all)}")
    else:
        print("[fetch_metric]   NO DATA (0 series)")
        df_all = pd.DataFrame(columns=['ts', 'value'])
    return df_all

if __name__ == "__main__":
    # Local now
    local_now = datetime.now()
    # Convert to UTC-aware datetime
    end = local_now.astimezone(timezone.utc)
    start = end - timedelta(hours=1)  # last 1 hour

    print(f"[main] Time window: {start} -> {end}")
    metrics = [
        'rate(windows_net_bytes_received_total{nic="Intel[R] Wi-Fi 6E AX211 160MHz"}[1m])',
        'rate(windows_net_bytes_sent_total{nic="Intel[R] Wi-Fi 6E AX211 160MHz"}[1m])',
        'windows_cpu_time_total',
        'windows_memory_available_bytes'
    ]
    for m in metrics:
        print("\n[main] Fetching:", m)
        df = fetch_metric(m, start, end, step="15s")
        print(f"[main]   DataFrame shape: {df.shape}")
        safe_name = re.sub(r'[^A-Za-z0-9_-]', '_', m)  # replace all invalid characters with _
        fn = f"data/{safe_name}.csv"
        df.to_csv(fn, index=False)
        print("[main]   Saved:", fn)