# Disaster recovery

How to bring the homelab back. Server names are those in the
[architecture overview](architecture.md).

The server and guest names here are made up, only to tell machines apart.

## What depends on what

```mermaid
flowchart TD
    N[Network] --> P[Proxmox cluster<br/>servers A and B]
    Q[QDevice on the<br/>Proxmox Backup Server] --> P
    P --> S[Unraid storage<br/>on server B]
    P --> D[DNS<br/>guests A1 and B2]
    P --> A[CrowdSec, Authentik and Traefik<br/>on guest B1]
    D --> A
    S --> A
    A --> R[Apps behind the reverse proxy]
    B[A backup copy] --> P
    K[Credentials and keys] --> B
```

Two things are easy to miss:

- DNS for the home runs inside the cluster. When the cluster is down, machines on the network
  need another resolver.
- Storage is itself a virtual machine, so it cannot come back before its Proxmox node does.

## Before you start

- Get the credentials and decryption keys from somewhere that does not depend on the homelab.
- Choose a backup copy that does not depend on the part you are rebuilding, and check that you
  can reach it by address, not only by name.
- Work from a computer with a working resolver.

## Backup layers

| Layer | Use it when |
|---|---|
| Guest backup | A virtual machine or Linux container is lost or will not start |
| Application backup | A host is fine but its files or definitions are lost |
| Database dump | One database is damaged or lost |
| Network controller backup | The gateway or its settings are lost |

Between them, the levels use three places.

## Rebuild order

1. **Network.** Bring up the Ubiquiti gateway, switches and access points, restoring the
   controller backup if needed. If DNS will be down for a while, change the network's DNS
   setting to a public resolver.
2. **Proxmox.** Bring up both nodes if you can, and the backup server, which runs the QDevice.
   Guests start only while the cluster holds a majority of votes. One node and the QDevice are
   enough. Check that first.
3. **Storage.** Restore or start the Unraid virtual machine on server B with its disks passed through, and
   check the shares.
4. **DNS.** Restore or start guest A1 and guest B2. Check that names resolve, then point the
   network back at them.
5. **Front door.** Restore guest B1. Bring up Traefik and CrowdSec first, then Authentik with
   its database.
6. **Apps.** If restoring from application backups, restore each database before its app.
7. **Everything else.** Restore the remaining guests.
8. **Check.** Confirm public DNS is right, open the apps from outside the home, and look at
   Uptime Kuma.

## Failure scenarios

### One app is broken

Look at its container and recent changes first. If its data is damaged, restore that app's files
or database dump rather than the whole host.

### One guest is lost

Restore it from a guest backup. Then check DNS and the reverse proxy can reach it.

### A DNS resolver is lost

The other resolver is on the other node. Confirm it is answering, then restore the lost one.

### A Proxmox node is lost

The QDevice on the Proxmox Backup Server keeps the surviving node in the majority. If the backup
server is down too, guests will not start until the expected vote count is lowered by hand. A
node that was running guests set to fail over restarts itself when it loses the majority, which
stops its guests. Read the Proxmox cluster documentation before lowering the count, and be sure
the other node is really off. To replace a node, remove the QDevice first and set it up again
afterwards.

Some Linux containers should start on the surviving node from their last copy, losing up to two
hours of changes. Check that they did. Then restore the other guests, the most needed first, in the
rebuild order. Some services depend on one node. If that is the node lost, restore its main guest
on the other first, if it has room. Storage returns once the lost node, or a replacement with the
storage disks attached, is running.

### A storage disk fails

The array has parity. Replace the disk and let Unraid rebuild it before making other changes to
the array.

### The gateway fails

Replace it and restore the controller backup from a copy kept off the gateway.

### The home internet connection fails

Uptime Kuma on server C is outside the home and can see that the connection is down. Nothing in
the homelab needs restoring.

### Both nodes are lost

Follow the whole rebuild order, starting from a backup copy that survived.
