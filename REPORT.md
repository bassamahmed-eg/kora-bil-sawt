Live build: 2.9.74. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 ccec9b540e2ec56dbcc73432856cd1522ee81b83a02fa4cc11a166f5315a8f8d, 79,323,572 bytes. Patch sha256 871efef99a3b343d49f85458121bcc489a130885ea90c99092079438f827e0f1, 80,654 bytes.

Updater verified end to end on the live feed: from a real 2.9.73 install the update to 2.9.74 was incremental, 62,912 bytes in 1.1 s, no missing files, second run "on the latest version", updater code identical to the shipped copy, ok true. So the fix works once the GitHub cache has settled: 63 KB instead of the 79 MB full zip I measured during the publish window.

Keeper numbers I measured while looking at angles, for the record: straight 20 m shot at the middle 36 saves of 60, straight at the corner 30 of 60, shots from the wing 25 m out only 8 of 60. Wing shots beating him that often is the weakest part of the keeper model and is the next thing I would tune, but I would rather do that with Bassam's ears on it than tune blind.

Selftest 270 checks, feature_check 43, all pass.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
