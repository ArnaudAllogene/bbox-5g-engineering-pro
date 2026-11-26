import json
from pathlib import Path

DS = {
    "type": "prometheus",
    "uid": "victoriametrics"
}

panels = []
pid = 0
y = 0


def row(title):

    global pid, y

    pid += 1

    panels.append({
        "id": pid,
        "type": "row",
        "title": title,
        "collapsed": False,
        "panels": [],
        "gridPos": {
            "x": 0, "y": y, "w": 24, "h": 1
        }
    })

    y += 1


def panel(title, queries, unit="none",
          kind="timeseries", x=0, w=24, h=8,
          thresholds=None):

    global pid

    pid += 1

    defaults = {
        "unit": unit,
        "decimals": 2,
        "noValue": "N/A"
    }

    options = {}

    if kind == "stat":

        defaults["color"] = {
            "mode": "thresholds"
        }

        defaults["thresholds"] = {
            "mode": "absolute",
            "steps": thresholds or [
                {"color": "blue", "value": None}
            ]
        }

        options = {
            "colorMode": "value",
            "graphMode": "none",
            "reduceOptions": {
                "calcs": ["lastNotNull"],
                "values": False
            }
        }

    else:

        defaults["color"] = {
            "mode": "palette-classic"
        }

        defaults["custom"] = {
            "drawStyle": "line",
            "lineInterpolation": "stepAfter",
            "lineWidth": 2,
            "fillOpacity": 8,
            "showPoints": "auto",
            "spanNulls": False
        }

        options = {
            "legend": {
                "displayMode": "table",
                "placement": "bottom",
                "showLegend": True,
                "calcs": [
                    "min", "max", "mean"
                ]
            },
            "tooltip": {"mode": "multi"}
        }

    panels.append({
        "id": pid,
        "type": kind,
        "title": title,
        "datasource": DS,
        "gridPos": {
            "x": x, "y": y, "w": w, "h": h
        },
        "fieldConfig": {
            "defaults": defaults,
            "overrides": []
        },
        "options": options,
        "targets": [
            {
                "refId": chr(65+i),
                "datasource": DS,
                "editorMode": "code",
                "expr": expr,
                "legendFormat": legend,
                "instant": kind == "stat",
                "range": kind != "stat"
            }
            for i, (expr, legend) in enumerate(queries)
        ]
    })


def last(metric, window="48h"):

    return (
        f"last_over_time("
        f"bbox_speedtest_{metric}[{window}])"
    )


def stat(title, expr, x, unit="none",
         thresholds=None):

    panel(
        title, [(expr, "")],
        unit, "stat", x, 6, 4,
        thresholds
    )


def graph(title, queries, unit="none"):

    global y

    panel(title, queries, unit)

    y += 8


BLOAT = [
    {"color": "green", "value": None},
    {"color": "yellow", "value": 30},
    {"color": "orange", "value": 60},
    {"color": "red", "value": 100}
]

# Executive overview

row("01 - Capacity Executive Overview")

stat(
    "Download",
    last("download_mbps"),
    0, "suffix: Mbps"
)

stat(
    "Upload",
    last("upload_mbps"),
    6, "suffix: Mbps"
)

stat(
    "Idle Latency",
    last("idle_latency_ms"),
    12, "ms"
)

stat(
    "Packet Loss",
    last("packet_loss_percent"),
    18, "percent"
)

y += 4

stat(
    "Download Bufferbloat",
    last("bufferbloat_download_ms"),
    0, "ms", BLOAT
)

stat(
    "Upload Bufferbloat",
    last("bufferbloat_upload_ms"),
    6, "ms", BLOAT
)

stat(
    "Last Successful Test Age",
    "time()-" + last(
        "last_timestamp_seconds", "90d"
    ),
    12, "s"
)

stat(
    "Last Test Volume",
    last("total_bytes") + "/1e6",
    18, "suffix: MB"
)

y += 4

# Throughput

row("02 - Throughput History")

graph(
    "Last Measured Download and Upload",
    [
        (last("download_mbps", "26h"), "Download"),
        (last("upload_mbps", "26h"), "Upload")
    ],
    "suffix: Mbps"
)

# Loaded latency

row("03 - Loaded Latency and Bufferbloat")

graph(
    "Idle and Loaded Latency - IQM",
    [
        (last("idle_latency_ms", "26h"), "Idle"),
        (last("download_latency_ms", "26h"), "Download"),
        (last("upload_latency_ms", "26h"), "Upload")
    ],
    "ms"
)

graph(
    "Bufferbloat History",
    [
        (last("bufferbloat_download_ms", "26h"), "Download"),
        (last("bufferbloat_upload_ms", "26h"), "Upload")
    ],
    "ms"
)

graph(
    "Jitter - Idle and Loaded",
    [
        (last("jitter_ms", "26h"), "Idle"),
        (last("download_jitter_ms", "26h"), "Download"),
        (last("upload_jitter_ms", "26h"), "Upload")
    ],
    "ms"
)

# Traffic budget

row("04 - Speedtest Traffic Budget")

stat(
    "Volume Last 24h",
    "sum_over_time(bbox_speedtest_total_bytes[24h])/1e9",
    0, "suffix: GB"
)

stat(
    "Volume Last 7 Days",
    "sum_over_time(bbox_speedtest_total_bytes[7d])/1e9",
    6, "suffix: GB"
)

stat(
    "Volume Last 30 Days",
    "sum_over_time(bbox_speedtest_total_bytes[30d])/1e9",
    12, "suffix: GB"
)

stat(
    "Successful Tests - 30 Days",
    "sum_over_time(bbox_speedtest_success[30d])",
    18
)

y += 4

# Radio and WAN correlation

row("05 - Radio and Network Context")

graph(
    "NR SINR",
    [
        ('bbox_radio_sinr_db{tech="NR"}', "NR SINR")
    ],
    "dB"
)

graph(
    "NR RSRP",
    [
        ('bbox_radio_rsrp_dbm{tech="NR"}', "NR RSRP")
    ],
    "dBm"
)

graph(
    "WAN Throughput",
    [
        ("rate(bbox_wan_rx_bytes_total[1m])*8/1e6", "RX"),
        ("rate(bbox_wan_tx_bytes_total[1m])*8/1e6", "TX")
    ],
    "suffix: Mbps"
)

graph(
    "Internet RTT",
    [
        (
            'bbox_net_rtt_avg_ms{target!="bbox"}',
            "{{target}}"
        )
    ],
    "ms"
)

# Diagnostics

row("06 - Collector Diagnostics")

stat(
    "Last Test Status",
    last("success", "48h"),
    0,
    thresholds=[
        {"color": "red", "value": None},
        {"color": "green", "value": 1}
    ]
)

stat(
    "Last Attempt Age",
    "time()-" + last(
        "last_attempt_timestamp_seconds", "90d"
    ),
    6, "s"
)

stat(
    "Download Duration",
    last("download_duration_seconds"),
    12, "s"
)

stat(
    "Upload Duration",
    last("upload_duration_seconds"),
    18, "s"
)

dashboard = {
    "id": None,
    "uid": "bbox-capacity-engineering",
    "title": "BBOX 5G Capacity Engineering",
    "description": (
        "Speedtest capacity, loaded latency, "
        "bufferbloat and traffic budget. "
        "Speedtest history holds the last measured "
        "value for up to 26 hours."
    ),
    "tags": [
        "BBOX", "5G", "Capacity", "Speedtest"
    ],
    "timezone": "browser",
    "schemaVersion": 39,
    "version": 1,
    "editable": True,
    "refresh": "1m",
    "time": {
        "from": "now-7d",
        "to": "now"
    },
    "templating": {"list": []},
    "annotations": {"list": []},
    "panels": panels
}

output = (
    Path(__file__).resolve().parent
    / "dashboards"
    / "bbox-capacity-engineering.json"
)

output.write_text(
    json.dumps(dashboard, indent=2)
)

print("[OK] Dashboard:", output)
print("[OK] Panels:", len(panels))
