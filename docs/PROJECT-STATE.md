# Project State

Baseline date: 2026-11-26
Target release: v1.5.0-rc.1

## Current components

| Component | Version / State |
|---|---|
| Radio collector | V2.2 |
| Network collector | V1.0 |
| Speedtest collector | V1.0 |
| Blackbox configuration | V1.1 |
| Grafana Alerting | V1.1 |
| Alert rules | 22 |
| Speedtest timer | Disabled |

## Radio collector

Active source:

    collector/bbox_collector_v2_2.py

Previous stable version:

    collector/bbox_collector_v2.py

The collector reads authenticated BBOX CGI responses.
Radio data is injected into VictoriaMetrics every
10 seconds when valid measurements are available.

Application watchdog timeout: 120 seconds.
systemd restart delay: 60 seconds.

## Alert thresholds

Radio collector Warning: age > 30 seconds.
Network collector Warning: age > 45 seconds.
Collector Critical: age > 120 seconds.

## Completed functional tests

Radio collector interruption test:

- Collector stopped for approximately 180 seconds.
- Maximum observed data age: 176.81 seconds.
- Radio Collector Down alert: firing.
- Network collector alerts: inactive.
- Radio collector restarted.
- Fresh data ingestion resumed.
- All 22 Grafana rules returned to normal.

## Last validated V2.2 startup

- systemd startup: 22:43:11 CET.
- BBOX session active: 22:43:25 CET.
- First successful ingestion: 22:43:26 CET.
- Application startup duration: 15 seconds.
- Data freshness: 5.39 seconds.
- Automatic restarts: 0.
- Failed systemd units: 0.

## Next engineering task

Validate the V2.2 application watchdog using
controlled CGI fault injection.

Do not confuse a manual service restart with
validated application self-healing.

## Remaining work

1. Complete GitHub baseline.
2. Back up persistent data and the virtual machine.
3. Validate radio self-healing.
4. Validate network collector outage detection.
5. Validate Blackbox outage detection.
6. Configure external alert notifications.
7. Pin Docker image digests.
8. Document automated installation and recovery.
9. Complete 24-hour endurance testing.
10. Perform security hardening.
