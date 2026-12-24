# TeleBackup

**Keep a recoverable copy of your own Instagram messages.**

A free, manual workflow using Instagram's official export and Telegram as a secondary cloud copy. No bot, scraping, API keys, subscription or separate TeleBackup login required. You must sign in to your own Instagram and Telegram accounts to use their services. An optional local-only Python 3 verification helper is included; skip it if you prefer manual hash commands.

> Your private data stays yours. This repository contains instructions and an optional local-only verification helper. Never commit a real export, chat screenshot, account credentials or passphrase.

## Quick start

1. On Instagram, open **Settings → Accounts Center (or Meta Account) → Your information and permissions → Export your information → Create export**. Choose your own Instagram profile, then **Export to device**.
2. Select only **Messages**, choose a date range (All time for a baseline), JSON format, and desired media quality. Start the export. Meta says notification may take up to 30 days; once ready, the download is available for 4 days.
3. Download the ZIP directly from Accounts Center. Keep one copy locally or on an external drive. Open the copy locally and check the date range and a few conversations. Deleted or otherwise unavailable messages may not be included.
4. Encrypt the upload locally with a strong unique passphrase (e.g., in 7-Zip or a compatible local archive utility, choose 7z/AES-256 and encrypt filenames if available). Keep your passphrase separately in a password manager. Test that you can extract it before uploading.
5. Open Telegram **Saved Messages**, or create a private channel with only yourself as a member and revoke unused invitation links. Enable Telegram's two-step verification. Attach the encrypted archive **as a file/document**, not as compressed media.
6. Compute SHA-256 of the exact file to be uploaded. Include the digest and export date in your own private backup manifest. Telegram's free accounts allow up to 2 GB per file; Premium allows up to 4 GB. For larger archives, use a compatible archive utility to create encrypted split volumes of 1,900 MB or smaller; upload and hash every part. Keep all parts together. Do not delete the local source to free space.
7. Download your uploaded file/parts to a separate folder. Check that each SHA-256 matches, then extract and spot-check your export. Only then mark the backup verified.

## Example: encryption and split volumes (Windows)

Install 7-Zip from its [official download page](https://www.7-zip.org/). Right-click a copy of your downloaded ZIP → 7-Zip → Add to archive (on some Windows versions, choose Show more options first). Set archive format to 7z, choose AES-256 and Encrypt file names, and enter your passphrase twice. If the archive would exceed 2 GB, set Split to volumes to 1900M. Keep every numbered part. On macOS, use [Keka](https://www.keka.io/en/download) from its direct-download page. Open Keka, select 7z format, enter your passphrase in Password and Repeat, enable Encrypt filenames, and if needed set Split to 1900 MB (or 1800 MB for extra margin). Drag a copy of your ZIP into the Keka window to create the archive. Check the actual part sizes are below 2 GB. Restore by opening the first numbered part with Keka after all parts are in the same folder, entering the passphrase when prompted. See the official [compression guide](https://github.com/aonez/Keka/wiki/Compressing-with-Keka) and [extraction guide](https://github.com/aonez/Keka/wiki/Extracting-with-Keka).

## Recovery commands (optional)

The following commands hash the file without modifying it. Hash the original archive and the restored archive in a different folder. The two filenames should match and their SHA-256 values must be identical. A match confirms identical bytes, not completeness of the original Instagram export.

macOS (Terminal):
```sh
shasum -a 256 "instagram-backup.7z"
```

Windows (PowerShell):
```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath "instagram-backup.7z"
```

## Limits and privacy

- Telegram Saved Messages/private channels are cloud chats, **not end-to-end encrypted**. Prefer strong client-side encryption; if you cannot protect the file, keep it offline instead. Secret Chats are device-specific and are not a cloud substitute.
- Do not share backups of private conversations with others or upload to public channels, groups, AI tools or GitHub. Consider other participants' privacy, consent and applicable rules. Only export data from accounts you are authorized to use.
- This is a point-in-time archive, not real-time sync. Repeat the manual process when needed. It does not import conversations back into Instagram.
- Telegram is a secondary copy, not the sole source of recovery. Keep a separate offline or independent backup, and occasionally verify restoration. Availability and account access can change. Telegram's default inactivity deletion period is 18 months; check the configured period in Settings.
- This guide does not include a tested automated uploader. An advanced implementation could queue user-provided, encrypted exports locally, preserve filenames and SHA-256 manifests, detect duplicate hashes, record upload receipts, resume safely, and require a verified restore before marking complete. Do not embed credentials or bypass platform limits; check official API limits separately.

## Optional local Python 3 verification helper

Run from the repository folder, replacing sample filenames with your own local paths. This utility never uploads, authenticates, encrypts, extracts, or reads the network. It checks a ZIP's CRCs without extracting files, calculates SHA-256, and compares restored file bytes to a manifest. Use the original unencrypted ZIP with check-zip; use the encrypted archive (or every volume) with manifest. Keep the manifest private; do not commit it.

```sh
python3 telebackup.py check-zip original.zip
python3 telebackup.py manifest instagram-backup.7z > manifest.json
python3 telebackup.py verify manifest.json restore/
python3 -m unittest discover -s tests
```

For a split archive, list every part explicitly (this example has two):

```sh
python3 telebackup.py manifest instagram-backup.7z.001 instagram-backup.7z.002 > manifest.json
python3 telebackup.py verify manifest.json restore/
```

Download all parts into restore/ without renaming. On Windows with the Python launcher, replace python3 with py -3. Test archive decryption separately using your archive utility. This project is not the private production backup system and does not perform Telegram uploads.

## Website

Open [docs/instagram/index.html](docs/instagram/index.html) locally. To host on GitHub Pages, upload only these documentation files to a public repository; in **Settings → Pages**, choose **Deploy from a branch**, main and /docs, then Save. Each project repository may have its own project site, independent of the single user-level site.

## Official references
- [Meta: Review and export Instagram information](https://srt.facebook.com/help/instagram/181231772500920/)
- [Meta: Information available to download](https://srt.facebook.com/help/instagram/6947552812036899/)
- [Telegram FAQ: file sizes, privacy, two-step verification](https://telegram.org/faq)
- [Telegram Privacy Policy](https://telegram.org/privacy)
- [Keka for macOS: compression, encryption and splitting](https://www.keka.io/)
- [7-Zip encryption features](https://www.7-zip.org/7z.html)
- [GitHub Pages overview](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
- [GitHub Pages publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

Platform information checked 24 December 2026. Menus and limits may change; the official references are authoritative.
