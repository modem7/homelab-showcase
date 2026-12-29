# Decision records

The main choices behind the [architecture](architecture.md), and why I made them.

## 1. Compute and storage are separate roles

Services run on a two-node Proxmox cluster, and Unraid only serves storage.

**Why:** each layer can be rebuilt without redesigning the other.

**Consequence:** the [rebuild order](recovery.md#rebuild-order) matters. Two nodes cannot
outvote each other, so a QDevice on the Proxmox Backup Server gives the third vote.

## 2. Monitoring lives outside the home

Uptime Kuma runs on a cloud server.

**Why:** it can still raise an alert when the home connection is down.

**Consequence:** there is one more machine to maintain.

## 3. Encrypted files instead of a secrets server

Secrets for tooling are SOPS files encrypted with age, and they are passed to one command at a time.

**Why:** a secrets server would be one more service to run.

## 4. Database dumps without stopping services

Databases are dumped while their services keep running.

**Why:** copying live database folders was unsafe.

**Consequence:** a new database is added to the backup configuration by hand.

## 5. Two DNS resolvers on separate nodes

Two Pi-hole resolvers, each with its own Unbound, share the same blocklists.

**Why:** DNS survives the loss of a node.

## 6. One identity provider

Authentik provides single sign-on.

**Why:** accounts are managed in one place.

**Consequence:** it comes early in a recovery.

## 7. One reverse proxy as the front door

Traefik is configured from container labels.

**Why:** routing sits next to each service.

## 8. CrowdSec on several machines, one view

Some machines run their own CrowdSec engine and others report to one. All are viewed in one console.

**Why:** one place to see what is happening.

## 9. IPv6 stays on for smart home devices

**Why:** Matter over Thread needs it.

## 10. The inventory does not depend on one container manager

Containers are collected through one interface, with a second, read-only source.

**Why:** replacing the container manager should not break the inventory.
