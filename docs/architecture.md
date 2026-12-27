# Architecture

Counts are from data collected on 16 December 2026.

The server and guest names here are made up, only to tell machines apart.

## Overview

![Overview: visitors reach Traefik through Cloudflare; three servers copy to backups](img/overview.svg)

- **Server A** and **server B** are the two nodes of a Proxmox cluster. Between them they hold
  21 guests: virtual machines and Linux containers.
- **Guests A1 to A4, B1 and B2** run Docker containers.
  The other 15 are not counted as container hosts.
- **Server C** is a separate server outside the home.

![Summary: 93 containers, 41 apps reachable from outside, 9 app databases, 3 backup places](img/summary.png)

There are 93 containers on the hosts the inventory reads, 41 apps reachable from outside and 9 application databases.

## Edge and DNS

Cloudflare hosts the public DNS and also acts as a proxy.

Inside the home, two Pi-hole resolvers run as virtual machines on different nodes
(guest A1 and guest B2). Each filters with its blocklists and passes queries to its own Unbound
resolver, which forwards outside lookups to Cloudflare and Quad9 over an encrypted connection. A
scheduled job copies the blocklists from one Pi-hole to the other.

The network itself is Ubiquiti: a gateway, switches and Wi-Fi access points.

## Reverse proxy

Traefik, on guest B1, is the reverse proxy for the web apps. Containers opt in and describe their
own routes with labels. Services that are not containers on that host are described in files.
Certificates are issued through a DNS challenge with Cloudflare.

CrowdSec works with Traefik to turn away traffic it has flagged. CrowdSec also runs on other
machines: some have their own engine and others report to one, with a shared console.

## Identity

Authentik provides single sign-on. It works at the reverse proxy or through an app's own
sign-in.

## Compute

Two Proxmox nodes form the cluster. Guest disks live on ZFS storage local to each node.
Guest B1, the largest container host, is one of the guests on server B. A third voter outside the
two nodes keeps the cluster running when one node is lost. Some Linux containers are also copied
to the other node every two hours and set to fail over to it.

## Storage

Unraid provides network storage from a parity-protected array. It runs as a virtual machine on
server B, with the storage disks passed through to it. It does storage only: applications run
elsewhere in the cluster, and the cluster mounts its shares.

## Containers

Containers are defined with Docker Compose. Guest B1 runs 57 of the 93. Containers with health
checks that fail are restarted automatically, and changes of container state send a notification.

## Monitoring

Uptime Kuma runs on server C, outside the home, so it keeps running when the home is offline.
A Homepage dashboard gives one view of the services.

## Backups

Backups are made at more than one level. Between them, the levels use three places.

| Level | What it holds |
|---|---|
| Guest | Whole virtual machines and Linux containers, taken by Proxmox |
| Application | Files, container definitions and database dumps, taken from inside a host |
| Database | Dumps taken while the services keep running |
| Network | The network controller's own configuration backup |

See [disaster recovery](recovery.md) for how they are used.

## Automation

A tool reads the APIs of Proxmox, the container hosts, the network controller, Traefik and
Cloudflare, then writes documentation and diagrams from what it finds.

```mermaid
flowchart LR
    A[Live APIs] --> B[Inventory] --> C[Documentation and diagrams]
    B --> D[Counts-only view] --> E[This repository's images]
```

A self-hosted CI server runs pipelines. There are also virtual machine templates.
