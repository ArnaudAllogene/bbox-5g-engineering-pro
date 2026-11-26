import json
from pathlib import Path

DS = "victoriametrics"
EXPR = "__expr__"

groups = {
    "BBOX - Collectors": [],
    "BBOX - Radio": [],
    "BBOX - Network": [],
    "BBOX - Services": []
}


def add(group, uid, title, query, operator,
        threshold, severity, pending,
        component, description,
        nodata="OK"):

    rule = {
        "uid": uid,
        "title": title,
        "condition": "B",

        "data": [
            {
                "refId": "A",
                "queryType": "",
                "relativeTimeRange": {
                    "from": 600,
                    "to": 0
                },
                "datasourceUid": DS,
                "model": {
                    "datasource": {
                        "type": "prometheus",
                        "uid": DS
                    },
                    "editorMode": "code",
                    "expr": query,
                    "instant": True,
                    "range": False,
                    "intervalMs": 1000,
                    "maxDataPoints": 43200,
                    "refId": "A"
                }
            },
            {
                "refId": "B",
                "queryType": "",
                "relativeTimeRange": {
                    "from": 0,
                    "to": 0
                },
                "datasourceUid": EXPR,
                "model": {
                    "datasource": {
                        "type": EXPR,
                        "uid": EXPR
                    },
                    "expression": "A",
                    "type": "threshold",
                    "refId": "B",
                    "intervalMs": 1000,
                    "maxDataPoints": 43200,
                    "conditions": [
                        {
                            "evaluator": {
                                "type": operator,
                                "params": [threshold]
                            },
                            "operator": {
                                "type": "and"
                            },
                            "query": {
                                "params": ["B"]
                            },
                            "reducer": {
                                "type": "last",
                                "params": []
                            },
                            "type": "query"
                        }
                    ]
                }
            }
        ],

        "noDataState": nodata,
        "execErrState": "Error",

        "for": pending,

        "annotations": {
            "summary": title,
            "description": description
        },

        "labels": {
            "project": "bbox-engineering-pro",
            "severity": severity,
            "component": component
        },

        "isPaused": False
    }

    groups[group].append(rule)


# 01 - COLLECTOR HEALTH

for name, metric, warn in [
    (
        "Radio",
        "bbox_collector_last_sample_timestamp_seconds",
        30
    ),
    (
        "Network",
        "bbox_net_collector_last_sample_timestamp_seconds",
        45
    )
]:

    key = name.lower()

    age = (
        f"(time()-last_over_time({metric}[10m]))"
        " or vector(999999)"
    )

    add(
        "BBOX - Collectors",
        f"bbox-{key}-stale",
        f"{name} Collector Stale",
        f"(({age}) > bool {warn})"
        f" * (({age}) <= bool 120)",
        "gt", 0.5,
        "warning", "30s",
        "collector",
        f"No fresh {name} sample",
        "Alerting"
    )

    add(
        "BBOX - Collectors",
        f"bbox-{key}-down",
        f"{name} Collector Down",
        age,
        "gt", 120,
        "critical", "0s",
        "collector",
        f"{name} collector data unavailable",
        "Alerting"
    )


# 02 - RADIO QUALITY

radio_rules = [
    ("rsrp_dbm", "NR RSRP", -100, -110),
    ("rsrq_db", "NR RSRQ", -15, -19),
    ("sinr_db", "NR SINR", 10, 0)
]

for metric, title, warn, crit in radio_rules:

    q = f'bbox_radio_{metric}{{tech="NR"}}'

    fresh = (
        "((time()-"
        "bbox_collector_last_sample_timestamp_seconds)"
        " < 30)"
    )

    q = f"({q} and on() {fresh})"

    add(
        "BBOX - Radio",
        f"bbox-{metric}-warn",
        f"{title} Degraded",
        f"({q} <= bool {warn})"
        f" * ({q} > bool {crit})",
        "gt", 0.5,
        "warning", "5m",
        "radio",
        f"{title} below warning threshold"
    )

    add(
        "BBOX - Radio",
        f"bbox-{metric}-crit",
        f"{title} Critical",
        f"{q} <= bool {crit}",
        "gt", 0.5,
        "critical", "5m",
        "radio",
        f"{title} below critical threshold"
    )


# 03 - NETWORK PERFORMANCE

network_rules = [

    (
        "internet-rtt",
        "Internet RTT",
        'avg_over_time(bbox_net_rtt_avg_ms'
        '{target!="bbox"}[3m])',
        50, 100
    ),

    (
        "jitter",
        "Internet Jitter",
        'avg_over_time(bbox_net_jitter_ms'
        '{target!="bbox"}[3m])',
        15, 30
    ),

    (
        "loss",
        "Internet Packet Loss",
        'avg_over_time(bbox_net_packet_loss_percent'
        '{target!="bbox"}[3m])',
        2, 10
    ),

    (
        "lan-rtt",
        "BBOX LAN RTT",
        'avg_over_time(bbox_net_rtt_avg_ms'
        '{target="bbox"}[3m])',
        10, 30
    )

]

for key, title, q, warn, crit in network_rules:

    q = (
        f"({q} and on() "
        "((time()-"
        "bbox_net_collector_last_sample_timestamp_seconds)"
        " < 45))"
    )

    add(
        "BBOX - Network",
        f"bbox-{key}-warn",
        f"{title} Degraded",
        f"({q} > bool {warn})"
        f" * ({q} <= bool {crit})",
        "gt", 0.5,
        "warning", "3m",
        "network",
        f"{title} above warning threshold"
    )

    add(
        "BBOX - Network",
        f"bbox-{key}-crit",
        f"{title} Critical",
        q,
        "gt", crit,
        "critical", "3m",
        "network",
        f"{title} above critical threshold"
    )


# 04 - DNS AND HTTPS SERVICES

for key, title, targets in [

    (
        "dns", "DNS",
        ["1.1.1.1", "8.8.8.8", "94.140.14.14"]
    ),

    (
        "https", "HTTPS",
        [
            "https://www.google.com",
            "https://www.cloudflare.com",
            "https://www.microsoft.com"
        ]
    )
]:

    terms = []

    for target in targets:

        labels = (
            f'{{job="bbox_{key}",'
            f'instance="{target}"}}'
        )

        q = (
            f"(probe_success{labels} "
            f"and (up{labels} == 1) "
            f"and ((time()-timestamp("
            f"probe_success{labels})) < 90))"
        )

        terms.append(
            f"(sum({q}) or vector(0))"
        )

    failures = "3-(" + "+".join(terms) + ")"

    add(
        "BBOX - Services",
        f"bbox-{key}-warn",
        f"{title} Partial Failure",
        f"(({failures}) >= bool 1)"
        f" * (({failures}) < bool 3)",
        "gt", 0.5,
        "warning", "2m",
        key,
        f"One or two {title} probes failed",
        "Alerting"
    )

    add(
        "BBOX - Services",
        f"bbox-{key}-crit",
        f"{title} Total Failure",
        failures,
        "gt", 2.5,
        "critical", "2m",
        key,
        f"All three {title} probes failed",
        "Alerting"
    )


document = {
    "apiVersion": 1,
    "groups": [
        {
            "orgId": 1,
            "name": name,
            "folder": "BBOX Alerting",
            "interval": "30s",
            "rules": rules
        }
        for name, rules in groups.items()
    ]
}

output = (
    Path(__file__).resolve().parent
    / "provisioning"
    / "alerting"
    / "bbox-alert-rules.json"
)

output.parent.mkdir(
    parents=True,
    exist_ok=True
)

output.write_text(
    json.dumps(document, indent=2)
)

output.chmod(0o644)

print("[OK] Alerting configuration:", output)

for name, rules in groups.items():
    print(f"[OK] {name}: {len(rules)} rules")

print(
    "[OK] Total rules:",
    sum(len(rules) for rules in groups.values())
)
