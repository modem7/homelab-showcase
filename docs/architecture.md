# Architecture

Counts are from data collected on 16 December 2026.

The server and guest names here are made up, only to tell machines apart.

## Overview

![Overview: visitors reach Traefik through Cloudflare; two clustered servers with a QDevice, and a third, copy to backups](img/overview.svg)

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

Two Proxmox nodes form the cluster. A QDevice on the Proxmox Backup Server, a separate
machine that is not a cluster node, gives the third vote. Two votes out of three are enough, so the cluster keeps
running when one node is lost.

```mermaid
flowchart LR
    subgraph C[Proxmox cluster]
        A[Server A<br/>1 vote] <--> B[Server B<br/>1 vote]
    end
    Q[Proxmox Backup Server<br/>QDevice, 1 vote] -.- C
```

Guest disks live on ZFS storage local to each node. Guest B1, the largest container host, is one
of the guests on server B. Some Linux containers are also copied to the other node every two
hours and set to fail over to it.

## Storage

Unraid provides network storage from a parity-protected array. It runs as a virtual machine on
server B, with the storage disks passed through to it. It does storage only: applications run
elsewhere in the cluster, and the cluster mounts its shares.

## Containers

Containers are defined with Docker Compose. Guest B1 runs 57 of the 93. Containers with health
checks that fail are restarted automatically, and changes of container state send a notification.

## Smart home

Home Assistant runs in its own virtual machine on the cluster. The device counts here are from
1 January 2027, later than the counts above.

![Smart home: Zigbee, Matter over Thread, Wi-Fi, Bluetooth and cloud devices all meet in Home Assistant](img/smart-home.svg)

- **Zigbee** is the largest group, about 70 devices. Zigbee2MQTT talks to them through a
  network-attached coordinator, so the radio does not have to be plugged into a server.
- **Matter over Thread** covers a handful of devices.
  [The field note](https://www.modem7.com/books/homelab-notes/page/matter-over-thread-on-unifi-ipv6-vlans-and-mdns)
  covers what the network needs for it.
- **Wi-Fi, Bluetooth and cloud services** make up the rest.
- **Wall switches and relays** are automated like everything else, and should still switch the lights
  if Home Assistant is down.

The device and automation lists are generated from Home Assistant into a private repository,
next to the restore steps, so that someone else could rebuild it.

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
