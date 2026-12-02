# ROM playbook

Use **ROMarr** to find, download and import ROMs. Use **RomM** to browse the finished library with cover art. Both use the same files; RomM gets read-only access to the ROM folder. Connect to Tailscale before opening either service. Use files and sources you are entitled to use.

## Find and download a game

1. In ROMarr, open **Library → Add New** or **Discover**, search by game name and choose the right platform. IGDB supplies titles and metadata, not download files.
2. On the game page, choose **Interactive Search**. Check the platform, region, format and source. Select the download action next to the release you want. Avoid variants you did not intend to get, such as ROM hacks, fan translations or a release for a different console.
3. Open **Activity → Queue**. A download can finish before its import does. Wait for **Imported**. If the transfer finished but import has not run, try **Import completed now** and read the result. **Activity → History** shows what ROMarr did.
4. Check **Library → Games** in ROMarr to confirm the file is available. Then open RomM and use **Scan** to pick up new files and fetch images. A file without cover art can still be present and playable in a compatible emulator.

## If it fails

| What ROMarr shows | What to try |
| --- | --- |
| `no usable release among 0 result(s)` | Check the platform and try a short title or alternate spelling. If it still returns nothing, try another configured source or manually import a file you own. |
| `no usable release` with one or more results | Open **Interactive Search** and read the rejection reason. Try an alternate title instead of relaxing matching for every game. For example, search `Mario Tennis` on Game Boy Advance for *Mario Tennis: Power Tour*. |
| `import-failed` | Check the queue details and history. Look for an existing library file before retrying. Use the import preview if offered; do not overwrite a working file or clear the failed entry before recording its reason. |
| Game is visible in ROMarr but not RomM | Scan in RomM and confirm the file is in the finished library, not staging. |
| Game is in RomM but has no cover | Open the game in RomM and use the metadata match or rematch action. Select the correct title and platform. Not every file has a match or an available image. |

Vimm, Archive.org and the homebrew plugins have different coverage. A listing in a plugin does not guarantee a downloadable file or an accepted match. Use manual grabs first; do not turn on broad scheduled searches just to clear failed rows.

## Where files go

Under `$DATA_ROOT` on the media drive:

```text
media/
  roms/                 Finished library, shared by ROMarr and RomM
    gba/                Game Boy Advance files
  games/                Separate from the ROM library
romarr/
  inbox/                Put existing files here for Manual Import
  staging/              In-progress or completed files awaiting import
```

The manual inbox is read-only inside ROMarr, so import cannot remove or rename your source file. See [ROM library setup](../flows/roms.md) for deployment, configuration and backup details.
