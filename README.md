# TeleBackup — Telegram cloud storage

**Copy first. Upload in the background. Verify before trusting the backup.**

TeleBackup is a personal storage project by Johannes Wong, designed to make photos, videos and ordinary files easier to archive using free Telegram cloud storage as a secondary copy.

This public repository is the independent educational edition: a no-code setup guide, project architecture, and an optional local SHA-256/ZIP verification helper. The private production scanner, upload worker, watchdog, gallery and catalog are **not included**. This is not an installable automated uploader, nor an official Telegram application.

- [Start the media and file backup guide](docs/index.html)
- [Instagram messages backup guide](docs/instagram/index.html) (official Meta export, private Telegram upload and verified restore)
- [Detailed Instagram guide in Markdown](INSTAGRAM.md)
- [Automation Lab project portfolio](https://lakeclimber.github.io/automation-lab/)

## The problem

Uploading files over the internet while a phone is attached makes transferring data slow and fragile. TeleBackup separates the fast local copy from the slower network transfer. A staged file can be uploaded after the phone is disconnected; incomplete copies must not be treated as ready.

## Production design (descriptive, not distributed here)

1. **Stage:** copy permitted shared-storage files to a local spool first, not a move. Preserve original Android path, filename and available modified time. Keep byte-identical image/video data and embedded capture metadata. Filesystem birth time may not survive Android/MTP transfer: record known timestamps with provenance instead of inventing capture time. Never copy protected app data, cache or trash as ordinary media. Existing staged/verified paths may be screened quickly; hash bytes when identity matters.
2. **Queue:** inventory staged files with paths, sizes, timestamps and SHA-256. Deduplicate exact bytes without conflating different paths. Local durable queue states separate copied, pending, in progress, acknowledged, uncertain and verified items. An interrupted USB transfer resumes when the device reconnects; already-staged items need no phone.
3. **Upload:** private Telegram destination. Original-quality archive as a document, optional native preview only for convenience. Large files are split into compatible volumes below the free per-file ceiling, preserving a manifest for reassembly. Background uploader can continue after unplugging the phone, provided computer, internet and account session remain available. A watchdog should detect stale progress, restart safely, respect rate limits and reconcile ambiguous receipts before retrying.
4. **Index:** searchable private gallery/catalog using paths, original timestamps, OCR and locally extracted visual descriptions. Automatic labels can be wrong; preserve manual corrections and confidence, and never silently rewrite capture dates. A preview copy is not the byte-exact original.
5. **Verify:** restore back to a different local directory; compare every original/volume SHA-256 and size, then check it opens. Do not delete original files solely on the strength of an upload receipt.

## Free manual setup (no coding)

This USB staging method applies to Android/MTP. iPhone transfer workflows differ. See [official Android transfer instructions](https://support.google.com/android/answer/9064445).

1. Use a trusted phone-to-computer copy workflow. On Android, choose File Transfer (MTP) if offered. Select only your own accessible media and documents. Copy DCIM, Pictures, Movies and selected folders to a dated local staging folder; preserve the relative directory structure and original bytes. On Mac, use a compatible trusted MTP transfer application if necessary; do not install tools you cannot verify.
2. Check a sample of files on the computer, compare counts and sizes, and inspect embedded dates. File-system dates may change during transfer, so record the original values when available. Keep the phone source intact.
3. Sign in to your own Telegram account. Open Saved Messages or create an owner-only private channel with no other members; revoke unused invite links and enable two-step verification.
4. For sensitive files, package the local staged folder in a locally encrypted 7z archive (AES-256). Use [7-Zip](https://www.7-zip.org/) on Windows or [Keka](https://www.keka.io/) on Mac, enable encrypted filenames, and use a strong unique passphrase stored separately. Use archive volumes of 1,900 MB or less when necessary. Verify actual sizes below Telegram's 2 GB free per-file limit. Native previews trade off privacy; do not upload unencrypted sensitive files as previews.
5. Send the files or encrypted volumes as **documents**, not ordinary compressed photo/video messages. Add a plain private manifest with names, original paths, hashes and dates where appropriate; encrypt sensitive metadata too.
6. Save an independent local/offline copy. Restore all uploaded documents into a different folder; verify hashes and open/extract every restored file. A sample is only an initial confidence check, not proof that the entire archive is recoverable. Repeat on a chosen schedule manually.

## Optional local verification utility

Download the helper from the [public GitHub repository](https://github.com/lakeclimber/telebackup). Requires Python 3. It does not copy a phone, upload, authenticate, encrypt, split, extract or connect to the network. It only measures files and verifies bytes against a private JSON manifest.

```sh
python3 telebackup.py hash "example.jpg"
python3 telebackup.py manifest "archive.7z.001" "archive.7z.002" > manifest.json
python3 telebackup.py verify manifest.json restore/
python3 -m unittest discover -s tests
```

On Windows use `py -3` if needed. Manifest filenames are basenames, so make separate manifests for duplicate filenames in different folders or create one archive whose original directory structure is intact. Keep every volume. Hash matches demonstrate identity, not whether every file on the phone was copied.

## Platform boundaries and privacy

- Telegram free client files: up to 2 GB each. Premium: up to 4 GB each. Official cloud Bot API differs (20 MB download/50 MB upload); local Bot API has 2000 MB upload support. This is a design distinction, not instructions to bypass limits.
- Telegram cloud chats are not end-to-end encrypted. Use client-side encryption where appropriate; Secret Chats are device-specific and not cloud backups. Do not put private files, original metadata, credentials or account sessions in GitHub.
- Telegram is a secondary copy, not a promise of unlimited, permanent storage. Retain an independent backup and periodically test recovery. Telegram account inactivity defaults to auto-deletion after 18 months; check this setting and maintain account access.
- The private production system is described here for teaching. No production source, credentials, personal images, private archive, operational metrics or real-world performance guarantees are included.

## Official references

- [Telegram FAQ](https://telegram.org/faq)
- [Telegram privacy policy](https://telegram.org/privacy)
- [Saved Messages](https://telegram.org/blog/new-saved-messages-and-9-more)
- [Telegram Bot API limits](https://core.telegram.org/bots/features)
- [Telegram local Bot API server](https://core.telegram.org/bots/api#using-a-local-bot-api-server)
- [Android USB transfer](https://support.google.com/android/answer/9064445)
- [7-Zip encryption](https://www.7-zip.org/7z.html)
- [Keka macOS archiver](https://www.keka.io/)
- [Meta official Instagram export](https://srt.facebook.com/help/instagram/181231772500920/)
- [GitHub Pages deployment](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

Platform references checked 24 December 2026. Publish only the educational files using main /docs as a GitHub Pages source.

## Homepage and topics

- **Live demo / homepage:** https://lakeclimber.github.io/telebackup/
- **Suggested repository topics:** `telegram`, `backup`, `cloud-storage`, `android`, `instagram-backup`, `github-pages`, `python`
