# Security

## Supported versions

Supported is the release that the stable selector `launcher/stable-1.21.1.txt` names, on Minecraft 1.21.1 / NeoForge 21.1.268 / Java 21, with its exact Packwiz metadata. The 26.3 / Fabric versions (up to 3.0.0) are no longer supported. Development/test revisions are not supported production releases. Update this section when production support changes.

## Reporting

Report vulnerabilities privately to the server maintainer using an existing trusted contact channel. Do not post credentials, exploitable private configuration, player data or world files in a public issue. If no trusted channel is available, request a private reporting channel without disclosing sensitive details. No response-time guarantee is established.

## Access and data

- Online authentication and whitelist are mandatory. Least privilege: owner administration, explicit trusted group, ordinary survival without command teleportation. Verify saved LuckPerms grants and non-OP behavior; granular restrictions not yet confirmed.
- Keep RCON, SSH, Unraid administration and other management interfaces private. Verify actual exposure; only intended game traffic should be tunneled. CI must not have administrative access to production.
- Keep RCON passwords, Playit credentials, account keys, private player names/UUIDs, whitelist/ops lists, permission databases, seeds, world files, raw config exports and complete environment dumps outside public Git. Restrict access to backups and logs; redact private identifiers and tokens before sharing. Do not treat gitignore as a substitute for reviewing staged changes.
- Preserve world/player data; use private backups and approved recovery operations. Nightly backups keep seven days and older archives are deleted by the backup plugin ([DEC-009](PROJECT.md#dec-009--production-backups-and-graceful-stop)); delete archive copies and restored data used in a restore drill afterwards. Recovery was last tested by a restore drill on 2026-12-17 (T-035), with a backup of the 4.3.0 server.
- Verify provider provenance, SHA hashes, dependencies, side, licenses and compatibility before accepting changes. No unapproved binary redistribution or untrusted update URLs. HTTPS verification is required for the permanent distribution endpoint; no insecure bypass.

## Threats and incident handling

Primary risks: unauthorized command privileges, exposed management ports/credentials, malicious or compromised dependencies, mismatched releases, world corruption/data loss and unintended exposure of player data. If suspected, stop unsafe publication or deployment, preserve relevant evidence privately, restrict affected access and notify the maintainer. Rotate exposed credentials and revoke access where appropriate; do not assume deleting a public commit revokes a secret. Recover only from a verified compatible backup and retest authentication, permissions and health before resuming. See [operations](docs/OPERATIONS.md) for diagnostic and recovery procedures; production actions require maintainer authorization.
