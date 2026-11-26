![BBOX 5G Engineering Pro](assets/banner.svg)

[English](README.md) · [Installation](docs/INSTALLATION.md) · [Architecture](docs/ARCHITECTURE.md)

# Comprendre et superviser sa connexion 5G

Projet communautaire indépendant de supervision avancée de la Bbox 5G de Bouygues Telecom. Aucun agent sur la box, aucune modification du firmware ni accès root requis. La collecte utilise une session d'administration autorisée.

**Version de référence : v1.5.0-rc.1**, expérimentale. Le watchdog fonctionne en régime nominal ; son déclenchement en panne réelle reste à qualifier. Le redéploiement sur VM vierge n'est pas encore validé.

## Matériel et offre de référence

![Illustration générique, pas une photographie du modèle](assets/hardware-illustration.svg)

[Offre officielle 5G Box de Bouygues Telecom](https://www.bouyguestelecom.fr/offres-internet/5g-box). Équipement de référence identifié comme Arcadyan, firmware 25.9.36 du 30 mars 2026 ; 5G NSA, LTE B3 et NR n78 observés. Révision matérielle exacte non vérifiée. Aucune garantie pour les autres modèles ou versions. [Compatibilité](docs/COMPATIBILITY.md).

## Fonctions

| Domaine | Supervision |
|---|---|
| Radio | RSRP, RSRQ, SINR, PCI, TAC, bandes, canaux, largeur déclarée, compteurs WAN |
| Réseau | Latence ICMP, jitter, pertes, disponibilité DNS et HTTPS |
| Capacité | Débits, latence à vide et sous charge, bufferbloat |
| Alerting | 22 règles Grafana ; fraîcheur, qualité radio et réseau, services |
| Résilience | Watchdog radio 120 s, redémarrage systemd après 60 s |

![Architecture technique](assets/architecture.svg)

## Galerie de supervision

Captures réelles du 26 novembre 2026. Les résultats sont propres à cet environnement.

### Radio Engineering

RSRP, RSRQ et SINR LTE et NR.

![Radio Engineering](assets/screenshots/radio-dashboard.png)

### Network Observatory

État des collecteurs et latence LAN/Internet.

![Network Observatory](assets/screenshots/network-dashboard.png)

### Capacity Engineering

563,91 Mbit/s descendants, 99,96 Mbit/s montants, latence au repos 16,81 ms ; bufferbloat montant +198,15 ms.

![Capacity Engineering](assets/screenshots/capacity-dashboard.png)

### Grafana Alerting

Quatre groupes de règles provisionnés (repliés sur cette capture).

![Grafana Alerting](assets/screenshots/alerting-dashboard.png)

## Exemple de mesure réelle

26 novembre 2026 : 585,28 Mbit/s descendants, 102,31 Mbit/s montants, latence au repos 19,67 ms, sous charge descendante 49,09 ms, sous charge montante 204,96 ms, pertes 0 %. Bufferbloat montant +185,29 ms. Résultat ponctuel non garanti. Le test a consommé environ 660 Mo ; le timer Speedtest reste désactivé.

## Déploiement et exploitation

VM de référence Debian 13, 2 vCPU, 4 Go de RAM, disque 20 Go ; Docker Compose, Python 3.13, Playwright, systemd. VictoriaMetrics conserve 90 jours de métriques.

[Installation manuelle](docs/INSTALLATION.md) · [Exploitation](docs/OPERATIONS.md) · [Sauvegarde et PRA](docs/BACKUP-RESTORE.md) · [Roadmap](docs/ROADMAP.md) · [Contribuer](CONTRIBUTING.md).

Projet indépendant, non affilié à Bouygues Telecom ni à Arcadyan. Les marques servent uniquement à identifier le matériel. Les composants tiers conservent leurs licences. Licence MIT proposée, à approuver par le propriétaire avant publication. Aucune photo commerciale n'est redistribuée.
