# Scripts reference

Every file in [`scripts/`](https://github.com/bugrauluyurt/homelab-media-stack/tree/main/scripts): what it does, what runs it, whether it needs root, what it changes and whether a second run is safe. It is for anyone operating or changing the stack; the flow pages tell the story around these scripts, and the [systemd reference](systemd.md) covers the units that run them.

**Anchors.** Each entry's heading is the file name, so its anchor is the file name in lower case with the dots removed: `vpn-port-sync` is `#vpn-port-sync`, `configure-arr.py` is `#configure-arrpy`, `stack_env.py` is `#stack_envpy`.

**Conventions.** Run the scripts as the stack user (`STACK_USER`) from the repository, for example `./scripts/stack-health`. That user has passwordless sudo and is in the docker group ([`host-install`](#host-install) checks both). In the tables and entries:

- **Root**: *no* runs as the stack user without sudo; *sudo* runs as the stack user and calls `sudo` itself for some steps; *sudo if needed* calls `sudo grep` only to read an app's API key from its `config.xml` when that key is missing from `.env`; *yes* must run as root.
- **Module**: the compose profile a script belongs to. When that module is off in `COMPOSE_PROFILES`, the script prints `~ <service> is off (COMPOSE_PROFILES in .env); skipped` and exits 0. See [compose profiles](configuration.md#compose-profiles).
- **Idempotent**: a second run changes nothing. The configure scripts print `+` for a change and `=` for something already in place, so a second run prints only `=` lines.

## Summary

| Script | Run by | Root | Changes state |
|---|---|---|---|
| [`host-install`](#host-install) | by hand, first | sudo | systemd units, udev rules, SSH and Docker config, rpcbind, apcupsd settings |
| [`configure-jellyfin.py`](#configure-jellyfinpy) | by hand | no | Jellyfin API |
| [`configure-sabnzbd.py`](#configure-sabnzbdpy) | by hand | sudo | `.env`, `sabnzbd.ini` (restarts SABnzbd), SABnzbd API |
| [`configure-arr.py`](#configure-arrpy) | by hand | sudo if needed | Radarr, Sonarr, Lidarr and Prowlarr APIs |
| [`configure-bazarr.py`](#configure-bazarrpy) | by hand | sudo if needed | Bazarr API |
| [`configure-lidarr.py`](#configure-lidarrpy) | by hand | sudo if needed | Lidarr API (restarts Lidarr), qBittorrent category, Navidrome admin |
| [`configure-indexers.py`](#configure-indexerspy) | by hand | sudo if needed | Prowlarr API |
| [`configure-plex.py`](#configure-plexpy) | by hand | sudo | Plex `Preferences.xml` (restarts Plex) |
| [`configure-seerr.py`](#configure-seerrpy) | by hand | sudo if needed | Seerr API |
| [`configure-jellyfin-plugins.py`](#configure-jellyfin-pluginspy) | by hand | no | Jellyfin API (restarts Jellyfin) |
| [`subtitle-downloads.sh`](#subtitle-downloadssh) | Jellyfin container startup | yes, in container | Jellyfin web assets and subtitle download loader |
| [`configure-cleanuparr.py`](#configure-cleanuparrpy) | by hand | sudo if needed | Cleanuparr API |
| [`configure-questarr.py`](#configure-questarrpy) | by hand | sudo if needed | Questarr API and database |
| [`configure-sftpgo.py`](#configure-sftpgopy) | by hand | no | folders, starts SFTPGo, SFTPGo API |
| [`configure-jellydash.py`](#configure-jellydashpy) | by hand | no | Jellyfin API key, `.env`, recreates JellyDash, JellyDash database |
| [`configure-dozzle.py`](#configure-dozzlepy) | by hand | no | `users.yml`, starts or restarts Dozzle |
| [`configure-glance.py`](#configure-glancepy) | by hand | no | Jellystat database, `.env`, recreates Glance |
| [`configure-grafana-watch.py`](#configure-grafana-watchpy) | by hand | no | Postgres role in `jellystat-db`, Grafana API |
| [`configure-navidrome.py`](#configure-navidromepy) | by hand | no | `media/singles` folder, Navidrome API |
| [`configure-uptime-kuma.py`](#configure-uptime-kumapy) | by hand | no | Python venv, Uptime Kuma settings and database |
| [`configure-scraparr`](#configure-scraparr) | by hand | no | Scraparr's config file |
| [`stack-up`](#stack-up) | `arr-stack.service` | no | starts containers; may recreate qBittorrent and slskd, restart Dozzle |
| [`vpn-port-sync`](#vpn-port-sync) | `arr-port-sync.timer`, `stack-up`, `stack-update` | no | qBittorrent settings; may restart gluetun |
| [`vpn-import-servers`](#vpn-import-servers) | by hand | no | verified Proton server files outside the repository |
| [`host-firewall`](#host-firewall) | `arr-firewall.service` and `.timer` | yes | iptables and ip6tables rules |
| [`stack-backup`](#stack-backup) | `arr-backup.timer`, `stack-update` | yes | restic repositories, key file, metrics |
| [`storage-mirror`](#storage-mirror) | `arr-mirror.timer`, by hand | yes | the backup drive (remounted read-write, then read-only), its trash, metric, a Scrutiny reading |
| [`storage-spindown`](#storage-spindown) | `arr-spindown.service` | yes | the backup drive's idle timer |
| [`stack-update-check`](#stack-update-check) | `arr-updates.timer` | no | state file, metrics, ntfy |
| [`stack-health`](#stack-health) | `arr-health.timer`, `stack-update`, by hand | sudo | test file on the drive, throwaway containers, ntfy |
| [`activity-watch`](#activity-watch) | `arr-watch.timer` | sudo if needed | state file, ntfy |
| [`downloads-throttle`](#downloads-throttle) | `arr-throttle.timer` | no | qBittorrent speed limits |
| [`youtube-sync.py`](#youtube-syncpy) | `arr-youtube.timer`, `stack-up` | no | Glance channel lists and video rows, metric; `.env` with `--login` |
| [`ups-metrics`](#ups-metrics) | `arr-ups-metrics.timer` | no | metric |
| [`drive-metrics`](#drive-metrics) | `arr-drive-metrics.timer` | yes | metric |
| [`stack-failure-notify`](#stack-failure-notify) | `arr-notify-failure@.service` | yes | ntfy only |
| [`ups-event`](#ups-event) | apcupsd (`apccontrol`) | yes | ntfy only |
| [`stack-update`](#stack-update) | by hand | sudo | pulls images, recreates containers, restores settings |
| [`drive-off`](#drive-off) | by hand | sudo | stops the stack, unmounts and spins down the drive |
| [`vpn-leak-test`](#vpn-leak-test) | by hand | no | nothing |
| [`indexers-check`](#indexers-check) | by hand, `stack-health` | sudo | nothing |
| [`cleanuparr-state`](#cleanuparr-state) | `stack-health` | no | nothing |
| [`viewer-add.py`](#viewer-addpy) | by hand | no | Jellyfin, Seerr, SFTPGo, Navidrome and Needle accounts |
| [`agent-install`](#agent-install) | by hand | no (refuses root) | user unit and agent config |
| [`stack_env.py`](#stack_envpy) | imported | not applicable | `.env` through `set_env` |
| [`stack-env.sh`](#stack-envsh) | sourced | not applicable | nothing itself |
| [`games_accounts.py`](#games_accountspy) | imported | not applicable | SFTPGo accounts |
| [`aliases.zsh`](#aliaseszsh) | `~/.zshrc` or `~/.bashrc` | not applicable | nothing |
| [`changelog.py`](#changelogpy) | release workflows | no | `CHANGELOG.md`, version files |
| [`repo-check`](#repo-check) | CI, by hand | no | nothing |

## Who runs what

Each timer starts the service of the same name, which runs the script. Arrows between scripts mean one calls or imports the other.

```mermaid
flowchart LR
  subgraph units["systemd units"]
    udev["99-arr-storage.rules"]
    stacksvc["arr-stack.service"]
    fwsvc["arr-firewall.service"]
    fwtimer["arr-firewall.timer"]
    porttimer["arr-port-sync.timer"]
    backuptimer["arr-backup.timer"]
    updtimer["arr-updates.timer"]
    healthtimer["arr-health.timer"]
    watchtimer["arr-watch.timer"]
    throttletimer["arr-throttle.timer"]
    yttimer["arr-youtube.timer"]
    mirrortimer["arr-mirror.timer"]
    upstimer["arr-ups-metrics.timer"]
    drivetimer["arr-drive-metrics.timer"]
    failsvc["arr-notify-failure@.service"]
    budev["99-arr-backup.rules"]
    spindownsvc["arr-spindown.service"]
  end
  subgraph hand["by hand"]
    update["update"]
    storageoff["drive-off"]
    addviewer["viewer-add.py"]
    confsftpgo["configure-sftpgo.py"]
  end
  udev -->|"drive on"| stacksvc
  stacksvc --> stackup["stack-up"]
  fwsvc --> firewall["firewall"]
  fwtimer --> firewall
  porttimer --> syncport["vpn-port-sync"]
  backuptimer --> backup["stack-backup"]
  updtimer --> checkupd["stack-update-check"]
  healthtimer --> health["stack-health"]
  watchtimer --> watch["activity-watch"]
  throttletimer --> throttle["downloads-throttle"]
  yttimer --> youtube["youtube-sync.py"]
  mirrortimer --> mirror["storage-mirror"]
  budev -->|"backup drive on"| spindownsvc
  spindownsvc --> spindown["storage-spindown"]
  upstimer --> upsmetrics["ups-metrics"]
  drivetimer --> drivemetrics["drive-metrics"]
  apcupsd["apcupsd, on a power event"] --> upsevent["ups-event"]
  failsvc --> notifyfail["stack-failure-notify"]
  stackup --> youtube
  stackup --> syncport
  update --> backup
  update --> syncport
  update --> health
  storageoff -->|"stops"| stacksvc
  health --> firewall
  health --> throttle
  health --> cstate["cleanuparr-state"]
  health --> checkidx["indexers-check"]
  addviewer --> games["games_accounts.py"]
  confsftpgo --> games
```

The Python scripts import [`stack_env.py`](#stack_envpy) and the bash scripts source [`stack-env.sh`](#stack-envsh) (all but `agent-install`, `changelog.py`, `repo-check` and the Jellyfin container hooks); those links are left out of the diagram.

## Setup

These run by hand while you set the server up, listed in the order [Getting started](../getting-started.md#configure-the-apps) runs them: `host-install`, then `configure-jellyfin.py` after the stack's first start, then the rest. All of them are safe to re-run, for example after changing a key in `.env`.

### host-install

Installs the host side of the stack: renders every template in `host/systemd/` with values from `.env` (see [placeholders](systemd.md#how-the-templates-are-installed)) into `/etc/systemd/system` and `/etc/udev/rules.d`, installs the SSH hardening from `host/sshd_config.d/` and Docker's log rotation from `host/docker/daemon.json`, switches rpcbind off and, when apcupsd is installed, installs the UPS settings from `host/apcupsd/apcupsd.conf` ([Power](../flows/power.md)). It checks prerequisites first and, for anything missing, prints the `apt-get` (Debian, Ubuntu) or `pacman` (Arch) command that installs it, then stops.

- **File:** [`scripts/host-install`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/host-install)
- **Runs:** by hand, first; again after changing `STACK_USER`, `STORAGE_MOUNT`, `STORAGE_UUID`, `BACKUP_MOUNT`, `BACKUP_UUID` or any file in `host/`.
- **Checks:** Docker with the compose and buildx plugins, restic, smartctl, hdparm, lsof, ip6tables, Tailscale, avahi-daemon, mDNS in `/etc/nsswitch.conf`, Python 3.9 or newer, passwordless sudo, the stack user in the docker group, and that `ARR_SUBNET` overlaps no other Docker network and holds `PROWLARR_IP`.
- **Root:** sudo; it needs passwordless sudo (it checks `sudo -n true`).
- **Changes:** writes the units, timers and udev rules, then `systemctl daemon-reload` and `udevadm control --reload`; installs `/etc/ssh/sshd_config.d/10-arr-hardening.conf` (keys only, no root login), checks it with `sshd -t` and reloads ssh, warning when the `Include` line is missing from `sshd_config`; installs `/etc/docker/daemon.json` only when it differs, leaving the Docker restart to you because it restarts every container; disables and masks `rpcbind.socket` and `rpcbind.service`. Without `STORAGE_UUID` it skips `99-arr-storage.rules` and removes an installed copy, and without `BACKUP_UUID` the same for `99-arr-backup.rules`. When `/etc/apcupsd` exists it installs `/etc/apcupsd/apcupsd.conf` when it differs, leaving `sudo systemctl restart apcupsd` to you, and links `/etc/apcupsd/onbattery`, `offbattery`, `doshutdown`, `commfailure`, `commok` and `changeme` to [`ups-event`](#ups-event); without apcupsd (no UPS) it skips both. It never enables, starts or restarts a unit.
- **Idempotent:** yes.

### configure-jellyfin.py

Completes Jellyfin's startup wizard: the admin account from `JELLYFIN_USER` (default `admin`) and `JELLYFIN_PASSWORD`, English metadata for the US, and the libraries Movies (`/data/media/movies`) and TV Shows (`/data/media/tv`) with real-time monitoring and chapter image extraction off. The scripts after it need `JELLYFIN_API_KEY`, an API key you create in Jellyfin (Dashboard, API Keys).

- **File:** [`scripts/configure-jellyfin.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-jellyfin.py)
- **Runs:** by hand, once, after the stack's first start and before the other configure scripts.
- **Root:** no.
- **Changes:** Jellyfin's startup API.
- **Idempotent:** yes; it exits at once when the wizard is already complete.

### configure-sabnzbd.py

Configures SABnzbd: the Usenet server from `USENET_*`, download folders `/data/usenet/incomplete` and `/data/usenet/complete` on the media drive (same filesystem as `media/`, so imports are instant moves), the web login, the host names it answers to, the networks it treats as local, and one category per app (`movies`, `tv`, `music`, `games`, `prowlarr`). It tests the server connection and exits with an error when the test fails.

- **File:** [`scripts/configure-sabnzbd.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-sabnzbd.py)
- **Runs:** by hand, before [`configure-arr.py`](#configure-arrpy) when you use Usenet.
- **Needs:** `USENET_HOST`, `USENET_USER`, `USENET_PASS`; `HOMEPAGE_ALLOWED_HOSTS` (its host names become SABnzbd's `host_whitelist`, plus `sabnzbd` for other containers).
- **Root:** sudo, to read SABnzbd's API key from `sabnzbd.ini`.
- **Changes:** writes `SABNZBD_API_KEY` into `.env`; writes `local_ranges` (`LAN_CIDR`, `100.64.0.0/10`, `172.16.0.0/12`, `127.0.0.0/8`) straight into `sabnzbd.ini` with SABnzbd stopped, then starts it again; everything else through SABnzbd's API.
- **Why:** SABnzbd ignores API changes to `local_ranges` (a security setting), and its default private-only list lacks Tailscale's range, so it refused phones on the tailnet.
- **Idempotent:** yes.

### configure-arr.py

Sets up Radarr and Sonarr, Lidarr when the music module is on, and Prowlarr's links to them.

- Radarr and Sonarr: root folder (`/data/media/movies`, `/data/media/tv`); hardlinks, extra files and media info on, recycle bin off; qBittorrent at `gluetun:QBIT_PORT` (category `radarr` or `sonarr`); SABnzbd when `USENET_HOST` is set; a delay profile preferring Usenet, with torrents waiting 60 minutes; a Jellyfin connection that rescans on import; an `Audio Description` custom format scored -10000 in the `HD Bluray + WEB` (Radarr) and `WEB-1080p` (Sonarr) profiles; ntfy alerts for health issues, manual interaction, failed downloads and failed imports when `NTFY_TOPIC` is set.
- Sonarr only: new series folders named `{Series Title} [tvdbid-{TvdbId}]`, an auto-tag `french` for French-language series, which picks Bazarr's French profile, and a delay profile for that tag with no torrent wait, because new French episodes come from the ratio trackers, where an early grab earns ratio.
- Lidarr: root folder `/data/media/music` with new artists unmonitored, hardlinks, qBittorrent (category `music`), SABnzbd, a delay profile of Soulseek, then Usenet, then torrents after 60 minutes, every import list off, ntfy.
- Prowlarr: Radarr, Sonarr (and Lidarr) linked with full sync and their Newznab categories; qBittorrent and SABnzbd (when `USENET_HOST` is set) for grabs from its own search page, into category `prowlarr`, except console and PC games, which go to `games` so Questarr finds them; NZBgeek and NZBFinder, each when its API key (`NZBGEEK_API_KEY`, `NZBFINDER_API_KEY`) is set, ntfy.

- **File:** [`scripts/configure-arr.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-arr.py)
- **Runs:** by hand, after [`configure-sabnzbd.py`](#configure-sabnzbdpy).
- **Needs:** `JELLYFIN_API_KEY` for the Jellyfin connection, and Recyclarr's `HD Bluray + WEB` and `WEB-1080p` quality profiles for the audio-description penalty.
- **Root:** sudo if needed; sudo to read SABnzbd's key when `USENET_HOST` is set.
- **Changes:** API writes to Radarr, Sonarr, Lidarr and Prowlarr.
- **Module:** the Lidarr steps need `music`.
- **Why:** Jellyfin's real-time folder watching is off so the drive can sleep; without the connection, new imports wait for the 12-hourly library scan. The audio-description format matches `Audio Description` but not a bare `AD`, which would hit titles like "AD Astra"; `apps/recyclarr/recyclarr.yml` lists the format under `reset_unmatched_scores.except`, or Recyclarr's sync resets its score to 0. The TVDB id in folder names lets Jellyfin match a show it knows only by its original title. Lidarr's import lists grabbed albums nobody asked for and made every artist refresh slow, so music comes only from what you or Needle ask for. qBittorrent is saved with `forceSave` because it is unreachable until the VPN is up.
- **Idempotent:** yes; every step checks for an existing entry first.

### configure-bazarr.py

Connects Bazarr to Radarr and Sonarr, sets its subtitle providers, and creates two language profiles: `English`, and `French audio` (French, then English) selected by Sonarr's `french` tag. Providers `yifysubtitles` and `subtitlecat` are always on; `opensubtitlescom` (with hash matching and AI or machine translations) and `subsource` join when their `.env` keys are set. It prefers external SRT files and upgrades subtitles.

- **File:** [`scripts/configure-bazarr.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-bazarr.py)
- **Runs:** by hand, after [`configure-arr.py`](#configure-arrpy); again after setting `OPENSUBTITLES_*` or `SUBSOURCE_API_KEY`.
- **Root:** sudo if needed. It reads Bazarr's own key from `$CONFIG_ROOT/bazarr/config/config.yaml`.
- **Changes:** Bazarr settings and language profiles through its API.
- **Why:** image subtitles force a transcode, and embedded ones make Jellyfin read the whole video before web players can use them, hence external SRT only. Don't re-add podnapisi (gone upstream), tvsubtitles (domain dead) or subf2m (HTTP 500 on every search): each cost every search a timeout. Addic7ed is left out because Bazarr can log in to it only through a paid anti-captcha service.
- **Idempotent:** yes.

### configure-lidarr.py

Gives Lidarr its Soulseek source: installs the Tubifarry plugin (Lidarr runs its plugins branch) and restarts Lidarr, adds slskd (`gluetun:5030`) as indexer and download client, and turns Soulseek searching on with a 20-second wait, accent-free search and a looser fallback search. It also turns track renaming on, saves album covers as `folder.jpg` through the Kodi/Emby metadata writer (then refreshes artists so existing albums get theirs), points the qBittorrent category `music` at `/data/torrents/music`, and creates the Navidrome admin from `NAVIDROME_USER` and `NAVIDROME_PASS`.

- **File:** [`scripts/configure-lidarr.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-lidarr.py)
- **Runs:** by hand, after [`configure-arr.py`](#configure-arrpy), which adds Lidarr's root folder, hardlinks, qBittorrent and Prowlarr link.
- **Root:** sudo if needed.
- **Changes:** Lidarr API; restarts the `lidarr` container once, after installing the plugin; qBittorrent category through `docker exec`; Navidrome admin account.
- **Module:** `music`.
- **Why:** the Soulseek indexer gets priority 1 (default 25) so it wins over public torrents, which rarely have seeders for music. The indexer template leaves searching off because Soulseek has no RSS feed; rare albums answer slowly and often drop accents. Lidarr writes no tags, so Navidrome would show no cover without `folder.jpg`. The category saves under `torrents/` so hardlinks into `media/` work.
- **Idempotent:** yes.

### configure-indexers.py

Adds public torrent indexers to Prowlarr (thepiratebay, yts, eztv, limetorrents, torrentproject2, Knaben, and the French torrent9 and world-torrent), plus the semi-private draupnirr and tr4ker once `DRAUPNIRR_API_KEY` or `TR4KER_API_KEY` is set, on an `RSS only` app profile, then runs a real search on every indexer and prints its hit count. Cloudflare-protected sites commonly fail the test; that is expected, not a configuration error. [Indexers](../operations/indexers.md) explains adding and fixing them.

- **File:** [`scripts/configure-indexers.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-indexers.py)
- **Runs:** by hand, after [`configure-arr.py`](#configure-arrpy) so Prowlarr syncs the new indexers to the apps.
- **Root:** sudo if needed.
- **Changes:** Prowlarr API (new indexers at priority 25; the `RSS only` app profile, which the account trackers use).
- **Why:** 1337x is left out: its Cloudflare often blocks residential IPs (error 1006), which Byparr can't get past, and Knaben indexes its listings. The account trackers enforce a ratio, so the apps use them for RSS and interactive search only: a new release has downloaders to upload to, while a backlog search grabs old releases that have none.
- **Idempotent:** yes; indexers already present are skipped, except that account trackers are moved to `RSS only`. The test searches run every time.

### configure-plex.py

Applies Plex preferences that keep playback on Direct Play: the home network and the tailnet (`100.64.0.0/10`) count as local bandwidth, the transcoder uses the `/transcode` RAM disk, library scans run daily instead of watching the folders, trash is not emptied automatically, and preview thumbnails, chapter thumbnails and loudness analysis are off.

- **File:** [`scripts/configure-plex.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-plex.py)
- **Runs:** by hand, once Plex has created its `Preferences.xml`.
- **Root:** sudo, to read and write `Preferences.xml`.
- **Changes:** stops `plex`, writes `Preferences.xml`, starts `plex`; only when a value differs.
- **Module:** `plex`.
- **Why:** without the tailnet range, Plex applies remote bitrate limits to tailnet clients and force-transcodes. Folder watching would keep waking a spinning drive. Plex rewrites `Preferences.xml` when it exits, so the file is written with Plex stopped.
- **Idempotent:** yes.

### configure-seerr.py

Points Seerr at Jellyfin (signing in as `JELLYFIN_USER`), enables every library, connects Radarr (`HD Bluray + WEB`, `/data/media/movies`, only once a film is released) and Sonarr (`WEB-1080p`, `/data/media/tv`, season folders), and sets ntfy for "media available" and "request failed" when `NTFY_TOPIC` is set. On the first run it initializes Seerr and syncs the existing library so what is already on disk shows as available, not requestable.

- **File:** [`scripts/configure-seerr.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-seerr.py)
- **Runs:** by hand, after Jellyfin and the arr apps are configured. Then copy Seerr's API key (Settings, General) into `SEERR_API_KEY` for the scripts after it.
- **Root:** sudo if needed.
- **Changes:** Seerr API.
- **Why:** re-sending the Jellyfin host name once it is stored returns HTTP 500, so later runs sign in with credentials only. Reading Seerr's library list resets every library to disabled, so it is read once for the ids and never again after enabling. New requests are left out of ntfy because JellyDash already pushes them.
- **Idempotent:** yes.

### configure-jellyfin-plugins.py

Sets up Jellyfin's plugins and look. It adds the plugin repositories (IAmParadox27, n00bcodr, Neptune, Jellyfin Stable) and installs File Transformation, Plugin Pages, Home Screen Sections, Jellyfin Enhanced, Neptune Indexers, Neptune MDM, TMDb Box Sets, Fanart and Trakt; uninstalls SeerrFin and Intro Skipper and drops their repositories; sets the Abyss theme CSS and the server name (`JELLYFIN_SERVER_NAME`, default `Home Media`); configures the home screen rows and Jellyfin Enhanced (Seerr requests, arr links, quality and rating tags, `TMDB_API_KEY`, `MDBLIST_API_KEY`); starts the TMDb Box Sets scan once on a fresh install. With `HWACCEL` set it also turns on hardware transcoding (see [compose.gpu.yml](configuration.md#composegpuyml-and-compose_file)). Abyss's Spotlight banner comes from `apps/jellyfin/custom-cont-init.d` on every container start, not from this script.

With both `OPENSUBTITLES_USER` and `OPENSUBTITLES_PASS` set, it installs and configures the official
Open Subtitles plugin. It enables subtitle management for active non-admin viewers while preserving
their other permissions; they can search, download and upload subtitles. Deletion still requires an
administrator. [`subtitle-downloads.sh`](#subtitle-downloadssh) adds the browser's **Save to device**
button separately.

- **File:** [`scripts/configure-jellyfin-plugins.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-jellyfin-plugins.py)
- **Runs:** by hand, after [`configure-seerr.py`](#configure-seerrpy); again after changing `TMDB_API_KEY`, `MDBLIST_API_KEY`, `HWACCEL` or `OPENSUBTITLES_*`.
- **Needs:** `JELLYFIN_API_KEY`, `SEERR_API_KEY`, `TAILSCALE_IP` (external arr links), `HOMEPAGE_ALLOWED_HOSTS` (one Seerr link per host Jellyfin is opened on, so links point where the browser already is).
- **Root:** no.
- **Changes:** Jellyfin API; `docker restart jellyfin` only when a plugin was added or removed or is not yet active.
- **Why:** the home rows' `OrderIndex` has no gaps because Home Screen Sections 3.0.2 returns an empty home screen when index 0 is followed by anything but 1.
- **Idempotent:** yes.

### subtitle-downloads.sh

Adds **Save to device** beside Open Subtitles search results in Jellyfin's web interface. It copies
the repository's JavaScript asset into the web root and adds its loader on every container start,
so image replacement keeps the customization. The browser uses the signed-in viewer's Jellyfin
session to fetch an SRT file; users install no extension. Changes to Jellyfin's UI or API can require
an update; unsupported screens omit or disable the button.

- **File:** [`apps/jellyfin/custom-cont-init.d/subtitle-downloads.sh`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/apps/jellyfin/custom-cont-init.d/subtitle-downloads.sh)
- **Runs:** Jellyfin's `/custom-cont-init.d` startup hooks.
- **Usage:** `subtitle-downloads.sh [WEB_ROOT]`; defaults to `/usr/share/jellyfin/web`. The optional path is for isolated tests.
- **Root:** yes, inside the container.
- **Changes:** Jellyfin's web assets and loader; no credentials.
- **Idempotent:** yes; repeated starts keep one loader and refresh the JavaScript asset.

### configure-cleanuparr.py

Configures Cleanuparr to remove stalled, failed and fake or malicious downloads: the admin account (user `admin`, `CLEANUPARR_PASSWORD`), qBittorrent, Sonarr, Radarr and Lidarr (when the music module is on), the malware blocker with the permissive blocklist, the queue cleaner (3 strikes for failed imports and for downloads stuck on metadata), a stall rule for public and private torrents (12 strikes, reset by any progress, about an hour without progress), and the `games` category ignored. It stays in dry-run while anything is still being connected and ends live unless you pass `--dry-run`.

- **File:** [`scripts/configure-cleanuparr.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-cleanuparr.py)
- **Runs:** by hand, after [`configure-arr.py`](#configure-arrpy).
- **Flags:** `--dry-run` leaves (or puts) Cleanuparr in dry-run mode, where destructive actions are only logged.
- **Root:** sudo if needed.
- **Changes:** Cleanuparr API. It refuses to go live while the download cleaner is on.
- **Why:** the stricter `blacklist` matches `*.srt`, `*.sub` and `*.idx` and would strip subtitles. Game releases legitimately ship `.exe` files and archives. The stall rule covers private torrents and removes them from qBittorrent too, because a tracker that refuses peers (for a low ratio, say) stalls its torrents for good. There is no "slow" rule, since slow is normal on public trackers. The download cleaner (seeding, orphan and no-hardlink removal) stays off because hardlinks mean seeding costs no disk space. [`stack-health`](#stack-health) verifies all three through [`cleanuparr-state`](#cleanuparr-state).
- **Idempotent:** yes.

### configure-questarr.py

Configures Questarr: the admin account (user `admin`, `QUESTARR_PASSWORD`), qBittorrent (category `games`, saving to `/data/torrents/games`), SABnzbd when `SABNZBD_API_KEY` is set, indexers synced from Prowlarr, IGDB credentials when `IGDB_CLIENT_ID` and `IGDB_CLIENT_SECRET` are set, and ntfy notifications through apprise when `NTFY_TOPIC` is set. It prints each downloader's connection test.

- **File:** [`scripts/configure-questarr.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-questarr.py)
- **Runs:** by hand, after [`configure-sabnzbd.py`](#configure-sabnzbdpy) and [`configure-indexers.py`](#configure-indexerspy); again after setting the IGDB keys.
- **Root:** sudo if needed.
- **Changes:** Questarr API; when the login fails, writes the password's bcrypt hash straight into Questarr's database through `docker exec`.
- **Module:** `games`.
- **Why:** Questarr's password policy (8 or more characters with a letter and a digit) rejects a simple password, but its login only compares the hash. Prowlarr is added by `PROWLARR_IP`, not by name, because Prowlarr writes the host it was called on into its download links and Questarr rejects links whose host differs. The sync adds and updates but never removes, so the script deletes indexers Prowlarr no longer has. Questarr has one shared login and no approval step, so the "download started" push is how you learn a viewer picked a release.
- **Idempotent:** yes.

### configure-sftpgo.py

Sets up SFTPGo, the read-only games download page: creates `$DATA_ROOT/usenet/complete/games` (compose mounts it but won't create it) and `$CONFIG_ROOT/sftpgo`, starts `sftpgo`, limits its admin to logins from the server and Docker, and creates or repairs your account from `GAMES_USER` and `GAMES_PASSWORD`. Viewers' accounts come from [`viewer-add.py`](#viewer-addpy); both go through [`games_accounts.py`](#games_accountspy).

- **File:** [`scripts/configure-sftpgo.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-sftpgo.py)
- **Runs:** by hand.
- **Root:** no.
- **Changes:** folders, `docker compose up -d sftpgo`, SFTPGo's REST API.
- **Module:** `games`.
- **Idempotent:** yes.

### configure-jellydash.py

Configures JellyDash: creates a Jellyfin API key named `JellyDash` and stores it in `.env` as `JELLYDASH_JELLYFIN_API_KEY`, brings JellyDash up with it, makes sure the admin `JELLYDASH_USER` exists with `JELLYDASH_PASSWORD`, and adds qBittorrent and SABnzbd to its Downloads page through JellyDash's own connection code, so its validation still applies.

- **File:** [`scripts/configure-jellydash.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-jellydash.py)
- **Runs:** by hand, after [`configure-sabnzbd.py`](#configure-sabnzbdpy).
- **Root:** no.
- **Changes:** Jellyfin API key; `.env`; `docker compose up -d jellydash`, which recreates it when the key changed; JellyDash's database through `docker exec`.
- **Module:** `stats`.
- **Why:** JellyDash refuses passwords under 8 characters, but its login only verifies the stored hash, so the account is created with a random password and yours is written as a hash, fed through stdin. qBittorrent needs no login from the Docker network, so its stored password is a placeholder.
- **Idempotent:** yes.

### configure-dozzle.py

Sets Dozzle's login from `DOZZLE_USER` and `DOZZLE_PASSWORD`. It writes `$CONFIG_ROOT/dozzle/users.yml` (mode 600) with Dozzle's own generator (`docker run amir20/dozzle generate`, password through stdin, never on a command line), starts Dozzle, and when the login doesn't work regenerates the file and restarts it. Dozzle refuses to start without `users.yml`, so the first run writes it before starting.

- **File:** [`scripts/configure-dozzle.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-dozzle.py)
- **Runs:** by hand.
- **Root:** no.
- **Changes:** `users.yml`; `docker compose up -d dozzle`, and a restart when the login changed.
- **Module:** `monitoring`.
- **Idempotent:** yes.

### configure-glance.py

Gives Glance the two keys it can't get from the apps' settings pages: it creates a Jellystat API key named `glance` (in Jellystat's `app_config` table) and stores it as `JELLYSTAT_API_KEY`, and copies ChangeDetection.io's generated key from its `changedetection.json` into `CHANGEDETECTION_API_KEY`. Glance is recreated only when one of them changed.

- **File:** [`scripts/configure-glance.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-glance.py)
- **Runs:** by hand, once Jellystat and ChangeDetection.io have started.
- **Root:** no.
- **Changes:** Jellystat's database through `psql` in `jellystat-db`; `.env`; `docker compose up -d glance`.
- **Module:** `dashboards`; the Jellystat key also needs `stats`.
- **Idempotent:** yes.

### configure-grafana-watch.py

Connects Grafana to Jellystat's viewing history, read-only. It creates the Postgres role `grafana_watch_reader` in `jellystat-db` (no superuser, create or replication rights, read-only transactions, 10-second statement timeout), grants it `SELECT` on eight columns of `jf_playback_activity` (`Id`, `UserId`, `UserName`, `NowPlayingItemName`, `SeriesName`, `PlaybackDuration`, `ActivityDateInserted`, `PlayMethod`) and nothing else, verifies those grants, and adds the Grafana datasource "Jellystat (read-only)" (uid `jellystat-readonly`) with a random password. The client IP column stays unreadable. It refuses to go on when the role has unexpected privileges or the existing datasource differs from what it expects.

- **File:** [`scripts/configure-grafana-watch.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-grafana-watch.py)
- **Runs:** by hand, after Jellystat's first visit, since it needs Jellystat's tables.
- **Root:** no.
- **Changes:** role and grants in `jellystat-db`; Grafana API.
- **Module:** `monitoring` (Grafana) and `stats` (`jellystat-db`); skipped when either is off.
- **Idempotent:** yes; the password is set only when the datasource is created.

### configure-navidrome.py

Gives Navidrome a second library, `Singles`, for the songs Needle fetches one by one: makes sure `$DATA_ROOT/media/singles` exists (owned by `PUID:PGID`), that Navidrome has a library on `/singles`, and that every non-admin user can see it (admins see all libraries). It signs in as `NAVIDROME_USER`.

- **File:** [`scripts/configure-navidrome.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-navidrome.py)
- **Runs:** by hand, after [`configure-lidarr.py`](#configure-lidarrpy) has created the Navidrome admin.
- **Root:** no.
- **Changes:** the folder; Navidrome API.
- **Module:** `music`.
- **Why:** Needle's single songs live outside Lidarr's music folder so Lidarr never manages them ([music flow](../flows/music.md)).
- **Idempotent:** yes.

### configure-uptime-kuma.py

Configures Uptime Kuma: the admin account, an ntfy notification that is the default for every monitor, Kuma's DNS cache off, the socket proxy as a Docker host, and a status page at `/status/stack` listing every monitor. The monitors: one HTTP monitor per published TCP port of every enabled service (SFTP on 2022 and Kuma itself excluded), HTTP monitors for Plex, Byparr, Scraparr and node-exporter, a keyword monitor "media drive mounted" that looks for the mount in node-exporter's metrics, a JSON monitor that gluetun's forwarded port is above 0, and a Docker health monitor for gluetun. A monitor whose service moved, such as node-exporter to the host network, gets its URL updated. Monitors of services gone from compose are deleted; monitors you added by hand are never touched.

- **File:** [`scripts/configure-uptime-kuma.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-uptime-kuma.py)
- **Runs:** by hand, last among the configure scripts, and again after adding or removing a service or switching a module off.
- **Root:** no.
- **Changes:** creates a Python venv in `$STATE/venv` with `python-socketio` from PyPI on first run; Kuma settings, monitors and status page; the admin password's hash in Kuma's database through `docker exec`.
- **Module:** `monitoring`.
- **Why:** Kuma 2 has no REST API, so the script speaks socket.io and re-runs itself inside the venv. Kuma refuses weak passwords, so the one from `.env` is written as a bcrypt hash, fed through stdin so it never shows in a process list. Kuma's DNS cache kept a recreated container's old address and reported it down for good. Proton can stop handing out a forwarded port while the tunnel stays up, which quietly costs torrents their incoming peers.
- **Idempotent:** yes.

### configure-scraparr

Renders `$CONFIG_ROOT/scraparr/config.yaml` (mode 600) from `apps/scraparr/config.yaml.template`, filling in `SONARR_API_KEY`, `RADARR_API_KEY`, `PROWLARR_API_KEY` and `BAZARR_API_KEY`. Scraparr can't read environment variables from its YAML, so the rendered file holds live keys and is written outside the repository, never into it.

- **File:** [`scripts/configure-scraparr`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/configure-scraparr)
- **Runs:** by hand, once the four keys are in `.env`, and after any of them changes; then `docker compose restart scraparr` so Scraparr reads the new file.
- **Root:** no.
- **Changes:** that one file.
- **Module:** `monitoring` (`scraparr`).
- **Idempotent:** yes.

## Timers and automation

These run unattended. The [systemd reference](systemd.md) has each unit's exact schedule and conditions.

### stack-up

Brings the stack up; it is `arr-stack.service`'s `ExecStart`. In order:

1. Refuses to start (exit 1) unless `STORAGE_MOUNT` is a mount point.
2. Creates every missing bind-mount folder under the app-data root (`CONFIG_ROOT`'s parent, which holds `config/` and `state/`) as the stack user. Docker would create them as root, and the services that run as `PUID` could then not write their own settings on a fresh install.
3. Seeds any missing Glance YouTube list, and an empty video row until the first sync, with [`youtube-sync.py --offline`](#youtube-syncpy).
4. Runs `docker compose up -d --remove-orphans`.
5. Fails (exit 1) when a library service is not running: prowlarr, radarr, sonarr, lidarr, bazarr, seerr, plex, jellyfin, navidrome, each only when its module is on.
6. When gluetun runs: waits up to 120 seconds for it to be healthy, then runs [`vpn-port-sync`](#vpn-port-sync), which restores downloaders only when the tunnel and forwarded port are ready. If the wait expires, the existing port-sync timer handles recovery later.
7. Restarts Dozzle when it started before Docker could list the containers.

A compose error with every library service up is only a warning (the VPN is probably still connecting), and the script exits 0.

- **File:** [`scripts/stack-up`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/stack-up)
- **Runs:** [`arr-stack.service`](systemd.md#arr-stackservice), at boot and whenever the media drive mounts. Start it with `sudo systemctl start arr-stack.service` rather than directly.
- **Root:** no; the unit runs it as the stack user.
- **Changes:** creates and starts containers; may recreate qBittorrent and slskd and restart Dozzle; qBittorrent settings through `vpn-port-sync`.
- **Why:** a VPN-only failure must not fail the unit, or systemd marks it failed and the `BindsTo=` drive binding stops working; gluetun retries on its own. After a boot, qBittorrent starts on its saved (stale) forwarded port, and syncing here closes the gap before the timer's next run. Dozzle lists containers once at start and never retries.
- **Idempotent:** yes.

### vpn-import-servers

Imports a verified Proton server pool from downloaded WireGuard configurations without making
network requests. It requires at least two distinct public IPv4 endpoints in the same country,
standard Proton server names matching each configuration's `[Peer]` comment, NAT-PMP on,
Moderate NAT off, the standard `10.2.0.2/32` address and port `51820`, and valid peer public keys.
Free servers, Secure Core, United States pools, and preshared keys are unsupported. Input client
private keys are never written to the output. The supplied country label still needs live exit
verification. [VPN and ports](../flows/vpn-and-ports.md#verified-proton-server-pool) covers rollout.

- **File:** [`scripts/vpn-import-servers`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/vpn-import-servers)
- **Runs:** by hand, with gluetun and its downloaders stopped before changing existing pool files.
- **Usage:** `vpn-import-servers --country Netherlands --output-dir "$CONFIG_ROOT/gluetun/verified-servers" --server 'NL#1=/path/first.conf' --server 'NL#2=/path/second.conf'`.
- **Root:** no, when the output directory is writable by the stack user.
- **Changes:** `manifest.json` and `protonvpn.json` in the chosen directory, replaced atomically after validating every input. Does not edit `.env` or contact Proton.
- **Idempotent:** unchanged records keep their existing files. After changed records are imported, recreate gluetun to apply the pool and current Compose settings, validate the VPN, then run `vpn-port-sync`.

### vpn-port-sync

Reconciles qBittorrent with the live VPN tunnel. It reads the tunnel address (`tun0` in gluetun) and Proton's forwarded port (gluetun's `/tmp/gluetun/forwarded_port`), then changes in qBittorrent only what differs:

- binds it to `tun0` and the tunnel address;
- sets its listen port to the forwarded port, with random port and UPnP off;
- lets Docker's network (`172.16.0.0/12`) and the tailnet (`100.64.0.0/10`) skip the login, while the home network must always log in;
- turns on CSRF protection and Host header validation, allowing `gluetun`, `127.0.0.1`, `HOST_NAME`, `HOST_NAME.local`, `HOST_NAME.*.ts.net` and the server's own addresses.

Each run first requires a healthy VPN, tunnel address and valid forwarded port (1024 to 65535), allowing up to 30 seconds for port forwarding to follow an initial healthy status. It reattaches stopped or detached downloaders even after the VPN recovers on its own, without restarting the healthy VPN or unrelated services. Missing or invalid qBittorrent preferences stop the run rather than writing guessed defaults. It then checks that qBittorrent listens on the tunnel address and port.

After 15 minutes without a ready tunnel, it may restart gluetun, at most once every 2 hours. It waits up to 3 minutes for readiness; if that fails it leaves downloaders untouched and reports failure. Success is reported only after reattachment and port verification. No extra watcher or timer is needed. [VPN and ports](../flows/vpn-and-ports.md) tells the whole story.

- **File:** [`scripts/vpn-port-sync`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/vpn-port-sync)
- **Runs:** [`arr-port-sync.timer`](systemd.md#arr-port-synctimer) (90 seconds after boot, then every 15 minutes), [`stack-up`](#stack-up), [`stack-update`](#stack-update) after a gluetun update, by hand.
- **Root:** no.
- **Changes:** qBittorrent preferences; the gluetun restart described above (an automatic exception the owner approved). State in `$STATE/port-forward-missing-since` and `$STATE/port-forward-last-heal`.
- **Exit:** 1 when the tunnel is down, there is no valid port, or qBittorrent isn't listening; 0 otherwise.
- **Why:** gluetun routes anything sent from the container's bridge address back out `eth0` (so the WebUI can reply), where its firewall drops tracker traffic and every tracker reports "Operation not permitted"; bound to the tunnel, qBittorrent also can't leak if the tunnel disappears. The tunnel address changes whenever Proton reconnects, hence the timer. The 15 minutes are timed by the clock since boot, not by run count, because two runs come about a minute apart at boot. The CSRF and Host checks stop a web page on a tailnet device from forging requests to the login-free API.
- **Idempotent:** yes.

### host-firewall

The host firewall, for IPv4 (`iptables`) and IPv6 (`ip6tables`). It builds three chains and hooks them first into `INPUT` (`ARR-IN`), `OUTPUT` (`ARR-OUT`) and `DOCKER-USER` (`ARR-FWD`):

- Traffic on `lo`, `tailscale0`, `docker0` and `br+` is trusted, as are replies to connections the server opened.
- From the home network (`LAN_CIDR`, and on IPv6 link-local plus the LAN's prefixes) only TCP 8096 (Jellyfin), 5055 (Seerr) and 8090 (the games page) answer, plus ICMP, DHCP, mDNS (UDP 5353) and Tailscale (UDP 41641). Everything else, SSH included, is dropped.
- The server and its containers can't open connections to other home devices; the router (default gateway) is the only exception.

The rules are rebuilt only when the wanted rules change (for example a new IPv6 prefix): a hash of them is stored as a comment in `ARR-IN`. It refuses to apply while ufw or firewalld is active, or when Docker uses its nftables firewall backend, which ignores `DOCKER-USER`. [Security](../security.md) explains the policy.

- **File:** [`scripts/host-firewall`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/host-firewall)
- **Runs:** [`arr-firewall.service`](systemd.md#arr-firewallservice) at boot and [`arr-firewall.timer`](systemd.md#arr-firewalltimer) every 15 minutes; [`stack-health`](#stack-health) runs `host-firewall home-ports`; by hand with sudo.
- **Subcommands:** none (apply); `off` removes every rule it added (they return with the next timer run); `status` prints the rules; `home-ports` prints the ports open to the home network.
- **Root:** yes.
- **Changes:** iptables and ip6tables chains.
- **Why:** Docker's published ports never pass through `INPUT`, so the same policy is hooked into `DOCKER-USER`. Home ports accept only home-network sources, so a global IPv6 address or a router port forward never exposes them to the internet. SSH answers only on the tailnet, so a leaked key is useless from the home network. Macvlan containers have their own LAN addresses and never pass through these rules.
- **Idempotent:** yes.

### stack-backup

Backs up the stack's settings (never media) with restic. It stages:

- `$CONFIG_ROOT`, including the imported `gluetun/verified-servers` pool, skipping what the apps rebuild or fetch again (logs, caches, transcodes, the apps' own backup folders, crash reports, codecs, media metadata and artwork, Python venvs, Grafana plugins, Recyclarr resources, Scrutiny's InfluxDB, gluetun's default `servers` cache, Jellystat's Postgres folder, Jellyfin's extracted subtitles), sockets, log files and live database side files, and copying every SQLite database through SQLite's online backup API;
- `.env`, the stack user's `~/.config/managarr` and `~/.config/qbt-tui`, and `$STATE`;
- a `pg_dump` of Jellystat's database when the stats module is on;
- a transactional MariaDB dump and copies of artwork and assets when the separate RomM project is deployed;
- the Calibre catalogue at `$DATA_ROOT/media/books/metadata.db` through SQLite's online backup API when the books module is on (book files remain excluded);
- the hand-made host files `/etc/fstab`, `/boot/firmware/cmdline.txt`, `/etc/docker/daemon.json`, `/etc/avahi/avahi-daemon.conf` and the stack user's `~/.ssh/authorized_keys`.

It backs this up to `$STORAGE_MOUNT/backups/restic` (tag `arr-stack`, host `HOST_NAME`), prunes it (7 daily, 4 weekly, 6 monthly; the last 5 `pre-update` snapshots kept apart), copies it to a second repository on the system disk (`/var/backups/arr-stack/restic`), on Sundays reads back 5% of the data in both repositories, copies it offsite when `RESTIC_OFFSITE_REPO` is set, and records the time in `/var/lib/arr-backup/last-success` and the Prometheus metric `arr_backup_last_success_timestamp_seconds`. It also keeps `RESTIC_PASSWORD` in `$STORAGE_MOUNT/backups/RESTIC_PASSWORD` (mode 600). It does nothing when the drive isn't mounted. [Backups](../flows/backups.md) covers restoring.

- **File:** [`scripts/stack-backup`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/stack-backup)
- **Runs:** [`arr-backup.timer`](systemd.md#arr-backuptimer) daily at 04:30; [`stack-update`](#stack-update) as `stack-backup pre-update`; by hand with `sudo`.
- **Arguments:** any extra restic tags. With a tag (as `stack-update` passes `pre-update`) it skips the Sunday read-back and the offsite copy; it always prints `snapshot <id>`.
- **Root:** yes; the app configs are owned by several container UIDs.
- **Changes:** restic repositories (created on the first run), key file, success stamp, metric.
- **Why:** a WAL-mode database keeps its newest writes in the `-wal` file, so copying the `.db` alone loses them; the online backup API gives a consistent copy without stopping the app, and retries while an app holds its database mid-checkpoint. The second copy on the system disk keeps the history if the media drive dies; the key beside the repository keeps the drive's backups readable if the system disk dies. `pre-update` snapshots skip the daily thinning, which would otherwise drop one taken the same day.
- **Idempotent:** each run adds a snapshot; retention keeps the repositories bounded.

### storage-mirror

Mirrors the whole media drive onto a second drive, the backup drive at `BACKUP_MOUNT` (default `/mnt/backup`), with `rsync -aHAX --numeric-ids --delete` from `$STORAGE_MOUNT/` to `$BACKUP_MOUNT/`: owners, ACLs, extended attributes and hardlinks are kept, so the copy is exact and a torrent and its library copy still take the space once. A file deleted or overwritten since the last run moves into `$BACKUP_MOUNT/.trash/<YYYY-MM-DD>/` instead of disappearing (rsync's `--backup-dir`, a rename on the same filesystem), and trash days older than 30 days are removed after the copy. It leaves out `/.trash/`, `/lost+found/`, `$DATA_ROOT/usenet/incomplete/` and `$DATA_ROOT/soulseek/incomplete/`. The backup drive is mounted read-only in fstab; the script remounts it read-write for the copy and back to read-only on exit, whether the copy worked or not. On success it writes `arr_mirror_last_success_timestamp_seconds` to `$STATE/metrics/mirror.prom`. [Backups](../flows/backups.md#the-media-mirror) covers restoring files and swapping the backup drive in.

After the metric, while the copy has the backup drive awake, it has Scrutiny read the drives (`docker exec scrutiny scrutiny-collector-metrics run`, or `~ Scrutiny not updated (not running)`), then runs the backup drive's SMART health, sectors and temperature checks ([`drive_smart`](#stack-envsh)). A failed check ends the run with `FATAL: the backup drive failed its SMART <check> check`; the copy and its metric are kept.

It refuses to start (exit 1, `FATAL`) when `BACKUP_UUID` is empty, when either mount is not a mount point, when the backup mount is not the drive `BACKUP_UUID` names (or, with `STORAGE_UUID` set, the media mount is not that drive), or when `DATA_ROOT` is empty.

- **File:** [`scripts/storage-mirror`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/storage-mirror)
- **Runs:** [`arr-mirror.timer`](systemd.md#arr-mirrortimer) daily at 05:30, after the 04:30 settings backup; by hand with `sudo` (the stack-backup skill, which asks first).
- **Flags:** `--dry-run` lists what would change (`rsync -n -i`) and touches nothing, the mount included.
- **Root:** yes; it remounts the backup drive and copies files of every owner.
- **Changes:** `$BACKUP_MOUNT` and its `.trash/`; `$STATE/metrics/mirror.prom`; a Scrutiny collector run.
- **Exit:** 0 when rsync succeeds or exits 24 (files vanished during the copy, normal while downloads run) and the backup drive passes its SMART checks; 1 otherwise, which fails `arr-mirror.service` and pushes ntfy.
- **Why:** mirroring from an unmounted media drive would empty the backup, and onto an unmounted backup mount would fill the system disk, hence the guards. Read-only between runs, nothing but this script can change the copy. The copy is the drive's root, so the backup drive can stand in for the media drive as it is. The trash is pruned by age only: trash that fills the drive makes rsync fail, which alerts. The backup drive sleeps between mirrors ([`storage-spindown`](#storage-spindown)), and `stack-health` and Scrutiny's hourly run leave it asleep, so its SMART data is read here, while the copy has it awake.
- **Idempotent:** yes; a second run copies only what changed.

### storage-spindown

Gives the backup drive a 10-minute idle timer with `smartctl -s standby,120` (the timer counts in 5-second steps), adding `-d sat` for a drive behind a USB bridge, so the drive spins down between mirrors. Any read wakes it again, which takes about 10 seconds. The drive forgets the timer when it loses power, so [`arr-spindown.service`](systemd.md#arr-spindownservice) runs this each time the backup drive mounts. It refuses to run (exit 1, `FATAL`) when `BACKUP_MOUNT` is not a mount point.

- **File:** [`scripts/storage-spindown`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/storage-spindown)
- **Runs:** [`arr-spindown.service`](systemd.md#arr-spindownservice), at boot and whenever the backup drive is plugged in; apply it now with `sudo systemctl start arr-spindown.service`.
- **Root:** yes (smartctl needs it).
- **Changes:** the backup drive's standby timer, held by the drive until it loses power.
- **Why:** two drives spinning in one fanless dual-bay dock kept the media drive about 12 C warmer (40 C alone, 52 to 53 C with both). With the backup drive asleep, the media drive fell from 53 to 50 C within 35 minutes and kept falling.
- **Idempotent:** yes.

### stack-update-check

Checks every image the stack's containers run for a newer build upstream for this machine's architecture. It writes the result to `$STATE/updates` (read by [`stack-health`](#stack-health) and [`stack-update`](#stack-update)) and the metrics `arr_image_updates_available` and `arr_image_updates_checked_timestamp_seconds`, and pushes each update not seen before to ntfy once, flagging a major version change. It never pulls or restarts anything. [Updates](../flows/updates.md) covers the whole cycle.

Images pinned with `@sha256:` are immutable and reported as current without registry requests.
Changing such a pin is a manual configuration change, including the gluetun failover preset.

- **File:** [`scripts/stack-update-check`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/stack-update-check)
- **Runs:** [`arr-updates.timer`](systemd.md#arr-updatestimer) daily at 06:00; by hand.
- **Root:** no.
- **Changes:** `$STATE/updates`, `$STATE/updates.notified`, the metrics file, ntfy.
- **Why:** it compares this architecture's manifest, not the multi-arch index, because the index changes whenever any architecture is rebuilt. Images labelled only `latest` (or not at all) show their build date, so an update never reads "latest -> latest". Dozens of registry lookups are too slow for every health check, hence a daily timer and a state file.
- **Idempotent:** yes; each update notifies once.

### stack-health

One-shot status of the whole stack, grouped as STORAGE, HARDWARE (only where `vcgencmd` exists, as on a Raspberry Pi), SYSTEMD, SECURITY, BACKUPS, POWER (only where `/etc/apcupsd/apcupsd.conf` exists), SERVICES, MONITORING, CLEANUP & INTROS, INDEXERS and VPN. It ends by listing available image updates from `$STATE/updates` (informational, never a failure) and exits 0 only when every check passes. Some of the thresholds:

| Check | Fails when |
|---|---|
| Disks | the media drive, the backup drive or the system disk is 90% full or more |
| Drive SMART | on the media drive, and on the backup drive with `BACKUP_UUID` set: health not passed, any reallocated, pending or uncorrectable sector (NVMe: media errors), or 55 C or hotter. A drive that is asleep passes without being woken; [`storage-mirror`](#storage-mirror) reads the backup drive after each copy |
| Backup drive | with `BACKUP_UUID` set: not mounted at `BACKUP_MOUNT`, or mounted read-write while `arr-mirror.service` isn't running |
| Raspberry Pi | under-voltage, frequency cap, throttling or soft temperature limit right now, or the SoC at 80 C or hotter |
| Backups | the last backup is 48 hours old or more, or a restic copy or the key file is missing; with `BACKUP_UUID` set, `arr-mirror.timer` isn't enabled or the last mirror is 48 hours old or more with none running (drive checks pass while the drive is off) |
| Power | with apcupsd configured: apcupsd isn't running, the UPS isn't answering it (`COMMLOST`), the UPS is on battery, or `arr-ups-metrics.timer` isn't enabled |
| Units | a timer or `arr-stack.service` isn't enabled, or any systemd unit other than `arr-health.service` has failed (the checker evaluates current conditions instead of counting its own retained failure) |
| Firewall | a chain isn't hooked, a port other than the firewall's `home-ports` is open to the home network, or SSH is |
| VPN | the exit country isn't in `VPN_COUNTRIES` or is the United States, or qBittorrent isn't bound to the tunnel on the forwarded port |
| qBittorrent | the alternative download limit is under 1,000,000 bytes/s, or the upload cap differs from `downloads-throttle --upload-cap` |
| Indexers | no indexer passes `indexers-check`, or Prowlarr reports any indexer down for more than 6 hours (the failure names it) |

- **File:** [`scripts/stack-health`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/stack-health)
- **Runs:** [`arr-health.timer`](systemd.md#arr-healthtimer) every 6 hours with `--notify`; [`stack-update`](#stack-update) after recreating containers; by hand (the `health` alias); the operational skills in `ai/homelab-plugin/skills/`.
- **Flags:** `--notify` pushes failing checks to ntfy and remembers the incident in `$STATE/health-failed`. The next successful notifying run sends one recovered message and clears the marker. Failed delivery retains the marker for the next notifying run; no topic configured means notifications are disabled. Notification state updates are locked. Manual checks without `--notify` neither create nor consume this state. The systemd service retries failed checks after five minutes, bounded to four starts per hour; the six-hour timer remains the fallback.
- **Calls:** [`host-firewall`](#host-firewall) `home-ports`, [`downloads-throttle`](#downloads-throttle) `--upload-cap`, [`cleanuparr-state`](#cleanuparr-state), [`indexers-check`](#indexers-check).
- **Root:** sudo (smartctl on both drives, iptables, `sshd -T`, the backup files).
- **Changes:** not read-only: it creates and removes a hardlink test file in `$DATA_ROOT/torrents/movies` and `$DATA_ROOT/media/movies`, and starts throwaway `curlimages/curl` containers on the `arr` network. Don't run it during a look-only investigation.
- **Module:** checks of a switched-off module's services are skipped.
- **Why:** a container created while the memory cgroup was unavailable silently loses its `mem_limit`, and compose won't recreate it because its config is unchanged, hence the memory-limit check. A Jellyfin update can disable plugins built for the older version without anything else failing. Byparr's `/health` launches a real browser, so its container health status is read instead.
- **Idempotent:** yes.

### activity-watch

Pushes alerts that need someone watching all the time: a stream Jellyfin transcodes in software (hardware transcodes are expected and skipped), a Jellyfin device never seen before, a failed Jellyfin login, and a Seerr request approved more than 48 hours ago that is out (Radarr: released; Sonarr: episodes aired) but still has nothing downloaded. Films not yet released are skipped, since Radarr waits for them on purpose. Each alert fires once; what was reported lives in `$STATE/watch-activity.json`, and the first run only records what already exists. When Jellyfin or Seerr answers with an HTTP error it exits quietly.

- **File:** [`scripts/activity-watch`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/activity-watch)
- **Runs:** [`arr-watch.timer`](systemd.md#arr-watchtimer) every minute, from 3 minutes after boot.
- **Root:** sudo if needed.
- **Changes:** its state file; ntfy.
- **Idempotent:** yes; an alert is not repeated.

### downloads-throttle

Keeps qBittorrent's speed limits: an alternative download limit of 20 MB/s and an upload limit of 10 Mbps in both normal and alternative mode. It switches the alternative (capped) mode on while anyone plays something in Jellyfin or Plex or the 5-minute load average is at least twice the CPU count, and off once nobody watches and the load is under the CPU count. It switches off only a cap it switched on itself (marked by `$STATE/throttle-by-script`), so a cap you set by hand stays. Downloads are otherwise unlimited.

- **File:** [`scripts/downloads-throttle`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/downloads-throttle)
- **Runs:** [`arr-throttle.timer`](systemd.md#arr-throttletimer) every minute, from 3 minutes after boot; `stack-health` runs `--upload-cap`.
- **Flags:** `--upload-cap` prints the upload cap as `<Mbps> <bytes per second>` and changes nothing.
- **Root:** no.
- **Changes:** qBittorrent preferences and speed limit mode (an automatic exception the owner approved).
- **Why:** at full speed, decrypting the WireGuard tunnel takes most of the CPU, playback stutters and qBittorrent drops the arr apps' requests; at 40 MB/s the VPN alone kept a Raspberry Pi 5's CPU about 90% busy.
- **Idempotent:** yes.

### youtube-sync.py

Keeps Glance's YouTube channel lists in step with your subscriptions, read through the YouTube Data API (read-only). For each tab in `apps/glance/youtube-channels.json`, or in `$CONFIG_ROOT/glance/youtube-channels.json` when that private copy exists, pinned channels you still follow come first and the remaining slots go to channels whose YouTube topics match the tab (Gaming, Tech, Markets). Each list is written to `$CONFIG_ROOT/glance/youtube-<tab>.yml` only when it changed; a tab with no channels keeps its previous list. Then the newest 25 uploads of each tab's channels (Shorts left out) go to `$CONFIG_ROOT/glance/youtube/<tab>.json`, renamed into place, which Glance serves at `/assets/youtube/` and draws with a `custom-api` widget. Signed in, the uploads come from the Data API (`playlistItems`, one quota unit per channel); otherwise from YouTube's RSS feed. A channel that fails keeps its previous videos and is named in a `!` line. Every sync writes the metric `arr_youtube_sync_timestamp_seconds`.

- **File:** [`scripts/youtube-sync.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/youtube-sync.py)
- **Runs:** [`arr-youtube.timer`](systemd.md#arr-youtubetimer) hourly; [`stack-up`](#stack-up) with `--offline`; by hand once with `--login`.
- **Flags:** none syncs (without `YOUTUBE_REFRESH_TOKEN` it keeps the pinned lists, reads videos from the RSS feed and says so); `--login` signs in once with Google's device flow and stores `YOUTUBE_REFRESH_TOKEN` in `.env`; `--offline` writes only missing lists, from the pinned channels, and an empty video row for each missing tab.
- **Root:** no.
- **Changes:** the list files, the video rows, the metric; `.env` with `--login`.
- **Module:** `dashboards` (`glance`). `stack-health` expects a sync within the last day.
- **Idempotent:** yes.

### ups-metrics

Turns apcupsd's readings (`apcaccess -u status`) into metrics for node-exporter's textfile collector, read by Grafana's UPS dashboard and Glance. It writes `$STATE/metrics/ups.prom` whole and renames it into place:

| Metric | From apcupsd |
|---|---|
| `arr_ups_up` | 1 while apcupsd reaches the UPS (`STATUS` present and not `COMMLOST`) |
| `arr_ups_online`, `arr_ups_on_battery` | `STATUS` contains `ONLINE`, `ONBATT` |
| `arr_ups_battery_charge_percent` | `BCHARGE` |
| `arr_ups_runtime_seconds` | `TIMELEFT`, in seconds |
| `arr_ups_load_percent`, `arr_ups_load_watts` | `LOADPCT`, and that share of `NOMPOWER` |
| `arr_ups_input_voltage`, `arr_ups_battery_voltage` | `LINEV`, `BATTV` |
| `arr_ups_transfers_total`, `arr_ups_on_battery_seconds_total` | `NUMXFERS`, `CUMONBATT` |
| `arr_ups_shutdown_charge_percent`, `arr_ups_shutdown_runtime_seconds` | `MBATTCHG`, `MINTIMEL` in seconds: where apcupsd shuts the server down |

When apcupsd can't reach the UPS, the file holds only `arr_ups_up 0`. A reading the UPS doesn't report is left out.

- **File:** [`scripts/ups-metrics`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/ups-metrics)
- **Runs:** [`arr-ups-metrics.timer`](systemd.md#arr-ups-metricstimer) every 30 seconds, from a minute after boot; skipped without `/etc/apcupsd/apcupsd.conf`.
- **Root:** no.
- **Changes:** `$STATE/metrics/ups.prom`.
- **Idempotent:** yes.

### drive-metrics

Reads each drive's temperature for node-exporter's textfile collector, read by Grafana's Media Server: Overview dashboard and Glance's Drives block. It writes `$STATE/metrics/drives.prom` whole and renames it into place:

| Metric | From |
|---|---|
| `arr_drive_temperature_celsius{drive="media"}` | the disk under `STORAGE_MOUNT` |
| `arr_drive_temperature_celsius{drive="backup"}` | the disk under `BACKUP_MOUNT`, only with `BACKUP_UUID` set and the mirror service running |

It finds each disk from its mount and reads it with `smartctl -j -n standby -A`, adding `-d sat` for a drive behind a USB bridge. A drive that is not mounted is left out, because its mount path would resolve to the system disk; a drive that is asleep is left out too, never woken (`-n standby`). With neither drive readable, the file is empty.

The backup drive is queried only while `arr-mirror.service` reports `activating`
(the running oneshot) or `active`. Inactive, failed, stopping or unknown states,
including a failed systemctl query, skip its SMART query entirely. Standby-aware
SMART reads can still prevent an awake drive from reaching its idle timeout.
When the mirror stops, the next collection removes the backup temperature from
this live metric. Glance falls back to Scrutiny's stored temperature labelled
`last reading`; Grafana retains historical samples but has a gap in live data.
No cached temperature is republished as current, and no drive is forced to sleep.

- **File:** [`scripts/drive-metrics`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/drive-metrics)
- **Runs:** [`arr-drive-metrics.timer`](systemd.md#arr-drive-metricstimer) every minute, from 2 minutes after boot. Optional: `stack-health` doesn't check that the timer is enabled.
- **Root:** yes (smartctl needs it).
- **Changes:** `$STATE/metrics/drives.prom`.
- **Idempotent:** yes.

### stack-failure-notify

The `OnFailure=` handler: pushes "media stack: `<unit>` failed" with the unit's last 8 log lines (at most 1500 characters) to ntfy. Without `NTFY_TOPIC` it does nothing.

- **File:** [`scripts/stack-failure-notify`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/stack-failure-notify)
- **Runs:** [`arr-notify-failure@.service`](systemd.md#arr-notify-failureservice), started with the failed unit's name when `arr-stack`, `arr-firewall`, `arr-backup`, `arr-mirror`, `arr-updates` or `arr-youtube` fails.
- **Arguments:** the unit name.
- **Root:** yes (the unit runs as root).
- **Changes:** one ntfy push per run.

### ups-event

Pushes one ntfy message per apcupsd power event. apcupsd's `apccontrol` runs `/etc/apcupsd/<event>` without naming the event, so [`host-install`](#host-install) links each event's file to this script, which reads the event from the link's name:

| Event | Push |
|---|---|
| `onbattery` | "media stack: on battery", with the charge, the minutes left and the shutdown thresholds |
| `offbattery` | "media stack: power restored" |
| `doshutdown` | "media stack: shutting down": the battery is nearly empty, and the server starts again when power returns |
| `commfailure` | "media stack: UPS not responding": until it is back, a power cut would not shut the server down cleanly |
| `commok` | "media stack: UPS responding again" |
| `changeme` | "media stack: replace the UPS battery" |

- **File:** [`scripts/ups-event`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/ups-event)
- **Runs:** apcupsd through `apccontrol`, on the six events above. [Power](../flows/power.md) has the whole outage sequence.
- **Root:** yes (apccontrol runs it as root).
- **Changes:** one ntfy push per run.
- **Exit:** always 0.
- **Why:** an event script that exits 99 cancels apccontrol's own action for the event, the shutdown included.
- **Idempotent:** yes.

## Day-to-day tools

### stack-update

Updates services safely, in four steps:

1. Takes a settings snapshot with `sudo stack-backup pre-update`, and stops if that fails or the drive is off.
2. Notes each service's current image.
3. Pulls and recreates the services. For each image that changed, the previous one is kept as `<repository>:rollback-<date>-<time>` (one per app; older rollback tags are removed) and recorded in `$STATE/rollback/<service>`. qBittorrent and slskd are recreated with gluetun. After a gluetun update, the script waits for VPN health before [`vpn-port-sync`](#vpn-port-sync) reattaches any detached clients and reconciles the port; a failed wait defers recovery to the existing timer. The updated images are marked current in `$STATE/updates`.
4. Runs [`stack-health`](#stack-health); on a failure it waits for the containers to finish starting, 30 seconds more, and checks again.

It pushes ntfy when recreating or the final health check fails. [Updates](../flows/updates.md) covers the flow.

- **File:** [`scripts/stack-update`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/stack-update)
- **Usage:** `stack-update` (every service `stack-update-check` found an update for); `stack-update jellyfin sonarr` (just these); `stack-update --rollback <service>` (the previous image and its settings from the pre-update snapshot); `stack-update --rollback <service> --image-only` (the previous image, keeping current settings).
- **Runs:** by hand (the `update` alias); the stack-update skill, which asks first.
- **Root:** sudo (backup, restic restore, copying settings back).
- **Changes:** pulls images, recreates containers, tags rollback images; a rollback stops the service, copies its settings folders under `$CONFIG_ROOT` back from the snapshot, fixes their ownership and recreates it.
- **Why:** rollback restores settings by default because updates often migrate an app's database, and the older version can't open a migrated one. Stale `-wal` and `-shm` files beside a restored database are deleted, since they would be replayed on top of the complete copy and corrupt it. Settings are copied over the live folder, not swapped in, because backups leave out caches and artwork.
- **Idempotent:** a second run finds nothing to update. Only an image that actually changed replaces the rollback record, so running it twice never makes the new image the one to roll back to.

### drive-off

Stops the stack and unmounts the media drive so you can switch it off: `sudo systemctl stop arr-stack.service`, `sync`, unmount (three tries, 3 seconds apart; when it stays busy it shows what holds it with `lsof` or `fuser` and exits 1), then spins the disk down with `hdparm -Y`, unless the mount lives on the system disk. [Storage and boot](../flows/storage-and-boot.md) covers switching the drive back on.

- **File:** [`scripts/drive-off`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/drive-off)
- **Runs:** by hand (the `drive-off` alias); the stack-power skill, which asks first.
- **Root:** sudo.
- **Changes:** stops every container of the stack, unmounts and spins down the drive.
- **Idempotent:** yes; it exits 0 when the drive is already unmounted.

### vpn-leak-test

Checks that qBittorrent's traffic leaves through the VPN: it compares the public IPv4 address seen by the host, by gluetun and by qBittorrent (from `api.ipify.org`), then compares Proton's forwarded port with qBittorrent's listen port.

- **File:** [`scripts/vpn-leak-test`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/vpn-leak-test)
- **Runs:** by hand (the `leaktest` alias); the vpn-check skill.
- **Exit:** 0 pass; 1 leak (gluetun's address equals the host's, or qBittorrent's differs from gluetun's); 2 inconclusive (an address couldn't be read). A port mismatch is printed but doesn't change the exit code.
- **Root:** no.
- **Changes:** nothing.
- **Why:** ipify answers in plain text to every client, while ifconfig.me serves HTML to wget, which silently breaks the comparison. The port comes from gluetun's port file because its control API needs authentication.

### indexers-check

Tests every indexer in Prowlarr and prints a table (enabled, test result, queries, failures, average response time, error) and Prowlarr's health warnings. Prowlarr already tracks failures and disables a failing indexer with backoff on its own; this surfaces that on demand.

- **File:** [`scripts/indexers-check`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/indexers-check)
- **Runs:** by hand (the `indexers` alias); [`stack-health`](#stack-health), which needs at least one `PASS`.
- **Root:** sudo; it always reads Prowlarr's key from its `config.xml`.
- **Changes:** nothing in the stack (Prowlarr records the test results as usual).

### cleanuparr-state

Prints Cleanuparr's safety-relevant state on one line: `live|dryrun downloadcleaner=on|off ignored=<categories>`. It signs in as `admin` with `CLEANUPARR_PASSWORD`.

- **File:** [`scripts/cleanuparr-state`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/cleanuparr-state)
- **Runs:** [`stack-health`](#stack-health) (live, download cleaner off, games ignored); by hand.
- **Root:** no.
- **Changes:** nothing.

### viewer-add.py

Gives someone their own accounts, all with one password: a Jellyfin user (watches everything and can search, download and upload subtitles; can't administer or delete), a Seerr user imported from Jellyfin that can request (requests wait for your approval unless `--auto-approve`), a read-only login to the games download page, and a Navidrome user for Needle, named after `NAME` up to any `@`. [Viewers](../flows/viewers.md) covers the Tailscale side, which is a separate step.

- **File:** [`scripts/viewer-add.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/viewer-add.py)
- **Usage:** `viewer-add.py NAME [--auto-approve] [--music-requests] [--spotify]`. It asks for the password, or reads it from stdin when that isn't a terminal. `--music-requests` lets the account get albums and songs in Needle and `--spotify` lets it connect Spotify (both shown and changeable in Needle, Settings, People).
- **Runs:** by hand.
- **Root:** no.
- **Changes:** Jellyfin, Seerr, SFTPGo, Navidrome and Needle accounts through their APIs.
- **Module:** the games login needs `games`; the Navidrome and Needle steps need `music`.
- **Idempotent:** yes; existing accounts keep their password, and the flags only switch permissions on.

### agent-install

Installs the always-on Telegram agent as a user service. It validates the agent's config and Telegram pairing through `ai/agent/gateway.py`, writes `~/.config/arr-agent/config.json` (keeping the old one as `config.previous.json`), renders `ai/agent/arr-agent.service` into `~/.config/systemd/user/` (keeping the old one as `arr-agent.service.previous`) and runs `systemctl --user daemon-reload`. It never starts the service and never replaces the agent's or Telegram's credentials; it prints the commands to check, start and inspect it, and the `loginctl enable-linger` command that lets it run without a login. [AI agent](../flows/ai-agent.md) covers the agent.

- **File:** [`scripts/agent-install`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/agent-install)
- **Flags:** `--enable` enables the service for later boots of the user manager (without starting it); `--profile NAME` picks an existing paired pi-telegram profile (default `default`).
- **Needs:** `node` and the `pi` agent CLI on `PATH`; repository, home and node paths without whitespace, quotes, backslashes or `%`.
- **Runs:** by hand.
- **Root:** no; it refuses to run as root.
- **Changes:** the agent's config file and user unit.
- **Idempotent:** yes.

## Shared helpers

### stack_env.py

Imported by the stack's Python scripts. It reads `.env` (a value wrapped in single or double quotes is unwrapped, because `.env` single-quotes any value containing `$`, which Compose and bash would expand) and provides:

- `REPO`, `ENV` (every `.env` value), `CONFIG` (`CONFIG_ROOT`), `STATE` (the `state` folder next to `CONFIG_ROOT`), `STORAGE` (`STORAGE_MOUNT`, default `/mnt/storage`);
- `COMPOSE_PROFILES=*` in the environment of child processes when `.env` doesn't set it;
- `set_env(key, value)`: replaces the key's line in `.env`, or appends one;
- `http()`: a JSON request that exits with the response on an HTTP error, or returns `None` when `fatal=False`;
- `arr_key(app)`: an arr app's API key from `.env`, else from its `config.xml` through `sudo grep`;
- `wait_ready()`, `notify()` (ntfy, a no-op without `NTFY_TOPIC`);
- `enabled_services()` (`docker compose config --services`) and `require_service(name)`, which prints the "is off" line and exits 0 when the service's module is off.

- **File:** [`scripts/stack_env.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/stack_env.py)
- **Changes:** `.env`, only through `set_env`.

### stack-env.sh

Sourced by the stack's bash scripts. It sets `REPO`, exports every `.env` value, defaults `STORAGE_MOUNT` to `/mnt/storage`, `BACKUP_MOUNT` to `/mnt/backup` and `COMPOSE_PROFILES` to `*`, sets `STATE_ROOT` (the `state` folder next to `CONFIG_ROOT`) and defines:

- `notify TITLE TAGS BODY` (ntfy, a no-op without `NTFY_TOPIC`);
- `write_update_metrics`: pending image updates for node-exporter's textfile collector, written whole and renamed into place so a scrape never sees half a file;
- `disk_of_mount PATH`: the whole disk a mount lives on, bind mounts included;
- `long_down_indexers`: the indexers that Prowlarr's `/api/v1/health` JSON on stdin reports down for more than 6 hours (its `IndexerLongTermStatusCheck`), comma-separated;
- `drive_smart MOUNT CHECK`: whether the disk under `MOUNT` passes `health` (SMART status passed), `sectors` (no reallocated, pending or uncorrectable sector; NVMe: no media errors) or `temperature` (under 55 C), read with `smartctl -j -n standby -a`, adding `-d sat` behind a USB bridge. A drive that is asleep passes without being woken and is read the next time it is used. Used by `stack-health` for both drives and by `storage-mirror` for the backup drive;
- `ups_field NAME`: one apcupsd reading without its unit (`apcaccess -u -p`, so `BCHARGE` reads `100.0`), empty when apcupsd can't be reached;
- `service_enabled NAME`: whether a service is in an active profile;
- `json_get`, `tunnel_ip`, `forwarded_port`, `qbit_prefs`, `vpn_healthy`, `wait_gluetun_healthy`;
- `vpn_apps_attached` and `reattach_vpn_apps`: qBittorrent and slskd share gluetun's network namespace, and when gluetun is restarted or recreated under them they keep "running" with a dead network until they are recreated too. slskd is named only when its module is on, because naming a service starts it even when its profile is off. Reattachment requires a healthy VPN, uses `--no-deps` to avoid touching other services, and waits for the downloaders to answer.

- **File:** [`scripts/stack-env.sh`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/stack-env.sh)
- **Changes:** nothing itself.

### games_accounts.py

Accounts for SFTPGo, the read-only games download page, through its REST API as `SFTPGO_ADMIN_USER`. It is the only supported way to manage those accounts.

- `ensure(name, password)`: creates the account, or re-applies the read-only settings: home `/srv/games`, `list` and `download` only, FTP and WebDAV denied, no uploads, no share links, no two-factor login (a lost phone would lock a viewer out). A password given for an existing account replaces its password.
- `lock_admin()`: lets the admin log in only from `127.0.0.0/8` and `172.16.0.0/12` (the server and Docker).
- `exists(name)`, `login_works(name, password)`, `wait_ready()`.

- **File:** [`scripts/games_accounts.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/games_accounts.py)
- **Used by:** [`configure-sftpgo.py`](#configure-sftpgopy) (your account) and [`viewer-add.py`](#viewer-addpy) (everyone else's).

### aliases.zsh

Terminal shortcuts, sourced from `~/.zshrc` or `~/.bashrc`: `arr` (managarr), `qbt` (qbt-tui), `dock` (lazydocker), `stack` (go to the repository), `health`, `stack-update`, `indexers`, `leaktest` and `drive-off`. The paths use `MEDIA_STACK_DIR`, default `~/homelab-media-stack`. [Terminal](../operations/terminal.md) covers the tools.

- **File:** [`scripts/aliases.zsh`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/aliases.zsh)

## Repository tooling

### changelog.py

Release tooling for this repository, not part of the server. Every change adds its entry as `changelog.d/<name>.<heading>.md`, and those headings decide the next version: `Breaking` or `Removed` bump the major version, `Added`, `Changed` or `Deprecated` the minor, `Fixed` or `Security` the patch; the highest bump present wins. [Releasing](../operations/releasing.md) is the procedure.

- **File:** [`scripts/changelog.py`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/changelog.py)
- **Subcommands:** `next <version-file>` prints the next version (nothing when `changelog.d/` is empty) and rejects a misnamed entry; `cut <version> <version-file>...` writes the entries into `CHANGELOG.md` under the version, deletes them, and writes the version into each JSON version file; `notes <version>` prints a released version's notes.
- **Runs:** the release-pr and release GitHub workflows, `scripts/repo-check`; by hand.
- **Changes:** `CHANGELOG.md`, `changelog.d/` and the version files, with `cut` only.
- **Why:** one file per change, so two pull requests never edit the same lines of `CHANGELOG.md`.

### repo-check

Every check CI and releases run, each tool from a pinned container, so it needs only Docker and Python 3: Python syntax, shell syntax, shellcheck (warnings and up), ruff, the Python unit tests (`tests/` and the agent's), JavaScript unit tests through Node's built-in runner, `docker compose config` against `.env.example` with every module, with none, with the GPU override and with the backup-drive override, a gitleaks secret scan, a heading in these reference pages for every file in `scripts/` and `host/systemd/`, no em or en dashes in tracked files (the vendored Grafana dashboard excepted), every Mermaid diagram rendering, and a strict build of the documentation site. It prints the failed steps and exits 1 when any fails.

- **File:** [`scripts/repo-check`](https://github.com/bugrauluyurt/homelab-media-stack/blob/main/scripts/repo-check)
- **Flags:** `--fast` skips rendering the diagrams and building the documentation site.
- **Runs:** the CI workflow on pull requests and pushes to `main`, and before releases; by hand before you push.
- **Root:** no.
- **Changes:** nothing in the repository.
- **Why:** on a kernel with 16 KiB memory pages, such as the Raspberry Pi 5's, ruff's arm64 build crashes on start, so `repo-check` skips ruff there and says so; CI still runs it on every pull request.

## State files

What the scripts keep between runs. `$STATE` is the `state` folder next to `CONFIG_ROOT`.

| Path | Written by | Read by |
|---|---|---|
| `$STATE/updates`, `$STATE/updates.notified` | `stack-update-check`, `stack-update` | `stack-health`, `stack-update` |
| `$STATE/metrics/*.prom` | `stack-update-check`, `stack-update`, `stack-backup`, `youtube-sync.py` | node-exporter, `stack-health` |
| `$STATE/metrics/mirror.prom` | `storage-mirror` | node-exporter (Glance), `stack-health` |
| `$STATE/metrics/ups.prom` | `ups-metrics` | node-exporter (Grafana's UPS dashboard, Glance) |
| `$STATE/metrics/drives.prom` | `drive-metrics` | node-exporter (Grafana's Media Server: Overview, Glance's Drives block) |
| `$STATE/rollback/<service>` | `stack-update` | `stack-update --rollback` |
| `$STATE/port-forward-missing-since`, `$STATE/port-forward-last-heal` | `vpn-port-sync` | `vpn-port-sync` |
| `$STATE/throttle-by-script` | `downloads-throttle` | `downloads-throttle` |
| `$STATE/watch-activity.json` | `activity-watch` | `activity-watch` |
| `$STATE/venv` | `configure-uptime-kuma.py` | `configure-uptime-kuma.py` |
| `$STORAGE_MOUNT/backups/restic` | `stack-backup` | `stack-update --rollback` |
| `$STORAGE_MOUNT/backups/RESTIC_PASSWORD` | `stack-backup` | `stack-update --rollback`, `stack-health` |
| `/var/backups/arr-stack/restic` | `stack-backup` | `stack-health` |
| `/var/lib/arr-backup/last-success` | `stack-backup` | `stack-health` |
| `$BACKUP_MOUNT/.trash/<date>/` | `storage-mirror` | you, when restoring a file ([Backups](../flows/backups.md#restoring-files-from-the-mirror)) |

## downloads-meeting

**Run by:** `arr-meeting.service`. **Root:** no. **Changes:** qBittorrent transfer state,
its default add-stopped preference, and an atomic journal in the stack state directory.
**Idempotent:** yes.

Serves the Glance Meeting mode iframe on the configured Tailscale IPv4 address, port 4536.
Enable the service after installing its template. Only allowed hostnames and same-origin,
CSRF-token-protected POST requests can change mode; GET requests never change mode.
No API credentials are sent to the browser.

Meeting mode stops all torrents and repeats the check every two seconds. New torrents
explicitly started by an API client can briefly transfer before the next check. The UI
confirms pause only after checking every torrent; unreachable qBittorrent shows an error.
A `missingFiles` torrent counts as inactive only when both reported transfer speeds are
zero. Missing or nonzero speed data stays unconfirmed; other active or unknown states
are not treated as stopped merely because their speeds are zero. Missing-file torrents
are removed from the resume journal (including older journals) and excluded when resuming,
so toggling Meeting mode does not start broken entries.
The service retries automatically and persists intent through a reboot. It does not stop
Soulseek, Usenet, streaming or other devices' traffic, and is not a VPN kill switch.

Turning mode off restores only transfers recorded as active before this controller stopped
them. Torrents already stopped before enabling, and newly added torrents that arrive stopped,
stay stopped. A one-hour duration expires using UTC wall time; manual mode never expires.
The original add-stopped preference is restored. Do not remove the journal while mode is on.

The widget is at the bottom of Glance's Lab right column, after Releases.
`apps/glance/meeting.html` contains the controls, spinner, accessible status messages and
three-second status polling. `apps/glance/assets/meeting-theme.js` sends resolved Glance
colours to the iframe through origin-checked messages, including when the theme changes.
The iframe accepts messages only from its parent page. Neither asset receives app API keys.
