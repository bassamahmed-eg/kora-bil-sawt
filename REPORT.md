Live build: 2.9.73 (feed still serving the previous JSON at the time of writing, zip and manifest are already 2.9.73).
Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 345a9e8d94dff38ae9b55b6d5158205d2b9010b10b491aeccf771bc6ce0ebb20, 79,323,474 bytes.

Updater work, measured honestly:
- 2.9.73 waits a few seconds for the file manifest when it lags the feed, instead of downloading the whole 79 MB for three changed files.
- What I found and could not fix by retrying: during the 2 to 10 minute cache window after a publish, the per-file copies on the server can be newer than the cached manifest, so the incremental path fails its hash check and the game falls back to the full zip. That fallback is correct - it never installs a bad file - it just costs 79 MB instead of about 300 KB.
- I tried a retry that re-reads the feed and manifest after a failed incremental and applies the newer plan. In the window I measured it changed nothing, because the feed itself was still cached, so I reverted it rather than ship an unproven fix.
- Practical consequence for Bassam: update a few minutes after I announce a version, not in the same minute.

Selftest 270 checks, feature_check 43, all pass. Working copy is byte-identical to the shipped 2.9.73.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
