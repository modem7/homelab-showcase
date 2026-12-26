# Homelab showcase

[![Licence: CC BY 4.0](https://img.shields.io/badge/licence-CC%20BY%204.0-981e32)](LICENSE)
[![Last commit](https://img.shields.io/github/last-commit/modem7/homelab-showcase?color=981e32)](https://github.com/modem7/homelab-showcase/commits/master)

![Proxmox](https://img.shields.io/badge/Proxmox-E57000?logo=proxmox&logoColor=white)
![Unraid](https://img.shields.io/badge/Unraid-F15A2C?logo=unraid&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Traefik](https://img.shields.io/badge/Traefik-24A1C1?logo=traefikproxy&logoColor=white)
![Cloudflare](https://img.shields.io/badge/Cloudflare-F38020?logo=cloudflare&logoColor=white)
![CrowdSec](https://img.shields.io/badge/CrowdSec-4B4896)
![Authentik](https://img.shields.io/badge/Authentik-FD4B2D?logo=authentik&logoColor=white)
![Pi-hole](https://img.shields.io/badge/Pi--hole-96060C?logo=pihole&logoColor=white)
![Uptime Kuma](https://img.shields.io/badge/Uptime%20Kuma-3A8F5C?logo=uptimekuma&logoColor=white)

A description of my real homelab: how it is put together and how I would rebuild it.

![Summary: visitors, the front door, services, data and backups](docs/img/summary.png)

## Read

- [Architecture](docs/architecture.md): the layers, with diagrams.
- [Disaster recovery](docs/recovery.md): dependencies, rebuild order and failure scenarios.
- [Decision records](docs/decisions.md): the main choices and why.

## What is left out

This is deliberately generalised. Machine names are made up, most applications are only counted,
and configuration files are not included. It is a description to read, not something to deploy.

## About the diagrams

The two diagram images come from
[homelab-inventory](https://github.com/modem7/homelab-inventory), my tool that reads live APIs
and draws what it finds. They show a counts-only view of data collected on 16 December 2026.

## Licence

Copyright 2026 modem7. The text and images are licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the full text is in [LICENSE](LICENSE).
