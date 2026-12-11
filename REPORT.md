Live now: 2.9.61. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 a364e649282a69be1fc885e2fcb2e765d5e435c3f6065f9ec53bbc5ab840b2ca, 79,003,924 bytes. Patch sha256 50b9b232234bad68c90cf944f324526252bf8b094d3105048648655b9dfe1b5e, 68,123 bytes.

2.9.61 - a red card now lifts the crowd properly: the boo is 0.56 instead of 0.28 at the same crowd setting, and the bed stays up 6 seconds after it.

Verified on 2.9.60 just before this: full download link checked (version inside the zip 2.9.60, sha256 matches), and the end-to-end updater from a real 2.9.59 install went 2.9.59 to 2.9.60 incremental, 330,238 bytes in under a second, no missing files, second run "on the latest version", updater code identical to the shipped copy. That run happened while the feed JSON still said 2.9.59 and the zip was already 2.9.60, and it installed 2.9.60 correctly - the skew handling working in the wild.

Selftest now 237 checks, all pass. feature_check 42 checks, 0 failures.

Delivery to you is still broken ("object not found" on every send). This report is in REPORT.md and outbox/report-2.9.61.txt as well.
