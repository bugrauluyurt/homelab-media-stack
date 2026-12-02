# ROM library with ROMarr

ROMarr verifies and imports ROMs into a separate folder library. Questarr and the read-only SFTPGo games page keep their existing folders and do not manage or serve this library. ROMarr is not an emulator.

## Enable and claim the service

1. Select the `roms` Compose profile. `COMPOSE_PROFILES=*` includes it too. Leave it out of an explicit profile list if you do not want it.
2. With the media drive mounted, create `$CONFIG_ROOT/romarr`, `$DATA_ROOT/media/roms`, `$DATA_ROOT/romarr/inbox` and `$DATA_ROOT/romarr/staging` with the configured stack ownership. `scripts/stack-up` also creates missing bind directories when bringing up the whole stack. To start only ROMarr, run `docker compose up -d romarr`.
3. Open `http://127.0.0.1:6868` locally and claim the instance with a strong password (minimum eight characters; there is no username). For remote setup, use an SSH tunnel over Tailscale: `ssh -L 6868:127.0.0.1:6868 <server>`. Do not publish the unclaimed setup page. The password hash and settings live under `$CONFIG_ROOT/romarr`, covered by the settings backup; keep credentials out of Git.
4. If remote access is wanted, run `tailscale serve --bg --https=6868 http://127.0.0.1:6868` after setup. Check tailnet access rules and confirm `tailscale serve status` shows tailnet-only access. Do not use Funnel, a LAN port binding or a router forward.

## Import one ROM first

Copy a ROM you own into `$DATA_ROOT/romarr/inbox`, use **Manual Import** to scan `/downloads`, and preview the platform, destination and verification status. Only confirm an import that preserves the original. The inbox is mounted read-only so ROMarr cannot delete or rename source files. Imported files go under `$DATA_ROOT/media/roms`, separate from the download clients and their seeding data. The settings snapshot does not back up ROM files; the optional media mirror covers them.

The lite install does not configure indexers or download clients. To include trusted ROM Hub sources in Interactive Search, install and enable the desired plugins, then add a **ROM Hub** client with save path `/staging`, test it, and save. This path is writable and separate from the read-only manual inbox. Set **Wanted search** and **RSS sync** intervals to `0` in Settings before enabling the client if you only want manual grabs. If adding a torrent client later, use the stack's qBittorrent behind Gluetun and verify category isolation, file paths and preservation of seeding.

## Disable

If enabled, remove just this Serve endpoint with `tailscale serve --https=6868 off`. Stop and remove ROMarr with `docker compose rm -sf romarr`; select an explicit profile list without `roms` to keep it from coming back on the next stack start. This leaves settings, inbox and imported ROMs intact.
