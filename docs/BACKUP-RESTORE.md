# Backup and recovery — design, not yet tested

Git preserves selected source/configuration files; it does not preserve metrics, Grafana runtime state, credentials or VM state.

- Back up VictoriaMetrics and Grafana named volumes using application-consistent methods; alternatively stop the writers and containers before copying volumes. Never treat a live raw file copy as guaranteed consistent.
- Encrypt credential backups and store separately from Git. Keep the SSH private key protected; prefer regenerating deploy credentials on restore.
- Power off the VM for a consistent independent VirtualBox export or backup of the complete VM including disk and configuration. Store on separate media; a snapshot alone is not a backup.
- Record date, versions, image digests, checksums and restore instructions. Test on an isolated VM to avoid duplicate router sessions and probes.
- Verify Grafana login, dashboards, metric history, systemd services, alert rules and data freshness after restore.

RPO/RTO are not measured. Proposed daily data backups and milestone VM backups require owner approval and restoration tests. Never upload secrets or volume archives to the public repository.
