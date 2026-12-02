# ROM library with ROMarr

ROMarr verifies and imports ROMs into a separate folder library. Questarr and the read-only SFTPGo games page keep their existing folders and do not manage or serve this library. ROMarr is not an emulator.

## Enable and claim the service

1. Select the `roms` Compose profile. `COMPOSE_PROFILES=*` includes it too. Leave it out of an explicit profile list if you do not want it.
2. With the media drive mounted, create `$CONFIG_ROOT/romarr`, `$DATA_ROOT/media/roms` and `$DATA_ROOT/romarr/inbox` with the configured stack ownership. `scripts/stack-up` also creates missing bind directories when bringing up the whole stack. To start only ROMarr, run `docker compose up -d romarr`.
3. Open `http://127.0.0.1:6868` locally and claim the instance with a strong password (minimum eight characters; there is no username). For remote setup, use an SSH tunnel over Tailscale: `ssh -L 6868:127.0.0.1:6868 <server>`. Do not publish the unclaimed setup page. The password hash and settings live under `$CONFIG_ROOT/romarr`, covered by the settings backup; keep credentials out of Git.
4. If remote access is wanted, run `tailscale serve --bg --https=6868 http://127.0.0.1:6868` after setup. Check tailnet access rules and confirm `tailscale serve status` shows tailnet-only access. Do not use Funnel, a LAN port binding or a router forward.

## Import one ROM first

Copy a ROM you own into `$DATA_ROOT/romarr/inbox`, use **Manual Import** to scan `/downloads`, and preview the platform, destination and verification status. Only confirm an import that preserves the original. The inbox is mounted read-only so ROMarr cannot delete or rename source files. Imported files go under `$DATA_ROOT/media/roms`, separate from the download clients and their seeding data. The settings snapshot does not back up ROM files; the optional media mirror covers them.

The lite install does not configure indexers or download clients. Leave automatic grabs off until an interactive test verifies category isolation, file paths and preservation of seeding. If adding a torrent client later, use the stack's qBittorrent behind Gluetun, not a downloader that bypasses the VPN.

## Optional artwork gallery

RomM is a separate Compose project and reads the same ROM library without write access. ROMarr remains responsible for imports. The gallery needs no downloader or access to the main Docker network.

Create `$CONFIG_ROOT/romm/app.env` and `db.env` with permissions `0600`. Set `DB_PASSWD` in the app file and the same value as `MARIADB_PASSWORD` in the database file. Set a separate random `MARIADB_ROOT_PASSWORD` in the database file and a random `ROMM_AUTH_SECRET_KEY` in the app file. For IGDB, set `IGDB_CLIENT_ID` and `IGDB_CLIENT_SECRET` in the app file; Hasheous hash matching is also enabled. Never commit these files.

With the media drive mounted, run `docker compose --env-file .env -f compose.romm.yml up -d --wait`. Claim the admin account locally on port 8086 before enabling tailnet access with `tailscale serve --bg --https=8086 http://127.0.0.1:8086`. Run a library scan in RomM to discover existing files and fetch metadata.

RomM runs a built-in Quick Scan every 30 minutes. Playmatch and Hasheous can look up ROM file hashes, not the ROM files themselves, for metadata matching. This does not enable automatic downloads in ROMarr.

`stack-backup` includes a transactional MariaDB dump and copies of RomM's artwork and assets. It does not copy the live database files, Redis cache or ROMs. The media mirror covers the ROM folder separately. To stop the gallery, remove its Serve endpoint and run `docker compose --env-file .env -f compose.romm.yml down` without `-v`.

## Disable

If enabled, remove just this Serve endpoint with `tailscale serve --https=6868 off`. Stop and remove ROMarr with `docker compose rm -sf romarr`; select an explicit profile list without `roms` to keep it from coming back on the next stack start. This leaves settings, inbox and imported ROMs intact.
