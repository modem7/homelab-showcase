# Homelab showcase

**93 containers, a two-node Proxmox cluster, and one server outside the house that tells me when it all falls over.**

I'm Alex (modem7), and I've been running a homelab since 2012.
[GitHub](https://github.com/modem7) · [Docker Hub](https://hub.docker.com/u/modem7) · [Wiki](https://www.modem7.com)

This is my real homelab: how it is put together, why, and how I would rebuild it from nothing.

### [▶ Explore the live diagram](https://modem7.github.io/homelab-showcase/#detail)

[![Animated overview: visitors pass through Cloudflare and Traefik to two home servers in a cluster with a QDevice, a third server sits outside, and all are copied to backups](docs/img/hero.svg)](https://modem7.github.io/homelab-showcase/#detail)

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

## The clever bits

| | |
|---|---|
| **It documents itself** | A tool I wrote reads the live APIs and draws the diagrams. [How](docs/architecture.md#automation) |
| **The watchman lives elsewhere** | Monitoring runs outside the home, so it can still shout when the home is offline. [Why](docs/decisions.md#2-monitoring-lives-outside-the-home) |
| **Backups without downtime** | Databases are dumped while their services keep running. [Why](docs/decisions.md#4-database-dumps-without-stopping-services) |
| **DNS survives a dead node** | Two Pi-hole resolvers, each with its own Unbound, on different nodes. [Why](docs/decisions.md#5-two-dns-resolvers-on-separate-nodes) |

## What if a server dies?

A QDevice on the backup server gives the surviving Proxmox node the vote it needs, and some
containers should start there from a copy at most two hours old. Some losses take more work than
that.
[The recovery plan](docs/recovery.md#failure-scenarios) covers them, down to losing both nodes.

## Read

- [Architecture](docs/architecture.md): the layers, with diagrams.
- [Disaster recovery](docs/recovery.md): dependencies, rebuild order and failure scenarios.
- [Decision records](docs/decisions.md): the main choices and why.
- [Smart home](docs/architecture.md#smart-home): how the devices connect.

## Field notes

Problems met along the way, written up for the next person.

- [When a CrowdSec ban goes missing from your blocklist mirror](https://www.modem7.com/books/homelab-notes/page/when-a-crowdsec-ban-goes-missing-from-your-blocklist-mirror): banned locally, but the firewall never heard about it.
- [Matter over Thread on UniFi](https://www.modem7.com/books/homelab-notes/page/matter-over-thread-on-unifi-ipv6-vlans-and-mdns): why IPv6 stays on.
- [Project secrets with SOPS and age](https://www.modem7.com/books/homelab-notes/page/project-secrets-with-sops-and-age-without-a-server): no secrets server to run.
- [A stateless Linux worker for Claude Code](https://www.modem7.com/books/homelab-notes/page/a-stateless-linux-worker-for-claude-code): somewhere safe to send the Linux jobs.

## Tools that came out of it

- [homelab-inventory](https://github.com/modem7/homelab-inventory): documentation and diagrams from live APIs.
- [crowdsec-troubleshooter](https://github.com/modem7/crowdsec-troubleshooter): a wellness check for CrowdSec with Traefik.
- [Taskcrane](https://github.com/modem7/taskcrane): a throwaway Linux box for Claude Code, over SSH.
- [public_scripts](https://github.com/modem7/public_scripts): scripts for the general public.

## What is left out

This is deliberately generalised. Machine names are made up, most applications are only counted,
and configuration files are not included. It is a description to read, not something to deploy.

## About the diagrams

The diagrams and the [live site](https://modem7.github.io/homelab-showcase/#detail) come from the counts-only
page that [homelab-inventory](https://github.com/modem7/homelab-inventory) writes. They show data
collected on 16 December 2026. To refresh them, run this and commit what changes. It needs Python 3.10 or later and Chrome or Edge.
Whatever is in `site/` is published when it reaches `master`.
The front section of the site is in `tools/front.html`. Its three figures and tool list are typed
by hand, so a rebuild does not refresh them.

```sh
python tools/build.py path/to/share-counts.html
```

## Licence

Copyright 2026 modem7. The text and images are licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the full text is in [LICENSE](LICENSE).
