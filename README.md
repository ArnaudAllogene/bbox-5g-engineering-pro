![BBOX 5G Engineering Pro](assets/banner.svg)

[Français](README.fr.md) · [Architecture](docs/ARCHITECTURE.md) · [Installation](docs/INSTALLATION.md) · [Compatibility](docs/COMPATIBILITY.md)

![Status](https://img.shields.io/badge/status-release%20candidate-orange) ![Python](https://img.shields.io/badge/Python-3.13-blue) ![Debian](https://img.shields.io/badge/Debian-13-red) ![Grafana](https://img.shields.io/badge/Grafana-3%20dashboards-orange)

# Take control of your 5G connection

Independent monitoring for the Bouygues Telecom 5G Box. Collect radio telemetry, understand network quality, analyze capacity and detect interruptions without modifying router firmware or installing an agent on the router.

**Current baseline: v1.5.0-rc.1.** Experimental release candidate; installation on a clean machine and watchdog fault recovery have not yet been qualified.

## Reference hardware

![Generic gateway illustration, not a product photograph](assets/hardware-illustration.svg)

The reference subscription is the [Bouygues Telecom 5G Box offer](https://www.bouyguestelecom.fr/offres-internet/5g-box). The tested gateway is reported as Arcadyan, firmware 25.9.36 (30 March 2026), with LTE B3 and NR n78 in NSA mode observed. Exact hardware revision and compatibility with other firmware remain unverified. Pricing and eligibility are intentionally not reproduced. See [compatibility](docs/COMPATIBILITY.md).

## What you can monitor

| Domain | Features |
|---|---|
| Radio engineering | LTE/NR RSRP, RSRQ, SINR, PCI, TAC, cell identifiers, bands, channel numbers, reported bandwidth and WAN counters |
| Network observatory | ICMP RTT, jitter, loss, DNS and HTTPS probes |
| Capacity | Download/upload, idle and loaded latency, bufferbloat, test volume |
| Alerting | 22 Grafana rules, collector freshness, radio and network quality, DNS/HTTPS availability |
| Self-healing | Application watchdog (120 s), systemd restart delay (60 s); nominal operation validated, fault injection pending |

## Architecture

![Data collection and monitoring architecture](assets/architecture.svg)

Reference VM: Debian 13, 2 vCPU, 4 GB RAM, 20 GB virtual disk. Python/Playwright collectors run under systemd; VictoriaMetrics, Grafana and Blackbox Exporter run in Docker Compose. Retention: 90 days. No router root access required.

## Dashboard gallery

Real screenshots from 26 November 2026. Results are specific to this environment.

### Radio Engineering

RSRP, RSRQ and SINR for LTE and NR.

![Radio Engineering](assets/screenshots/radio-dashboard.png)

### Network Observatory

Collector health and LAN/Internet latency.

![Network Observatory](assets/screenshots/network-dashboard.png)

### Capacity Engineering

563.91 Mbps download, 99.96 Mbps upload, 16.81 ms idle latency; upload bufferbloat +198.15 ms.

![Capacity Engineering](assets/screenshots/capacity-dashboard.png)

### Grafana Alerting

Four provisioned rule groups (collapsed in this capture).

![Grafana Alerting](assets/screenshots/alerting-dashboard.png)

## Example benchmark

One real test on the reference connection, 26 November 2026 (not a guarantee):

| Download | Upload | Idle latency | Loaded download | Loaded upload | Loss |
|---:|---:|---:|---:|---:|---:|
| 585.28 Mbps | 102.31 Mbps | 19.67 ms | 49.09 ms | 204.96 ms | 0% |

Upload bufferbloat: +185.29 ms relative to idle. Test traffic: approximately 660 MB. Speedtest is optional and its timer is disabled; obtain the CLI separately and check its terms before use.

## Getting started

Read [installation](docs/INSTALLATION.md) first. This is a manual reference procedure, not a verified one-click installer. Use a dedicated test VM, authorized router credentials and local-only access. See [operations](docs/OPERATIONS.md), [security](SECURITY.md) and [backup](docs/BACKUP-RESTORE.md).

## Project status and contribution

[Project state](docs/PROJECT-STATE.md) · [Changelog](CHANGELOG.md) · [Roadmap](docs/ROADMAP.md) · [Contributing](CONTRIBUTING.md)

Contributions and sanitized compatibility reports are welcome. Never publish subscriber identifiers, raw browser sessions, passwords or public IP addresses.

## Independence and rights

Independent project; not affiliated with, endorsed by or supported by Bouygues Telecom or Arcadyan. Product names identify compatibility only. Third-party components retain their own licenses. The proposed MIT license must be approved by the repository owner before publication. No commercial product photography is redistributed.
