# Network Anomaly Detection – Quick Start

## 1. Prerequisites
- Install **Python 3.9+** and `pip`.
- Install Python packages:
  ```bash
  pip install requests pandas
  ```
- Install and run:
  - **Prometheus** (listening on `http://localhost:9090`)
  - **Windows Exporter** on this machine (so Prometheus can scrape Windows metrics)
  - (Optional but recommended) **Grafana** for dashboards.

## 2. Start Monitoring Stack
1. Start **Windows Exporter** service.
2. Start **Prometheus** with a config that scrapes the Windows Exporter.
3. (Optional) Start **Grafana** and import the provided dashboard from `web interfaces/`.

Make sure Prometheus is up by opening `http://localhost:9090` in a browser.

## 3. Fetch Metrics to CSV
From the project root (`net_anom_det/`):
```bash
python fetch_prometheus.py
```
This will query Prometheus for several metrics over the last hour and save them as CSV files in the `data/` folder.

## 4. Analyze Data in Notebook
1. Start Jupyter Lab/Notebook (from project root):
   ```bash
   jupyter lab
   ```
2. Open `detection_notebook.ipynb`.
3. Use the CSV files in `data/` to run analysis and anomaly detection steps.

You can repeat step 3 (re-run `fetch_prometheus.py`) whenever you want new data, then re-run cells in the notebook to analyze the updated CSVs.

## 5. Grafana Dashboard JSON
- Export your Grafana dashboard as JSON and save it as `web interfaces/grafana_dashboard.json` inside this project.
- To re-attach/import it later in Grafana: go to **Dashboards → New → Import**, upload `grafana_dashboard.json`, and select the correct data source (the Prometheus you are running for this project).