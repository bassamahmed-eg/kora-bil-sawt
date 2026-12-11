Live build: 2.9.89. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 ad0a902648dbe5587d33b9c62a58ddfde82138aae4523143c95b55dd3aeb51a6, 89,866,047 bytes.

2.9.88 ends swap, the third of Bassam's match-structure specs. At half time the teams change ends: attacking direction is now an attribute of the match rather than baked into the code, so shots, through balls, the one-two, keeper positioning, offside, goal kicks, the opponent's AI, the zone names I speak and the stereo panning all follow it.

Measured before publishing: a 20 m shot leaves at 35.2 m/s toward +X in the first half and -35.2 toward -X in the second; a goal is credited to the right team in both halves; the keeper steps 0.36 m toward the ball's crossing point in both halves and stays put when the ball is going away; the zone names come out defence/middle/their-defence correctly in both halves. First-half behaviour is unchanged: four complete 10-minute matches run before and after the change produced identical scorelines (0-8, 0-10, 0-10, 0-10). Selftest 281 checks, feature_check 43, 0 failures.

2.9.89 adds the help text for half time and the ends swap.

Two things to be clear about. I cannot hear the game, so the swap is verified by measuring coordinates, directions and goal attribution, not by listening; the one thing I could not test by ear is whether the mirrored stereo panning feels right, and that is worth his ears. And an unattended simulation (nobody moving the player) concedes a lot of goals in both versions, 22-23 before and 26-28 after, because my team stands still; that is not a balance reading, and the identical first-half comparison above is the one that shows nothing regressed.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
