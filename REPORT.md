2.9.33 live. zip sha256 90f5845caa6712b32f4f4306a0ed5d17d25903d185f7ce72c784b233a0125ec8, 71,741,641 bytes. patch sha256 819452f3bd7ad81eb24633ac126f8cce4a7166d0665eb36b3102d986a0f4d349.
Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip

Shipped since 2.9.32: 3 referee-whistle and 4 air-horn recordings, all CC0 from Openverse/Freesound, each with its source, creator and licence in sounds\CREDITS.txt. Sound library is now 22 real recordings of 74 files; the other 52 are still derived and named in sounds\INVENTORY.txt.

Verification passes he asked for, both done on 2.9.32/2.9.33:
1. Every function exercised. feature_check.py walks every screen (34), every row, every settings row (45), every key rebind, every help topic (24), every sound file and family, every match action and combo, a goal, save/resume, subs, end of match, season, cup, penalties, career, archive, achievements, report, training, pass test, search, custom team, export/import and the update screen. 42 checks, 0 failures. Self-test at 195 checks.
2. Updater end to end on the live feed, from a real older install: 2.9.31 install -> 2.9.32 downloaded 264,858 bytes in 1.17 s (not 71 MB), every file hash matched, and a second run said latest. The full-zip fallback also ran cleanly (71,310,173 bytes, staged ready, no error).

Bugs found and fixed in the process: Enter on the career/archive/achievements/report screens raised NameError; Q+W lob through pass did nothing while holding the ball; commentator speed «سريع» crashed the settings screen; the update manifest was built from my working folder and listed two log files that are not in the zip, which broke the incremental plan (it is now generated from the zip itself).

Libraries: every bundled package is already the current stable release on PyPI (numpy 2.5.5, pygame 2.6.1, soundfile 0.14.0, sounddevice 0.5.6, comtypes 1.5.0, pywin32 312, cffi 2.1.1, pycparser 3.12, platformdirs 4.14.10, platform-utils 1.6.3, libloader 1.4.3, accessible-output2 0.17, PyOpenAL 0.7.11a1). Nothing to upgrade. The Python runtime stays at 3.12: every compiled extension in runtime/ is built for 3.12, and a 3.13/3.14 jump would need all of them replaced and tested on Windows, which I cannot run from here. That is the one thing left behind.

Caveat on the sound batch: Openverse search relevance is weak, so I only accept a recording whose title names the sound and whose length is sane. Several results were rejected (a car passing, an accordion). I cannot hear the files, so this is title and measurement, not listening.

Still open: 52 derived sound files, and PSG's squad is unverified.
