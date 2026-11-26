# Security Policy

## Repository

This repository is private.

## Credential management

BBOX credentials are stored outside the repository:

    /etc/bbox-monitor/bbox.password

The radio collector uses systemd LoadCredential.

Never commit:

- BBOX or Grafana passwords.
- SSH private keys.
- GitHub access tokens.
- Browser cookies and authentication sessions.
- IMSI, ICCID or subscriber identifiers.
- Raw Speedtest results.
- Docker persistent data.
- Virtual machine disk images.
- Unreviewed historical backups.

## Network exposure

VictoriaMetrics and Blackbox Exporter are intended
to remain accessible locally on the monitoring VM.

Grafana authentication must remain enabled.
Anonymous access must remain disabled.

## GitHub access

Repository-specific Ed25519 deploy key.
Private key protected with a passphrase.

## Operational security

- Review staged files before every commit.
- Apply least privilege.
- Review dependencies and container images.
- Maintain encrypted backups outside Git.
- Rotate credentials following suspected exposure.
- Do not expose monitoring endpoints to the Internet.

## Known limitations

The current platform is an engineering release candidate.
A complete security assessment remains pending.
