# BBOX 5G Engineering Pro

Advanced 5G radio engineering, network observability,
capacity monitoring and self-healing platform.

## Project status

Release candidate: v1.5.0-rc.1

Private engineering project.

## Architecture

BBOX 5G
  -> Playwright Radio Collector
  -> VictoriaMetrics
  -> Grafana Dashboards and Alerting

Network monitoring:
  -> ICMP Network Collector
  -> Blackbox Exporter (DNS / HTTPS)
  -> VictoriaMetrics

Capacity monitoring:
  -> Ookla Speedtest CLI
  -> Python Speedtest Collector
  -> VictoriaMetrics

## Infrastructure

- Debian 13.8 Trixie
- Oracle VirtualBox
- 2 vCPU
- 4 GB RAM
- 20 GB virtual disk
- Docker Engine and Docker Compose
- Python 3.13
- Playwright / Chromium
- VictoriaMetrics
- Grafana
- Prometheus Blackbox Exporter
- systemd

## Features

### Radio Engineering

- LTE and 5G NR monitoring
- RSRP, RSRQ and SINR
- PCI, TAC and cell identifiers
- Radio bands and channel numbers
- Reported channel bandwidth
- WAN traffic counters
- Historical radio measurements

### Network Observatory

- IPv4 ICMP latency
- Packet loss
- Jitter and latency deviation
- HTTPS availability and response time
- DNS availability and response time

### Capacity Engineering

- Download and upload throughput
- Idle and loaded latency
- Bufferbloat
- Speedtest traffic consumption
- Historical capacity measurements

### Alerting

- 22 Grafana alert rules
- Collector freshness monitoring
- Radio quality thresholds
- Network performance thresholds
- DNS and HTTPS availability
- Warning and Critical severity levels

### Self-Healing

- Radio collector V2.2
- Automatic BBOX authentication
- IPv4 hostname resolution
- Dependency readiness checks
- Application watchdog: 120 seconds
- systemd restart delay: 60 seconds
- Restart rate limiting
- Controlled Chromium shutdown

## Repository structure

    collector/       Python collectors and readiness script
    grafana/         Dashboards and alerting provisioning
    victoriametrics/ Scraping configuration
    blackbox/        DNS and HTTPS monitoring configuration
    systemd/         Services, timers and overrides
    docs/            Engineering documentation
    scripts/         Maintenance and deployment scripts

## Operational services

- bbox-collector.service
- bbox-network.service
- bbox-speedtest.service
- bbox-speedtest.timer (disabled)

## Security

Credentials are managed outside Git.
The repository must not contain passwords,
private keys, browser sessions or raw subscriber data.

## Validation status

- Radio collection: validated
- Network collection: validated
- DNS and HTTPS monitoring: validated
- Grafana alert provisioning: validated
- Radio critical outage detection: validated
- Radio alert recovery: validated
- Radio V2.2 nominal operation: validated
- Self-healing fault injection: pending
- Network outage testing: pending
- Blackbox outage testing: pending
- External notifications: pending
- Backup and restore testing: pending

## Limitations

BBOX firmware interfaces are not guaranteed stable.
The collector relies on authenticated browser responses.
Reported bandwidth is not independently validated.
VirtualBox NAT may affect ICMP measurements.
The application watchdog cannot detect a completely
blocked Python execution loop.
Docker images must be pinned for reproducible deployment.
Speedtest automation remains disabled.

## License

Private project. No public distribution license granted.
Third-party software remains subject to its own licenses.
