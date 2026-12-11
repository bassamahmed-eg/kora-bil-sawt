Live now: 2.9.67. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 b36effdbf6c6f313b39b22cfa135986ced1e7111775bb56825a5bdc17b081ddc, 79,006,374 bytes. Patch sha256 6ab72331f034ec475148714ec8cc525ccd7ca53f91778c47b350da4944db3647, 70,624 bytes.

Shortcuts, as Bassam asked - this is the top priority item done:
- Every key in the game is now rebindable, including the four movement keys. He can move with W/A/S/D and put actions on the arrows, or put anything on F-keys, keypad keys, numbers.
- Keys are stored as the key itself, not a name, so any key the keyboard sends can be bound. Before this, several keys (modifier keys, some keypad keys) were silently rejected.
- If he binds a key another action already used, that action takes his old key instead of being reset to a default, so nothing is lost and every action keeps a key.
- Enter and Escape stay fixed for menus whatever he changes, so he cannot lock himself out of the menus. Everything else is free.
- The help topic «الأزرار» explains all of this, and it now lists the movement keys as rebindable too.

Verified: selftest 261 checks, all pass, including bind pass to F2, bind shoot to keypad 1, bind movement up to W with the swap, old arrow released, Escape refused, and keys stored as codes. feature_check 42 checks, 0 failures, including a check that every one of the 21 bindable actions rebinds and returns with no duplicate keys.

Portable build: removed from the backlog as he asked, and the backlog says why.

Delivery to you is still broken ("object not found" on every send). This report is in REPORT.md and outbox/.
