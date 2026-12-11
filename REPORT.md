Live build: 2.10.4. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 0def9a411136b1f134b4a6a5c33f8d0cbaedc43fff9121fb43914c3f84903fb7, 89,984,274 bytes.

2.10.4 corrects the movement to what Bassam actually described: one tap is one step (0.72 m) with a grass step sound, holding the key moves him continuously, releasing stops him. Measured: ten taps moved 7.2 m with ten step sounds, a one second hold moved 4.35 m continuously, and no key means no movement.

On his other three points, straight:
- Both teams playing real football: the opponent does attack (it shoots and scores in the simulations), but his team's AI does not defend as a unit, which is why it feels like a shooting gallery. Making both sides play properly is the biggest remaining gameplay job and I am starting it next.
- Real clubs in every league: the leagues are real and each holds only its own clubs, but the sets are short (England 8, Spain 4, Italy 4, Germany 3) because I will not invent players. Filling them needs a squad source I can read and cite, which so far I have not found.
- The standard: a blind player should feel a real match. That is what I am measuring everything against.

Selftest 290 checks, feature_check 43, 0 failures.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
