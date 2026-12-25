# SSDS 8 — a ledger with an entry signed by a key that is not in force

```text
GOVERNING SSDP: 7.2.1 (identities from PROTOCOL-RELEASE-STATE.yaml)
PLAN: Phase H, part H7a (rule H7R1)
```

Before H7a, an Admission whose key file was missing made a new key, and could append an entry signed with it. No reader
accepts that entry. Since H7a only the preparation of a genesis makes the key, so SSDS can no longer cause this. No real
ledger is known to be in that state.

**The sign.** `ssds status --ledger <id>` shows "position N: key not in force".

**What to do.** H7a does not mend such a ledger, and there are no commands for it yet.

1. Stop every program that writes to this ledger, in this home and in every copy of it.
2. Change nothing: no ref, no key, no witness. Do not run `restore` or `recover`.
3. Keep every copy of the home and of the witnesses, and every key file, the new one too.
4. Ask. The mend depends on what the other copies and the witnesses hold.
