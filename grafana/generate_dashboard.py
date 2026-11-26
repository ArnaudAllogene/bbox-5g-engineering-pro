import json
from pathlib import Path

DS = {
    "type": "prometheus",
    "uid": "victoriametrics"
}

panels = []
pid = 0


def panel(title, kind, x, y, w, h):
    global pid
    pid += 1

    p = {
        "id": pid,
        "title": title,
        "type": kind,
        "datasource": DS,
        "gridPos": {
            "x": x, "y": y,
            "w": w, "h": h
        },
        "targets": [],
        "fieldConfig": {
            "defaults": {},
            "overrides": []
        },
        "options": {}
    }

    panels.append(p)
    return p


def target(expr, legend="", ref="A", instant=False):
    return {
        "datasource": DS,
        "expr": expr,
        "legendFormat": legend,
        "refId": ref,
        "editorMode": "code",
        "instant": instant,
        "range": not instant
    }


def stat(title, expr, x, y, w=4, h=4,
         unit="none", thresholds=None, decimals=0):

    p = panel(title, "stat", x, y, w, h)

    p["targets"] = [
        target(expr, instant=True)
    ]

    p["fieldConfig"]["defaults"] = {
        "unit": unit,
        "decimals": decimals,
        "noValue": "N/A",
        "color": {"mode": "thresholds"},
        "thresholds": {
            "mode": "absolute",
            "steps": thresholds or [
                {"color": "blue", "value": None}
            ]
        }
    }

    p["options"] = {
        "colorMode": "value",
        "graphMode": "none",
        "justifyMode": "center",
        "orientation": "auto",
        "textMode": "value",
        "reduceOptions": {
            "calcs": ["lastNotNull"],
            "fields": "",
            "values": False
        }
    }

    return p


def graph(title, queries, x, y, w=24, h=8,
          unit="none", minimum=None, maximum=None):

    p = panel(title, "timeseries", x, y, w, h)

    p["targets"] = [
        target(expr, legend, chr(65+i))
        for i, (expr, legend) in enumerate(queries)
    ]

    defaults = {
        "unit": unit,
        "color": {"mode": "palette-classic"},
        "custom": {
            "drawStyle": "line",
            "lineWidth": 2,
            "fillOpacity": 8,
            "showPoints": "never",
            "spanNulls": False,
            "lineInterpolation": "stepAfter"
        }
    }

    if minimum is not None:
        defaults["min"] = minimum

    if maximum is not None:
        defaults["max"] = maximum

    p["fieldConfig"]["defaults"] = defaults

    p["options"] = {
        "legend": {
            "displayMode": "table",
            "placement": "bottom",
            "calcs": ["min", "max", "mean", "lastNotNull"],
            "showLegend": True
        },
        "tooltip": {
            "mode": "multi",
            "sort": "none"
        }
    }

    for name, color in [
        ("LTE", "blue"),
        ("NR", "purple"),
        ("Download", "green"),
        ("Upload", "orange")
    ]:
        p["fieldConfig"]["overrides"].append({
            "matcher": {
                "id": "byName",
                "options": name
            },
            "properties": [{
                "id": "color",
                "value": {
                    "mode": "fixed",
                    "fixedColor": color
                }
            }]
        })

    return p


def row(title, y):
    p = panel(title, "row", 0, y, 24, 1)
    p["collapsed"] = False
    p["panels"] = []
    p.pop("datasource", None)
    return p


RSRP = [
    {"color": "red", "value": None},
    {"color": "orange", "value": -110},
    {"color": "yellow", "value": -100},
    {"color": "green", "value": -90}
]

RSRQ = [
    {"color": "red", "value": None},
    {"color": "orange", "value": -20},
    {"color": "yellow", "value": -15},
    {"color": "green", "value": -10}
]

SINR = [
    {"color": "red", "value": None},
    {"color": "orange", "value": 0},
    {"color": "yellow", "value": 10},
    {"color": "green", "value": 15}
]

# ==========================================
# 01 - COLLECTOR HEALTH
# ==========================================

row("01 - Collector Health", 0)

health = stat(
    "Collector Status",
    '((bbox_collector_up == bool 1) * '
    '((time() - bbox_collector_last_sample_timestamp_seconds) '
    '< bool 30)) or vector(0)',
    0, 1, 8, 4,
    thresholds=[
        {"color": "red", "value": None},
        {"color": "green", "value": 1}
    ]
)

health["fieldConfig"]["defaults"]["mappings"] = [{
    "type": "value",
    "options": {
        "0": {"text": "OFFLINE", "color": "red"},
        "1": {"text": "ONLINE", "color": "green"}
    }
}]

stat(
    "Last Sample Age",
    "time() - last_over_time("
    "bbox_collector_last_sample_timestamp_seconds[1h])",
    8, 1, 8, 4,
    unit="s",
    thresholds=[
        {"color": "green", "value": None},
        {"color": "yellow", "value": 20},
        {"color": "red", "value": 30}
    ]
)

stat(
    "Radio Samples - 5 min",
    'count_over_time(bbox_radio_rsrp_dbm{tech="LTE"}[5m])',
    16, 1, 8, 4
)

# ==========================================
# 02 - RADIO LIVE
# ==========================================

row("02 - Radio Live Metrics", 5)

for i, tech in enumerate(["LTE", "NR"]):

    for j, (metric, unit, thresholds) in enumerate([
        ("rsrp_dbm", "dBm", RSRP),
        ("rsrq_db", "dB", RSRQ),
        ("sinr_db", "dB", SINR)
    ]):
        title = tech + " " + metric.split("_")[0].upper()
        expr = f'bbox_radio_{metric}{{tech="{tech}"}}'

        stat(
            title, expr,
            j*4+i*12, 6,
            unit=unit,
            thresholds=thresholds
        )

# ==========================================
# 03 - RADIO ENGINEERING HISTORY
# ==========================================

row("03 - Radio Engineering History", 10)

graph(
    "RSRP - Reference Signal Received Power",
    [("bbox_radio_rsrp_dbm", "{{tech}}")],
    0, 11,
    unit="dBm"
)

graph(
    "RSRQ - Reference Signal Received Quality",
    [("bbox_radio_rsrq_db", "{{tech}}")],
    0, 19,
    unit="dB"
)

graph(
    "SINR - Signal to Interference and Noise Ratio",
    [("bbox_radio_sinr_db", "{{tech}}")],
    0, 27,
    unit="dB"
)

# ==========================================
# 04 - CELL TRACKING
# ==========================================

row("04 - Radio Cell Tracking", 35)

for i, tech in enumerate(["LTE", "NR"]):

    for j, metric in enumerate([
        "band", "pci", "arfcn"
    ]):
        stat(
            tech + " " + metric.upper(),
            f'bbox_radio_{metric}{{tech="{tech}"}}',
            j*4+i*12, 36
        )

graph(
    "Physical Cell ID - History",
    [("bbox_radio_pci", "{{tech}}")],
    0, 40, 12, 7
)

graph(
    "Radio Band - History",
    [("bbox_radio_band", "{{tech}}")],
    12, 40, 12, 7
)

# ==========================================
# 05 - WAN PERFORMANCE
# ==========================================

row("05 - WAN Traffic & Performance", 47)

stat(
    "Download Total",
    "last_over_time(bbox_wan_rx_bytes_total[1h]) / 1e9",
    0, 48, 12, 4,
    unit="suffix: GB",
    decimals=2
)

stat(
    "Upload Total",
    "last_over_time(bbox_wan_tx_bytes_total[1h]) / 1e9",
    12, 48, 12, 4,
    unit="suffix: GB",
    decimals=2
)

graph(
    "WAN Throughput - RX / TX",
    [
        (
            "rate(bbox_wan_rx_bytes_total[1m]) * 8 / 1e6",
            "Download"
        ),
        (
            "rate(bbox_wan_tx_bytes_total[1m]) * 8 / 1e6",
            "Upload"
        )
    ],
    0, 52,
    unit="suffix: Mbps",
    minimum=0
)

graph(
    "WAN Traffic - Volume per 5 minutes",
    [
        (
            "increase(bbox_wan_rx_bytes_total[5m]) / 1e6",
            "Download"
        ),
        (
            "increase(bbox_wan_tx_bytes_total[5m]) / 1e6",
            "Upload"
        )
    ],
    0, 60,
    unit="suffix: MB",
    minimum=0
)

stat(
    "Download - Selected Period",
    "increase(bbox_wan_rx_bytes_total[$__range]) / 1e9",
    0, 68, 24, 4,
    unit="suffix: GB",
    decimals=2
)

dashboard = {
    "id": None,
    "uid": "bbox-engineering-pro",
    "title": "BBOX 5G Engineering Pro",
    "description": (
        "Arcadyan 5G radio and WAN monitoring "
        "using VictoriaMetrics"
    ),
    "tags": ["BBOX", "5G", "LTE", "NR", "Engineering"],
    "timezone": "browser",
    "schemaVersion": 39,
    "version": 1,
    "editable": True,
    "refresh": "10s",
    "time": {
        "from": "now-1h",
        "to": "now"
    },
    "timepicker": {
        "refresh_intervals": [
            "10s", "30s", "1m", "5m", "15m"
        ]
    },
    "templating": {"list": []},
    "annotations": {"list": []},
    "panels": panels
}

path = (
    Path(__file__).resolve().parent
    / "dashboards"
    / "bbox-engineering-pro.json"
)

path.parent.mkdir(parents=True, exist_ok=True)

path.write_text(
    json.dumps(dashboard, indent=2),
    encoding="utf-8"
)

print("[OK] Dashboard genere :", path)
print("[OK] Panneaux :", len(panels))
