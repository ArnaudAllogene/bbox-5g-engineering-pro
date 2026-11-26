# Architecture

![Architecture](../assets/architecture.svg)

- Host: Debian 13, VirtualBox NAT, reference 2 vCPU / 4 GB / 20 GB.
- Radio: authenticated Playwright Chromium session, native CGI response event, sample injection every 10 s when valid data exists. Local hostname mapping to gateway IPv4. CGI responses do not guarantee modem values themselves are fresh.
- ICMP: parallel probes, 15 s cycles; NAT can distort ICMP measurements.
- Blackbox: DNS and HTTPS HEAD every 30 s; HEAD measures availability and response, not full-page transfer.
- Capacity: manual optional test, timer disabled.
- VictoriaMetrics: Prometheus ingestion and scraping, 90-day retention; host loopback 8428. Blackbox loopback 9115.
- Grafana: provisioned datasource, three dashboards and 22 alert rules. Reference access via VirtualBox host loopback forwarding to guest port 3000.
- Secrets: systemd LoadCredential, root-owned password outside repository. No anonymous Grafana access.

Single VM is a single point of failure. No external monitoring or notification delivery qualified. No HA or guaranteed RTO/RPO.
