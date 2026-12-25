# SSDS 8 — a witness whose medium is not mounted

```text
GOVERNING SSDP: 7.2.1 (identities from PROTOCOL-RELEASE-STATE.yaml)
PLAN: Phase H, part H3f (rule H3R8, finding F-H3-1)
```

Before H3f, a `FILE` witness whose medium was not mounted, and which left an empty mount point, was taken for a witness that
holds nothing. SSDS could also write its folder onto that mount point. Since H3f a witness without the ledger's folder does
not answer, and only the first preparation of a genesis makes that folder.

SSDS cannot see a folder that an earlier SSDS left on a mount point: such a folder still answers while the medium is away.

**How to look.** Do this for each witness that lies on a medium of its own.

1. Stop every program that writes to this ledger, and unmount the medium.
2. List the mount point: `ls -A <mount point>`. It must be empty.
3. Mount the medium again. `findmnt -T <the witness's folder>` must name it.

**If the mount point is not empty,** change nothing, delete nothing, and ask. The mend depends on what that folder and the
medium hold.
