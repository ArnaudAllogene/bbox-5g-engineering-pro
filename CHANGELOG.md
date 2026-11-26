# Changelog

## v1.5.0-rc.1 - 2026-11-26

### Added

- Debian 13 monitoring infrastructure.
- Docker Compose monitoring stack.
- VictoriaMetrics time-series storage.
- Grafana dashboard provisioning.
- LTE and NR radio collectors.
- Authenticated Playwright collection.
- systemd persistent collector services.
- IPv4 BBOX hostname resolution.
- Dependency readiness checks.
- ICMP network monitoring.
- Blackbox DNS and HTTPS monitoring.
- Speedtest capacity collector.
- Radio Engineering dashboard.
- Network Observatory dashboard.
- Capacity Engineering dashboard.
- 22 Grafana alert rules.
- Radio collector V2.2 application watchdog.
- Git repository and environment inventory.

### Fixed

- Collector startup after VM reboot.
- Chromium shutdown handling.
- Docker DNS resolution.
- DNS probe target availability.
- Excessive HTTPS probe traffic.
- Grafana provisioning directory permissions.
- MetricsQL operator precedence causing false alerts.

### Validated

- Persistent radio collection.
- VictoriaMetrics ingestion.
- Radio critical outage detection.
- Alert resolution after service recovery.
- Radio collector V2.2 nominal operation.

### Pending

- Self-healing fault injection validation.
- Network and Blackbox outage testing.
- External alert notifications.
- Docker image digest pinning.
- Automated deployment.
- Backup and restore procedures.
- Long-duration endurance testing.
- Security hardening.

### Notes

Speedtest timer remains disabled.
This is the initial Git baseline.
Earlier development stages are not separate Git releases.
