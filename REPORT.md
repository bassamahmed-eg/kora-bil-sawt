2.9.17 pushed; the zip is already serving 63,033,860 bytes and the feed JSON lags a few minutes.
- 2.9.17 zip sha256 3239be53fe81e178b20b6f20e643ded22e3821c367876d8c6822489cd68a39a3, patch sha256 28dc48ff51bc1d3a2314c7fa2aff2929916d487187f8af06cbc8c6050a4cb6a4.
- It fixes a real bug I shipped earlier today: nine settings rows (stadium, night/day, score alert, pass assist, captain, gamepad, front/back, commentator speed, audio device) were wired into the Enter branch instead of the arrow-key branch, so they could not be changed at all in 2.9.12, 2.9.13 and 2.9.16. They are now in the right place and every one of them changes a value.
- I added an automated audit that walks all 43 settings rows and checks each one actually does something: 35 change a value, 8 open a screen or run a test (sound screen, keys, commentator test, last updates, per-competition save, stereo test, export, import). No dead rows.

Also in 2.9.16: a real referee whistle recorded CC0 (Wikimedia Commons, source and licence in sounds\CREDITS.txt, 3.33s, peak 13681, rms 2643 measured) added to the whistle family, and a distinct sound per event: offside that whistle, corner a crowd reaction, throw-in a ball kick, goal-kick another whistle.
Sound families on disk now: whistle 7 candidates, kick 6, horn_up 6, horn_low 6, flourish 6, player cues 5 each, crowd roar/groan/boo one each.

Your list checked against the code: per-sound volume screen, the own-files sound library (sounds\custom), the radar tone and gamepad are all live since 2.9.0 to 2.9.5. What is genuinely missing is more real crowd recordings and a second real recording for throw-in and corner.

Blocked there, plainly: six different real recordings per crowd sound needs a licensed pack. The CC0 Signature Sounds pack states CC0 but exposes no direct file link, and Commons only yielded the one referee whistle. I will not fake variants by detuning copies, which is the fake quality he rejected. If he records or downloads a pack himself, dropping the WAVs in sounds\custom makes them selectable immediately.
