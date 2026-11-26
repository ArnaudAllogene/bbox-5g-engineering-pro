import json
from pathlib import Path

DS = {"type": "prometheus", "uid": "victoriametrics"}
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
        "gridPos": {"x": 0, "y": y, "w": 24, "h": 1}
    })
    y += 1


def panel(title, queries, unit="none",
          kind="timeseries", x=0, w=24, h=8):

    global pid
    pid += 1

    defaults = {
        "unit": unit,
        "decimals": 2,
        "noValue": "N/A"
    }

    options = {}

    if kind == "stat":
        defaults["color"] = {"mode": "thresholds"}
        defaults["thresholds"] = {
            "mode": "absolute",
            "steps": [{"color": "blue", "value": None}]
        }

        options = {
            "colorMode": "value",
            "graphMode": "none",
            "textMode": "auto",
            "reduceOptions": {
                "calcs": ["lastNotNull"],
                "values": False,
                "fields": ""
            }
        }

    else:
        defaults["color"] = {"mode": "palette-classic"}
        defaults["custom"] = {
            "drawStyle": "line",
            "lineWidth": 2,
            "fillOpacity": 8,
            "showPoints": "never",
            "spanNulls": False
        }

        options = {
            "legend": {
                "displayMode": "table",
                "placement": "bottom",
                "showLegend": True,
                "calcs": ["min", "max", "mean", "lastNotNull"]
            },
            "tooltip": {"mode": "multi"}
        }

    p = {
        "id": pid,
        "title": title,
        "type": kind,
        "datasource": DS,
        "gridPos": {"x": x, "y": y, "w": w, "h": h},
        "fieldConfig": {"defaults": defaults, "overrides": []},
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
    }

    panels.append(p)
    return p


def stat(title, expr, x, w=6, unit="none", status=False):
    p = panel(title, [(expr, "")], unit, "stat", x, w, 4)

    if status:
        d = p["fieldConfig"]["defaults"]
        d["thresholds"] = {
            "mode": "absolute",
            "steps": [
                {"color": "red", "value": None},
                {"color": "green", "value": 1}
            ]
        }
        d["mappings"] = [{
            "type": "value",
            "options": {
                "0": {"text": "OFFLINE", "color": "red"},
                "1": {"text": "ONLINE", "color": "green"}
            }
        }]


def graph(title, queries, unit="none"):
    global y
    panel(title, queries, unit)
    y += 8


def net(metric):
    m = "bbox_net_" + metric
    return (
        f"{m} and "
        "(bbox_net_probe_error == 0) and "
        "((time()-bbox_net_last_probe_timestamp_seconds) < 45)"
        f" and (timestamp({m}) == timestamp(bbox_net_probe_error))"
    )


DNS = (
    '{job="bbox_dns",'
    'instance=~"1.1.1.1|8.8.8.8|94.140.14.14"}'
)

HTTPS = '{job="bbox_https"}'

RADIO_AGE = "time()-bbox_collector_last_sample_timestamp_seconds"
NET_AGE = "time()-bbox_net_collector_last_sample_timestamp_seconds"

# 01 - EXECUTIVE OVERVIEW

row("01 - Executive Overview")

stat(
    "Radio Collector",
    f"((bbox_collector_up == bool 1) * "
    f"(({RADIO_AGE}) < bool 30)) or vector(0)",
    0, status=True
)

stat(
    "Network Collector",
    f"((bbox_net_collector_up == bool 1) * "
    f"(({NET_AGE}) < bool 45)) or vector(0)",
    6, status=True
)

stat("Radio Sample Age", RADIO_AGE, 12, unit="s")
stat("Network Sample Age", NET_AGE, 18, unit="s")

y += 4

for i, target in enumerate(
    ["bbox", "cloudflare", "google", "quad9"]
):
    stat(
        target.upper() + " RTT",
        f'({net("rtt_avg_ms")})'
        f' and bbox_net_probe_success{{target="{target}"}} == 1',
        i*6, unit="ms"
    )

y += 4

# 02 - LATENCY

row("02 - LAN and Internet Latency")

graph("RTT Average", [(net("rtt_avg_ms"), "{{target}}")], "ms")
graph("RTT Minimum", [(net("rtt_min_ms"), "{{target}}")], "ms")
graph("RTT Maximum", [(net("rtt_max_ms"), "{{target}}")], "ms")

# 03 - STABILITY

row("03 - Network Stability")

graph("RTT Jitter", [(net("jitter_ms"), "{{target}}")], "ms")
graph("RTT Standard Deviation", [(net("rtt_mdev_ms"), "{{target}}")], "ms")
graph("Packet Loss", [(net("packet_loss_percent"), "{{target}}")], "percent")

graph(
    "ICMP Probe Success",
    [("bbox_net_probe_success", "{{target}}")]
)

# 04 - PERCENTILES

row("04 - Latency Analytics")

for q, name in [(0.5, "P50"), (0.95, "P95"), (0.99, "P99")]:
    graph(
        name + " RTT Average - Rolling 1 hour",
        [(f"quantile_over_time({q}, "
          "bbox_net_rtt_avg_ms[1h])", "{{target}}")],
        "ms"
    )

# 05 - DNS

row("05 - DNS Engineering")

graph(
    "DNS Probe Success",
    [("probe_success" + DNS, "{{instance}}")]
)

graph(
    "DNS Request Duration - Successful Probes",
    [(
        '(probe_dns_duration_seconds'
        '{job="bbox_dns",phase="request",'
        'instance=~"1.1.1.1|8.8.8.8|94.140.14.14"}'
        ' * 1000) and on(job,instance) '
        '(probe_success' + DNS + ' == 1)',
        "{{instance}}"
    )],
    "ms"
)

graph(
    "DNS Availability - Rolling 24h",
    [("avg_over_time(probe_success" + DNS + "[24h])*100",
      "{{instance}}")],
    "percent"
)

# 06 - HTTPS

row("06 - HTTPS Engineering")

graph(
    "HTTPS Probe Success",
    [("probe_success" + HTTPS, "{{instance}}")]
)

graph(
    "HTTPS Total Duration - Successful Probes",
    [(
        "(probe_duration_seconds" + HTTPS + "*1000)"
        " and (probe_success" + HTTPS + " == 1)",
        "{{instance}}"
    )],
    "ms"
)

for phase in ["resolve", "connect", "tls", "processing", "transfer"]:
    graph(
        "HTTPS Phase - " + phase,
        [(
            f'probe_http_duration_seconds'
            f'{{job="bbox_https",phase="{phase}"}}*1000',
            "{{instance}}"
        )],
        "ms"
    )

graph(
    "HTTPS Availability - Rolling 24h",
    [("avg_over_time(probe_success" + HTTPS + "[24h])*100",
      "{{instance}}")],
    "percent"
)

# 07 - RADIO CORRELATION

row("07 - Radio and Network Correlation")

graph(
    "Radio SINR",
    [("bbox_radio_sinr_db", "{{tech}}")],
    "dB"
)

graph(
    "Internet RTT",
    [(net("rtt_avg_ms") + ' and bbox_net_probe_error{target!="bbox"} == 0',
      "{{target}}")],
    "ms"
)

graph(
    "Radio RSRQ",
    [("bbox_radio_rsrq_db", "{{tech}}")],
    "dB"
)

graph(
    "Radio RSRP",
    [("bbox_radio_rsrp_dbm", "{{tech}}")],
    "dBm"
)

graph(
    "WAN Throughput",
    [
        ("rate(bbox_wan_rx_bytes_total[1m])*8/1e6", "Download"),
        ("rate(bbox_wan_tx_bytes_total[1m])*8/1e6", "Upload")
    ],
    "suffix: Mbps"
)

# 08 - COLLECTOR DIAGNOSTICS

row("08 - Collector Diagnostics")

graph(
    "Network Probe Errors",
    [("bbox_net_probe_error", "{{target}}")]
)

graph(
    "Blackbox Scrape Status",
    [('up{job=~"bbox_dns|bbox_https|blackbox_exporter"}',
      "{{instance}}")]
)

graph(
    "Collector Sample Age",
    [
        (RADIO_AGE, "Radio"),
        (NET_AGE, "Network")
    ],
    "s"
)

dashboard = {
    "id": None,
    "uid": "bbox-network-observatory",
    "title": "BBOX Network Performance Observatory",
    "description": "ICMP, DNS, HTTPS, Radio and WAN observability",
    "tags": ["BBOX", "5G", "Network", "Engineering"],
    "timezone": "browser",
    "schemaVersion": 39,
    "version": 1,
    "editable": True,
    "refresh": "15s",
    "time": {"from": "now-1h", "to": "now"},
    "templating": {"list": []},
    "annotations": {"list": []},
    "timepicker": {
        "refresh_intervals": ["10s", "15s", "30s", "1m", "5m"]
    },
    "panels": panels
}

path = Path(__file__).resolve().parent / "dashboards"
path.mkdir(parents=True, exist_ok=True)

output = path / "bbox-network-observatory.json"
output.write_text(json.dumps(dashboard, indent=2))

print("[OK] Dashboard:", output)
print("[OK] Panels:", len(panels))
