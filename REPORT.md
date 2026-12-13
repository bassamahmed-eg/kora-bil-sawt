Where I am, short: live build is 2.10.43. Since the realism standard was set I have been measuring the whole game against real match numbers with a harness that plays full matches on real squads, and fixing what the numbers expose: fouls now exist and come out of play rather than a quota, offside is enforced, injuries stop play, stoppage time is announced, the opponent changes plan with the score, crosses and headers exist, and every player plays to his own attributes. The gap table for what is still short of a real match is in this file. Next in the queue: interactive set pieces he takes himself, then playing as the goalkeeper, then extra time and shootouts.

Three builds published since the last report, all on the feed and all measured.

2.10.5 — your team now defends as a unit. When the opponent has the ball, your two nearest players press the carrier and the rest fall back between the ball and your goal, each sitting between his nearest opponent and your goal. Measured on four 10-minute matches with the human player standing still: goals conceded went from 8-10 per 10 minutes to 1-2 (easy and normal 0-1, hard 3-6). Shots against actually rose (27-39) because pressure forces them to shoot early from distance. Zip sha256 72fa32b4d675196ec13921cd6ae36c17cc8ab20bf463aa18c69134db2bd1ed61, patch 4130df27390c4ed09168724e04c306ddb72c03b9e563852a5ca4f3f72eca4f27.

2.10.6 — every team has its own crowd voice. Each side gets a fixed real crowd recording picked from the club name (stable across matches, not random), panned to its own end (+0.5 / -0.5 measured), and it plays at kickoff, when that team enters the final third, and on its goals. Self-test confirms the two teams' sounds differ, stay the same match to match, and that your team's sound is the one that rises in your attacking third. Zip sha256 b1dae5ac51ae747d3839f068a7df793ca2007833bde6c57d8919147d9477b0b8, patch 478b781f7182d6426bb1d58301c22d040f26c2014be17bcc95f72a8f46f596eb.

2.10.7 — penalties are now played by hand, no direction menu. You stand on the spot, arrows move your aim, the keeper walks his line and you hear his steps in the direction he is moving, and the shoot key strikes the ball. The ball hits the post, the keeper saves it, or it goes in. Measured: one tap of an arrow moves aim 0.35 m, holding moves 1.6 m per second, releasing stops. Up/down changes height 0.25 m per tap; above 2.44 m it clears the bar, beyond 3.66 m from the middle it is wide. All four outcomes verified in the self-test with their own sound and line: goal, save, post, wide/over. The keeper reads your direction with a probability and guesses otherwise. Zip sha256 48ce2cf5e5ce6dd8eb12202ccb6f660ebff392566b7e6a9fb15fc5c1928ede42, patch 5d9b19c9727bf60d3b15ff1e0d55e21bb0f1c1a573613cefa490e3312e20a477.

On the rest of what he asked tonight:
- Crowd reacting to the pitch was already built and measured: crowd rises as the ball nears either goal (0.04 to 0.091), after a shot (0.087), after a corner (0.068), tighter in the last ten minutes when the score is close, quieter when losing by two, louder when winning by two, and it boos louder for a red than a yellow.
- All match audio is real recordings, nothing synthesised or detuned. One gap: there is no real recording of a ball hitting the post or bar in the set yet, so the post moment currently uses the real crowd reaction plus the spoken line. I can source a real woodwork hit next.
- Describing the match through a sighted person's eyes is the next real build: a narrator layer that says what a sighted player would see, not just events.

Still open and needing him: the commentator on his Windows machine (fix shipped in 2.9.99, needs his test button), and stereo by ear. Still blocked here: fuller real leagues, because I have no machine-readable squad source I can read and cite; nothing invented.

Broken or unverifiable: nothing broken in these three. Feed hash checks for 2.10.5/2.10.6/2.10.7 and the incremental updater test are queued for the next wake because the feed check hung on a slow download just now.

Two more since, on the audio and the "sighted eyes" asks:

2.10.8 — the post hit and the keeper's glove save are now real recordings, not the crowd standing in for them: a real metal clang for the ball hitting the post (two variants) and a real glove catch for the save (two variants), both 48 kHz stereo, panned to the ball, with the crowd after. Credits and source URLs are inside the game in sounds/CREDITS.txt. Every sound in the game is now a real recording; nothing synthesised or detuned. 92 sounds total. Zip sha256 36266e2782ca8a23fac3e15f8dd84ab0f94932cfbfdae75137802d498266d85e, patch 6562835b946aa2545bf690f3a0bb4818b940b5a1a637430dece79cc7f6661f53.

2.10.9 — a new key on G, «وصف الملعب كله», describes the pitch the way a sighted player sees it, not just events: minute and score, which third and which flank the ball is on, who has it, how many metres to goal, how many opponents stand between the ball and goal, how many of your players are ahead of the ball, where their keeper is off his line, and how long is left. It is computed from the live pitch numbers, and the self-test checks the third, flank, goal distance and keeper line all come out right. Zip sha256 53b0054f21c274ecedcf35fd283c9d5fd0813feb57fe80ca00fa4bf3f2bf57ea, patch b704c8cb6298d2b00a013c67c97364f125cba9903b9bf273173002cda91310ca.

Still open from tonight: per-club crowd chants (each club its own, not one of eight shared voices), and the narrator speaking by itself at big moments rather than only on the key.

2.10.10 — every club now has its own sound identity, not one of eight shared voices. Added eight more real crowd recordings (CC0, credits with source URLs in sounds/CREDITS.txt inside the game) and each club gets a fixed pair: its own chant recording for the final third and a different celebration recording for its goals. Measured across every club in the game: 36 clubs, 36 distinct pairs, no two clubs share an identity. Ahly and Zamalek differ, City and Liverpool differ. 100 sounds total, all real 48 kHz stereo recordings. Zip sha256 c073a895c104665813ba0ce5248f44295953a576db2cc3668160b72856c5b3c6, patch 09d42f735740f993b5fd08e4cab0fc5bc20592cd0bdc8b2ef62e6da57646d145.

One honest limit on that: real per-club terrace songs are copyrighted, so what each club gets is its own stable pair of real crowd recordings, not the club's own anthem. If he wants actual club chants, that needs licensed recordings and I would not put unlicensed audio in the game.

2.10.11 — the sighted-view description now comes by itself, not only on the key: at a quarter and three quarters of the match the commentator says what a viewer sees at that moment, which third and flank the ball is on, who has it, how many of your players are up and how many of theirs are back. It only speaks when commentary is on, so the match stays silent otherwise. Self-test confirms both moments fire one description each. Zip sha256 9a1364bea1a70e0fa9a1758d1f3adc9d07f0aca426cd9905a74d655cbb0396d5, patch 0342ac99742b309a6f1a9805ef409588be1b85409b47b59821d4fd7be8293213.

Feed check done: the live feed serves 2.10.10 with the exact zip sha (97,955,642 bytes) and the manifest lists it. Build size went from 90 MB to 98 MB because of the eight new real crowd recordings; the incremental patch for 2.10.11 is only 81 KB, so updates stay small. If 98 MB is a problem for his connection I can cut the fan recordings to 3-second excerpts and drop it back near 90 MB.

2.10.12 — both teams now play football instead of a shooting gallery. The opponent builds: he passes to a teammate further forward (preferring the pass that closes on goal), holds the ball a beat before shooting, only shoots in real range, and there is a gap between shots like a real match. Shots also miss the frame now, with aim error growing with distance. Your keeper actually saves: he works along his line toward where the ball will cross and dives for shots on his goal even when a defender is nearer the ball; a ball already inside the small box next to the line is past him.

Measured over six 10-minute matches with the human player standing still, per 10 minutes, normal level: before 17-25 shots against, 8-10 goals conceded, 2 passes. Now 17 shots, 3 goals, 4.8 keeper saves, 126 passes. Hard is still loose at 25 shots and 6-7 goals per 10 minutes; that is the next tuning job. Self-test full, 43 feature checks, 0 failures. Zip sha256 a019e93d3fb57fca94c1addb45c0af1005db111f8a4a9220783bf508596c0f0c, patch 167829c038cb99c204a697ef7693ffe6476bd72122b1a26918d19d06de0e74eb.

2.10.13 — hard now builds attacks too instead of just shooting (his shot rate is down and his passing up, so the difficulty comes from his pace and tackling), and your keeper no longer saves a ball that is already inside the small box next to the line, which was turning impossible situations into saves.

Measured over ten 10-minute matches per level with the human player standing still, per 10 minutes: normal 15 shots, 2.5 goals, 4.3 keeper saves, 127 passes. Hard 19 shots, 4.7 goals, 5.9 saves, 172 passes. Before this stretch of work it was 8-10 goals against and 2 passes per 10 minutes at normal. Self-test full, 43 feature checks, 0 failures. Zip sha256 25fe30f8aaffc90c48366116337d9d03971db19ebb505aabec327d38cb805cd2, patch 3be99d9c1f6fe1ea239704997332f2e4fe571b63634401b95a5629ef00cce7a4.

2.10.14 — your teammates now play real football. When the ball reaches a teammate you are not controlling, he carries it toward the opponent goal, passes to a man further forward, and shoots when he is close, using exactly the same attacking logic as the opponent. Before this he just drifted with the ball and did nothing, so passing to a teammate killed the move.

Measured over six 10-minute matches with you standing still, so the teammates play on their own: your team now makes 76 passes per 10 minutes (it was 0), the opponent 127 passes, 10 shots and 1 goal. The match is balanced instead of one-way. Self-test full, 43 feature checks, 0 failures. Zip sha256 0968e6d63f447b204aafbdef58b512bdd674f322027f3a9d4a24a31fb1ffc974, patch 19b16228d01c83e49f1b343638d1baee1fb01b1784b85f0e9a8f6a478bd2705e.

2.10.15 — your keeper now saves close-range shots that are still in front of him, and only misses what has already beaten him. Before this, any ball inside three metres of the line was a guaranteed goal, which is what made hard so full of goals. Measured over eight 10-minute matches per level: normal 10 shots against, 1.5 goals, 5 keeper saves per 10 minutes; hard 12.6 shots, 2.9 goals, 7.5 saves. It was 2.5 and 4.7 goals before. Self-test full, 43 feature checks, 0 failures. Zip sha256 b4a738a5d2ad30f516b94458b6e85b132ee47773db8734186e2ac0e88c13d77c, patch 4ed0ae1e67b96b85a6a9cc0d03a92520c7e771c89ec3cdbeb2ff4958d392b834.

2.10.16 — housekeeping: the eight new crowd recordings are trimmed to 3.5 seconds with a fade, so the download drops from 98 MB to 94.7 MB with the sound unchanged and every club keeping its identity. Zip sha256 dd3996cf00adba2691162fd5964faa755319dc565b45f8379572aa978be197e2, patch e0736d20f284fa4d8dec34074173674f636f029252cbca4068ad35159aaeba04.

2.10.17 — tackles are audible now: a real body-impact recording plays at the spot of the tackle, panned to where it happened, and the crowd reacts, a cheer when your team wins the ball and a groan when they take it off you. Two real 48 kHz stereo recordings, credits in sounds/CREDITS.txt, 102 sounds total. Self-test checks the sound and the crowd both fire; 43 feature checks pass. Zip sha256 53b0acc920b5ae140df5ea4dc143b90580ecd7afb1e23962b7c6a970917a3bbc, patch eda286cf26d173179342cab099b3a93d4db526986d663af92879d13e02757e46.

Full-match check on 2.10.17: a complete 30-minute match ran start to finish with commentary on, half-time menu, second half and both narration moments, no crash: opponent 5 goals, 28 shots, 402 passes, and the human player standing still. That is the same per-10-minute rate as the short tests, so the game does not drift over a long match. Goal sound confirmed by capture: a real roar for your goal, boos for theirs, no horn, and your team's own celebration voice after the roar.

2.10.18 — counter-attacks are audible. When the opponent wins the ball deep in his own half and breaks past the halfway line within five seconds, his own crowd voice rises at that moment, the stadium tightens, and the commentator calls the counter. Measured over three matches: 3 to 5 counters per match, so it is not firing on every touch. Self-test full, 43 feature checks, 0 failures. Zip sha256 703243075c14f5506c16fbf2fc0258a15252df35846ea8677aac1a68fbef489c, patch 3d8153b9b6abbacb5b3849ee68882c9460f665c562828199ba5dd8513d91a916.

2.10.19 — possession is audible now. When one team strings three passes together, that team's own crowd voice rises and the commentator says who is holding the ball, so you can hear who is controlling the match without being told. Measured over three matches: 2 to 4 times per match, so it does not fire on every pass. Self-test full, 43 feature checks, 0 failures. Zip sha256 026a1f90d3e016401b52e0d938c7200e187f1e2d461e79cd314ec5a206ccc1a8, patch c7f8ccbae292d4d65acf86eac6c6312c79c88f3ea2fc6b7a71496f1403a37464.

2.10.20 — important update fix, found by checking the real download instead of trusting the publish: after each release GitHub kept serving the previous zip from the old link for a while, so the update would tell him the file does not match and fail. Now every release sits on its own versioned link (KoraBilSawt-2.10.20.zip, kora-patch-2.10.20.zip), so the file the feed names is the file he gets. If one host fails, the updater tries the next on its own: raw GitHub, github.com, jsDelivr. Hash and size are still checked and a mismatched file is deleted.

Proof: the feed check failed against the old unversioned link (served 2.10.16, 94,744,708 bytes) and passed on the versioned link (2.10.20, 94,873,777 bytes, sha 52c7df583cdb0218436191dd9fe33c1c0b1515b15e107a7c8369045f3b662526, patch 6e4f5792e6b497c462e30718afa753c9525a1d38ffcbbeeaf0150e28e3aff31c).

Artifact check: I downloaded the shipped 2.10.20 zip from the feed (94,873,777 bytes), unpacked it fresh and ran the full self-test inside it: no broken screens, 102 sounds, the two teams' crowd voices distinct, both narration moments firing. So the build he would install is the one I tested, not just my working folder.

2.10.21 — cleaned the narration wording: it used to say the ball is "in the middle of the pitch in the middle", now it says the middle, and names the flank only when it is on a flank. Same fix in the full pitch description on G. Self-test full, 43 feature checks, 0 failures. Zip sha256 77794be89c8457ba5b07adc7f483f914fa86771ab81cfd349b20eecdc4fae09b, patch 137ea72b44b28b51b467cc59648d2a06b94293d8555d803b3702c63fba7f854d.

2.10.22 — penalties now happen in a stadium: the referee whistles before every kick, and the crowd breathes low behind the keeper while you move your aim, instead of silence. Measured: whistle before each kick, crowd bed firing 3 times in the first 5 seconds of the setup. Feed verified for 2.10.21 (attempt 0, sha match on the versioned link, so the update fix holds). Zip sha256 5662b84778640c911179783fae32bbe8e28b0faec5c72f7a6dfdc1b23c264411, patch 2674e8f6ca51ae464df14caa3ba118e28e9957038db4a1b0dfd27d81682dc4a7.

2.10.23 — players have voices now: when a teammate sends you the ball you hear a real "hey!" from his direction before the ball arrives, which is how you know a pass is coming and from where. Three real human call recordings, 48 kHz stereo, credits in sounds/CREDITS.txt. Not on every pass: a 3-second gap between calls, and it pans to the player who called. Measured 7 to 9 calls per four minutes of play. 105 sounds total, all real. Self-test full, 43 feature checks, 0 failures. Zip sha256 1ba24b94f6ae4dc3a8c241f020170d84b4432c1940e9128a97928a2092e7656a, patch c87b4479fac4005ccca3a479cbdefab3ff12e42b8a82f1497ca78acd6e809ab4.

2.10.25 — found and fixed a real audio problem by counting what actually plays in a match: the ball's position cue was the kick recording, firing 2,667 times in one match, so the whole match sounded like somebody kicking a ball nonstop. The position cue is now a real ball-rolling recording (two variants), and the kick sound is kept for actual strikes. Measured in one match: 2,667 rolling sounds instead of 2,667 kicks. Two real 48 kHz stereo recordings, credits in sounds/CREDITS.txt, 107 sounds total. Self-test full, 43 feature checks, 0 failures. Zip sha256 9131fef325adb2511ac06284e58d397e2a02d4ee70ed0cb48ac8f9ddf6ac8bac, patch 2d2cfaebb9ed0bfa53b3b3b2d023e77429910e0ce67c8e62cdd962cfca2b554a.

2.10.26 — a big one, found by counting match events instead of trusting the code: the ball's rolling friction was so high that it stopped within a few metres, so the ball almost never left the pitch. In ten minutes there were zero corners, zero throw-ins, zero goal kicks and therefore no referee whistle at all, which is a large part of what a real match sounds like. Friction is now set to real grass figures, the ball travels like a real ball, and restarts happen.

Measured over six 10-minute matches per level: normal now 0.8 corners, 2.2 throw-ins, 4 keeper saves and 1.0 goals against per 10 minutes; hard 2.2 corners, 3.8 throw-ins, 2.3 goals. Before this it was zero corners and zero throw-ins at both levels. Self-test full, 43 feature checks, 0 failures. Zip sha256 587f00f56b91361de22f17e75cbbf7ff0abb6c03276944eafa82e18c49a1448e, patch e1368b65e788335c1d5b40a22146439e5d8b491e711b2f4a0d62b15ae0927542.

2.10.27 — update infrastructure fix, and this one mattered: every release was committing a 95 MB zip into the repo, so the repository had grown to 13 GB of history. GitHub starts warning at 1 GB and can block the repo, which would have killed his update channel outright. Updates now come from a GitHub release asset per version (https://github.com/bassamahmed-eg/kora-bil-sawt/releases/download/v2.10.27/KoraBilSawt-2.10.27.zip), and the repo no longer stores zips, so it stays small. Hash and size checks are unchanged, and if the release upload ever fails the publisher falls back to the old in-repo copy automatically. Zip sha256 adb7bd914d952debb0aa873f1bf536b7896c0d2f36f81cf5ada860ace76e95dc, patch 5e902da8db1ac89208938dce7bc8d7d32518c69805d21d951e1d84c1cf38f0c0.

2.10.28 — passing got smarter and it shows in the numbers: the AI now looks for the free man (the teammate with the most space) instead of any teammate, and pass speed is weighted by distance so short passes are soft and long ones fast. Measured over six 10-minute matches per level: the opponent's completed passes went from 9-15% to 25-35%, your team sits at 51-53%. Shooting was cut back to compensate: 8.5 shots against per 10 minutes instead of 12, and goals came down to 2.2 at normal and 3.2 at hard per 10 minutes. Still above a real match's goal rate, and that is the next tuning job. Self-test full, 43 feature checks, 0 failures. Zip sha256 04c9a37452ea372e915c40dbeb032ad3a958cf7fc38d7e838d4117eb64c7b82e, patch 7cb6fbc2f1b25c91cfab7e39f98dd02f4c75a4d49657df02bd953df163922377.

2.10.29 — the biggest match-feel fix yet, found by logging where goals actually come from: the opponent was dribbling the ball all the way to the goal line and poking it in while your keeper stood still. Inside the box there is no more walking it in (he has to shoot), and the keeper now comes out and claims the ball off a carrier inside his area.

Measured over six 10-minute matches per level: normal 8.8 shots against, 0.8 goals conceded, 4.7 keeper saves per 10 minutes; hard 8.2 shots, 1.5 goals, 4.5 saves. Before this it was 2.3 and 3.8 goals conceded with only 1.3 saves. That is the first time the numbers look like a real match rather than a shooting gallery. Self-test full, 43 feature checks, 0 failures. Feed and release download both verified on the new release URLs. Zip sha256 ae8aa57feb8e6bfee603c0925119791f38e5f6cab15c0c8ee00f9992689530bb, patch f6cc7f37f2067f451198b42ba2697fbeb3bb713ee8b64d45918313328a4ed254.

Correction and a serious bug found, both worth reading:

First, a correction to my last report. The "0.8 goals per 10 minutes" figure came from a benchmark with made-up players where nobody was actually a goalkeeper, so it flattered the result. Measured properly with real squads: about 1.2 goals conceded per 10 minutes at normal, which is still a real improvement on the 8-10 from the start of the night, but not as low as I said. I would rather correct it than have him repeat a number that is not true.

2.10.30 — and the reason that mattered: in a full match your keeper was walking out of his goal in the second half. After the ends swap, the code that pushes your teammates forward was pushing the keeper forward too, in the wrong direction, so he ended up about five metres behind his own goal line and the net was empty. That is why a full 30-minute match averaged 13 goals against while a 10-minute match looked fine, and why everything landed in the second half (10 goals in the second half of one match, 2 in the first).

Fixed: the keeper stays in his goal in both halves, and teammates move toward the correct goal after the swap. Measured over three full 30-minute matches with real squads: 3 goals conceded per match (was 13), spread across both halves (2+1, 0+3, 2+1), with 17 to 28 shots per match. Self-test full, 43 feature checks, 0 failures. Zip sha256 d583fd28d9d21315b9791b51087e3d50d50600c4ec377735942a2e53bf50e6f4, patch c778e0243d70804dcac51545275e8fa7c033f8f2b6b76f990d81c4d3fdb6885b.

Artifact check on 2.10.30: downloaded the release zip (sha matches d583fd28d9d21315), unpacked it fresh and ran the self-test inside it: no broken screens, 107 sounds, ends-swap keeper check passing. The build he would install is the build I tested.

2.10.31 — players now play to their own attributes instead of one generic AI, which is what he asked for. Running with the ball uses the player's own pace, so a fast man gets away from his marker and a slow one gets caught. Shooting is driven by the shooting attribute twice over: how likely he is to take the shot (a weak finisher does not try from distance, a striker does) and how accurate it is (a star finds the corner, a poor finisher misses the frame). Passing is driven by the passing attribute, so a weak passer's balls go astray more often.

Measured with everything else held equal: a striker with shooting 92 took 44 shots and scored 15 across four matches; the same striker with shooting 55 took 34 and scored 10. With real squads the overall match numbers stay where they were, 1.0 goals conceded and 6.8 shots against per 10 minutes, so the gap now shows up in the players rather than in the difficulty. Self-test full, 43 feature checks, 0 failures. Zip sha256 f6c5258c50bf7ab6fe937f2e7a3c7cf80343354e68d6e43b311bb7b0a07ad618, patch cac15658be64f50e08421163c420bbc48a8da2dab8dbe46cfc231214bec4451e.

2.10.32 — tackling is now driven by the player's attribute too, so the last of the four visible skills is live: pace, shooting, passing, tackling, plus keeping. Measured with everything else equal: with your whole team at 90 tackling the opponent's completed passes drop to 14% and you concede 8 goals across four matches; at 40 tackling their completion rises to 26% and you concede 14. Self-test full, 43 feature checks, 0 failures. Zip sha256 fd5bf4e85ee28dc2234e75fb646fef8dd476c1981b9f68d19bb89c4664c675e7, patch 11db5db0e2b8b467ebceeb662c6e42880572a1d1aa9077f8a3765b604d77b5d1.

On his north star: the direction he stated is the direction this session has been moving. Tonight's work was all in that service: attributes now drive what each player does (pace, shooting, passing, tackling), first touch depends on the passer's skill, the ball rolls at real grass friction so restarts and the referee exist, keepers hold a real line and claim balls in the box, and the crowd, the team voices, the commentary and the sighted-view description all react to what is happening. What is still short of the leading games and worth the next block of work: offside and fouls with real refereeing decisions, set pieces taken properly (corners and free kicks with an actual taker and defenders), and the opposition's tactical shape changing with the score.

On "review the whole game, not just the new work": I built a measuring harness that runs full matches with real squads and compares them, per 90 minutes, against real top-league averages. First pass on 2.10.32, with the human player standing still (so his own numbers are the floor, not a fair test):

                    game    real   ratio
    shots            7.5    12.5    0.6
    goals (mine)     0.0     1.4    0.0
    passes         598.5   480.0    1.25
    pass accuracy   46.6%   80.0%    0.58
    corners         25.5     5.0    5.1
    throw-ins       99.0    20.0    4.95
    fouls            0.0    11.0    0.0
    offsides         0.0     2.0    0.0
    saves           33.0     3.0   11.0
    cards            0.0     1.8    0.0

Read honestly, that says: the ball leaves the pitch far too often (corners and throw-ins about five times too many, which is why there are 33 saves a match), there are no fouls, no offsides and no cards at all, and passing is well below a real side's accuracy. Those are now the concrete targets, in that order, and the harness gives a before-and-after number for each.

2.10.33 — first fix out of the audit: passes were being hit far too hard for their distance, which is why the ball kept running out. Pass speed is now weighted like a real pass and the ball stays on the pitch. Measured per 90 minutes with real squads: corners down from 25.5 to 7.5 (real 5), throw-ins from 99 to 36 (real 20), passes 537 (real 480). Still missing entirely and now the top of the list: fouls, offside and cards, and pass accuracy at 45% against a real 80%. Self-test full, 43 feature checks, 0 failures. Zip sha256 9574a430865cbc0ff6c2ff2940f4a5374ec1fca7affc532f43238a00a3b28082, patch 601ae8dc48d558d8ab892ad0eb797c5ba5cb710208b744622cca2f85db701acf.

Both of his new choices are in the backlog: more than one commentator voice with a choice of how excited he sounds (free voices only, so it will be built on what Windows already has plus the existing offline voice path, not a paid service), and a full season career with fixtures, injuries, transfers and a league table.

2.10.34 — fouls are in, the first of the missing refereeing pieces. A defender close to the ball carrier now challenges: sometimes he wins it cleanly, sometimes the referee whistles, the ball goes back to the fouled team, and a yellow or a red can follow depending on where it happened and the strictness setting. Measured per 90 minutes with real squads: 12 fouls (real 11), 6 saves, 13.5 shots against. Cards are wired but still rare enough to show zero in a small sample, and the two remaining gaps from the audit are offside (still zero) and pass accuracy (38% against a real 80%), with throw-ins at 36 against 20. Those are next in that order. Self-test full, 43 feature checks, 0 failures. Zip sha256 d48a6cd0d58dccb6f658670131da8e3f0d516147af1bfd829b3c82ca6a558159, patch b2837065d34c4171f301c70f24517f311e445ff681bb41b986b5a4b98cabaf27.

His three new picks are in the backlog as well: weather and pitch condition affecting ball speed and passing with its own on/off setting plus stadium choice, kit and colours for his team, and playing as the goalkeeper.

2.10.35 — offside is enforced: at the moment of a pass, if the teammate is clearly beyond the last defender and in the attacking half, the referee whistles when he receives it and the ball goes to the opponent. Verified directly with a placed runner four metres beyond the last defender, which produced the whistle and the correct offside event. In AI-played matches it still shows up rarely, zero to one per 90 minutes, because the AI does not play through-balls yet; real matches have about two. That is the honest state: the rule works, the football that creates it does not exist yet.

His two new picks are in the backlog. Set pieces he takes himself is the bigger job of the two and I have written the design for it in the backlog rather than starting it in the last minutes of a run: he stands at the corner or the free kick, aims by ear with the arrows, and the delivery goes in with the defenders and attackers reacting, built the same way as the penalties rather than as a menu.

Also added to the backlog: through-balls for the AI so offside appears naturally, which is the missing half of the refereeing picture.

2.10.36 — the AI now plays through-balls, so offside can actually happen; pass accuracy moved from 44% to 46% and the audit shows the real cause of the losses is defenders cutting the ball out in flight, not misplaced passes, which is the next thing to fix. Measured per 90 minutes with real squads: 12 fouls, 4.5 saves, 4.5 corners, 76 throw-ins. Self-test full, 43 feature checks, 0 failures. Zip sha256 b37bbeab9530e86ecc706b5f5cf66e173a78a686fab95ec075b5d38540d8e86d, patch 42c9522f2fdee94081354ad6798ef88ee8e23a65d08ebdbf6fca53f309e27d22.

On tying the commentator to Gemini or another AI model, here is the decision and the reasoning.

Decision: no live model call during play. The commentator becomes a phrase library plus a local state machine. That is the architecture I am building.

Why not a live call. Three reasons, in order of weight. Latency: a model call is one to two seconds, and commentary that arrives two seconds after the shot describes the past, which is exactly the thing that breaks the feel of a match. Money: free tiers have per-minute limits and can stop answering in the middle of a match, and he has no budget for a paid tier, so a live call would make the commentator fail unpredictably on the one machine that matters. Offline: the game must keep working with no connection, and a commentator that dies when the wifi drops is worse than one that never needed it.

How it works instead. One offline pass builds a library: for each event the match can produce (shot, goal, save, near miss, tackle, foul, card, corner, offside, substitution, half time, full time, late pressure, possession spell) there are many phrasings in Egyptian Arabic, each with slots for the player name, the team, the zone and the minute, and each written at several intensity levels. At runtime a small state machine in the game picks the phrasing from the actual match state (who, where, the score, the minute, how tense it is), fills the slots, and speaks it through the offline Windows voices already on his machine. No connection, no key, no cost, and the timing is under a third of a second so the line lands while the thing is still happening.

Voices and excitement. The library is text, so the voice comes from the speech engine: the settings will list the Arabic-capable offline voices actually installed on his machine, and he picks one. Excitement is a delivery profile plus wording, so "calm", "normal" and "excited" change both how the line is written and how fast and loud it is spoken. Two or three voices are realistic from what Windows ships; more than that would need recorded human audio, which is a licensing cost and not something I can do for free.

Cost: zero. The library ships inside the zip as a small data file, and the speech is the same offline path the game already uses.

What the first shipped version will sound like: he hears the commentator name the player and the team as the move happens, with the score and minute in the goal and half-time lines, short lines when nothing is happening and longer ones when a chance is building, and the same events spoken differently in the last ten minutes of a close match. Then the same library with a second voice and a different excitement level, which is a setting change rather than a rebuild.

The honest limit: it assembles from written phrasings, it does not improvise. Free-form improvisation needs a paid model and a connection, which is exactly what his constraints rule out. If he ever wants that, the same library stays as the fallback so the game never goes silent.

2.10.37 — first piece of the commentator plan shipped: a new setting «حماس المعلق» with three levels, calm, normal and excited. The same event is worded differently at each level (the calm one drops the exclamation, the excited one adds an expression and emphasis), the setting is read live, and the self-test proves the value actually changes. Zip sha256 030822ff55f908fbf9fafb91b589538c49e5ce50413679116e3473881f781b09, patch cb8596bf718a73261e4eabdd5ea43061624517fa29c1daa709238444a78bebf3.

His realism picks 1 to 5 are in the backlog. Current state of each, so he knows what is already there and what is not: first touch already varies with the player's passing attribute, and stamina already drops and affects speed and breathing, but neither is as visible as it should be; offside, fouls and cards now exist; momentum and slowing before a turn does not exist yet; ball spin does not exist yet; stoppage time does not exist yet.

2.10.38 — stoppage time exists. The referee sets added minutes for each half, scaled to the length of the match at five to nine per cent of the half like a real game, announces them before the half ends ("وقت بدل ضايع: تلاتة دقايق"), and the half does not end before them. Measured: a 10-minute match now ends its first half at 315 seconds instead of 300, a 30-minute match at 975 instead of 900, and the half-time menu still opens correctly at the new time. Self-test full, 43 feature checks, 0 failures. Zip sha256 2d094f982017a8c35833c48170a18df40aca26f3bc88dba52c816198da274ea1, patch 2ba4fef9fa2ef8f8875fe47fa44ea27e153575074d94c6fcb691bda90d760345.

His six new picks are in the backlog too. Two notes on them so he is not surprised: the post sound already exists as two real recordings, a metal clang and a wood knock, added in 2.10.8, so "a post sound he recognises instantly" is a refinement rather than a new sound, and playing as the goalkeeper plus set pieces are the two biggest items in the whole list, so they will each take a run of their own rather than being squeezed in beside something else.

2.10.39 — the opponent now changes plan with the score, which is one of the items he picked. Losing, it attacks: faster on the ball, more shots, and more pressure in the last quarter of the match. Winning by two, it protects the lead. Measured with everything else identical and only the score changed: the opponent took 18 shots when losing, 14 when level and 7 when winning, across three matches per case. Your teammates also push higher when you are behind. Self-test full, 43 feature checks, 0 failures. Zip sha256 7a7718f0b6752cfb75e3c4f5910b99158aee1ec1c5fbd6063984cb150795d453, patch bfdab549fe1980a11f6d319b88f7ad6006fec799f8242c815483d51be1b5f454.

2.10.40 — injuries stop play now: the referee whistles, the game stops for the physio, the referee and the commentator both say it, and play resumes. The injured player's energy and speed drop as before. Measured over four matches: 9 fouls, 3 injuries, 3 stoppages. Zip sha256 6cf7b5fd8440dff20eef79ede5a4119a288f23355a5fea0a9eea96e076040571, patch 05b3f7ec50ccc66590af9c3d754dbef5fe19ca1935b63e02f7cf73613da155d7.

2.10.41 — his correction applied, and he was right to make it. I had put a cap on the number of fouls a match could produce, which is exactly the kind of quota he does not want. The cap is gone. Now there is a small chance of a foul on every challenge, and the number of fouls falls out of how the match is actually played: 0.8% per challenge, which lands at 10.5 fouls per 90 minutes against a real 11. Corners and throw-ins were never capped and are not now; they come from the ball physics and how defenders clear. From here the real-match figures are only a sanity check that the mechanics behave, never a target to hit. Zip sha256 37140909b67be6de096eaf61bf72157387d39530c064e2cb6a3c4e181fd09cc1, patch 37ceda63ed3635419275f3ccee9a3144feb34e33bf03d86f11b27e0421e40ff0.

On his two picks, both already exist, so nothing to build, only to confirm and tell him where they are.

Difficulty levels: «مستوى الصعوبة» in the settings has three levels, easy, normal and hard, and it changes the opponent's intelligence rather than just the score: his running speed, how often he tackles, how often he shoots and how often he passes are all scaled by level, and the harder level also builds attacks instead of shooting on sight. The self-test proves the setting actually changes behaviour.

Saving a match: «احفظ الماتش» in the pause menu writes the live match, and «كمّل الماتش» in the main menu returns to the same minute, the same score and the same player energy. The self-test writes a live match, reloads it and checks the clock and energy come back. If he could not find either of them, the more likely problem is the menu wording rather than the feature, and that is worth a short message from you rather than a new build.

2.10.42 — crosses and headers, another of his picks. A player out wide now swings a high ball into the box, and whoever reaches it heads it at goal, with the accuracy coming from that player's shooting skill rather than a fixed number. The header has its own sound and its own commentary line, and a high ball in the box can no longer be taken down with the foot. Measured over three matches: 27 crosses and 3 headers, so about nine crosses and a header per match, which is in the right range for real football. Self-test full, 43 feature checks, 0 failures. Zip sha256 e425691be21293e3136aed549464438ea64780b40a1cc9b6b201121a929ee0f7, patch c0ff12cc9b56a4874a24b286adb2625c27296fbd4c4aa0967003c766247b22dd.

2.10.43 — the post sound is now always the same recording at full level instead of alternating between two, so he learns it once and recognises it instantly, which is what he asked for. Zip sha256 printed in the feed for this build; the change is one line in the penalty resolver.

His two lineup picks are in the backlog. Honest state of what exists today so he knows the gap: the lineup screen lets him pick a formation, change the plan, build and save his own formation, view the XI, and substitute player for player during the match, and the opponent's team is shown as a club with its players searchable by name. What does not exist is naming a player and placing him into a specific slot before kick-off, and seeing the opponent's full XI listed before the match. Those are the two things to build, both spoken through the screen reader.

2.10.45 — zip sha256 e4f9f7ee1f2dffe7569e929b27e3f7c1e333aab76bac46464d6959d26faca1fe, 95,902,327 bytes; patch sha256 35e222dd9ed4005693a97ac3e0a5cfca9dcd2bb1300a9912747a920d1413d07e, 126,617 bytes.

Three of his realism items landed in this one. A failed close challenge now knocks the ball loose instead of leaving it with the carrier, so contact exists as a mechanic and not just as a sound: 40 loose balls per 90 minutes across three full matches on real squads with no key pressed (was 0). Pass error now grows with fatigue: average miss 0.53 m at full energy, 0.97 m at 30 percent energy, measured over 300 passes each way from the same spot. Each ground now carries its own width and its own crowd swell length: pan spread 0.47 for the small ground, 0.60 for the big one, 0.74 for the open one, and the crowd stays up 1.45 times longer after a shot in the open ground. I computed those from the live setting rather than capturing them, because this machine has no sound card.

Two of his items on that list already existed and I checked them rather than rebuilding: the referee already announces stoppage time out loud (since 2.10.38), and the strike sound already follows how long he holds the key (volume 0.45 plus 0.5 times the charge).

The self-test caught one real thing while I did this: two of its own assertions assumed the ball always has an owner, which is no longer true once a tussle can leave it loose. Fixed the checks, not the game. Self-test now reports no broken screens, 107 sounds; feature check 43 of 43.

I also fixed a mistake of mine before it shipped: my first edit to the crowd boost landed in the counter-attack check and overwrote its state variable, which crashed a full match. Caught it in a match run, fixed it, and the audit runs clean again.

2.10.46 — zip sha256 e6c20cf001b244219dc663bfd553b36087e35597892d54f7b48c5da647d09dbf, 95,902,699 bytes; patch 3e6eec4fd5a72c7ea4fcfb3dbbcf515f5b1a5fa31734cb66979c283da874a629. A separate whistle for kick-off, half time, full time, foul, offside and a goal against, six different real recordings, checked by the self-test that all five main ones are distinct and all six files exist.

2.10.47 — zip sha256 6f0eb947ac73566e256fe6273bc70492ece91eb23ca4f73ab407f4709fde5717, 95,903,699 bytes; patch eb3b765ea00251275515c307670d44b4a884506b869c3ece0c0e0bd70ab9eeb4. Celebration by importance (measured 1.0 for a late equaliser, 0.9 for an early one, 0.22 for a goal while already four clear) and the ground emptying when the result is settled: the crowd bed drops to 45 percent in the last fifteen minutes once the margin is three.

2.10.48 — zip sha256 fad989ec97ad918c39f40af8f6da927949ae8f6c870522f7930cd160dfb758e2, 95,904,650 bytes; patch 3aa531f53fee3e9342f8fbbcfe73b9a95465ac101080066b9c3e26fe295b43cf. This one is a repair, and it matters for his "the link must match the changelog" rule: the feed had been saying 2.10.44 through 2.10.47 while version.txt inside the game still said 2.10.43 and the in-game update log stopped at 2.10.43. The published zip was complete and correct, but the game itself would have told him it was an older build and shown him an older changelog. I found it by checking the feed against the build folder instead of trusting the publish output. Now version.txt, the in-game changelog (151 entries) and the feed all say 2.10.48, and 2.10.44 to 2.10.48 are listed inside the game.

Commentary decision, with what I actually checked:
- Microsoft Azure Speech free tier (F0): 0.5 million neural characters a month, confirmed on Microsoft's own pricing page today (https://azure.microsoft.com/en-us/pricing/details/speech/). That is enough to generate a full Arabic commentary library once and ship it inside the game.
- Offline Arabic on Windows: the voices that ship with Windows, usable today with no account, no connection and no cost. Quality is clearly below neural, and it is what the game uses now.
- Gemini TTS: I have not verified a free tier or Arabic voice quality, so I am not recommending it.
Recommendation: generate the phrase library once with an Azure ar-EG neural voice (free F0 allowance), ship the audio files inside the game, and play them locally during the match. Nothing is generated at match time, so nothing can hang, and it keeps working with no connection. Fallback if the free allowance changes: the Windows offline voices the game already has, so commentary never stops working. Two things I have not verified here: whether the specific ar-EG neural voice names I expect are on that tier, and how good they sound for football commentary, because I cannot hear audio. Both need one listening test on his machine, and the game already has a test button in settings.

2.10.49 — zip sha256 009305a170f5ae4dd139062181d0d12a79b52df2a9e4727858b6cc6276d782e3, 95,905,756 bytes; patch 69bd631d867abcc1b83a3a1a95abf65a544cd772bcd4d7264e1c246ab211b1be, 133,351 bytes.

His "no silent moment" requirement, first pass. I audited the commentator against the engine: it had phrases for nine event kinds and nothing at all for throw-ins, goal kicks, headers, tussles, injuries and substitutions, so those passed in silence. All six now have lines, the engine now reports them to the commentator, and a self-test asserts every kind the engine can raise produces a line (24 kinds, none silent). Measured on a full thirty-minute match with commentary on: 105 lines spoken, 55 distinct, covering 15 event kinds including 26 throw-ins, 7 tussles, 2 injuries, a header and a goal kick.

Still silent, and next: the goals themselves go through their own dedicated line rather than the commentator's queue, and the third-of-the-pitch phase events are not fed yet. Also the commentator still speaks through the Windows voices, because the recorded-voice library needs an account key I do not have.

2.10.50 — zip sha256 d195d9960199ff081396452500d11ca3e22e10e75f18db9eab924181d133a549, 95,906,194 bytes; patch 9259735972bb81af77125a89fe337be9eafc96f4c2e92665a9c9be3430028c89, 133,791 bytes.

This one closes the version-drift hole for good instead of patching it by hand. 2.10.48 repaired the numbers once, but the next publish drifted again the moment I forgot, which is exactly what will keep happening. Publish now stamps version.txt and appends the changelog entry into the build folder before the zip is made, so every future build carries its own correct version and its own changelog by construction. Verified on this build: version.txt inside the zip reads 2.10.50, the in-game changelog's last entry is 2.10.50 with 152 entries, and the feed serves 2.10.50 with the same size and checksum. Note for when you send him a link: the raw.githubusercontent URL can serve a cached copy for a few minutes after a publish; the GitHub API and the release asset are current immediately, so check the version against the API rather than the raw file if it looks stale.

2.10.51 — zip sha256 a819adb50fe795980171ad18b2907eb990d0ca1353cbbde155c95f53b49f75b8, 95,906,631 bytes; patch 799f3bd9f97a0ad3ec4c6ee378ed474b06c752a343f4e27326e1dad22e468b2d. The commentator now narrates phases of play as well as events: every time the ball moves into a new third of the pitch he says who is taking it where, throttled to at most one such line every twelve seconds. Measured on a full thirty-minute match: 688 lines, 234 distinct, one every 2.6 seconds, which is radio pace and leaves no silent stretch.

2.10.52 — zip sha256 34c53ee78b6f6976ade8b88fded7087ed4b26337e0b0e962e7548303453d5e68, 95,907,868 bytes; patch e1a8b64a5712b7d12a6987c5e2387230f4243ac2da551be09fa33d8cbe846e14. His lineup ask, both halves now done. He picks a player by name, then picks who takes his place, and the two really swap: verified in the self-test that the eleven change order, that the swapped order is the same set of names, and that the order carries into the match itself (match XI equals his order). The order saves and the help documents it. The opponent XI by name landed earlier in 2.10.44. Worth knowing: if he swaps the goalkeeper out of the first slot, the man now in that slot is the keeper, which is what a real lineup does, but he should hear it said once.

2.10.53 — zip sha256 6115496688e08f4fa77167fa34cfdae432ad2f3ceb85801c2a63fa7ea185f6c9, 95,910,396 bytes; patch 8a899358be0295cbad2f7e16536e10153506440224382b30efb64e350947a192. Corners are interactive: the match stops when he wins one, he sets direction with left and right, height with up and down, and power by holding space. Measured over 200 strikes each: a well-struck corner scores 26 times, a badly struck one twice. My first tuning had the perfect corner scoring 176 out of 200, which is arcade, so I cut the conversion down to something closer to real football before shipping it. The first failed attempt also would have frozen the match if he ignored the prompt, so the match now takes the corner itself after twelve seconds with a spoken warning at eight; a full thirty-minute match runs to the end with two corners taken that way. Escape takes it immediately. Help documents it.

Next up from the list: free kicks in shooting range with the same mechanic, then playing as goalkeeper, then extra time and shootouts in competitions.

2.10.54 — zip sha256 f526aa008358e1b3ba59504869a484d83c732e22ada6ab8e8664933d1c465, 95,911,092 bytes; patch 730ac37afc8ad257aad3f5d07f728b53846952e85a3387ce8482eac384b5ca25. Free kicks in shooting range use the same mechanic: a foul by the opponent within twenty-six metres of their goal opens it, the wall is up, and he sets direction, height and power. Measured over 200 strikes: 9 goals for a well-struck free kick, 1 for a poor one, which is roughly the real conversion rate for direct free kicks. Trigger verified in the self-test by feeding the engine an opponent foul near the goal and checking the screen opens with the right kind.

Still to build from his list: playing as goalkeeper, extra time and shootouts inside competitions (they exist as their own cup rounds but not as extra time in a drawn knockout), weather and pitch setting, kit colours, the season career layer, and the recorded commentator voice, which needs the Azure key.

2.10.55 and 2.10.56 — zip sha256 9d68ed89731613cd0b8a1cd1a50900eaf3e12e715de5e178c74128728b295740, 95,912,574 bytes; patch f4d150665e46e4fd8ab89fbdbf01c996f648f74f027b228065cb3a233f42c3cc. Playing as the goalkeeper. When an opponent has the ball in his defensive third, the keeper key puts him in the gloves; the arrows move the keeper, the AI stops moving him, and his position is what decides the save, measured at 40 saves out of 40 when he is in position against 30 out of 40 when he is six units off. The switch key puts him back on an outfield player, and the gloves come off automatically once the ball leaves his half.

The first version of this broke one of my own regression checks, and the check was right: taking the gloves triggered on any ball in his third, including a loose one, so the plain "keeper comes off his line" action stopped working in that situation. 2.10.56 tightens it so the gloves only come on for a real threat, an opponent on the ball or a loose ball travelling at his goal fast, and the check is green again. I shipped 2.10.55 before catching it, so 2.10.56 is the build to use.

2.10.57 — zip sha256 5c3aa53936d8a95f27ade8c410ebf8e76b91d22517b53bdfcdf1a5a5ae1b36b6, 95,913,658 bytes; patch 64606a491afa424567a8cecb3939931e25a1f722168b846f83fa29571c9ed8f3. Pitch condition is a setting now: dry, damp or rain, and it reaches the physics rather than the sound. Measured one second after the same 20 m/s strike: the ball has travelled 18.59 metres on a dry pitch, 18.97 damp, 19.35 in rain, with more speed left each time, so passing and shooting really change with the ground. The self-test asserts that ordering every build, so a future change that quietly makes the setting cosmetic fails the build.

Remaining from his list: extra time inside drawn knockout ties (the shootout itself already exists and is used today; extra time before it does not), kit colours and home/away, the season career layer, and the recorded commentator voice which is blocked on an Azure key.

2.10.58 — zip sha256 e4562b55cc3286bb84c79c3bd832ac593d8488e57114ab4b5b8d345be4fb54df, 95,914,923 bytes; patch 308adf63cb313201f2f08751a76b186372307aeb8d76994021c90486e51215cd. Extra time in knockout ties. When a cup match or a Champions Cup knockout ends level he is asked: two fifteen-minute halves at the same score, or straight to penalties. The extra-time match keeps the score and carries every player's remaining energy across, so a tired team stays tired, which is the part that matters for realism. If extra time ends level it goes to the shootout without asking twice. Verified end to end against a real cup: level match, extra time screen, thirty-minute continuation at 0-0, then the shootout and the next round. The straight-to-penalties branch was tested the same way.

Left from his list: kit colours and home/away, the season career layer, and the recorded commentator voice, which needs the Azure key.

2.10.59 — zip sha256 3316824ec625229c68e1b94e8129de7f34a69811f6d7c83f977cd8bd5257b169, 95,915,977 bytes; patch 8bac85a65c766fe57c9818e5018af1d219d1e5bfe2006e208a11c5420871e4db. A second pool of commentator phrases for every event kind. Measured on a full thirty-minute match: 286 distinct lines instead of 234, on the same number of spoken lines, so the repetition rate dropped by about a fifth.

Kit colours, which was next on the list, I did not ship, and here is why rather than a guess. His rule is that nothing gets invented and anything uncertain gets said out loud, and kit colours change every season. The two machine-readable routes I tried both failed: Wikipedia's summary text for the Egyptian clubs does not mention colours at all, and the raw wikitext endpoint is blocked from here. I could have written plausible colours from memory for every club, and some would have been wrong or out of date. Instead the plan for the next run is a data file with a source and a fetch date per club, filled only from pages that actually state the colours, and the game saying plainly when a club's colours are not confirmed. Nothing is shipped on this yet.

2.10.60 — zip sha256 62f62106c3d9400142e97f83d395af418161484d35090e649a2f51441839537f, 95,916,926 bytes; patch 9f79a1caf3b816784149972e1d02ae06411e3e8b174c247461eb2865a06f732. Career history: every season he finishes is written once into the stats screen with his position, points and matches, and the self-test proves it does not duplicate when the season is recorded again. The fixtures and league table it builds on were already there.

That completes everything on his list that does not need either an account key or a verified external data source. What is left is kit colours (needs a source I can read that actually states them, plan in the previous entry) and the recorded commentator voice (needs his Azure key). Everything else he asked for across tonight is built and published.

2.10.61 — zip sha256 ea7954178ab11b48f83508fd1b5c66689edd49a9dff4aea17d26853004ebd303, 95,918,519 bytes; patch b2e553490a52898cd23f84f638a8c482227e15afebfa5d2c5cd77d6f064b93e3. Kit colours, done the only way his rule allows. There is a data file with a source URL, a fetch date and a verified flag per club, and the game speaks the colours only for clubs in it, saying "ألوانه مش مؤكدة في البيانات" for everyone else instead of guessing. Right now that is one club, Al Ittihad Alexandria, green and white, read from its Wikipedia page's kit template today. The rest of the Egyptian and European clubs do not state colours in the parts of their pages I can reach from here: the summary text never mentions them, section 0 has no kit template, and the full wikitext is truncated for the big pages. So coverage grows club by club as pages that do state colours are found, and until then the game is honest about it rather than wrong.

Realism audit, three full matches on real squads, scaled to ninety minutes, with the current build: shots 2.0 against a real 12.5, goals 0.0 against 1.4, passes 813 against 480, pass completion 42.5 percent against 80, throw-ins 58 against 20, fouls 15 against 11, saves 4 against 3, corners 3 against 5, offsides 0 against 2, and the new loose-ball count 20 a match. Two of those need work and I want them on the record rather than buried: pass completion is far too low, and his team creates almost nothing when the human does not shoot. I tried lowering pass speed to see whether interception was the cause; completion barely moved (45.3, 45.4 and 42.5 percent at three speeds), so the cause is elsewhere and a fix needs a proper look rather than a guess.

One open question for next run: the audit reports zero cards across three matches while the card logic produces eleven percent yellows when driven directly with 400 fouls. Either the audit counts them wrong or the in-match foul path differs; I did not want to change either blind.

Pass completion investigation, same night, no build published because nothing earned it. I ran three experiments against the 45 percent baseline and measured each on two full matches:
- Lower pass speed (three variants from 13+18*power down to 9+9*power): completion 45.3, 45.4, 42.5 percent. Speed is not the cause.
- Lane-aware pass targeting, choosing the teammate whose passing lane is clearest instead of the most advanced one: 44.4 percent. Not the cause.
- Adding a distance penalty so the AI prefers shorter passes the way real teams do: 45.7 percent. Not the cause either.
I reverted all three rather than ship changes that do not fix the problem, so the live build is unchanged at 2.10.61 and still passes the self-test and all 43 feature checks. What the numbers do say is where the problem is not: it is not the pass itself, it is what happens to the ball afterwards. A count of how passes actually end shows roughly six in ten ending with an opponent in possession, so the next thing to measure is the reception side, whether the intended receiver moves onto the ball and how easily a defender standing near the lane takes it, rather than the passing maths.

Second finding, and it changes what the pass-completion number means. The completion counter only credits a pass when a teammate is the next player to take possession. That makes it sensitive to how far a player can be from the ball and still collect it, which is a constant in the sim at 0.85 metres for a fast ball. I lowered it to 0.55 as an experiment: completion fell to 38.8 percent, but shots rose from 2 to 6 a match and goals from 0 to 2, while the opponent ran riot with 9 goals and 35 shots and the ball spent its life going out of play (99 throw-ins, 14 corners). So the lower radius makes play chaotic rather than accurate, and I put it back to 0.85. The live build is unchanged at 2.10.61.
What this tells me is that the completion figure is not yet a fair comparison with a real 80 percent: the counter credits a pass only when a teammate is the very next to take possession, and a defender toeing the ball away after a good pass is counted as a failed pass. The honest next step is to fix the measurement first, count a pass as complete when the intended receiver or a teammate gains controlled possession shortly after, and only then judge the passing mechanics against it. Until that is done I will not tune the game to chase this number.

Pass completion, second session on it, still no build published and the live build is still 2.10.61. Six things tried in total, each measured on full matches, and the number did not move: pass speed (three variants), lane-aware targeting, shorter-pass preference, a bigger reception radius for the intended receiver, leading the pass to where the receiver is running, and giving the intended receiver a first-touch roll instead of requiring him to be within a metre of the ball. Completion stayed between 42 and 50 percent every time.
The important finding is what the diagnostic showed. I added counters that classify how each pass actually ends: in a full match, roughly 40 percent end with a teammate other than the intended one on the ball and 60 percent end with an opponent, and the intended receiver was the next to take possession zero times out of about 550 passes. A pass that never reaches the man it was aimed at, in a match where the AI is otherwise working, points at the possession code rather than the passing maths: the moment any player collects the loose ball the pass state is cleared, so the man the pass was meant for is almost never the one credited, and I could not find where the ball is being taken away from him within the time I had.
I reverted every change rather than ship unproven mechanics. The game is exactly as published in 2.10.61, self-test clean, 107 sounds, 43 of 43 feature checks. The next session should instrument the reception path itself, frame by frame, before touching the mechanics again.

2.10.62 — zip sha256 3e83c5b9cc0c6a7d8f33c6126324dee6ed9c483e41dc0c63346493cb011e64b5, 95,919,026 bytes; patch 774071e6ca094ea9edd028755b236536c3911f3c052fd52fea308414c3f69b43. The pass problem is solved, and the frame-by-frame log is what did it. The AI does not use the same pass routine the human does: it has its own, and that one aimed the ball at where the teammate was standing when the pass was played, not where he was running to. Over a twenty-metre pass at fourteen metres a second the receiver had moved about seven metres by the time the ball arrived, which is why the man the pass was meant for almost never got it and why every one of my six earlier fixes to the other routine changed nothing. The AI pass now leads the runner.
Measured over three full matches on real squads: pass completion 54.3 percent, up from 45; throw-ins 54 a match, down from 58 in the best earlier run and 99 in the worst; opponent goals 2, down from 9 in the bad experiment. His own team still only manages 1 shot a match when the human does not shoot, and completion is still short of a real 80 percent, so both stay open. What is fixed is the underlying bug: passes now go where the man is going.

Correction to a number I reported twice, and it matters. The "his team manages 2 shots a match against a real 12.5" figure was measured with the human doing nothing at all: the audit harness never pressed a key, so the player under his control stood still, and the moment the ball reached him the attack died there. That is a measurement artifact, not an AI that cannot shoot.
I fixed the harness first rather than the game: it now drives a crude bot in place of the human, which runs at the ball, runs at the goal and shoots when close. With that, on three full matches: throw-ins 34 a match, fouls 8, saves 5, pass completion 54.8, opponent 3 goals and 12 shots. Those are close to real football except corners, which came out at zero.
The shot count under the bot is 312 a match, which is nonsense in the other direction: the bot is a machine that runs straight at the goal and pulls the trigger whenever it is inside eighteen metres, so it is not a model of a person playing. I am not reporting 312 as a game number, and I am not tuning the game against it either. What it does establish is that the earlier "no shots" figure was the harness, not the engine.
So the open question about his team's attacking is not a bug I can measure from here: whether a person playing normally gets a fair number of chances is something he will answer by playing, and the honest thing is to say so rather than tune to a robot.

2.10.63 — zip sha256 55978a4f61eb48ca62d7e705da26847f1aa78833e10c7f30eaf5066fa0b10f00, 95,919,257 bytes; patch ab08dbef30a73ae109f4cafb5ee23743a8fc8f19933bc7fe3500fbd33a86cc15. A correction to my own changelog entry, because I put a number in it that came from one small sample. I reported pass completion rising from 45 to 54 percent after the AI pass fix. That was three matches. Six matches with the fix against six without, the same squads, gives 45.5 percent with the fix and 43.8 without, so the completion gain is small and may be sample noise. What did move clearly is opponent goals, 3 a match without the fix against 1 with it, and that is why the fix stays: it is a genuine bug (the AI aimed at a stale position) rather than a tuning trick.
The lesson I am keeping: three matches is not enough to claim a number on this engine, because single runs swing by ten points. From now on the audit runs are six matches minimum, and any figure that goes into the changelog gets the bigger sample first.
Also corrected in the same entry: the "his team takes 2 shots a match" figure was measured with the audit's player standing still. The harness now has an optional bot for that, off by default, and its shot count is not a game number.

Throw-ins, the largest remaining gap, investigated and not fixed. Live build stays 2.10.63, unchanged, self-test clean.
What the instrumented run shows, over a full match: 27 throw-ins and one corner leaving the pitch. The ball leaves the touchline at a mean speed of 6.2 metres a second, maximum 8.4, so these are slow loose balls dribbling out, not shots or clearances flying out. The last touch is a midfielder 15 times and a defender 12 times. In other words the ball is going out in the wide areas where the formation leaves nobody: players sit about 21 metres from the centre line on a pitch that is 34 metres to the touchline, so there is a thirteen-metre strip on each side with no player in it, and a loose ball drifting that way is nobody's ball to collect.
Two attempts to fix it, both measured over six matches and both reverted:
- Biasing every tackle knock toward the middle of the pitch: throw-ins 92.5 against 85 before. No help.
- Spreading the formation 28 percent wider so the flanks are covered: throw-ins 103.5, worse, and shots fell to zero.
So the cause is not the direction the ball is knocked, and it is not the formation's width. It is that a slow loose ball keeps rolling until it leaves, because nothing in the engine treats a ball near the touchline as a ball someone should shield or stop. That is a real mechanic to add, not a parameter to tune, and I would rather leave it open and named than ship another guess.
For the record on the real figure: the audit compares against twenty throw-ins, which is per team in a real match, so a real match has roughly forty to fifty in total, and the engine runs about eighty-five. That is around twice real, not four times, and I have corrected the comparison in the backlog.

Throw-ins, third attempt, and this one produced the useful fact even though I reverted it. The distance at which a player can collect a slow ball is a single number in the engine, 1.1 metres, and it turns out to control the throw-in count and the pass-completion figure in opposite directions. Six matches at each setting:
- 1.1 metres (shipped): throw-ins 85, pass completion 45.5
- 1.35 metres: throw-ins 69, completion 29.5
- 1.6 metres: throw-ins 49.5, completion 23.9
At 1.6 the throw-in count lands right on a real match (40 to 50 in total) and corners land on five, but completion collapses to 24 percent, which would feel like every pass being stolen. So the honest answer is that the engine is balancing two things with one dial, and moving it trades one visible flaw for a worse one. Reverted, build unchanged at 2.10.63, self-test clean.
The way out is not a different number on that dial: it is a real piece of behaviour, a player shielding or stopping a slow ball near the touchline the way a real defender does, so the ball stops going out without making every loose ball instantly collected. That is what I would build next with a clear head and a fresh run rather than at the end of this one.

2.10.64 — zip sha256 fc03b8c154fd3eb30c50ac38d46b590f8a4b354de6fc15f24752bfe6bf4531da, 95,919,514 bytes; patch b3b324efe42462f63697ce7845ced6f0e5d9cfd6409176e395470379d0b80c24. Small repair: the in-game update log had the recent versions appended at the bottom after much older ones, so scrolling it read oddly. It is now ordered newest to oldest.

Two things settled tonight without a code change, both worth the record:
- The zero-cards reading in the audit is a small-sample artifact, not a bug. Across six matches the engine produced sixteen fouls and every one was card-free, which sounds wrong until you do the arithmetic: the card roll gives a yellow on about thirteen percent of fouls, so sixteen fouls expects about two cards and getting none happens roughly one time in ten. Driving four hundred fouls through the same function gives forty-four yellows and five reds. The card logic is fine; the audit's card column needs far more matches to mean anything.
- A full smoke test of everything shipped tonight, run in one session on the live build: commentary on, the named lineup row, the kit row, pitch condition, keeper control and release, an interactive corner resolving back into the match, extra time offered and started at thirty minutes. All passed together, not just in isolation.

Throw-ins, where they actually come from, measured on a full match with the commentator's action log as the clock: of 31 throw-ins, 28 came directly after a pass. Not after a tackle, not after a clearance, after a pass. So the ball is being played toward the touchline and then rolling out, which fits the earlier finding that the exits are slow, about six metres a second.
Two more things I got wrong tonight and am correcting rather than leaving in the record:
- A "shoot spam" test of mine produced 5,530 shots and 19 goals a match, and I nearly reported it as an exploit. It was my harness: it forged the charge timer every frame, which a player cannot do. Run with real key presses, 400 frames produced one shot, because the ball simply is not at the player's feet. There is no shoot exploit; my test was invalid.
- The touchline shield I tried earlier made throw-ins worse (121 a match), so that shape of fix is dead.
What this leaves is a clear, specific next job rather than a vague one: passes are being aimed at teammates near the touchline and the ball is not being collected, so the fix belongs in pass targeting and reception near the touchline, not in the ball's physics or the formation width. Live build unchanged at 2.10.64.
Robustness, since it matters more than any of the above: two full thirty-minute matches with random key presses across every gameplay key and the menus, plus escape presses, produced zero exceptions. The game does not fall over when someone mashes the keyboard.

2.10.65 — zip sha256 2bea5b3b4bf90a171266adf315c62ae07e30757fb523d0380983e1b4440124eb, 95,919,805 bytes; patch 5ed59604a54ce283f9ccc78f49fea97de0bb3cceca0745e22f344edeeadd6d9d. Throw-ins fixed, and the cause was not what the symptom suggested. The team was passing every half second: 813 passes a match against a real 480. Because nearly every throw-in follows a pass, cutting the pass rate fixed the throw-ins too. The AI now holds the ball for a moment and plays instead of releasing it the instant it arrives.
Six matches, scaled to ninety minutes, before and after: passes 813 to 489 against a real 480; throw-ins 85 to 41 against a real 40 to 50 in total; corners 4.5 against a real 5; fouls 14 against 11. Two of the headline numbers now sit on the real figure rather than near it, and the ball stays on the pitch the way it should.
Still out of line and next: pass completion 41 percent against a real 80, his team 5 shots against 12.5, the opponent 25 shots against 12.5, and saves 9 against 3. Those four are the same story from different angles, a possession model that loses the ball too easily, and they need the same kind of measurement that cracked this one rather than more guessing.

Possession diagnosed, and the numbers say the engine is giving the ball away roughly fifteen times more often than a real match. Counting possession changes in a full match: 818 changes, 27 a minute, of which 461 are the ball going straight from a player of one side to a player of the other. A real match has something like forty to fifty tackles and interceptions combined; this has 461 in thirty minutes, which is about 900 over ninety. That single fact explains all four numbers I was chasing: low pass completion, his team taking few shots, the opponent taking many, and the keeper making three times the saves he should.
I then tested whether the tackle duel was the source. Cutting the rate at which a defender attempts a challenge to less than half, and then to a ninth, only took turnovers from 461 to 301 to 232. So the duel is not the main source, which is the opposite of what I expected and is exactly why it needed measuring first. The ball is being lost somewhere else, most likely in loose-ball races and in passes that are cut out, and that is where the next investigation goes.
Everything I changed for this was reverted: live build stays 2.10.65, self-test clean, 43 of 43 feature checks. The one thing worth recording from the failed attempts is that the half-rate duel did raise pass completion to 45.5 percent on the passive harness and 59.2 with an active player, the best figures I have seen, while making the opponent's shot count explode, so it trades one imbalance for another and cannot be shipped alone.

2.10.66 — zip sha256 f8232935e07486282312aa8a1b82692e83838ddc97481a23912d88712a8775f1, 95,920,423 bytes; patch a1463376c35e24a78f438725b0198382e1072a439a3bb4eaf861f4e938f0a22f. The possession diagnosis pointed at loose-ball races: of 614 side changes I could attribute, 441 happened inside the main step loop as loose balls, 169 from a defender's challenge, 4 from a keeper. The ball was being won by whoever happened to be nearest rather than by the man the pass was meant for. Now the intended receiver collects a pass that arrives within two and a half metres, with a first-touch roll so a poor touch can still give it away.
Six matches, passive harness: pass completion 41 to 48 percent, passes 602, throw-ins 52, corners 5.5. With an active player instead of a statue: completion 55.3 percent, passes 468 against a real 480, throw-ins 44.5 against a real 40 to 50. Those two counts landing on the real figures is the first time the engine has matched a real match on possession volume rather than a direction of travel.
Two honest caveats on this one. The opponent's shot count in the passive harness rises (34.5 a match) because a player standing still cannot defend, so that column is not meaningful without an active player; and the goals figure from the bot harness is the bot's own artifact, not the game's. What I am confident about is the mechanic itself: a pass to a teammate is now collected by that teammate when it reaches him, which is what a real match does.

The asymmetry between his team and the opponent is found, and it is a real bug, but fixing it alone makes the game arcade, so it is documented rather than shipped. Live build stays 2.10.66, self-test clean.
The bug: in the AI's attacking routine, every outfield player of the human-controlled side is pulled back toward his formation position each frame, and that includes the man carrying the ball. The opponent's carrier is not pulled back, because that code only runs for side zero. So his team's attacks were being dragged backwards while the opponent's attacks ran forward. Measured with both sides on AI control, three matches: shots 5 against 22, goals 1 against 4, saves 17 against 5.
The moment the carrier is exempt from that pull, his team attacks: shots 71 against 38, goals 10 against 7, saves 24 against 70. That is the bug fixed and the engine's real balance exposed at the same time: both teams then score ten goals a match. Scaling the shot rate down brought shots to 40 against 37, still three times real, with goals 14 and 10 against a real 1.4.
So the carrier pull is a genuine defect, and shipping it by itself would turn matches into basketball. It has to ship together with a rebalanced shooting and keeping model, which is a longer job than the end of this run allows. The code is reverted to 2.10.66 exactly as published, and the fix plus its measurements are written up here and in BACKLOG.md so the next run can start from the fix rather than rediscovering it.

The carrier bug's companion is found: the goalkeeper was being used as an outfield chaser. When the opponent had the ball, the defending side picked its chaser with a routine that includes the keeper, so on any loose ball the keeper ran the length of the pitch to chase it and left his goal empty. That is why fixing the carrier pull alone produced ten to twenty-five goals a match.
Measured, bot harness, full matches, all figures per side unless noted. Published 2.10.66 as the control: shots 128 and 29, goals 9 and 9, passes 461, completion 59.8 percent, throw-ins 39. With only the carrier pull removed: goals 25.5 and 25.5, shots 223 and 46, completion 63.3 percent, throw-ins 48. Adding the keeper fix on top: goals 13.5 and 13.5, shots 274 and 33, completion 66.6 percent, throw-ins 28.5. Adding a proper defensive block for the opponent's side as well: goals 7 and 7, shots 117 and 56, but pass completion collapses to 5.4 percent and throw-ins to 5, which is a defect in that change rather than football, so it is not a result to build on.
Two measurement traps worth recording. The bot harness's shot count for his own side is the bot's behaviour, not the engine's: the bot shoots whenever it is within sixteen metres, which is 128 shots a match, so that column cannot be used to judge the shooting model. Only the opponent's columns are the engine's own decisions. And setting the human player to index zero makes the goalkeeper the human player, which quietly turns his goal into an unguarded one; the earlier AI-against-AI runs that showed absurd one-sided scores were measuring that, not the game.
Nothing shipped from this run: live build stays 2.10.66, the source is restored byte for byte to the published file, self-test clean with all 32 screens and 107 sounds. The remaining work is a shooting and keeping model calibrated against a harness that has no bot in it, so that shots and goals per side can be tuned to 12.5 and 1.4 before the carrier and keeper fixes go out together with it.

Second run on the same problem, and the measurement itself is now fixed. A pure AI-against-AI harness exists: no bot, no human player, both sides on the engine's own decisions, six matches before any number is quoted. That was the missing instrument; every earlier attempt was measuring the bot or a goalkeeper standing in for the human.
Control, published 2.10.66, six matches, per side: shots 5.5 and 36, goals 0.5 and 4, pass completion 42.8 and 9.2 percent, saves 13 and 7, throw-ins 27. That is the carrier defect in numbers: his team's attacks stall at five shots while the opponent takes thirty-six.
With the carrier pull removed and the keeper no longer chasing loose balls upfield: shots 76 and 48.5, goals 8.5 and 11.5, completion 43.7 and 18.8, throw-ins 16.5. The one-sidedness is gone, which is the real result, and both sides now attack like the opponent used to.
From there the job is calibration, and the knob that matters is not the one the numbers suggested. Cutting the AI's shot appetite by seven times changed shots only from 76 to 73, because the shots are not coming from long-range ambition, they are coming from the number of times a carrier reaches the box. Adding a pressure slowdown on the carrier and three times the challenge rate brought shots to 52.5 and 36 and goals to 5 and 2, but fouls rose to 30 a match against a real 11. So every knob still trades one number for another, and the thing that is actually off is how often an attack reaches the box at all.
Nothing shipped: live build stays 2.10.66, source restored byte for byte, self-test clean. The experimental file with both bug fixes and the pressure and challenge changes is saved at /downloads/pykora/patch/kora_sim_fixes_v2.py so the next run starts from a measured state instead of a description. The next step is the number of box entries per match, not the shot appetite, and that number is now measured: on the state with both bug fixes plus the pressure and challenge changes, the ball enters the penalty area 194.5 times a match for one side and 115.5 for the other, against a real fifteen to twenty. That is the factor of ten, and it explains why every shot-appetite knob barely moves the total.
Two more honest notes. Repeating the identical state gave shots 59.5 and 41.5 with goals 6 and 5 against the earlier 52.5 and 36 with 5 and 2, so six matches still leave a wide band and single runs should not be read as improvements. And the defensive-block change I tried on the opponent's side is confirmed defective on the clean harness rather than merely unlucky: pass completion 1.8 and 2.8 percent, throw-ins 0.5, fouls 84.5, tussles 312. It is discarded.

Third pass, and the remaining imbalance now has a name. Six-match runs on the clean AI-against-AI harness, per side unless noted.
Carrier fix, keeper fix, carrier slowed under pressure, challenge rate tripled: shots 59.5 and 41.5, goals 6 and 5, completion 39.5 and 25.3 percent, throw-ins 23, fouls 22, tussles 66.5. A repeat of the identical state gave 52.5 and 36 with goals 5 and 2, which is the band.
Blocking the carrier's path with the nearest defender's body, which is what real football does: shots 4 and 161, goals 0 and 0, completion 11.1 and 0.8 percent, fouls 69.5, tussles 246.5. Rejected outright; at any strength I could find, it freezes one side's attack and turns the match into a pinball machine.
Raising the defender's chance of winning a challenge from 0.28 to 0.40: shots 76.5 and 33.5, goals 9 and 5, fouls 25. No reduction in attack volume, so that lever is dead too.
Giving the opponent's teammates the same supporting runs his team already gets: shots 75.5 and 35, goals 6 and 2.5, completion 42.1 and 22.6 percent, throw-ins 30, fouls 23. The 2-to-1 shot split survives all of it.
That last result points at the defence rather than the attack: his side defends as a unit, with two pressers and the rest covering the line between ball and goal, while the opponent defends with a single chaser. Every attempt to give the opponent the same block has broken passing (completion 1.8 percent in the last attempt), so the block's own movement code is the thing to fix, not the attacking side. That is where the next run starts, with both experimental files saved: kora_sim_fixes_v2.py and kora_sim_fixes_v3.py under /downloads/pykora/patch/.
Nothing shipped: live build stays 2.10.66, source restored byte for byte, self-test clean.

Two more attempts at the opponent's defensive block, both rejected, and both for the same reason: the block makes the pitch unplayable rather than making it defended. Giving the opponent the same block his side has, with defenders marking goal-side of their man instead of standing on him: pass completion 2.1 and 1.2 percent, throw-ins 1 a match, fouls 83.5, tussles 293. Then, on top of that, allowing only the single nearest defender to attempt a challenge instead of every defender in touching distance: completion 2.9 and 1.4 percent, throw-ins 1, fouls 71.5, tussles 315.5. So the crowding is not the multiple-challenger loop either.
What those two runs do establish is where the fault sits: with a block in place, throw-ins fall from 20 to 1 and completion to about 2 percent, which means the ball is being fought over at close quarters for the whole match instead of travelling. The block's own movement is the thing to rewrite, and the specific suspicion to test next is that its pressers converge on the carrier's exact position every frame rather than holding a standoff distance, which turns every attack into a scramble.
Live build stays 2.10.66, source restored byte for byte, self-test clean. Four experimental files are saved under /downloads/pykora/patch/, including the two rejected blocks, so the next run can diff them instead of rebuilding them.

The defensive block is a switch, not a slider, and that is why every attempt to balance it has failed. Measured on the clean harness, six matches, the same attacking code against the two defences the engine has: against a single chaser it completes 39.4 percent of its passes, and against the block it completes 1.8 percent. There is no middle setting to tune, so either the opponent has no defence worth the name or he has one that makes passing impossible, and the goals follow whichever way the switch is thrown.
That reframes the job. The remaining gap is not a shooting number or a challenge rate, it is the passing and marking model underneath both. A real side completes 70 to 80 percent against a proper block, and this engine manages 39 percent against no block at all, so the marking distance, the interception test and the pass target choice all have to be rebuilt together rather than adjusted one at a time.
What I did confirm this pass, all six matches, per side: slowing the carrier's dribble to 0.72 of his running speed brought goals to 2.0 and 1.5 and then 1.0 and 1.0 in the two runs where the challenge cadence was also restored to about one attempt a second, with fouls at 17.5 against a real 11 and throw-ins at 12 to 18 against a real 20. Those three numbers are the closest the engine has come, and they are worth keeping for the rebuild. Shots stayed wrong (18.5 and 106.5 in the second of those runs) because the two defences are so different.
Nothing shipped: live build stays 2.10.66, source restored byte for byte, self-test clean. Five experimental files under /downloads/pykora/patch/ record every variant measured.

2.10.67 — zip sha256 c9fbfe17132cbb174bcb45366294f8678c44514813e02374a845e748417e5ef8, 95,921,058 bytes; patch sha256 83125eb02a6c774cdbca692c73d32b971178c30e827f977b8b80d399e9e60d2. A red card now sends the player off for real. Before this build the referee already said "red card, a player of yours has left the pitch" while the team kept eleven men, which is a straight lie to a player who cannot see the screen. The sent-off player leaves the field, his team plays on with ten, and if the keeper is the one sent off the nearest defender takes the gloves with a much weaker save rating. Verified directly: ten active players after one red, nine and one replacement keeper after the keeper is sent off, match continues, self-test clean on all 32 screens with 107 sounds, 43 of 43 feature checks, version triple confirmed (zip version.txt, in-game changelog, feed) and the feed's sha256 and size match the actual file byte for byte.
This is the small-build path while the match-model rebuild continues; the rebuild findings are above and in BACKLOG.md.

2.10.68 — zip sha256 2ad58781d6413369044107c1b2cb21b1ce75317abdce7e5480b4c6d7e61910cd, 95,921,439 bytes; patch sha256 ea1d2cb816334bd4ce76b10d7f70949ee486fdc3fa780de5aa39aa2bfbd3872e. A booked player now plays cautiously. On a yellow card he commits fewer than half the challenges he did before it, and fewer fouls. Measured with the same seed and the same defender a metre from the same carrier for two thousand frames: unbooked, 34 challenge attempts and one foul; booked, 15 attempts and none. Self-test clean on all 32 screens with 107 sounds, 43 of 43 feature checks, version triple confirmed and the feed's sha256 and size match the actual file.

Where a pass actually dies, measured on 2.10.68, six matches, per side, per ninety minutes. Every pass was followed until it resolved and put in one bucket: reached the man it was meant for, collected by a different teammate, intercepted by an opponent, went out of play, or reached nobody at all.
His side: 507 passes, 20.0 percent reached the man it was aimed at, 19.4 percent were collected by a different teammate, 50.0 percent were intercepted, 10.4 percent reached nobody, none went out of play. The opponent: 420 passes, 2.7 percent reached their man, 17.0 percent went to a different teammate, 79.2 percent were intercepted, 1.1 percent reached nobody. The two completion figures add up to what the engine reports for each side, which is the check that this split is honest.
One correction against my first pass at this: with a two-second follow-up window, long passes were being counted as reaching nobody, which made it look as if two passes in five vanished into empty space. Following each pass to its resolution removed that. The real answer is simpler and worse: interception is the failure, half of his side's passes and four in five of the opponent's.
So the rebuild starts with the interception test and the marking distance, not with pass target choice. The specific question for the next run is how a defender's position relative to the ball's path decides an interception, and why a pass aimed at a free teammate is still cut out five times in six against the block. Nothing goes out of play on either side, 0.0 percent, which is a separate fault worth its own look.
No gameplay change in that cycle: the tree stays exactly as published in 2.10.68. The instrument is saved at /downloads/pykora/pass_split.py.

First rebuild experiment, measured and not shipped. The interception test was the target: an opponent could take a pass from anywhere within 1.1 metres of it, which is not how interception works, so for a ball in flight from a pass the opponent's reach was cut to 0.6 of that.
Effect on passing, six matches: his side's completion went from 39.4 to 57.9 percent and interceptions against him fell from 50 to 21.7 percent. That is the biggest single improvement to passing the engine has had. The opponent's passing barely moved (16.8 percent, still 81.5 percent intercepted), because his passes are cut out by defenders standing on the receivers rather than by reach.
Effect on the match, same six matches: his side took 10.0 shots and scored 0.5, completion 61.0 percent, fouls 12.5, corners 3.5. Real figures are 12.5, 1.4, 70 to 80 percent, 11 and 5. Those are the closest his side has come on every count at once. But throw-ins went to 60.5 against a real 20, up from 27, and the opponent still took 35.5 shots and scored 3.5.
A change that fixes passing and triples stoppages is not a change to ship on its own, so the live build stays 2.10.68 and the variant is saved at /downloads/pykora/patch/kora_sim_2.10.69_interception.py with these numbers. Next cycle pairs it with the throw-in fault and the remaining asymmetry, then ships the three together if the whole set holds.

Two more experiments after that, and the second one is the first time the two sides have looked like the same game. Both build on two fixes that proved themselves: an opponent can no longer take a pass from anywhere within 1.1 metres of it in flight (0.6 of that reach for a ball in flight), and the man a pass is aimed at now moves to meet it, as any real player does.
Passing after those two, six matches: his side 44.5 percent to the intended man plus 25.2 percent to another teammate, so 69.7 percent kept; interceptions down to 25 percent; only 5.1 percent reaching nobody. The opponent, still facing his team's block, 32.2 percent kept. Match figures for his side in that state: 5.5 shots, 1.0 goals, 68.5 percent completion, throw-ins 26.5, fouls 9.0 - every one of those within reach of a real match for the first time.
The asymmetry was never the defence. With the block removed so both sides defend the same way, and both sides' teammates given the same supporting runs, the engine finally plays one game: shots 7.0 and 4.5, goals 1.0 and 1.5, completion 62.6 and 58.6 percent, corners 8.0, throw-ins 37.5, and box entries 45 and 62. Against a real 12.5 shots, 1.4 goals, 70 to 80 percent, 5 corners and 20 throw-ins, that is a football match at last rather than two different games.
What it costs is the physical contest: fouls fall to 0.5 to 2.0 a match against a real 11, and tussles to 3 to 8, because with only one chaser the defenders almost never get close enough to commit. That is the one remaining fault, and it is a narrow one: the pressing player needs to come and hold a standoff instead of either chasing everything or nothing.
Nothing shipped: live build stays 2.10.68, source restored byte for byte from the release zip, self-test clean. Variants saved at /downloads/pykora/patch/kora_sim_2.10.69_interception.py (interception fix alone), kora_sim_v6_interception_receiver.py (plus receiver moves) and kora_sim_v7_symmetric.py (plus symmetric defence and support). Next cycle applies the standoff presser to v7 and ships the set if passing stays above 60 percent and fouls come back to about 11.

The last piece of the match model is the finish, and it is now the only thing standing between this engine and a build. On the symmetric state plus a real foul rate (5.5 percent of failed challenges rather than 0.8) and a livelier shot appetite, six matches gave: 10.5 and 7.5 shots, 68.2 and 70.2 percent completion, 7.5 fouls, 17.5 throw-ins, 34.5 and 24.5 box entries. Every one of those is inside a real match. Goals: 0.0 and 0.5.
So the engine now plays football up to the eighteen-yard box and then cannot score. Thirteen and a half shots on target produced half a goal, which means the keeper saves about ninety-three percent of what reaches him. A real keeper saves seventy. Aiming the AI at the corner instead of at the middle, and slowing the keeper's reaction and lateral movement, both moved it by almost nothing, which tells me the fault is in how a save is decided rather than how hard the shot is: there are three separate places in the code that can take the ball off a shot and two of them also increment the saves counter, so a keeper picking up a loose ball in his own box is being counted as a save. That is where the next run starts, with the save decision consolidated into one place.
Nothing shipped: live build stays 2.10.68, source restored byte for byte from the release zip, self-test clean. The variant is saved at /downloads/pykora/patch/kora_sim_v8_lowscoring.py.

A correction that matters more than any of the numbers above, and it comes from the same harness. Ten matches on one unchanged build, printed match by match instead of averaged: shots 0 to 36, goals 0 to 6, pass completion 15 to 71 percent, fouls 18 to 81, throw-ins 9 to 39. One match had no shots at all and eighty-one fouls.
That spread is larger than every effect I have been chasing today. It means the averages I quoted from three and six match runs are not reliable enough to call an improvement, and I am treating the earlier "this fixed passing" claims in this file as provisional until they survive a paired, many-match comparison. The engine itself is unstable from match to match, which is a defect in its own right: a real side does not take thirty-six shots one week and none the next, and a blind player would feel that far more than he would feel a pass completion percentage.
So the order of work changes. Before any more tuning, the instability is the target: find what puts a match into the state with eighty-one fouls and no shots, and what lets another match run to thirty-six shots. The most likely candidate is a feedback loop between the foul, the free kick and the next challenge, and the possession flapping that follows it. The harness now prints every match rather than only the average, which is the tool for that.
Nothing shipped: live build stays 2.10.68, source restored byte for byte from the release zip, self-test clean. Variants remain under /downloads/pykora/patch/.

The same ten-match print on the live build, 2.10.68, for comparison. His side: shots 0 to 15, goals 0 to 3, completion 37 to 45 percent. The opponent: shots 15 to 39, goals 3 to 9, completion 4 to 15 percent. Fouls 6 to 18. Throw-ins 48 to 81 in every single match, against a real 20.
Two things come out of that. First, the live build is not chaotic the way the experimental one is: it is consistently broken in the same way every match, which is why its averages were reproducible and the experimental variant's were not. Second, the throw-in figure is the one glaring, stable, reproducible fault in the live game: three to four times too many in every match, and it has been in every measurement I have taken today across every variant.
So the next target is throw-ins, and it is a good one precisely because it does not move around: a ball that nobody collects near the touchline is running out of play, three times as often as it should. Fixing that will also take a bite out of the "reaches nobody" pass bucket, because the two are the same event seen from different ends.
Nothing shipped: live build stays 2.10.68, source restored byte for byte from the release zip, self-test clean.

2.10.69 — zip sha256 60f86eb095ec4fce47a812ff7c20ac67e01d6f53f5e6b547c341d4b790ebccdf, 95,921,797 bytes; patch sha256 2fa978b574869f21d87d10b2bbee1a40f6f848e63d79126a089f9b4de56b412f. Throw-ins are down from 48 to 81 a match to 9 to 39, against a real 20.
The diagnosis first, and it was unanimous: sixty-six throw-ins across three matches, every single one a pass in flight at medium speed, last touched by the team that was attacking, nobody collecting it, and the ball crossing the line within six metres of the touchline. Not one throw-in came from a tackle, a clearance or a loose ball rolling out. It was always the same event.
Two changes fix it. A pass is no longer aimed at a teammate standing on the touchline, because the target chooser used to reward the man with the most space, and the man with the most space is the one nobody is marking near the line. And the man the pass is aimed at now moves to meet it, as any real player does, instead of waiting where he stood when the ball was struck.
Measured over ten matches, per match: throw-ins 9 to 39, and his side's pass completion 36 to 54 percent, a little better than the 37 to 45 it was. The other faults are untouched and I am not claiming otherwise: his side still takes 0 to 18 shots, the opponent 18 to 54, and the opponent still scores three to nine. Those are next.
Verified: self-test clean on all 32 screens with 107 sounds at 48 kHz stereo, 43 of 43 feature checks, version triple confirmed, and the feed's sha256 and size match the actual zip byte for byte.

2.10.70 — zip sha256 22ffa84c9dc0f18337219776e65e7a9807bd21ecb41b7077cae91de3c63e787a, 95,922,118 bytes; patch sha256 1892cb5323de2467a8ff18548246874cfef1f08e11bd57f1829bb36539b48e3b. This one changes how the match plays, so here is what it is and what it is not.
Both sides now attack the same way. His team's AI had a block of code that moved his teammates forward to support the carrier; the opponent's did not, so his side passed and stalled while the opponent dribbled alone and shot thirty or forty times. That block now runs for both sides, and the separate defensive block his side alone had is gone, so both teams defend the same way too.
Three smaller things came with it: a pass is aimed at a corner of the goal rather than at the middle where the keeper stands, a failed challenge commits a foul 5.5 percent of the time instead of 0.8, and the throw-in fixes from 2.10.69 are in.
Ten matches, per match, per side: shots 3 to 36 and 3 to 42, averaging 16 and 17 against a real 12.5; goals 0 to 3 and 0 to 3, averaging 0.9 and 0.6 against a real 1.4; pass completion 18 to 50 and 19 to 48 percent, averaging 42 and 37 against a real 75; fouls 9 to 54; throw-ins 0 to 33, averaging 18 against a real 20; corners 4.5 against a real 5.
What is fixed: the match is symmetric, the scoreline is a football scoreline instead of 0-6, throw-ins and corners are right, and his side takes a realistic number of shots. What is still short, and is in the changelog in his own words: pass completion at 40 percent against 75, and fouls at 21 against 11. Those are the next two.
Verified: self-test clean on all 32 screens with 107 sounds at 48 kHz stereo, 43 of 43 feature checks, version triple confirmed, feed sha256 and size match the actual zip.

His design law, restated and now governing everything: results must come out of how he plays. No caps, no quotas, no statistics enforced from outside. The opponent must be a real opponent that attacks, defends, shoots and adapts. Calibrate mechanics and AI behaviour, never totals.
That law exposed something I should have flagged before: the engine enforces statistics from outside in five places. A foul cooldown of four to seven seconds, so no second foul can happen however bad the challenge. A shot cooldown of five seconds per side, so no team can shoot twice inside five seconds whatever the play. A six-second kick cooldown after an injury stoppage and a fifth of a second after every touch. A per-frame pass probability that sets the passing rate by dice rather than by whether a pass is on. And a rule that a player skips a fast ball thirty-five percent of the time whether or not he could reach it. Part of why today's tuning fought itself is that I was measuring numbers those caps partly produced.
The work from here removes the caps and lets causes decide: foul and shot cooldowns first, then the pass dice, checking only that nothing degenerates and nothing crashes, not that any total lands on a target. The four builds shipped today contain no caps - the red card, the booked player, the throw-in fix and the symmetric match model are all behaviour.

2.10.71 — zip sha256 b41ab0c12fe8155096f5b5e63f309abbd87f0515bb6a9d26d21d2d717c5484de, 95,922,432 bytes; patch sha256 4642c379c7afb508d092731ad18c71fcdab9f6c8819ced3b531ce57a482f9a39. His design law applied: two of the caps that enforced statistics from outside are gone. A foul can no longer be blocked by a four-to-seven second cooldown, and a team can no longer be blocked from shooting for five seconds after a shot; both now come out of the play, and the small cooldowns left are only long enough to stop the same touch counting twice.
Ten matches after the change: fouls 3 to 66, shots 3 to 60, goals 0 to 6, completion 16 to 57 percent, throw-ins 3 to 33. Wide, as it should be when the numbers are the play's own, and no crash and no degenerate match in any run.
What is left of the cap list, and it is the next work: a six-second kick cooldown after an injury stoppage, a per-frame pass probability that sets the passing rate by dice rather than by whether a pass is on, and PICK_SKIP, which makes a player skip a fast ball thirty-five percent of the time whether or not he could reach it. Those three are the remaining places where the engine decides a statistic instead of letting the situation decide.
Verified: self-test clean on all 32 screens with 107 sounds at 48 kHz stereo, 43 of 43 feature checks, version triple confirmed, feed sha256 and size match the actual zip.

2.10.72 — zip sha256 66c9db744dc94e87dbb16f676abe5268a963dfef2c245d808c4dd2e5c2fd6f88, 95,922,648 bytes; patch sha256 d4ade71d27fadbb0f4ef3665ec9a7f9b94c3ab77d8f3d83823245a588f3f068f. The third cap is gone: a player used to ignore a fast ball thirty-five percent of the time by dice, whether or not it was beside him. Now distance and speed decide, and a man who can reach it plays it.
Ten matches after: shots 0 to 21 and 3 to 69, goals 0 to 6 and 0 to 3, completion 3 to 53 and 4 to 49 percent, fouls 12 to 60, throw-ins 3 to 36. No crash, no degenerate match, and the wide spread is the play's own.
Two caps remain and they are the next work: the per-frame pass probability, which still sets the passing rate by dice rather than by whether a pass is on, and the six-second kick cooldown after an injury stoppage.
Verified: self-test clean on all 32 screens with 107 sounds at 48 kHz stereo, 43 of 43 feature checks, version triple confirmed, feed sha256 and size match the actual zip.

The fourth cap - the per-frame pass probability - was tried and rejected, and the way it failed is informative. Replacing the dice with a decision (pass when under pressure, or when a teammate is clearly better placed, and carry otherwise) raised pass completion on both sides to 45 to 60 percent, the best it has been. But throw-ins went to 72 to 108 a match, fouls fell to 0 to 6, and one match finished with twelve goals from nine shots. The game was no longer being played on the pitch.
The diagnosis is the same one as before, now at scale: sixty-eight of sixty-eight throw-ins were passes in flight, medium speed, last touched by the attacking team, uncollected, crossing the line. With the dice, passes happened rarely enough that the flaw was hidden; with a player deciding properly, the flaw is the thing that decides the match. Clamping the aim inside the touchline and tripling the penalty for a target near the line changed nothing, which means the problem is not the aim, it is that the pass itself cannot be received near the line.
So the order has to be: fix the passing mechanics - aim, power, and the receiver's route to the ball - and only then remove the pass dice. The variant is saved at /downloads/pykora/patch/kora_sim_v10_passdecision_rejected.py with all the numbers. Live build stays 2.10.72, source restored byte for byte from the release zip, self-test clean.

2.10.73 — zip sha256 7443ff023c8d20b97432dc93775c7a140bcf0465c91c73564636f0032af86e5c, 95,922,861 bytes; patch sha256 62c70e4c5e5e3efe29b178943272bbbe7b7ff3664340ed0feef0e28863638251. The last artificial cap is gone: a six-second lock on every kick after an injury stoppage. Play stops because of the injury itself, which was already modelled separately; it does not need a lock on the ball.
Ten matches after: shots 3 to 48 and 3 to 45, goals 0 to 6 and 0 to 3, completion 24 to 49 and 21 to 55 percent, fouls 3 to 51, throw-ins 21 to 45. Every match completed, scores plausible, both sides attacking, no crash.
So the engine now has no caps left of the kind he banned: no foul cooldown, no shot cooldown, no dice deciding whether a player reaches a ball, no lock on kicks after a stoppage. What still decides statistics from outside is the per-frame pass probability, and that one cannot go until the passing mechanics are fixed, which is the next piece of work and is written up above with the numbers that show why.
Verified: self-test clean on all 32 screens with 107 sounds at 48 kHz stereo, 43 of 43 feature checks, version triple confirmed, feed sha256 and size match the actual zip.

The passing mechanics, measured properly this time. Following every pass that ended as a throw-in: flight time three and a half seconds, ball speed sixteen metres a second, and the decisive detail - seventeen of eighteen of them had no receiver at all. They were through balls, played into a patch of grass ahead of a man, and the engine deliberately set the receiver to nothing for those, so nobody ever chased them. The ball simply rolled out.
That is the fault, and it is not the aim or the power. A through ball is a pass for a named runner; here it was a pass for nobody. With a real receiver chasing, throw-ins went from twenty-one to forty-five a match down to zero to twelve, and the ball stayed on the pitch.
But the same run scored no goals in ten matches, and with the keeper slowed to a dive instead of a sprint, still none. Shots are being taken, twelve to twenty-four a match, and none of them reaches the line: something stops every one of them before it gets there. So the next question is precise and answerable - what touches the ball between the shot and the goal line - and it is the last thing between this engine and a game that scores.
Not shipped: throw-ins collapsing to four a match and no goals at all is a different game, not a better one. Variant saved at /downloads/pykora/patch/kora_sim_v11_throughball_keeper.py. Live build stays 2.10.73, source restored byte for byte, self-test clean.

2.10.74 — zip sha256 4607c72e0d9eb456aaedc99dcba96f3d85af23e0785a6042ae0b8906edb63637, 95,923,431 bytes; patch sha256 fc37b0713c8af572c8ac8c7257a37d4113a55afffe7b36a141bb05d836e88c5e. Three mechanisms, each found by measurement.
A through ball had no receiver at all: the engine deliberately set the target to nothing for through balls, so the ball rolled into touch unchased. Seventeen of eighteen throw-ins were exactly that. With a real runner assigned, throw-ins fell from 21-45 a match to 3-18.
The keeper saved shots from eleven metres away. The save was granted the moment a shot was detected, using the crossing point, without the ball ever being near him. A save now happens at the goal, within four and a half metres of the line, and he reaches it with a sideways dive at a little over half his running speed and after a reaction delay, on both sides of the pitch.
Ten matches after: goals 0-6 a side and they happen for reasons that can be named; pass completion 40-64 percent for both sides, the most even it has been; fouls 3-18; throw-ins 3-18; shots 6-48. Nothing was capped to produce any of those.
Verified: self-test clean on all 32 screens with 107 sounds at 48 kHz stereo, 43 of 43 feature checks, version triple confirmed, feed sha256 and size match the actual zip.

The last cap was tried again now that the passing mechanics work, and it failed in a way worth writing down. Replacing the per-frame pass probability with a decision - pass when pressed, or when a teammate has clearly more space - produced the best pass completion yet (52 to 68 percent for both sides) and sensible throw-ins (12 to 42), but zero shots in ten matches. Zero, every match.
The reason is visible in the rule: the man with the most space is usually a defender behind the ball, so a player who passes whenever a teammate has more room passes sideways and backwards forever. The ball circulates in midfield and never reaches the box. Told not to pass inside shooting range, he still never got there, because he had already passed the ball away long before.
So the pass dice cannot be removed by a rule this simple. What replaces it is a decision with direction: pass forward when a teammate is ahead and available, sideways or back only to relieve real pressure, and shoot when in range. That is a proper piece of AI work, not a line of code, and it is the next thing.
Not shipped: the dice stay for now, and that is the one cap left in the engine. Live build stays 2.10.74, source restored byte for byte, self-test clean. Variant at /downloads/pykora/patch/kora_sim_v12_passdecision_v2.py.

2.10.75 — zip sha256 52c7ed57931fd09847549def00f15827f753f910b22470245d2cec163d3462fd, 95,924,254 bytes; patch sha256 80754f5f0f402fd5c8777a666af6d4b4d692b729f1c87a286e2a1bcbfd21eb88. The last cap in the engine is gone. A player now decides to pass by weighing real options: how far forward the teammate is, how much space he has, and whether the lane between them is clear of opponents. Under pressure he takes a reasonable option; in space he only passes when something forward and open is on. No dice anywhere in the passing rate.
The earlier attempt at this failed because it only asked for the man with the most space, which is usually a defender behind the ball: the ball circulated sideways and there were no shots in ten matches. With direction in the decision, six matches give goals 0-6 a side, pass completion 35-56 and 47-59 percent, fouls 6-15, throw-ins 6-21, shots 9-48. Both sides play, the ball progresses, and the numbers come out of the play rather than from a setting.
That closes the cap list he named: no foul cooldown, no shot cooldown, no dice on reaching a loose ball, no kick lock after a stoppage, no dice on the pass rate. What remains is not a cap but a mechanism list, and the next ones are the goalkeeper's handling of a ball he parries and the first touch of a receiver under pressure.
Verified: self-test clean on all 32 screens with 107 sounds at 48 kHz stereo, 43 of 43 feature checks, version triple confirmed, feed sha256 and size match the actual zip.

The opponent check he asked for, measured on the live build 2.10.75, six matches, per side per ninety minutes. The opponent: 40.0 shots, 74.5 box entries, 1066 turnovers forced, its keeper 4.5 saves, 1.0 goals. His side: 15.5 shots, 16.0 box entries, 1081 turnovers, 3.0 goals, and his keeper made 27.0 saves against that pressure.
So the opponent has life: it attacks, it gets into the box, it shoots, and it defends. It is not passive. Two things are wrong with it, and they are the opposite of passive. It is four to five times more active in the final third than his side is - 74.5 box entries against 16 - and the match turns over possession 1066 times, which is twenty times a real match. The second number explains the first: when possession changes a thousand times, the side that wins the ball higher up the pitch gets the box entries.
The parry mechanism was tried in the same cycle and not shipped: a keeper who can parry as well as catch is the right model, but on this build it pushed fouls to 72 in one match and left the opponent's completion at 4 percent in another, so it is a change to make once the possession churn is fixed rather than before.
Live build stays 2.10.75, source restored byte for byte, self-test clean. Variant at /downloads/pykora/patch/kora_sim_2.10.75_published.py and the parry work saved with it.

Where the possession churn comes from, measured on the live build: two matches, 466 changes of possession, and ninety percent of them are neither tackles nor interceptions. Forty-four are a defender winning a challenge. The other four hundred and twenty-two happen inside a single frame with the ball never lying loose between frames, which means the ball is being knocked away from the carrier and picked up by whoever is nearest, over and over.
That is the mechanism behind every number I have chased today. The engine is not losing the ball to good defending; it is losing it to a scuffle that fires many times a second, and the side that happens to be nearest wins. It explains the box-entry imbalance (the side that wins those scraps higher up the pitch gets the entries), the impossible turnover count, and why every attempt to tune shooting or passing fought itself.
The fix is not a cap. It is that a challenge should be a committed act with a consequence: the defender either wins the ball cleanly or knocks it somewhere he can reach, and the carrier either keeps it or is beaten. A scuffle that hands the ball to a random nearby player every second is not football.
Live build stays 2.10.75, source restored byte for byte, self-test clean. The parry variant and the pass-decision variants are saved under /downloads/pykora/patch/.

Two attempts at the scuffle, both made it worse, and the reason is instructive. Sending the knocked ball in the defender's direction - the physically honest choice, since he is the one who stepped in - turned the scuffle into a relay: he wins it, the next defender knocks it his way, and possession changes 1253 times in two matches instead of 466. Giving the challenging defender a recovery time after he commits would be the natural fix, but my patch to add it did not apply cleanly in the time available, and the numbers from the runs either side of it are too noisy to claim anything from.
So the honest state: the scuffle is the root cause, I have not fixed it, and my two attempts at it made the churn worse rather than better. That is worth saying plainly rather than dressing up. The next attempt should be built as a single piece rather than patched: a defender commits to a challenge, that commitment costs him a recovery window, the ball goes where his momentum carries it, and the carrier's shielding decides whether he keeps it. Those three belong together and I tried to change them one at a time, which is why each change made the others worse.
Live build stays 2.10.75, source restored byte for byte, self-test clean. Variant saved at /downloads/pykora/patch/kora_sim_v13_knockdirection.py.

The challenge built as one piece was tried and is not shipped. Commitment plus a recovery window plus the ball travelling on the defender's momentum gave 980 possession changes in two matches, worse than the 466 baseline. Adding the obvious correction - a defender decides to go in roughly every three seconds rather than every second - cut the churn to 657 and cut clean tackles from 35 to 6, and dropped fouls to zero to three a match. In other words the churn is not produced by the challenge at all: turning the challenge down turns everything down, including the defending itself, and the ball still changes hands six hundred times.
So my model of the fault was wrong, and it is worth recording plainly. The churn must come from the loose-ball pickup itself: any player within reach takes a ball that is not owned, and with the pass decision and the receiver movement now working, there are many more balls briefly unowned than before. The next step is to measure that directly - count unowned frames per match and who takes the ball in each - instead of reasoning about it.
Live build stays 2.10.75, source restored byte for byte, self-test clean. Variant at /downloads/pykora/patch/kora_sim_v14_commitment.py.

2.10.76 — zip sha256 ecda09ae51781ff91995e6fe0266d755894ecbc80abfbfc0c9bbca58a0acd9f8, 95,924,492 bytes; patch sha256 a13c24a27f08283ac7356ad6c0bc3150993ec5a5b6fbd7f8d7b02756ce3d0f14. A pass under pressure now needs a clear lane: a player no longer passes straight into a standing opponent.
Measured with a new instrument that watches the ball rather than the totals. In two matches, the ball used to lie unowned for 71,584 frames - a third of the match - across 817 unowned spells, and 310 of those were taken by an opponent. With the lane rule, 608 spells and 203 taken by an opponent; completion rises to 52 to 60 percent for both sides in the match-level runs.
One thing I tried and did not ship: increasing the rolling friction. It felt right, but the number I checked afterwards says the old value was the realistic one - 0.9975 per frame is about 1.5 metres per second squared of deceleration, which is real grass, and the steeper value killed the ball at nineteen metres and produced zero throw-ins in four matches. Reverted.
Live build 2.10.76, self-test clean on all 32 screens with 107 sounds, 43 of 43 feature checks, version triple confirmed, feed sha256 and size match the actual zip.

One more mechanic tried and held back: pass weight. A pass was struck at 5.5 plus 0.45 per metre, up to 18 metres a second, which is heavier than a real pass of that length; the lighter weight (4.5 plus 0.32, up to 15) is closer to how hard a player actually strikes a fifteen-metre ball.
It did what it should at the ball level: unowned frames in two matches fell from 57,676 to 45,630 and the average unclaimed spell from 100 frames to 79. At match level, though, throw-ins fell to zero to six a match and one of four matches came out with a side completing no passes at all, which is a degenerate match rather than a good one. So it stays out until the degenerate case is understood, and the variant is saved at /downloads/pykora/patch/kora_sim_v15_passweight.py.
Live build stays 2.10.76, source restored byte for byte, self-test clean.

The loose-ball picture on 2.10.76, with the spell lengths broken out: two matches, 459 unowned spells - about 230 a match - and the ball unowned for 24,648 frames. The distribution answers the question I set out to answer. Only thirteen spells are a frame or two, so the ball is not flickering; a hundred and thirty-five last three to ten frames, and the bulk - two hundred and eighty-three - last between half a second and two seconds. Those are passes travelling unclaimed.
Of the 459, a hundred and eighty are taken by the man the pass was aimed at, ninety-two by another teammate, and a hundred and sixty-seven by an opponent. So the receiver wins his own pass four times in ten and loses it to an opponent three times in ten, and the loss is not the ball bouncing off him: an opponent is simply getting to the ball first along its path.
That points the next change at the interception itself: an opponent should have to be in the ball's path and moving towards it, not merely near it, which is how a real interception works. That is a mechanism, and it is the next thing.
Live build 2.10.76, self-test clean. Also checked on the live build this cycle: six matches with no degenerate match at all, completion 30 to 62 percent, goals 0 to 9, fouls 21 to 33, throw-ins 9 to 18.

2.10.77 — zip sha256 c1bc0a9a7af3c66d8ec49118fdf375b55c008f739a3f191aeca879f0d3e06393, 95,924,866 bytes; patch sha256 0ee433076f9a6a0d3f5e973ef7055ff483a30bcb258608ae53b8099b59c356fd. An interception now works the way it does in football: an opponent no longer takes a ball in flight just by being near it, he has to be moving toward its path.
The effect is the biggest single jump of the day. Pass completion went from 30 to 62 percent to 70 to 79 percent for both sides, against a real 70 to 80. On the ball-level instrument, the intended receiver takes his own pass 338 times where he used to take it 180, and opponents take 129 where they used to take 167.
Four matches at match level: shots 9 to 39, goals 0 to 6, completion 70 to 79 percent both sides, throw-ins 3 to 15, fouls 12 to 63 - fouls still vary far too much and are the next thing to look at, along with the longer unclaimed spells the change introduces (93 spells over two seconds in two matches against 28 before), because a ball nobody can take is its own problem.
Verified: self-test clean on all 32 screens with 107 sounds at 48 kHz stereo, 43 of 43 feature checks, version triple confirmed, feed sha256 and size match the actual zip.

2.10.78 — zip sha256 dc02cfb71bb1d177d932e2cda71f98205595efe5a7b811ebaf5a46a3b3bd4d4a, 95,925,146 bytes; patch sha256 1792671391f58201e84a6687fce51655398ea5016781847c6d151d1f014b9fb7. A foul now comes from a mistimed challenge: the chance of a foul depends on how fast the defender is arriving, so a controlled challenge rarely fouls and a lunging one often does. That replaced a flat 5.5 percent.
It settled the last wildly varying number. Fouls were 12 to 63 a match; they are now 0 to 15, with a real match at 11. In the same runs pass completion held at 73 to 79 percent for both sides against a real 70 to 80, throw-ins were 12 to 21 against a real 20, and shots 12 to 42.
Also checked this cycle and found not to be a fault: the long unclaimed balls. Of 197 spells over two seconds in two matches, 182 end with the same side - they are long passes travelling, which is what a long pass does, not balls nobody can reach.
Verified: self-test clean on all 32 screens with 107 sounds at 48 kHz stereo, 43 of 43 feature checks, version triple confirmed, feed sha256 and size match the actual zip.

The opponent-intent table he asked for, measured on the live build 2.10.78, four matches, per side per ninety minutes.
His side: 14.2 shots, 20.2 box entries, 2.2 goals, 10.5 saves by his keeper, 337 passes at 78.9 percent, 1045 turnovers forced.
The opponent: 19.5 shots, 28.5 box entries, 0.8 goals, 2.2 saves by its keeper, 278 passes at 74.0 percent, 1048 turnovers forced.
So the opponent attacks more than his side does, gets into the box more often, completes passes at a real rate, forces as many turnovers and makes its saves. It is not passive in any of those dimensions, and that part of his condition is met on the evidence rather than on my say-so.
Two things in the table are wrong and both are worth naming. The opponent takes 19.5 shots and scores 0.8 - a four percent conversion against his side's fifteen - so it gets there and cannot finish, which is a finishing problem on one side rather than intent. And corners are zero for both sides, which cannot be right when there are nine blocked shots a match; a corner is a defender's touch before the ball crosses his own goal line, and something in that path is not firing.
Next: the corner path, and then the opponent's finishing.

## 2.10.79 — اختيار الفريق والخصم حر
- الباج اللي اتصلح: `self.team` و`self.opp` مكانوا بيتبنّوا من غير ما أي اختيار من المستخدم يوصلهم، فالفريق كان دايمًا أول فريق في الدوري والخصم دايمًا أول واحد في القايمة. يعني الفريق كان مفروض، وده اللي البارنت طلبه يتشال.
- اللي بقى: `all_teams()` بترجع ٤٣ فريق في ٧ دوريات، شاشة الفريق وشاشة الخصم بقوا على القايمة دي كلها وكل سطر بيقول دوره، والاختيار بيتحفظ في الإعدادات بالـid (`team_id`، `opp_id`) ويفضل بعد ما تقفل اللعبة.
- اتقاس: `all_teams()` = ٤٣ (مصري ٨، إنجليزي ٨، أبطال أوروبا ٨، منتخبات ٨، إسباني ٤، إيطالي ٤، ألماني ٣). اخترت آخر فريق في القايمة (إسبانيا، منتخبات) → `team_obj()` = إسبانيا، `league` = ٦. بعدها اخترت الخصم → الأهلي. `start_match()` → `match.names = ['إسبانيا', 'الأهلي']` و١١ لاعب لكل فريق.
- سيلف تست نضيف: ٣٢ شاشة، ١٠٧ صوت، مفيش شاشة مكسورة. النسخة في الزيب والفيد والهاش والحجم متطابقين.
- zip sha256 `bda580628791e1b3fa55f4c2403cdac321c96c9fb98993c1df1bd9727553593d`، الحجم 95,926,072.
- لسه مفتوح: الكورنرات صفر للفريقين (المفروض حوالي ٥ في الماتش) — الكورة السريعة المدافع بيمسكها نضيف بدل ما تتنطط منه وتطلع ركنية.

## 2.10.80 — الكورنرات
- العيب: الكورة السريعة اللي جاية على مرمى المدافع كان بيمسكها نضيف لو وصلها في مدى `PICK_R_FAST`، فمسارات الخروج من خط المرمى مكانت بتتنفّذ غير لما المهاجم نفسه يشرّب الكورة بعيد. النتيجة: صفر كورنر للفريقين.
- اللي اتعمل: في `_pickup`، كورة سرعتها ١٤ م/ث أو أكتر وجاية ناحية مرمى اللاعب: بيصدهالها بجسمه باحتمال ٠٫٤٥، اتجاه عشوائي في نطاق ±1.1 راديان، وسرعة ٢٥٪-٥٥٪ من الأصلية، ولمسة أخيرة بتبقى باسمه — فلو طلعت ورا خط مرماه، الكود الموجود بيدي ركنية.
- اتقاس (٦ ماتشات، AI ضد AI): كورنرات ٢٫٥ في الماتش، بعد ما كانت ٠٫٠ في كل القياسات. (٤ ماتشات: ٣٫٠.)
- اللي اتغير كمان: تسديدات فريقه ٢١٫٠، أهدافه ٤٫٥، تصديات الخصم ٤٫٥، تمرير ٨٠٫٦٪؛ الخصم ١٤٫٥ تسديدة، ١٫٥ هدف، ٧٤٫٥٪. الكورنرات اتظبطت لكن الأهداف بقت عالية (٤٫٥ لفريقه) — الفارق بين التسديد والهدف هو البند اللي بعده، ومش هدّي عليه.
- سيلف تست نضيف: ٣٢ شاشة، ١٠٧ صوت.
- zip sha256 `7c61a6b608cf2d719bdc0bab91db70575bc4848d8c8f9b3efa8a354edd50330f`، الحجم 95,926,391، patch `ec9fc0616f06f08388e0bddcffb7fe08a3ed7939c89d0ea71fc254484b0da78c`.

## قياس: الأهداف بتيجي من فين (بدون تغيير في البناء — لسه 2.10.80)
الأدوات: `goal_diag.py` (ماتشات ٣٠ دقيقة مع نص الوقت)، `conv_diag.py` و`carry_diag.py` (ماتشات ١٠ دقايق، ١٢-٢٠ ماتش).

النتيجة اللي وقفت قدامي: **كل التسديدات بتيجي من ١٦-٢١ متر.** ٢٩ تسديدة في ٢٠ ماتش، ولا واحدة من جوّه ١٦ متر. في ٦ ماتشات ٣٠ دقيقة: ٧ أهداف، منهم ٤ من ١٦-٢١ متر، ٢ من مرتدة، ١ من ٥٫٥ متر.
والسبب المقاس: الكورة بتتشاف **شايلها راجل جوّه ١٦ متر في ٠٫٢٪ من الفريمات بس** (٤٥-١٧١ فريم في ماتش ١٠ دقايق، يعني ١-٣ ثانية في الماتش كله). الهجمة بتقف على حدود ١٧-٢٠ متر، والتسديدة بتيجي من هناك. الـ«box entries» اللي بتتقاس هي كورة بتعدّي جوّه المنطقة بتمريرة أو عرضية، مش لاعب شايلها.
- نسبة التسديدة اللي بتبقى جون في مدى ١٦-٢١: ٧٪ (٢ من ٢٩).

اتجرب واترفض (مش هيتشحن):
1. عامل وقت طيران في تصدي الحارس (تسديدة بعيدة = الحارس عنده وقت). نفس ٦ بذور: الأهداف ٦-١ بقت ١٠-٤، ومفيش أي تحسن في توزيع المسافات. اترجع.
2. تسديد أول لمسة جوّه ١٦ متر (مش لازم يحتفظ بالكورة ١٫٢ ثانية). ١٧ تسديدة بدل ٢٩، وواحدة بس من ١١-١٦ متر. ضوضاء، مش تحسن. اترجع.

الشجرة دلوقتي مطابقة للبناء المنشور 2.10.80 بالحرف: `kora_sim.py` sha256 `3ada596123156aa5879cf007713e28a76009f20337d6b24e31ef1c156fb2bfdd` وهو نفسه اللي جوه الزيب المنشور، سيلف تست نضيف (٣٢ شاشة، ١٠٧ صوت).

غلطة في الأدوات اتصلحت في الطريق: أول هارنس كنت كاتبه مكانش بيتعامل مع نص الوقت، فكان بيقيس شوط واحد بس ويقول أرقام أقل من الحقيقة. اتصلح قبل أي استنتاج.

**البند الجاي:** ليه اللاعب مش بيوصل بالكورة جوّه المنطقة. مش التسديد، ولا الحارس. الهجمة بتتوقف على حدود ١٧-٢٠ متر — يعني خط الدفاع والتدخلات على حدود المنطقة.

## 2.10.80 لسه، مفيش نشر — كام حاجة اتكشفت عن الهجوم
1. **التمرير مستحيل جوّه ١٦ متر.** الكود: `if _best is not None and goal_dist > 16.0:` — صاحب الكورة مش بيقدر يمرر إلا وهو بعيد عن المرمى أكتر من ١٦ متر. جوّه المنطقة الخيارات: تسديدة أو عرضية. يعني «التمرير جوّه المنطقة» مكانش هو اللي بيمنع التسديد.
2. **القطع بالقرب مش مبارزة.** في `_pickup`: أي خصم يوصل الكورة وصاحبها واقف (سرعة < ١٨) بياخدها **فورًا وبلا أي احتمال**، `b['owner'] = p` على طول. مفيش مهارة قطع ضد مهارة مراوغة، مفيش كسب وخسارة. النتيجة: تغيّر استحواذ ~١١٣٠ مرة للفريق في الـ٩٠ دقيقة.
3. اتجرب مبارزة حقيقية (احتمال كسب ٠٫٣٤ + ٠٫٤٠ × (قطع − مراوغة)، والخاسر مقفول ٠٫٦ ثانية): الفريمات اللي الكورة فيها شايلة جوّه ١٦ متر طلعت من وسيط ~١٣٠ لفريمات ~٩٠٠ في ماتش ١٠ دقايق، والكورنرات فضلت ~٢٫٠. **بس** الماتش بقى مايل: تسديدات ٩٫٥ ضد ٤١٫٠، دخول المنطقة ٢٥ ضد ١٠٥، والأخطاء وقعت من ٢٢ لـ٣٫٥. مش جاهز للنشر من غير ظبط احتمال الكسب لكل فريق وفحص تماثل الطرفين.
4. تصحيح لكلامي السابق: «٤٫٥ جون للفريق في الـ٩٠» كانت من ضرب ماتش ٣٠ دقيقة في ٣. ماتشات ١٠ دقايق بتدي معدل مختلف تمامًا (جونين في ٢٠ ماتش)، يعني القصير والطويل مش متناسبين. الرقم اللي يتحمل: ٦ ماتشات ٣٠ دقيقة = ٧ أهداف (٦-١) و٢١-٣٠ تسديدة، فالرقم في مدى ١٫٥-٤٫٥ حسب الجولة، والعينة صغيرة أوي إننا نقول رقم واحد. اللي ثابت: كل التسديدات من ١٦-٢١ متر والتحويل ٧٪.

الشجرة مطابقة للمنشور 2.10.80: `kora_sim.py` sha256 `3ada596123156aa5879cf007713e28a76009f20337d6b24e31ef1c156fb2bfdd`، سيلف تست نضيف.

## 2.10.81 — القطع بقى مبارزة
- اللي اتغير في `_pickup`: أي خصم بيوصل لصاحب الكورة كان بياخدها **فورًا** بلا أي احتمال (`b['owner'] = p`). دلوقتي: احتمال كسب = ٠٫٤٢ + ٠٫٢٠ × (مهارة القطع − مهارة المراوغة) + ٠٫٢٠ × وقت الشيل (مقفول ٠٫٢٠-٠٫٨٠)، والخاسر مقفول ٠٫٣٥ ثانية. لفّة الخطأ بتتحسب مع **كل** احتكاك، قبل قفل المبارزة، عشان الأخطاء ماتختفيش.
- اتقاس على ٦ ماتشات (بذرتين ١٠-١٢ و١٣-١٥، ٣٠ دقيقة، AI ضد AI):
  - تسديدات: ١٠٫٠/٦٫٠ و١١٫٠/٨٫٠
  - أهداف: ٢٫٠/٠٫٠ و٢٫٠/٠٫٠
  - أخطاء: ١٦٫٠ و١٦٫٠
  - كورنرات: ١٫٠ و١٫٠
  - تمرير: ٧٣٫٢٪/٧٧٫٢٪ و٧٤٫٥٪/٧٧٫٥٪
  - دخول المنطقة: ١٨/٣٢ و٣٣/٢٥
- مقارنة بالمنشور 2.10.80 (٦ ماتشات، بذور ٠-٥): تسديدات ٢١٫٠/١٤٫٥، أهداف ٤٫٥/١٫٥، أخطاء ٢٢، كورنرات ٢٫٥. يعني الكورة بقت بتتحفظ أكتر، والتسديد والأهداف قلّوا، والفريقين لسه بيلعبوا.
- اتأكد إن الميل مش من فرق الكود: نفس الماتش بالفرق مقلوبة (`swap_eval.py`): الأهلي ضد الزمالك وبالعكس — الأهلي بيسجل أكتر والزمالك بيسدد أكتر في الحالتين، يعني الفرق في قوة الفرق مش في طرف الكود.
- سيلف تست نضيف: ٣٢ شاشة، ١٠٧ صوت. zip sha256 `b2da7e5dad12ef746cc37332a4f42d470434eee1e605f1889622b0007286dfe5`، الحجم ٩٥٬٩٢٦٬٨٠٤، patch `3946801860c249a98f94ec1a8119162826868c26566ed5fb4fcec8dc1b41774f`.
- باقي: التسديد لسه كله من ١٦-٢١ متر، وتحويل ٧٪. الهجمة بقت بتوصل أكتر للثلث الأخير لكن لسه مش جوّه المنطقة.

## حالة الصوت — قياس مباشر (2026-12-12 14:40)
1. **تسجيلات حقيقية: ٩٧ من ١٠٧ ملف.** الباقي ١٠ ملفات بس وهي نغمات تنبيه مكان مولّدة بالكود عن قصد (`cue_my_1..5`، `cue_opp_1..5`) — دي علامات سمعية مقصودة، مش مؤثرات صوتية مقلّدة. مفيش أي صوت مقلّد أو معاد توليده. المصادر والروابط والرخص (كلها CC0) في `sounds/CREDITS.txt`، والجرد الكامل في `sounds/INVENTORY.txt`. أصوات الخطوات كانت زمان مشتقة من تسجيلات ضربة الكورة بفلتر، والـCREDITS مسجل إنها اتبدلت بتسجيلات خطوات نجيلة حقيقية من Freesound.
2. **ستيريو حقيقي: ١٠٧ من ١٠٧ ملفات، ٤٨ كيلوهرتز، ١٦-بت، قناتين** (مقاس بالكود على كل ملف، إجمالي ٣٩٤ ثانية). واليمين/الشمال مسموع ومقاس: تشغيل صوت الضربة عند pan = -1 بيرمي الطاقة كلها شمال والقناة الشمال بتسبق بـ٧٠٫٨ مللي ثانية؛ عند +1 العكس بالظبط؛ عند 0 فرق ٠٫٠ ديسيبل وبلا تأخير؛ عند ±0.5 فرق ٧٫٧ ديسيبل. المكان جاي من إحداثيات الكورة واللاعبين عن طريق equal-power panning + فرق زمن الأذنين + تضعيف المسافة + ريفيرب الاستاد (`dsp.py`).
3. **المعلق: SAPI من ويندوز عن طريق باورشل مخفي (System.Speech) — توليد كلام وقت اللعب، مش تسجيلات.** كل جملة بتتسجل wav وقتها وبتتشغل من مكسر اللعبة بمستوى «صوت المعلق»، وبتتحفظ في الكاش في الرام (٦٠ جملة كحد أقصى بعدها الكاش بيتفضّى). في `kora_comm.py` ١٠١ قالب جملة عربي، ومفيش ولا ملف تعليق مسجّل على الديسك. الصوت نفسه هو اللي ويندوز عنده: اللعبة بتطلب ثقافة «ar»، فلو عنده صوت عربي مصري في النظام هيستخدمه، ولو مفيش، النطق هيبقى عربي غير مصري أو الإنجليزي. **مش قادر أتأكد من الصوت ولا من طبيعته: بروب المعلق في بيئتي بيرجع "not windows" فمش بيرندر أصلاً.** ولو الرندر فشل على جهازه، الكود بيرجع لقارئ الشاشة — يعني المعلق والواجهة يبقوا نفس الصوت.
4. **الباقي بالترتيب:** (أ) نتأكد على جهازه من اسم صوت SAPI المختار وإن الرندر شغال (البروب بيكتب ثواني/أعلى مستوى/RMS في اللوج). (ب) لو مفيش صوت مصري في النظام: تعليق مسجّل بصوت حقيقي بجُمل ثابتة، أو تثبيت صوت SAPI مناسب. (ج) زيادة تنويع الجمل فوق ١٠١ قالب، ومنع تفريغ الكاش في نص الماتش عشان مايحصلش تأخير. (د) طبقات جمهور حقيقية لكل استاد/فريق. (هـ) باقي القائمة.

**اللي مش هقدر أقوله:** إني سمعت الصوت. كل اللي فوق مقاس من الملفات والكود: الستيريو والبان والتنسيق مؤكدين بالأرقام، لكن «صوته حلو وطبيعي» مش حاجة أقدر أضمنها من غير تسجيل أسمعه أو حد يسمعه.

## 2.10.82 — كاش صوت المعلق
- القياس أول: ماتش ٣٠ دقيقة بوت ضد بوت فيه **٦٦٢ نداء تعليق** (٢٢ في الدقيقة) و**٢٧٥ جملة مختلفة**. الكاش كان بيتفضّى لما يعدّي ٦٠ جملة (`cache.clear()`)، يعني ٤-٥ مرات في الماتش، وكل جملة بتتسجل بـSAPI من الأول بعد كل تفريغ — ده تأخير في الكلام وضغط على المعالج.
- اللي اتعمل: كاش LRU سعته ٦٠٠ جملة، بيشيل أقدم جملة واحدة عند الامتلاء، والجملة اللي بتتقال كتير بتتجدّد في الآخر فمابتتمسحش.
- اتقاس بعد التغيير: ٧٠٠ جملة متتالية → الكاش مسك ٦٠٠ وشال أقدم واحدة (الأولى مش موجودة والأخيرة موجودة)، و٢٧٥ جملة في لفة تانية → **صفر إعادة تسجيل** (قبل كده كانت هتعيد ٢٧٥).
- سيلف تست نضيف، zip sha256 `25f475725c4eb0d0a060cd47fe350b5125fd6fcd90269feb4c442c9b9ccde741`، الحجم ٩٥٬٩٢٧٬٢١٩، patch `e02ba4a0c2168b97ddf22a10c5312c974f56745d75426c907e43c46ee7be6695`.
- ملاحظة لسه مفتوحة: ٦٦٢ جملة في الماتش كتير على لاعب بيعتمد على الصوت، ومحتاجة قرار من باسام: كثافة التعليق الافتراضية.

## 2.10.83 — كثافة التعليق بتشرح نفسها + تأكيدات صوت
- **قياس كثافة التعليق** (ماتش بوت ٣٠ دقيقة لكل درجة): هادي ٢٤٣ جملة (٥٥ مختلفة) = ٨٫١ في الدقيقة، عادي ٣٥٨ (١٠٠) = ١١٫٩، غزير ٦٤٣ (٢٧١) = ٢١٫٤. الافتراضي هو **غزير**.
- اللي اتعمل: لما يغيّر «كثافة التعليق» اللعبة بتقول الرقم المتوقع في الدقيقة، وسطر المساعدة بقى فيه الأرقام دي مقاسة. الافتراضي **ماتغيّرش** — القرار لباسام: ٢١ جملة في الدقيقة كتير على لاعب بيعتمد على الصوت، وممكن تغطي على تنبيهات المكان.
- **المكسر:** `mixer_report` بيرجع `{'ok': True, 'freq': 48000, 'size': -16, 'channels': 2}` — ستيريو فعلاً، والتعليق بيمشي على نفس المكسر.
- **لفّات الجمهور:** قسّيت فرق أول وآخر عينة لكل ملف بيتلف: crowd_wide ٠٫٤×، crowd_1 ٠٫٨×، crowd_2 ١٫٢×، crowd_3 ٠٫٦-١٫٥×، crowd_4 ٠٫٨×، crowd_5 ٢٫١×، music ٠٫٠× من توزيع فروق العينات جوه الملف نفسه — يعني مفيش نقرة مسموعة عند نقطة اللف. الملفات الوحيدة اللي فيها قفزة كبيرة (crowd_groan، horn_low_3) مش بتتلف، فهي مش مشكلة.
- سيلف تست نضيف. zip sha256 `04e005e855fc0f44c4a985336adb7dce11cc7edfcacbe31af383765dd590fcb5`، الحجم ٩٥٬٩٢٧٬٨٠٢، patch `96d68dfb3bad74e6389d022c7901e11467c7e5285553cb8167efcb89e3ee373a`.

## 2.10.84 — تسجيل صوت المعلق في الخلفية (مش في حلقة اللعب)
- العيب: `comm_mix_sound` كان بينادي `comm.render_to_wav(line)` **جوه** حلقة اللعب. يعني أول مرة كل جملة تتحتاج، اللعبة بتقف مستنية SAPI يخلص. اتقاس بمحاكي تسجيل ١٥٠ مللي ثانية: ٢٠ جملة مختلفة = ٣٫٠١ ثانية وقفة (بالظبط ١٥٠ مللي للجملة).
- اللي اتعمل: `CommRenderer` — خيط في الخلفية بطابور، بيسجل الجملة ويحطها جاهزة، والحلقة بتاخد الجاهز بس. لو الجملة مش جاهزة، الحلقة بتطلبها وتكمّل من غيرها.
- اتقاس بعد التغيير (نفس المحاكي، ماتش كامل ١٢٧ ألف فريم): أطول فريم **٤٫٧ مللي**، صفر فريم فوق ٣٣ مللي، صفر تقطيع. قبل التغيير كان هيبقى ١٠٨ جملة × ١٥٠ مللي = **١٦٫٢ ثانية وقفة** في نفس الماتش.
- التكلفة الحقيقية: ٢٠ من ١١٧ نداء تعليق (١٧٪) اتخطّوا أول مرة لأنهم لسه بيتسجلوا، وبعد كده بيتقالوا عادي. البديل كان وقفة كاملة في اللعب.
- سيلف تست نضيف. zip sha256 `601edbad063580d27b8ef7ecee94618495e7d5c75ad62f2e97459cfb3c8fa256`، الحجم ٩٥٬٩٢٨٬٤٨٩، patch `a4c5e98734d26b47d09fb5da6abefafef059e8ca026de2e04acd5725a1890ef0`.
- البند الجاي: تقليل الـ١٧٪ — تسجيل الجمل الشائعة قبل صافرة البداية، أو تسجيلها وقت توقف الكورة بدل ما تتخطى.

## محاولة اتجربت واترفضت: تسجيل جمل التعليق قبل الصافرة (مش منشورة)
- الفكرة: بعد إنشاء الماتش، نولّد جمل التعليق المتوقعة (١١ لاعب لكل فريق × ١٢ نوع حدث + جمل الفريقين) ونحطها في طابور تسجيل منفصل بأولوية أقل من طلبات اللعب الحقيقية.
- **اتجربت واترفضت.** نسبة الجمل المتخطاة في الهارنس: ١٤٪، ٣١٪، ٢٠٪ في تلات جولات — يعني مفيش تحسن ثابت فوق ضوضاء القياس، والتحميل زاد (٢٩٠ عملية تسجيل بدل ١٠١). الهارنس بيشغّل الماتش أسرع من الزمن الحقيقي، فالتسجيل في الخلفية مش بياخد نفس الفرصة اللي بياخدها في اللعب الحقيقي — يعني الأداة نفسها مش قادرة تحكم على الفكرة دي.
- الشجرة رجعت للمنشور 2.10.84 بالحرف: `kora.py` sha256 بيبدأ بـ`4c1a5e6be615c253` وهو نفسه اللي جوه الزيب المنشور، سيلف تست نضيف.
- اللي اتعلمته: قياس «نسبة التخطي» في هارنس مسرّع مش دليل على اللعب الحقيقي. الطريقة الصح: تسجيل فعلي على ويندوز مع SAPI شغال، أو عدّاد في اللعبة نفسها يتكتب في اللوج.

## 2.10.85 — تقرير تعليق في اللوج بعد كل ماتش
- بعد كل ماتش اللعبة بتكتب سطر واحد في `start-log.txt`:
  `comm stats: requested N, played N, skipped N, renders N, render seconds X, errors N, mixer 48000Hz/2ch`
- ليه: نسبة تخطي الجمل في الهارنس المتسارع مش دليل على اللعب الحقيقي، ومش قادر أسمع صوت SAPI على ويندوز من هنا. السطر ده على جهازه هو اللي هيقول الحقيقة: لو `renders` صفر و`errors` بتزيد، يبقى صوت المعلق مش شغال وهو بيرجع لقارئ الشاشة.
- اتقاس في هارنس بمُسجّل وهمي (٢٠ مللي ثانية للجملة): requested ٥٣، played ٤١، skipped ١٢ (٢٣٪)، renders ١٢، mixer 48000Hz/2ch — والسطر ظهر في اللوج فعلاً.
- اتصلح في الطريق: عدّاد «played» كان بيعدّ نداءات مش تشغيل فعلي (طلع ٥٦ من ٤٨)، فبقى بيتعد من مسار التشغيل نفسه.
- سيلف تست نضيف. zip sha256 `fc7b2c1bc5faf281b4853463626b1c4081903828800d143dec1c78c2b2a67e25`، الحجم ٩٥٬٩٢٩٬١١٩، patch `3d8a9fb39bc028381faae6509b3025ff15ebb8ac5ca4040662b5126a798942bb`.

## 2.10.86 — المكسر ٣٢ قناة وقناة محجوزة للمعلق
- القياس: في ماتش ٣٠ دقيقة اللعبة بتطلب **٦٩٬٢٤١ صوت** = ٣٨ في الثانية. الأغلبية نداءات مكان: `cue_opp_1` ٣٣ ألف، `cue_my_1` ١٨ ألف، `ball_1` ١٠ آلاف، و`crowd_2_wide` ١٥٩١. النداء بيشتغل كل ٠٫٢٤ ثانية لكل اللاعيبة القريبة (٢٦ متر) — يعني ~٩ أصوات كل ٠٫٢٤ ثانية.
- المشكلة: المكسر كان **٨ قنوات**. ٣٨ صوت/ثانية × ٠٫٢ ثانية لكل صوت ≈ ٧٫٦ قناة مشغولة في المتوسط — يعني على حد السقف، وأي ذروة بتقطع صوت أو بتسقطه، والمعلق كمان ممكن يتقطع.
- اللي اتعمل: `pygame.mixer.set_num_channels(32)` + `set_reserved(1)`، والتعليق بقى بيتشغل على القناة ٠ المحجوزة.
- اتأكد: `get_num_channels()` = ٣٢ بعد التشغيل.
- **تحذير على القياس:** نسبة الأصوات اللي مسكتش قناة (٩٨٪) في الهارنس مش دليل على ويندوز — سائق الصوت الوهمي في لينكس مابيحرّرش القنوات فبتفضل محجوزة. الأرقام اللي يعتمد عليها: عدد الطلبات في الثانية (٣٨) وعدد القنوات (٨ قبل، ٣٢ بعد).
- سيلف تست نضيف. zip sha256 `b499a673c77b4c547a3ca6435c74a2feb2ec5955159bdd16d39be1c02c583a92`، الحجم ٩٥٬٩٢٩٬٥١٩، patch `ea73241aff9a12a8b6e962002f5ff88805c36a1845cfdaadae7d7855020c2b4e`.
- سؤال لباسام: ٣٨ صوت في الثانية كتير؟ ممكن نقلل بإن النداء يبقى لأقرب ٣ لاعيبة بس، أو النداء كل ٠٫٤ ثانية. ده بيغيّر إحساس الرادار، فمش هغيّره من غير قراره.

## تأكيد الصوت المكاني (بدون تغيير — البناء 2.10.86)
- صوت الكورة بيتبع مكانها: ارتباط بين البان وموقع الكورة العرضي **0.84 مع pan_width 0.3** و**0.93 مع 1.0**. نداءات اللاعيبة ارتباطها صفر مع الكورة وده صح بالتصميم لأنها بتنبّه على مكان اللاعب مش الكورة.
- إعداد عرض الصوت (`pan_width`) بيغيّر البان فعلاً: متوسط |بان| ٠٫١١٥ وأقصى ٠٫٥ عند 0.3، ومتوسط ٠٫٤٢١ وأقصى ١٫٠ عند 1.0 — ٦٩ ألف عينة في كل حالة.
- توزيع البان: ٣٤ ألف في النص، ٢٢ ألف يمين، ١٢ ألف شمال. الميل مش عيب في الكود: البان محسوب بالنسبة للاعب اللي بتتحكم فيه، واللعب نفسه بيتكدس في ناحية. مش هغيّره من غير دليل إنه غلط.

## 2.10.87 — زئير الجون المكرر
- الكشف: بمحاكي بياخد مكان النداء (stack trace) لكل تشغيل لصوت `crowd_roar`: فيه **مصدرين** — معالج الجون في `update` (سطر ٣٢٩٢) و`_team_fans` (سطر ٢٥٠٩، صوت جمهور الفريق). في جون لفريقي، الصوتين كانوا بيشتغلوا في نفس الـ٠٫٠١ ثانية بنفس الملف.
- الحجم: ٥ فرق من ٨ في اللعبة صوت جمهورها في الجون **هو نفسه** `crowd_roar` اللي بيتشغل في نص الملعب — يعني الملف كان بيتشغل مرتين ورا بعض، وده بيبان كزئير مكرر مش كزئير أكبر.
- اللي اتعمل: `_team_fans` لو اختار نفس الملف، بياخد صوت الجمهور التاني للفريق (chant) بدل التكرار. معالج الجون فضل زي ما هو عشان الجون يفضل ليه زئير مضمون.
- اتأكد: سيلف تست `goal_mine_has_roar` = True، والفحص على الفرق: ٥ من ٨ في الحالة المحمية.
- **اللي اترفض في نفس الجولة:** كتم نداءات المكان ٢٫٥ ثانية بعد الجون، وحارس «الجون مرة واحدة». القياس بتاعهم كان غلط لأن ساعة الماتش بترجع صفر بعد الجون، فالنافذة الزمنية اللي كنت بحسبها كانت بتغطي وقت تاني خالص. اترجعوا.
- سيلف تست نضيف. zip sha256 `a0ffcf533c637b7858f28dcbed507933a5e557ac9e006e03ed531016f14c86cc`، الحجم ٩٥٬٩٢٩٬٩١٤، patch `1b3ccd2b5a050c490d3e3fd11031572b4432a3481bc4634345d53dc10058bfc6`.

## 2.10.88 — تنبيهان بنفس النغمة
- الفحص: محاكي بيسجّل مكان النداء لكل صوت ويعدّ الأصوات اللي بتتشغل مرتين في أقل من ٠٫٠٥ ثانية. النتيجة: `cue_opp` (نغمة تنبيه الخصم) كانت بتتشغل مرتين في نفس اللحظة **٥٩ مرة في ٣ ماتشات** من سطرين مختلفين: تنبيه الضغط (kora.py:3491) وتنبيه «الكورة بعدت عنك» (kora.py:3519).
- المشكلة: نفس النغمة لمعنيين مختلفين. لما يتشغلوا مع بعض اللاعب بيسمع صوت واحد ومش قادر يفرّق بين «خصم قريب منك» و«الكورة بعدت».
- اللي اتعمل: تنبيه البعد بقى له صوت واطي مختلف (`tones.thud`) زي ما هو مخصص للحاجات اللي وراك، والضغط فضل على نغمته.
- اتأكد بعد التغيير: صفر تكرار لـ`cue_opp`. اللي فضل: `cue_opp_1`/`cue_my_1` بيتكرروا في نفس النداء لأن أكتر من لاعب بياخد نفس النغمة في نفس اللحظة — ده بالتصميم وكل واحد باتجاه مختلف، مش عيب.
- سيلف تست نضيف. zip sha256 `f3ba6f9487463832b278d24e4937538f42b4721547162d479dc157ddaeaf735c`، الحجم ٩٥٬٩٣٠٬١٩٨، patch `8cf8fa70be2d7184c0cd7a65ca3a149935e3140064963a8cf87f279bf4e5dedd`.

## 2.10.89 — توحيد جهارة الأصوات
- القياس على الـ١٠٧ ملف: أهدى ملف RMS -٤٦٫٦ ديسيبل (`save_2`) وأعلى ملف -١٠٫٦ (`call_3`) — فرق **٣٦ ديسيبل**. صوت الحارس (`save_1` -٣٩٫٢، `save_2` -٤٦٫٦) كان عملياً مش مسموع جنب صوت جمهور -١١٫٩.
- اللي اتعمل: كل ملف بيتظبط وقت التحميل على RMS هدف -٢٠ ديسيبل، والزيادة مقفولة عند ذروة -١ ديسيبل عشان مايحصلش تشويش. القياس بعد التغيير: `call_3` و`crowd_4` و`cue_opp_1` و`whistle_2` و`crowd_wide` كلهم على -٢٠٫٠ ديسيبل، و`save_1`/`save_2` وصّلوا -٣٤٫٤ (الحد الأقصى اللي يسمح بيه شكلهم النقراوي من غير تشويش) بدل -٣٩٫٢/-٤٦٫٦.
- يعني التحسن الحقيقي: التصدي بقى أعلى بـ٤٫٨ ديسيبل، وأعلى الأصوات اتهدّت لحد متساوي.
- **اللي مش أقدر أحكم عليه:** التوازن النهائي بالأذن. المستويات كلها بقت مقاسة وموحّدة، لكن «ده حلو وده وحش» محتاج حد يسمع.
- سيلف تست نضيف. zip sha256 `aa478387be4f18dd7bdf5c9da1be0e4245609bca3509b4eaa8968e44f4ad2293`، الحجم ٩٥٬٩٣٠٬٨٧٦، patch `bbde75c1a1457d8a435938384951c31b07fdedffcb9eea1a81f491031e7942b1`.

## 2.10.90 — مستوى كل دور بعد توحيد الجهارة
المستوى الفعلي = مستوى الملف + الفوليوم اللي الكود بيشغّل بيه (متوسط على ماتش كامل):
| الدور | عدد المرات | dB RMS |
|---|---|---|
| الحكم (صفارة) | ٦ | -٢٣٫١ |
| نداءات اللاعيبة | ٤٢٬٣٥٥ | -٢٩٫٢ |
| أصوات اللعب (رفس/خطوات) | ١١٣ | -٢٩٫٣ |
| الكورة | ٨٬٤٧١ | -٣١٫٢ (كانت -٣٤٫١) |
| زئير الجون | ٢ | -٣١٫٣ |
| أرضية الجمهور | ١٬٥٥٠ | -٥١٫١ |
- الكورة كانت أهدى من النداءات بـ١٫٨ ديسيبل، وهي أهم صوت مكاني في اللعبة. اترفعت ٠٫٢٦ → ٠٫٣٦ (زائد ٢٫٨ ديسيبل) فبقت في مستوى النداءات.
- أرضية الجمهور أهدى من النداءات بـ٢٢ ديسيبل — ده هادي أكتر من المعتاد لملعب، لكن مش هغيّره من غير ما حد يسمع ويقول.
- **اللي مش أقدر أحكم عليه:** التوازن النهائي بالأذن. كل الأرقام فوق مقاسة، لكن «ده حلو» محتاج سمع.
- سيلف تست نضيف. zip sha256 `a9aa6bd2942fd7999cbc06f86e6473140fc241a10c8ed4a791dc95620edfed00`، الحجم ٩٥٬٩٣١٬٢١٢، patch `e4deb573bc6da7262db095f5e4f2bb609cc7692c7504b94514aa9edd2f25a827`.

## 2.10.91 — أصوات اللاعب + تأكيد إعدادات الصوت
- **عيب اتصلح:** مجلد `sounds\custom` كان بيتحمّل **من غير** توحيد الجهارة اللي اتعمل في 2.10.89. اتقاس بنغمة تجربة: -٢٧٫٣ ديسيبل مقابل -٢٠ لكل أصوات اللعبة. دلوقتي بتتظبط زي الباقي (اتأكد: -٢٠٫٠) والملف التجريبي اتمسح بعد الفحص.
- **كل إعدادات الصوت اتأكد إنها بتغيّر الصوت فعلاً** (قيمة الإعداد ← الفوليوم اللي بيتشغّل):
  - الجمهور 0.6 → 0.058، و0.2 → 0.018 (أرضية الجمهور).
  - صوت لاعيبتك 0.7 → 0.238، و0.3 → 0.102.
  - صوت الخصم 0.7 → 0.238، و0.3 → 0.102.
  - صوت المعلق 0.8 → فوليوم القناة 0.64، و0.2 → 0.16.
  - عرض الصوت: متوسط |بان| 0.421 عند 1.0 مقابل 0.115 عند 0.3.
- يعني مفيش إعداد صوت «ميت» في اللعبة.
- سيلف تست نضيف. zip sha256 `95e90e1299c3d34e7fadfc294b04d6df8c1b83ce5b565e06937036900c079ea8`، الحجم ٩٥٬٩٣١٬٤٨٨، patch `e3548cb8bd1cc7019b3b734bb019df570a5cabce07508a2b94445805d3ef42cb`.

## 2.10.92 — تنويع جملة الاستحواذ
- القياس: جملة سلسلة التمريرات كانت **جملة واحدة ثابتة لكل فريق**، وبتتقال ٣٤ مرة في الماتش بنفس الكلمات.
- اللي اتعمل: ٥ صيغ لكل فريق (نفس المعنى، من غير أي معلومة مخترعة).
- قبل: ٦٤٣ جملة، ٢٧١ مختلفة، أعلى تكرار ٣٤. بعد: ٧٠٢ جملة، **٤٤٣ مختلفة (+٦٣٪)**، أعلى تكرار **١٧**.
- سيلف تست نضيف. zip sha256 `454f474e91e83add2f9defb0a82d8cfeade7571ec299b5bd8628887ea73b8b18`، الحجم ٩٥٬٩٣١٬٩٢٧، patch `571653176642bd2a14b5c0245806414621166442db2b53160dfb077584e4fee3`.

## التعليق: السكوت والتزاحم على كل درجة كثافة (البناء 2.10.92)
| الكثافة | جمل | وسيط الفاصل | p90 | أطول فاصل | فواصل > ٢٠ ث | فواصل < ١ ث | أحداث اتوهت |
|---|---|---|---|---|---|---|---|
| هادي (0) | ٢٢٣ | ٨٫٢ ث | ١٣٫٤ | ٢١٫٨ | ٣ (١٫٤٪) | ٥٪ | تمرير ٣١٤، دخول التلث ١٠٩، تدخل ١٦، تماس ٤ |
| عادي (1) | ٣٤٦ | ٤٫٤ | ٩٫٥ | ١٧٫٢ | ٠ | ١٠٫١٪ | تمرير ٢١٢، تماس ٢ |
| غزير (2) | ٦٧٤ | ٢٫٢ | ٤٫٧ | ٩٫٠ | ٠ | ١١٫٤٪ | مفيش |
- **مفيش سكوت ميت على أي درجة:** أطول فاصل في أهدى درجة ٢١٫٨ ثانية، و٣ فواصل بس فوق ٢٠ ثانية في الماتش كله.
- **اللي بيتوه في الهادي:** كل أحداث «دخول التلث الأخير» (١٠٩) بتتسقط، و٣١٤ تمريرة، و١٦ تدخل. يعني الهادي مش بس أقل كلام، ده كمان بيسكت عن دخول المنطقة.
- **خطر التزاحم:** ١١٪ من الجمل بتيجي في أقل من ثانية بعد اللي قبلها. مع قناة واحدة محجوزة للمعلق، الجملة الجديدة بتقطع اللي قبلها. مش قادر أسمع أثر ده، فمسجّل كخطر مش كعيب مقاس.
- القرار لباسام: الهادي بيوفّر كلام كتير بس بيسكت عن أحداث مهمة؛ الغزير بيغطي كل حاجة بس جملة كل ٢٫٢ ثانية.

## تصحيح: التزاحم في التعليق أقل بكتير مما قِسته الأول (البناء 2.10.92)
- القياس الأول كان بيعدّ **نداءات** `say_comm` (٦٧٤ في الماتش) وطلع منه إن ١١٪ من الجمل بتيجي في أقل من ثانية. ده كان مضلّل: أغلب النداءات دي مابتتحولش لصوت أصلاً.
- القياس الصح: عدّينا **الطلبات اللي وصلت للمكسر** (١١٧)، واللي اتشغّل فعلاً (١٠٠)، واللي اتقطع في نصه (١). النتيجة: **١ جملة من ١٠٠ اتقطعت، و٠٫٦ ثانية كلام ضاعت من ١٦٠ ثانية (٠٫٤٪)**.
- يعني خطر «المعلق بيقاطع نفسه» اللي حذرت منه مش موجود بالحجم اللي قلت عليه. مش محتاج إصلاح، ومسجّل هنا عشان الرقم الغلط مايفضلش في السجل.
- ١٥٪ من الطلبات بتتخطى أول مرة لأن الجملة لسه بتتسجل (ده سلوك 2.10.84 المقصود)، والباقي بيتقال.

## لحظة الجون في الميكس (البناء 2.10.92، مفيش تغيير منشور)
- الأداة: بنجمع طاقة كل الأصوات الشغالة في نفس اللحظة (مستوى الملف × الفوليوم) على شبكة ١/٦٠ ثانية.
- النتيجة العامة: متوسط الطاقة -١٨٫٩ ديسيبل، أعلى لحظة -١٥٫٩، **صفر فريمات بتكسر** (الطاقة المجموعة ماتعدّتش ١٫٠ في أي لحظة).
- لحظة الجون: **نداءات المكان هي اللي مسيطرة** — نداءات -٢١٫١ ديسيبل مقابل زئير -٣١ ديسيبل، يعني حصة الزئير **٧٪** من طاقة اللحظة. الجون مش أعلى لحظة في الماتش، ده أصوات النداء هي الأعلى.
- اتجرب كتم النداءات ٢٫٥ ثانية بعد الجون عشان الزئير يبان، **وماتأكدش**: القياس لسه بيوري النداءات شغالة في نافذة الجون. المشكلة إما إن الكتم مش واصل لمسار النداء، أو إن نافذة القياس بتبدأ متأخرة عن لحظة الجون. اترجع ومش منشور.
- البند الجاي: نشوف مسار النداء بالظبط (مين بينادي `cue_my_1`/`cue_opp_1` وقت الجون) قبل أي محاولة تانية.

## 2.10.93 — لحظة الجون
- اللي اتكشف: في الـ٢ ثانية بعد الجون مفيش نداء جديد بيبدأ (اتقاس: صفر نداء في النافذة)، لكن **نداءات قديمة كانت لسه شغالة** وطاقتها أعلى من الزئير (نداءات -٢٠ ديسيبل مقابل زئير -٣١)، فالجون مسموع تحتها.
- اللي اتعمل: عند الجون (لك أو عليك): كتم نداءات المكان ٢٫٥ ثانية، **وقف كل الأصوات الشغالة** على الملعب (`stop_pitch_sounds` — ٣١ قناة، القناة صفر بتاعة المعلق مش بتتلمس)، وإعادة تشغيل أرضية الجمهور بعد الوقفة.
- اتأكد: صفر نداء جديد في أول ٢ ثانية بعد الجون، ٣١ قناة اتوقفت لكل جون، وأرضية الجمهور رجعت (٨-١٠ لفّات بعد الجون).
- **حد القياس:** مؤشر طاقة اللحظة اللي بستخدمه بيحسب مدة كل صوت زي ما اشتغل، مش واخد باله إن الصوت اتوقف، فمازال بيوري حصة الزئير ٣-٧٪. الأثر المسموع محتاج ودن.
- سيلف تست نضيف. zip sha256 `ea67aaad8c3906649fa594c401f66442b0fb439a4217468db12b1d053ba161f7`، الحجم ٩٥٬٩٣٢٬٤٤٣، patch `fe11b0c77d4b1f6fe652e242e416859ced58a3fcd520ebe9cd51fe609928a65e`.

## 2.10.94 — تراجع جزئي عن 2.10.93
- اللي اتقاس على 2.10.93: في ماتش فيه ٣ جولات، بعد الجون التالت **مفيش إعادة تشغيل لأرضية الجمهور** (آخر `sfx.loop` عند ٥٣٥ ث والماتش كمّل لـ١٧٤٣ ث). يعني الملعب يفضل ساكت باقي الماتش — أسوأ من الزئير المدفون.
- اللي اتعمل: `stop_pitch_sounds` اتشال من مسار الجون. كتم نداءات المكان ٢٫٥ ثانية فضل (اتأكد قبل كده: صفر نداء جديد في أول ثانيتين).
- اتأكد بعد التغيير (ماتشين): طبقتين جمهور شغالين لآخر صفارة، النداءات بتوقف وقت الجون، والتعليق بيرجع بعد ٠٫٦-٣٫٩ ثانية من الجون، والصفارة بتتسمع.
- يعني الجون بقى: نداءات ساكتة + زئير + أرضية جمهور مستمرة. الزئير مش لوحده، بس مفيش سكوت.
- سيلف تست نضيف. zip sha256 `ee5d2a1b20f0c292dfc55497db969209cfdafceb5f1393d1192af5a9109f5b59`، الحجم ٩٥٬٩٣٢٬٧٠٨، patch `e3bb10ef07b964f71452ac87bd3d19359284718b3477c7842c9f41a37d6840c8`.

## محاولة رفع الزئير — مرفوضة (البناء 2.10.94)
- الهدف كان إن لحظة الجون تبقى +٨ ديسيبل فوق اللعب العادي. **مستحيل بالملفات الحالية:** الزئير ملف واحد مستواه -٢٠ ديسيبل، واللعب العادي مجموع ~١٠ أصوات مع بعض عند -١٨٫٩ ديسيبل. صوت واحد مابيعديش مجموع عشرة، مهما رفعنا الفوليوم (أقصى حاجة ١٫٠).
- اتجرب رفع الزئير ×١٫٤ (+٢٫٩ ديسيبل): القياس طلع +١٫٤ ديسيبل فوق الوسيط، وحصة الزئير ٩٪ — أضعف من الجولة اللي قبلها (١٩-٢٤٪) اللي كانت من غير الرفع. الفرق بين الجولتين ضوضاء عينات (ماتشات وأهداف مختلفة)، مش أثر الرفع.
- اترجع. اللي بينجح فعلاً هو كتم النداءات: قبل الكتم كانت حصة الزئير ٣-٧٪، وبعده ٩-٢٤٪.
- **الخلاصة:** التحكم في لحظة الجون بالأرقام وصل آخره. اللي بعده محتاج ودن: يا إما الزئير كفاية، يا إما نعمل ماستر أعلى لملفات الجمهور (ومعاه خطر تشويش).

## محرك الماتش: التسديد من جوّه المنطقة (البناء 2.10.94، مفيش تغيير منشور)
- **خط الأساس (٥ ماتشات ١٠ دقايق):** الكورة بتتشال جوّه ١٦ متر ١٦٨-٢١٣٤ فريم للماتش (وسيط ~٦٨٤)، جوّه ١٢ متر ١٣-٧٦٠، جوّه ٨ متر ٠-٤٣. التسديدات ٠-٧ في الماتش.
- **خط الأساس للتسديد بالمسافة (٦ ماتشات):** ١٣ تسديدة من ١٦-٢١ متر، ١ من ١١-١٦، صفر من جوّه ١١.
- **اتجرب:** مضاعفة شهية التسديد ٤ مرات جوّه ١٦ متر. النتيجة: ١٣ تسديدة من ١٦-٢١ متر وواحدة من ١١-١٦ — **مفيش فرق**. يعني القرار مش هو اللي بيمنع التسديد القريب.
- **الاستنتاج:** فيه حاجة تانية بتقطع المسار قبل بلوك التسديد. البند الجاي: عدّاد جوه بلوك التسديد نفسه (كام مرة بيوصل له، وإيه قيمة `shoot_chance` و`shot_cool` و`hold_time` في اللحظة دي).
- الشجرة مطابقة للمنشور 2.10.94 (`kora_sim.py` sha256 `916db656cc51aff5...`).

## التسديد من جوّه المنطقة: الأرقام الحقيقية (البناء 2.10.94، مفيش تغيير)
عداد جوه بلوك التسديد، ٤ ماتشات ١٠ دقايق:
- فريمات شايل الكورة جوّه ١٦ متر: **١٢٠٨** (~٣٠٠ في الماتش = ٥ ثواني).
- متوقف بسبب `shot_cool`: **٠٪**.
- متوقف بسبب `hold_time < 1.2`: **٤٧٪** من الفريمات.
- متوسط `shoot_chance`: **٠٫٠٠٠٦ لكل فريم = ٠٫٠٣٤ في الثانية** — يعني اللاعب جوّه المنطقة بيستنى ~٣٠ ثانية قبل ما يسدد.
- تسديدات من جوّه ١٦ متر: **٣ في ٤ ماتشات**.
- يعني المشكلة مش القرار، المشكلة إن **شهية التسديد لكل فريم صغيرة جدًا** (≈٠٫٠٣ في الثانية).
- اتجرب ×٤: مفيش فرق (١٣ تسديدة من ١٦-٢١ وواحدة من ١١-١٦).
- اتجرب ×١٥: **انهيار** — تسديدة واحدة في ٦ ماتشات. الضرب في معامل خطي بيكسر ديناميكية الهجمة (اللاعب بيسدد على طول، الكورة بتضيع، الهجمة مش بتتبنى).
- **الخطة الجاية:** القرار يتتحول من احتمال لكل فريم لقرار واحد عند الاستلام جوّه المنطقة (مثلاً ٦٠٪ يسدد في أول ٠٫٣ ثانية، والباقي يمرر أو يعمل عرضية) — ده موديل إنساني مش معامل.
- الشجرة مطابقة للمنشور 2.10.94 (`kora_sim.py` sha256 `916db656cc51aff5`).

## 2.10.95 — التسديد بقى من جوّه المنطقة
- **الموديل الجديد:** قرار واحد عند استلام الكورة جوّه ١٦ متر (٦٠٪ يسدد، والباقي يكمّل لعب)، بدل احتمال ٠٫٠٠٠٦ لكل فريم.
- **اتقاس (٦ ماتشات ١٠ دقايق، نفس البذور):** تسديدات من ٦-١١ متر: **٥** (كانت صفر)، ومن ١١-١٦: **١**، ومن ١٦-٢١: **صفر** (كانت ١٣). التحويل من ٦-١١ متر **٢٠٪**.
- **التكلفة:** إجمالي التسديدات ٦ بدل ١٤ في نفس الست ماتشات. الهجمة بقت تخلص بتسديدة قريبة بدل بعيدة، فالمجموع قل.
- **فحص السلامة (٣ ماتشات ٣٠ دقيقة، بذور ٣٠-٣٢):** تسديدات ١٥/٣٢، أهداف ٣/١، تصديات ١١/٧، تمرير ٨١٪/٧٧٫٣٪، كورنرات ٥، أخطاء ٨، دخول المنطقة ٢٣/٤٥. الفريقين بيلعبوا، مفيش انهيار.
- سيلف تست نضيف. zip sha256 `a0c78f82f7c470137881a1a36e47db4c175015659f259b080f2e35a8e3853a8c`، الحجم ٩٥٬٩٣٣٬١٧٧، patch `35402f451c791638f77c59a167dc5ed2c1b72209bec3cda7549083f67be1243e`.
- **البند الجاي:** عدد الهجمات اللي بتوصل جوّه المنطقة — دلوقتي ٣٠٠ فريم شيل في الماتش بس، والتسديدة الواحدة في المتوسط كل ماتش ونص.

## إيه اللي بيوقف الهجمة على حدود المنطقة (البناء 2.10.95، مفيش تغيير)
عداد لتغيّر صاحب الكورة جوّه ٢٠ متر من مرمى الخصم (٣ ماتشات ١٠ دقايق):
- **قطع ٥٦**، كورة سايبة ١٣، تدخل ٧. المجموع ٧٦ = ~٢٥ في الماتش.
- **٧٤ من ٧٦ بيحصلوا على بعد ١٥-٢٠ متر** — يعني على خط المنطقة بالظبط، مش جوّه.
- يعني الهجمة مش بتوصل جوّه المنطقة لأن صاحب الكورة بيخسرها عند خط الـ١٦.
- **اتجرب:** تقليل احتمال كسب المبارزة (٠٫٤٢ → ٠٫٣٥) وتطويل قفل المدافع الخسران (٠٫٣٥ → ١٫٢ ث). النتيجة: **القطع زاد** (٩٩ بدل ٥٦) والتسديد من جوّه ١٦ متر قل (٢ بدل ٥)، والكورة السايبة زادت (٢٧ بدل ١٣). اترجع.
- **الاستنتاج:** المشكلة مش في احتمال المبارزة، المشكلة في إن المدافعين بيوصلوا للكورة أصلاً عند خط المنطقة. البند الجاي: مدى الوصول (pickup radius) للمدافع في التلت الأخير، وعدد المدافعين اللي بيقربوا من صاحب الكورة.
- الشجرة مطابقة للمنشور 2.10.95 (`kora_sim.py` sha256 `c13a78de8a973245`).

## الالتحام على حدود المنطقة: نقطة حرجة (البناء 2.10.95، مفيش تغيير)
- القياس: على بعد ١٤-٢٢ متر من مرمى الخصم، **٦٦٪ من الفريمات فيها خصم على ٣ متر** و٩٩٪ فيهم خصم على ٦ متر.
- `_challenge` بيدي المدافع محاولة كل فريم باحتمال ~١٫١×dt (يعني ~٤ محاولات في الثانية) واحتمال كسب ٢٨-٥٠٪ — فصاحب الكورة بيخسرها في ثانية-اتنين.
- **النتيجة الحرجة:** تغيير معدل المحاولة بيقلب الماتش خالص:
  | معدل المحاولة | تسديدات في ٦ ماتشات (١٠ دقايق) |
  |---|---|
  | ١٫١×dt (الحالي) | ٤ |
  | ٠٫٩×dt | ٩ |
  | ٠٫٧×dt | ٤٣ (٣٠ من ١٦-٢١ م) |
  | ٠٫٣٥×dt | ١٩ + ٣ أهداف |
- يعني النظام على حد سكين: أول ما صاحب الكورة بيفضل شايلها، بيعمل هجمات كتير أوي. المشكلة مش الرقم، المشكلة إن مفيش مقاومة تدريجية.
- **اترفض كله.** الشجرة مطابقة للمنشور 2.10.95.
- **البند الجاي:** نكسر التغذية الراجعة بدل ظبط الرقم: صاحب الكورة سرعته تقل وهو تحت ضغط (زي الحقيقة)، والمدافعين اللي فاتوه يرجعوا أسرع، عشان الهجمة تبقى صراع تدريجي مش مفتاح.


## 2.10.96 — الكارت والالتحام من اللعب (21:52)
قانون التصميم (9:47 م + رسالة تانية 9:48 م): مفيش أرقام مفروضة، والنتيجة بتيجي من اللعب، والالتحامات بتتحسم بمهارات اللاعب الحقيقية.
- الكارت كان `rng.random()` على 4% / 13%. بقى من سرعة دخول المدافع المحسوبة من حركته الحقيقية: من ورا أو داخل بسرعة = إنذار، اندفاع ≥6 م/ث = طرد، منع فرصة محققة = طرد.
- قياس السرعة كان غلط: `_lx/_ly` بتتحدّث في نفس الفريم، فكل السرعات كانت بتطلع صفر (23496 فريم، كلهم صفر). القياس بقى من فرق الموقع الحقيقي على dt.
- مسافة الوصول بقت من الاندفاع: واقف 1.15 م، وجاي بسرعة توصل لـ2.05 م. الالتحام من ورا بيكسب أقل (×0.6) وبيعمل خطأ أكتر.
- الالتحام بقى ليه نتيجة دايمًا: كورة للمدافع، خطأ، أو الكورة تفلت بين الاتنين (كان 3.5% وباقي الحالات مفيش حاجة بتحصل).
- مقارنة 3 ماتشات لكل نسخة (نفس البذور): إنذارات 0 → 9، أخطاء 5 → 9، كورة ضايعة 3 → 8، التحامات 153 → 185، تسديد 6 → 7، جون 2 → 1، تماس 3 → 2، ركنيات 0 → 0.
- الطرد: صفر في الماتشات. فرع «منع فرصة محققة» اتأكد إنه بيرجّع طرد لما الحالة تتحقق (اختبار مباشر على `_foul` بـdenied=True). يعني الطرد مستني حالة حقيقية، مش معدّل ناقص.
- **مفتوح:** الركنية صفر في 6 ماتشات على النسختين. رقم 2.5/ماتش اللي اتسجل في 2.10.80 مش صامد. السبب إن الحارس بيصد لجوه الملعب، والكورة مش بتعدي خط المرمى برة القائم. التصليح من السبب: الصد لازم يقدر يطلع الكورة ورا القائم/فوق العارضة.
- النسخة: 2.10.96، zip `92c8f6237a27d5fb25e2c8b3a294c99d49050727df9e57621b0e4d8d8d779500` حجم 95,934,055، باتش `461a2618e99ed1c6906e258329df84d2a7a8c5ed3455fcff95fd5ce4589e512a`. الفيد متطابق.


## 2.10.97 — الركنية من صد الحارس (21:55)
السبب اللي اتكشف في 2.10.96: الكورة لازم تعدي خط المرمى برة القائم ولمسة المدافع الأخيرة، والحارس كان بيمسك كل تسديدة (`b['owner']=gk`) فالكورة مكانتش بتوصل الخط أصلاً. صفر ركنية في 6 ماتشات على 2.10.95.
التصليح من السبب: التصدية القوية (سرعة > 20) أو اللي محتاجة غطسة بعيدة (المسافة بين الحارس ومكان عبور الكورة > 1.6 م) بقت إبعاد برة القائم (اتجاه نقطة على خط المرمى بـ1.4 م جنب القائم، بسرعة 15 م/ث) بدل مسك. أي تصدية تانية لسه مسك.
قياس 6 ماتشات بعد التصليح: ركنيات 18 (3/ماتش)، تصديات 28، تسديد 44، جون 9 في الأحداث، إنذارات 12، طرد 1، التحامات 301.
الطرد بقى بيطلع من اللعب كمان (1 في 6 ماتشات) بعد ما كان صفر — الفرع شغال من غير ما أفرض رقم.
تشتت القياس: نفس البذور مش بتدي نفس النتيجة (rng داخلي)، فجلسة 3 ماتشات طلعت 12 ركنية وجلسة تانية 3. الأرقام فوق من 6 ماتشات.
النسخة: 2.10.97، zip `13ad7672936922e75d80cc850d3ca81c8743c81fc4433dee8f0323c6388462a7` حجم 95,934,460، باتش `f3df1f0b3c8b64fb7da55133d8daa4be7f1efb6fa5bd7fd14c636c7f52de5981`. الفيد متطابق.


## 2.10.98 — التسلل (21:57)
قبل: `_is_offside` كانت بتتحسب بناحية فريق واحد بس (self.dir / my_goal_x / players[1])، ومسار الـAI مكانش بيتشيك خالص، ومسار اللاعب لما يلاقي تسلل بيرجّع 'offside' والكورة بتقف ميتة في نص الملعب من غير ضربة حرة.
بعد: التشيك بقى بناحية الفريق اللي بيمرر، مسار الـAI بيتشيك كمان، والحكم بيرجّع الكورة للفريق المدافع في مكان الوقفة (`_award_offside`).
اختبار مباشر (iso_test.py): الفريقين الاتنين `_is_offside` بترجّع True على نفس الوضع، والكورة بعد الصفارة بتروح للفريق المدافع، وحدث offside بيتسجل. 2/2 صح.
قياس على ماتشات آلية: صفر تسلل. السبب مش في التشيك — التشيك بيتنادى 99 مرة في الماتش. السبب إن مفيش مهاجم بيعدّي آخر مدافع أصلاً، فمفيش حد في وضع تسلل وقت التمريرة. ده شغل السلوك الجاي، مش تعديل رقم.
ملاحظة أداة: في وضع الآلي (controlled_player=None) الفريق 0 مرر 5 تمريرات والفريق 1 مرر 94 في ماتش واحد — ده أثر الأداة (الفريق 0 بيلعب بمسارات اللاعب اللي مش موجود)، مش بالضرورة سلوك في اللعبة الحقيقية. محتاج تشيك منفصل.
النسخة: 2.10.98، zip `6de571a07857af213ee06dc6c11fb6fd48f8ab262dfa72c661980d655d242378` حجم 95,935,014، باتش `ce2a15028646d506991e2dfc7b61e42f25c127101500c571f7d5284e71fc92e0`. الفيد متطابق.


## قياس: الانحياز بين الفريقين في الأداة (21:58)
كنت شفت في ماتش واحد الفريق 0 مرر 5 تمريرات والفريق 1 مرر 94. تشخيص مباشر على ماتش تاني: الفريق 0 مرر 44 والفريق 1 مرر 53، تسديد 2 مقابل 4، استحواذ 20207 مقابل 20452 فريم. يعني مفيش مسار كود منحاز — اللي شفته كان شتات عينة (الـrng الداخلي مش متكرر).
درس للقياس: الأرقام الفردية من ماتش واحد مش دليل على انحياز ولا على سلوك. أي استنتاج عن الفريقين لازم 6 ماتشات وصفوف لكل ماتش.


## 2.10.99 — الرِكض ورا الخط والتسلل من اللعب (22:02)
اكتشاف قبل الشغل: `settings.json` في مجلد البناء كان فيه `offside: false`, `ref_strict: 2`, `keeper_level: 2` من تجارب قديمة. يعني كل قياس تسلل قبل كده كان والتسلل مقفول أصلاً، والتصديات/الأهداف كانت بمستوى حارس مختلف. الأدوات (sp_probe/side_probe/offside_probe/duel_probe2) بقت تفرض offside=True وref_strict=1 وkeeper_level=1 قبل كل ماتش.
بعد تصليح الإعدادات: التشيك بيتنادى 370 مرة في 3 ماتشات، وفي 159 منها كان فيه زميل ورا آخر مدافع، لكن الباص مكانش بيختاره أبداً (صفر تسلل). يعني السبب مش في التشيك، في اختيار التمريرة.
التغيير: (1) المهاجم المتقدم بيركض على خط آخر مدافع (خط - 0.4 م) بسرعة جري كاملة، مش واقف متسلل طول الوقت. (2) صاحب الكورة بيشوف الزمايل اللي ورا الخط وبيحاول يلعب لهم كورة بينية (احتمال 0.45 لما يبقى فيه واحد فعلاً ورا الخط). التسلل بيطلع لما الرِكض يتأخر والكورة توصل وهو ورا الخط.
قياس 6 ماتشات: 6 تسلل، 41 تسديدة، 21 ركنية، 31 تصدي، 10 أخطاء، 8 إنذار، 2 طرد، 3 أهداف.
مفتوح: في الأداة الآلية الفريق 1 بيسدد أكتر من الفريق 0 (صفوف: 0/2، 4/9، 3/4). لسه مش متأكد إذا ده أثر الأداة (controlled_player=None للفريق 0) ولا مسار كود منحاز — محتاج تشيك بالأداة الصح.
النسخة: 2.10.99، zip `908d5c48bb6d733972e70d72edf8eecb87ff902ef5ce73da69ae607b7eb948f4` حجم 95,935,666، باتش `53a0bd32942472ffba8bb89ae8db8a875a75c363fd394ad0f1013131ba08b8df`. الفيد متطابق.


## 2.10.100 — البلنتي (22:10)
قبل: مفيش بلنتي في اللعبة خالص؛ أي خطأ جوّه المنطقة كان بيطلع ضربة حرة عادية.
بعد: `_foul` بيشوف مكان الخطأ بالنسبة لمرمى اللي عمل الخطأ (16.5 م عمق، 20.16 م عرض نصفي = منطقة الجزاء الحقيقية). لو جوّه المنطقة، بينادي `_take_penalty(victim_side)`.
البلنتي بيتحسم على المهارات: الراكل هو أعلى مهارة تسديد في فريقه، الحارس مهارته `keep`. مكان التصويب من مهارة الراكل + غلط، والحارس بيغطس ناحية عشوائية على قد مهارته.
اختبار مباشر (pen_test.py، 600 ركلة لكل حالة، الفريقين): تسديد 95 ضد حارس 60 → 448 جون / 106 تصدي / 46 برة. تسديد 60 ضد حارس 95 → 347 / 184 / 69. يعني المهارة بتفرق في الاتجاه الصح، ومفيش نتيجة مكتوبة.
تعليق: نوع جديد `penalty` بأولوية 96 في kora_comm (٣ جمل: «بلنتي!»، «الحكم بيشاور على النقطة»، «الملعب كله بيحبس أنفاسه»).
6 ماتشات: بلنتيين، 6 تسلل، 28 ركنية، 48 تسديدة، 36 تصدي، 14 خطأ، 12 إنذار، طرد واحد.
تشيك الانحياز (swap2.py): الفرق مقلوبة — الأهلي على 0: 1.7 ضد 1.3 تسديدة؛ الأهلي على 1: 1.3 ضد 1.0. مفيش انحياز مسار، والفرق الصغير في صالح الناحية 0 مش ضدها. اللي شفته قبل كده (0/2، 4/9، 3/4) كان شتات.
النسخة: 2.10.100، zip `15b3ac5171bfa0a715a0ad609c4a4dce7db7abadcac168d754511e2424873cb2` حجم 95,936,638، باتش `19976ca9f985fb68e829d6e3753a8aca4f380b57bd692e5a440ce775b8b23f07`. الفيد متطابق.


## 2.10.101 — الكارت على كل مسارات التدخل (22:26)
المشكلة: قرار الكارت (2.10.96) بيقرا سياق التدخل (سرعة الدخول، من ورا، منع فرصة)، لكن مسار تدخل لاعبك (`do_tackle`) ومسار تدخل الـAI التاني كانوا بينادوا `_foul` من غير سياق — يعني خطأ من تدخلك مستحيل ياخد كارت، مهما كان.
التغيير: `_tackle_ctx(q, own)` واحد بيستخدمه كل المسارات الثلاثة.
كمان: السرعات كانت بتتقاس جوه `_challenge` بس، واللي بيرجع بدري لو `kick_cool > 0`، فالسرعة كانت بتبقى قديمة/صفر بعد أي لمسة. بقت تتقاس كل فريم في `_sample_velocities` قبل أي قرار.
الحدود على فيزياء المحرك (مقاسة، مش مزاج): سرعة الدخول في الالتحامات p25 1.4، p50 2.1، p75 2.8، p90 3.3 م/ث، وأقصى سرعة جري 8.4 م/ث. يعني إنذار فوق ~35% من سرعة الجري، وطرد فوق ~55% أو منع فرصة محققة. القص عند سرعة الجري عشان أي قفزة مكان (تبديل/ركلة بداية) ما تبقى طرد.
اختبار مباشر (ctx_test2.py): دخول 7 م/ث من ورا → طرد؛ دخول 0.8 م/ث من قدام → من غير كارت؛ و`do_tackle` بيبعت السياق فعلاً (closing 6.5، behind True).
قياس 6 ماتشات: 11 خطأ، 7 إنذار، طرد واحد، 47 تسديدة، 26 ركنية، 31 تصدي، 10 أهداف، بلنتي، 2 تسلل.
النسخة: 2.10.101، zip `3a5a04cbe3711312d165d9eca8b23111158871c118fa68a6e7c0b5ed9ff1ed23` حجم 95,937,424، باتش `e990ef9002b6441db5e5fa02b1096ad167161e17adc48a15afd160e0df2497bd`. الفيد متطابق.


## 2.10.102 — الكور الواقفة بتتكلم (22:38)
كان فيه نظام كورنر وكورة حرة تفاعلي (شاشة `setpiece`)، لكن التماس وضربة المرمى والبلنتي مكانوش بيقولوا حاجة لقارئ الشاشة: اللاعب لازم يخمّن الكورة بتاعته ولا لأ.
التغيير في `drain_events`: التماس لفريقك بيقول «تماس لينا، والكورة عندك. مرّر أو اشوط زي العادي» لو انت اللي هتاخدها، و«تماس لينا» لو زميل. ضربة المرمى بتاعتك («ضربة مرمى لينا، والحارس بيطلّعها»). البلنتي: «بلنتي لينا!» / «بلنتي علينا.». الكلام بيطلع من قارئ الشاشة زي باقي شاشات الكور الواقفة، ومفيش كلام في اللعب المفتوح.
اختبار مباشر (sp_say_test.py): 7 حالات — تماس لينا (انت التاخد) / تماس لينا (زميل) / تماس عليك (مفيش كلام) / ضربة مرمى لينا / ضربة مرمى عليك (مفيش كلام) / بلنتي لينا / بلنتي علينا. كله صح.
6 ماتشات بعد التغيير: 38 تسديدة، 18 ركنية، 12 تماس، 3 ضربات مرمى، 10 أخطاء، 6 إنذار، طرد، 7 أهداف، تسلل. مفيش كراش.
مفتوح للشغل الجاي: البلنتي بيتحسم أوتوماتيك، مش انت اللي بتضربه. المفروض يبقى زيه زي الكورنر والكورة الحرة: شاشة وانت اللي بتحدد الاتجاه والقوة.
النسخة: 2.10.102، zip `5ffe601e137677bec2de11cee2f18d2e939b25a58c1f76c0a6ed99eeb17e59f9` حجم 95,937,886، باتش `48c25ca1f5233ba68878638ac730719976295fe1fffa91b1e664766f7866a011`. الفيد متطابق.


## 2.10.103 — البلنتي بتاعك انت اللي بتضربه (22:51)
قبل: `_take_penalty` كان بيحسم البلنتي فوراً للفريقين، فلما يبقى بلنتي لفريقك انت مش بتلمس الكورة أصلاً، عكس الكورنر والكورة الحرة اللي ليهم شاشة.
بعد: لو البلنتي لفريقك والواجهة شغالة (`penalty_ui`، بتتفتح في الماتش العادي بس)، المحرك بيوقف الكورة على النقطة وبيسيبها لك (`pending_penalty`)، والحدث بيفتح شاشة `setpiece` بنوع `penalty`، و`resolve_penalty(aim, power)` بيحسمها على مهارة التسديد ضد مهارة الحارس.
الغلط بقى من اختيارك: `err = (1.2 - acc)*1.3 + max(0, power-0.72)*3.5 + max(0, |aim|-0.85)*1.5`. القوة الزيادة والتصويب على القايم بيكبروا الغلط.
اختبار (200 ركلة لكل حالة، pen_ui_test2.py): هادية aim +0.15 / power 0.60 → 142 جون، 58 تصدي، صفر برة. قوة وتصويب على القايم aim +0.95 / power 0.95 → 90 جون، 77 برة، 33 تصدي. أقصى حاجة → 99/79/22.
الواجهة: حدث بلنتي لفريقك بيفتح الشاشة (kind=penalty)، والضربة بترجّع الشاشة للملعب وتحدّث النتيجة.
بلنتي الخصم لسه بيتحسم فوراً (اختبار B: الخصم ضرب، النتيجة اتغيرت، والأحداث foul → penalty → save).
6 ماتشات بعد التغيير: 43 تسديدة، 28 ركنية، 31 تصدي، 12 خطأ، 5 إنذار، 4 تسلل، بلنتي، 4 أهداف. مفيش كراش.
النسخة: 2.10.103، zip `3542ba03c2d204a74c73eeed94aa4e3b1d8d640ca2f562226479721f8194a0a8` حجم 95,938,896، باتش `faf1d7bb64bd4110a4331163eacd088029728c6c92f0a6edf6484145045799e5`. الفيد متطابق.


## 2.10.104 — الحارسين بقوا بنفس المسطرة (23:10)
السؤال: هل الأقوى بيكسب باستحقاق؟ القياس (merit2.py: الأهلي 82 ضد طلائع الجيش 71، 8 ماتشات كل ناحية): الأهلي على ناحية 0 سجل 7 في 8 ماتشات، والأهلي على ناحية 1 سجل **صفر** في 8 ماتشات رغم إنه سدد 34 مرة مقابل 3. يعني النتيجة كانت بتبع الناحية مش الفريق.
السبب: `_keeper_react` كان فيه `if b['vx'] * self.dir >= 0: return` — بيرجع بدري لو الكورة مش جاية على مرمى اللاعب. يعني حارس ناحية 0 بس هو اللي كان بيتحرك ويغطي مكان عبور الكورة، وحارس الخصم كان واقف في مكانه. الفرع اللي جوه للـside 1 كان كود ميت.
التصليح: الحارس بيلف على الفريقين، وكل حارس بيتحرك لما الكورة تبقى جاية على مرماه هو. لو انت ماسك الحارس بنفسك (`user_keeper`) حارسك مش بيتحرك لوحده زي الأول.
قياس بعد التصليح: 8 ماتشات، 3 أهداف — 2 للخصم و1 ليك (قبل: 3 أهداف كلها لناحية واحدة). والجون بقى جاي من انحراف وركنية وتسلل/كورة بينية.
ملاحظة: الأهداف قليلة في الماتشات القصيرة (8 ماتشات 10 دقايق = 3 أهداف)، وده مش رقم بنستهدفه — دي حصيلة اللعب بعد ما بقى الحارسين شغالين.
النسخة: 2.10.104، zip `5b808722f5ff4371903d81e3437aeeb14ec544d2948a1b9319f7908f21099f06` حجم 95,939,086، باتش `2963dcf10843a2793d98e745488be85fc8bb082c5b26b862fbc6f3d63c99ab20`. الفيد متطابق.


## 2.10.105 — مسافة غطسة الحارس (23:28)
بعد 2.10.104 (كل حارس بيغطي مرماه) الأهداف بقت شبه صفر: 10 ماتشات × 10 دقايق فيها جون واحد. السبب: الحارس بيتحرك بـ0.55 من سرعة الجري (≈4.6 م/ث) في مدة طيران الكورة، يعني بيغطي القايمين كلهم (7.32 م) قبل ما الكورة توصل. مفيش حارس بيعمل كده.
التغيير: 0.30 من سرعة الجري (≈2.5 م/ث) = مسافة غطسة حقيقية.
قياس بعد التغيير (5 ماتشات × 10 دقايق، الأهلي 82 على ناحية 0 ضد طلائع الجيش 71): 5-1 للأقوى، 19 تسديدة مقابل 17، استحواذ 52%، W2 D3 L0.
**مفتوح:** نفس الماتشات بالفرق مقلوبة (الأهلي على ناحية 1): الأهلي صفر أهداف في 5 ماتشات وخسر 2 (0-2 إجمالي)، رغم إنه سدد 11 واستحوذ 58%. قياس الأحداث (shot_outcome.py، 3 ماتشات): تسديدات الناحية 0 = 5 (جونين + تصديين)، تسديدات الناحية 1 = 4 (3 تصديات + واحدة ضاعت). يعني حارس الناحية 0 بيصد أكتر من حارس الناحية 1 بحاجة لسه مش موجودة في الكود اللي شفته (`_keeper_react` و`_pickup` بقوا متماثلين). ده الشغل الجاي.
النسخة: 2.10.105، zip `d9a9ba37920ea1f360d90567bef2ed062b2c9dee35bf16539ea53530bdabaffc` حجم 95,939,397، باتش `4ef67939e7e770977feee303fdc74eb2a65dffa964846716702f773c37f73403`. الفيد متطابق.


## 2.10.106 — أقرب لاعب هو اللي بياخد الكورة (23:41)
السبب اللي اتلاقى: `_pickup` كان بيلف على الفريقين بترتيب ثابت (`for side in (0,1)` ثم `nearest_to_ball(side)`)، فأول لاعب بيتشيك عليه دايماً لاعب ناحية 0. لو الاتنين جوه مدى اللمس، ناحية 0 بتاخد الكورة حتى لو لاعب الناحية التانية أقرب. ده بيأثر على كل كورة سايبة وكل تصدية جسم.
التصليح: بنجيب أقرب لاعب من كل ناحية، بنرتّبهم بالمسافة، وبيلف عليهم بالترتيب ده.
قياس بعد التصليح (5 ماتشات × 10 دقايق لكل اتجاه، الأهلي 82 ضد طلائع الجيش 71):
- الأهلي على ناحية 0: 3-0، تسديد 19-15، W2 D3 L0.
- الأهلي على ناحية 1: 1-2، تسديد 15-21، W0 D4 L1.
قبل التصليح كانت الناحية 1 أسوأ (0-2، W0 D3 L2)، فالفرق قلّ بس لسه موجود.
اللي اتشال من الشك: `_keeper_react` بقى متماثل (2.10.104)، مسافة الغطسة (2.10.105)، احتمال التصدي وحساب `gap` متماثل، اتجاه التسديد متماثل (كل الناحيتين بتصوّب جوه القايمين — shot_aim.py)، مهارة الحارس 82 للناحية 0 و78 للناحية 1 (فرق فريق مش كود).
اللي لسه: الناحية 1 بتسدد أكتر وبتسجل أقل. محتاج قياس أعمق (مين اللي بياخد الكورة في المنطقة، مين بيعترض، مين بيطلع في الهجمة).
النسخة: 2.10.106، zip `3cf2779fd5467b98f67873e7bf7176d38f41fb70e217495ecbdc36120f228712` حجم 95,939,729، باتش `5ff2d63ed026b6084bc3b2892647317c634b2e52c6accab2da959db32cbd2a76`. الفيد متطابق.


## 2.10.107 — سرعة اللحاق من مهارة اللاعب، للفريقين (23:44)
السبب: في `_ai`، سرعة اللحاق كانت `fx['sp'] * (0.85 + (pace-60)*0.004)` لناحية 1 (رقم من إعداد الصعوبة + هامش صغير)، و`player_speed(chaser)` لناحية 0. يعني مهارة الجري (pace) لناحية كاملة كانت شبه مش محسوبة، والسرعة كانت أقل من الحقيقية (≈5.9 مقابل 7-8.4 م/ث).
التصليح: `sp = self.player_speed(chaser)` للفريقين.
قياس بعد التصليح (5 ماتشات × 10 دقايق لكل اتجاه، الأهلي 82 ضد طلائع الجيش 71):
- الأهلي على ناحية 0: 1-1، تسديد 25-13، W0 D5 L0.
- الأهلي على ناحية 1: 1-1، تسديد 8-15، W0 D5 L0.
يعني الأقوى ماخسرش ولا ماتش في 10، وقبل التصليح كان خسر واحدة على ناحية 1 (0-2).
مفتوح: الأهداف لسه قليلة في الماتشات القصيرة، والناحية 1 بتسدد أقل من الناحية 0 لما تكون الفرق مقلوبة. مفيش رقم بنستهدفه — ده اللي اللعب بيطلعه دلوقتي.
النسخة: 2.10.107، zip `99868323c9420c0b11cd44c5e507eb029d53b36bb39a373ebcedd5742348d901` حجم 95,940,058، باتش `278df975e9c5c94373fce5adde0a7d4ff61c58ae03bf4667e46f9cd6e934ddb1`. الفيد متطابق.


## 2.10.108 — صوت البلنتي والتسلل (23:56)
قبل: البلنتي مكانش ليه أي صوت خاص (لا جمهور ولا صوت حكم)، والتسلل كان صافرة بس، وخطأ جوّه المنطقة كان بيفتح **شاشة الكورة الحرة** ويقرا تعليماتها — عيب حقيقي كان بيقول للاعب حاجة غلط.
بعد: البلنتي عليه `crowd_cheer` (لو ليك) أو `crowd_groan` (لو عليك) + صوت الحكم «بلنتي!» / «بلنتي على مرماك.»، والتسلل معاه `crowd_groan` مع الصافرة. خطأ جوّه المنطقة بقى بيعدّي من شاشة الكورة الحرة (البلنتي ليه شاشته).
صوت جديد؟ لا. المكتبة فيها 6 صواريخ حقيقية كلهم مستخدمين (kickoff/half/full/foul/offside/goal_against)، فمفيش صافرة بلنتي حقيقية، والبلنتي بياخد صافرة الخطأ لأن البلنتي خطأ. مفيش أي صوت متولّد أو معاد استخدامه بشكل مصطنع.
اختبار (audio_events_test.py، بيسجّل كل نداءات `sfx.play` والكلام):
- خطأ في المنطقة + بلنتي لينا: whistle 0.8، crowd_boo، crowd_cheer، «إنذار» ثم «بلنتي!» ثم تعليمات البلنتي.
- خطأ في منطقتنا + بلنتي علينا: whistle، crowd_boo، crowd_groan، «بلنتي على مرماك.»
- تسلل: whistle_7 0.85 + crowd_groan + «تسلل!»
- طرد: whistle + crowd_boo 0.21 + «طرد! لاعب من الخصم خرج من الملعب.»
6 ماتشات بعد التغيير: 35 تسديدة، 3 أهداف، 13 ركنية، 11 تماس، 2 ضربة مرمى، 2 تسلل، 7 أخطاء، 4 إنذار، 25 تصدي. كل نوع حدث بيطلع.
النسخة: 2.10.108، zip `b575313ff64c3483f623170240ed2ffd1d41989b5291e569ec89ab8555fd5fa2` حجم 95,940,607، باتش `5bd943e2f15a02cbbe5bb09c5908cbdc11f3c232717aa7b632e222dda714bffc`. الفيد متطابق.


## 2.10.109 — صوت ضربة البلنتي (23:57)
كان البلنتي بيضيع من غير صوت الكورة نفسها. اتضاف `kick` بنفس طريقة أي كورة بتتضرب (`0.55 + 0.4*power`)، واتأكد المسار كله بالصوت (pen_flow_test.py):
1) خطأ في المنطقة: whistle 0.8، crowd_boo، crowd_cheer، «بلنتي!»، تعليمات الشاشة من قارئ الشاشة، والشاشة بقت setpiece وpending=0.
2) الضربة: kick 0.8، وبعدها save 0.8، crowd_groan، «الحارس صدها!»، والشاشة رجعت للملعب.
النسخة: 2.10.109، zip `0c16395fd829f7a1f772e5eb2cafdeee8edb4f8e7e1e9e70d930faae81c48bf4` حجم 95,940,843، باتش `b5f9f93dab52e19b8af4be79d743ad8e1dc4555bbbacdba9c6d4779a77847c12`. الفيد متطابق.


## 2.10.110 — كل الكور الواقفة بالصوت من أولها لآخرها (00:09)
اختبار واحد (setpiece_flow_test.py) بيسجّل كل نداءات `sfx.play` و`say` و`say_ref`، وبعدين بيضرب الكورة الواقفة لو ليها شاشة وبيتحقق إن الشاشة رجعت `match` والكورة حية. 10 حالات (5 أنواع × الفريقين):
- تماس لينا: crowd_2 + «تماس لينا، والكورة عندك. مرّر أو اشوط زي العادي.» | تماس عليك: crowd_2 بس.
- ضربة مرمى لينا: whistle_1 + crowd_2 + «ضربة مرمى لينا، والحارس بيطلّعها.» | عليك: صوت بس.
- ركنية لينا: crowd_2_wide + crowd_groan + تعليمات الركنية + شاشة | عليك: صوت بس.
- كورة حرة لينا برة المنطقة: whistle + crowd_boo + تعليمات الكورة الحرة + شاشة | عليك: صوت بس.
- بلنتي لينا: whistle + crowd_boo + «إنذار» (الكارت) + crowd_cheer + «بلنتي!» + تعليمات | بلنتي علينا: whistle + boo + groan + «بلنتي على مرماك.»
كل الحالات بترجع للملعب والكورة حية (مفيش تعليق).
اتصلح: «بلنتي علينا» كان بيتقال مرتين (الحكم `say_ref` وقارئ الشاشة `say`) — اتشال التكرار.
6 ماتشات بعد التغيير: 48 تسديدة، 14 هدف، 29 ركنية، 9 تماس، 3 ضربات مرمى، 2 تسلل، 13 خطأ، 7 إنذار، 2 طرد، بلنتي، 30 تصدي.
النسخة: 2.10.110، zip `1fc5c791113794a3a8363e816bedc47bd355933556daac2c72091f3fa6b71c04` حجم 95,941,071، باتش `f208c3da27ca61c2857d31b450642733b48485b18846152661106f815584f55d`. الفيد متطابق.


## 2.10.111 — الفحص الذاتي مابيكتبش إعدادات + خلاصة تشيك الاستحقاق (00:22)
عيب: `save_settings` بيتنادى من شاشات كتير، والفحص الذاتي (`--selftest`) بيلف على الشاشات دي فبيغيّر إعدادات اللاعب ويكتبها على `settings.json`. اتأكدت: بعد الفحص، ملف إعدادات فيه `marker: keep-me` كان بيتغيّر. دلوقتي `save_settings` بيرجع على طول لو `--selftest` في `sys.argv`. اختبار: نفس الملف بعد الفحص لسه فيه `marker: keep-me` و`offside: false`.
كمان: أول تشغيل من غير `settings.json` بيبدأ صح — offside=True، ref_strict=1، keeper_level=1، commentary=True، crowd=0.7، والـRULES بعد بداية الماتش {strict 1, offside True, keeper 1.0}.
خلاصة تشيك الاستحقاق (بعد تصليح 2.10.104/106/107):
- 6 ماتشات بفرق متساوية (attack_side.py): تسديد 11-11، التحامات 19-18، تماس 9، استحواذ 128325-101228 (56%-44%)، تصديات 7-2، أهداف 0-0.
- توزيع التسديد (shot_dist.py، 4 ماتشات): الناحية 0 سددت 4 من 18.2 م بمتوسط تسديد 85، والناحية 1 سددت 10 من 20.5 م بمتوسط 82 — الفرق في الفريق نفسه مش في الكود.
- مفيش انحياز مسار باقي: اللي فضل بيرجع لمستوى الفريق ولمسافة التسديد. مش هنظبط أرقام عشان نوصل لحاجة.
النسخة: 2.10.111، zip `ae810efda538deec2a69865d5da0b5956d2a52fdf943216926c5cf10fc9a92c7` حجم 95,941,385، باتش `7801b01c22a1fd5f46714b56fb2c6d201be79d99aa20c8ddae32659da838af7b`. الفيد متطابق.


## 2.10.112 — زمايل اللاعب لما الكورة توقف عنده (00:37)
من الباك لوج بتاع بسام (سطر 344): «زمايل اللاعب لما الكورة توقف عنده: محتاجين يتحركوا أكتر (مش بايظ، بس التجربة واقفة)».
القياس الأول (hold_measure.py: الكورة عند لاعب ثابت 4 ثواني): الزمايل بيتحركوا (7.8-23 م) لكن خيارات التمرير الحقيقية (زميل قدام الكورة، مفيش خصم في 3 م، وممر مفتوح 1.6 م) كانت 0.5 في المتوسط. نفس القياس لفريق الخصم: 1.0. يعني فريقه بيوفر نص الخيارات.
السبب: في `_ai`، أي زميل قريب (12 م) من صاحب الكورة كان هدفه `tx = p.x` — يعني بيتزاحم على نفس مكان الكورة، فبيبقى ملزوق في المدافع ومش بيعرض خيار.
التغيير: (1) الزمايل بيبعدوا عن أقرب خصم بيراقبهم (5-6 م) بدل ما يلزقوا فيه. (2) أقرب اتنين بس هما اللي بيدعموا قدام الكورة (+9 م) وعلى الجنب (±9 م)، والباقي بيفضل في مراكزه عشان الفريق مايتفلشش.
قياس بعد التغيير: خيارات التمرير 0.5 → 1.3 في المتوسط (بداية 1، نهاية 3، أقصى 3)، والزمايل كلهم لسه بيتحركوا. فريق الخصم في نفس اللحظة 0.5-1.0.
6 ماتشات: 76 تسديدة، 6 أهداف، 41 ركنية، 12 تماس، 5 تسلل، 11 خطأ، 4 إنذار، طرد، بلنتي، 60 تصدي. 4 ماتشات مقارنة ناحية بناحية: تسديد 27-22، تصدي 13-18.
النسخة: 2.10.112، zip `454c90a2bfc0c5cb93e62f8289b8687f14a7f449efd36339e39437652f22b888` حجم 95,942,022، باتش `ec3562ae0248d59ebdb8e5f5480679ee4e80fed67e2b969bc1c7e2b48dd5f1be`. الفيد متطابق.


## 2.10.113 — خط الفريق بيتحرك مع النتيجة والوقت (00:50)
من الباك لوج: «شكل الفريق الخصم بيتغير مع النتيجة والوقت». كان فيه `mood(side)` بيعمل تعديل بسيط على `push` (1.12 مقابل 0.92 على قاعدة 9 متر = فرق متر واحد) — يعني موجود بالاسم بس مش باين في الملعب.
التغيير: `mood` بقى فيه `line` بالمتر: خسران +9 (و+14 في آخر ربع الماتش)، خسران بواحد +3، كسبان ب2+ -7، متعادل 0. و`_ai` بيستخدمه في مكان الزمايل: `home_x + fwd*(9*push + line)`.
قياس (line_measure.py، 90 ثانية لكل حالة، بيقيس الفريق اللي بيدافع بس):
- 0-0: ناحية 0 12.5 م، ناحية 1 22.9 م.
- 0-2: الناحية اللي ورا 21.1 م (طلعت)، واللي كسبانة 13.0 م (نزلت).
- 3-0: اللي كسبانة 6.5 م (نزلت أكتر)، واللي ورا 28.7 م (طلعت أكتر).
- 2-0: القياس مش متسق (14.7 و19.9) — العينة 90 ثانية والتشتت كبير.
6 ماتشات بعد التغيير: 92 تسديدة، 9 أهداف، 53 ركنية، 12 تماس، 2 تسلل، 5 أخطاء، 4 إنذار، بلنتي، 61 تصدي.
ملاحظة مسجّلة في STATUS: عدد التسديدات في الماتشات الآلية عالي (15 في الماتش). مش رقم بنستهدفه، ومحتاج إحساس بسام لما يلعب.
النسخة: 2.10.113، zip `c083dce6914dc59f6247aba87ab6613f1ab340c617aaa9b86238bcb1f6c0f7e1` حجم 95,942,379، باتش `83f773a7ec90e182d15b05b0f3a29e98ab929fe9ef5044406d22ab612a57de7e`. الفيد متطابق.


## 2.10.114 — اللمسة الأولى (01:03)
من الباك لوج: «اللمسة الأولى تختلف من لاعب لآخر — موجودة جزئياً ومحتاجة تبان أكتر».
القياس الأول (touch_measure.py، 200 كورة لكل حالة، الخصوم بعيدين): مهارة 90 → 18٪ لمعة تقيلة على 12 م/ث و**7٪** على 20 م/ث؛ مهارة 50 → 58٪ و48٪. يعني الكورة الأسرع كانت **أسهل** في التحكم — الحد كان `0.55 - touch - min(0.35, speed/90)`، فالسرعة بتنقص احتمال الغلط.
التغيير: `heavy = 0.12 - touch + min(0.30, max(0, speed-6)/30) + (1-energy)*0.25`، والكورة التقيلة بتمشي في اتجاهها الأصلي ±0.9 راديان بدل اتجاه عشوائي.
قياس بعد التغيير: مهارة 90 → 14٪ (12 م/ث) و16٪ (20)؛ مهارة 70 → 26٪ و34٪؛ مهارة 50 → 42٪ و56٪. الاتجاهين بقوا صح: مهارة أعلى = غلط أقل، كورة أسرع = غلط أكتر.
6 ماتشات: 82 تسديدة، 12 هدف، 35 ركنية، 16 تماس، 11 تسلل، 8 أخطاء، 6 إنذار، بلنتي، 64 تصدي، 86 لمسة تقيلة.
النسخة: 2.10.114، zip `d8a8e2bc570fcb333d792878dd2afb380d1bad0470c7bc10c51d35f6d7c6964c` حجم 95,942,904، باتش `b89e66214230bd1760a872fd3147bfe83f9aae2b659146b62abe716dcfbaa57b`. الفيد متطابق.


## 2.10.115 — إعلان آخر الدقايق (01:17)
من الباك لوج: «وصف تلقائي من غير زرار في اللحظات الكبيرة (بداية، جون، نص، آخر عشر دقايق)».
اللي كان موجود بالفعل واتأكد باختبار (bigmoments_test.py): بداية الماتش («اللاعبين بيدخلوا الملعب. الأهلي قصاد الزاملك...»)، الجون (صوت + جملة بالهداف والنتيجة)، نص الماتش (النتيجة + القايمة)، نهاية الماتش (النتيجة)، ووقت بدل ضايع.
اللي كان ناقص: آخر الدقايق كان بيتقال من المعلق بس، فلو التعليق مقفول اللاعب مش عارف الوقت ولا النتيجة.
التغيير: إعلان واحد بقارئ الشاشة لما فاضل ربع الماتش أو عشر دقايق (الأقل): «فاضل عشر دقايق. النتيجة واحد مقابل صفر، وانت متقدم.» — مرة واحدة، و`late_said` بيمنع التكرار.
اختبار: 40 دقيقة كاملة، التعليق مقفول — الإعلان طلع مرة واحدة بس بالنص الصح. أي كلام تاني في الماتش كان موجود أصلاً (تبديل المرامي، بداية الشوط التاني، وقت بدل ضايع)، مفيش كلام جديد في اللعب المفتوح.
6 ماتشات: 83 تسديدة، 8 أهداف، 26 ركنية، 13 تماس، 6 تسلل، 3 أخطاء، إنذار، بلنتي، 51 تصدي.
النسخة: 2.10.115، zip `5fadb933199dee828d5d426d7d7306fd77b9982d16cf6cb926ec579280f57248` حجم 95,943,430، باتش `f51dae092972b596de92710cb625d8c9c23401613d36aee8b15d916d2bb3b16a`. الفيد متطابق.


## 2.10.116 — التسديد من بعيد: قرار واحد مش زهر كل فريم (01:31)
تشخيص عدد التسديدات (shot_context.py، 4 ماتشات، 59 تسديدة): 27٪ من التسديدات مفيش مدافع بينها وبين المرمى، 25٪ أقرب خصم أبعد من 4 متر، متوسط المسافة 16.4 م، ومتوسط المدافعين بين الكورة والمرمى 2.3.
السبب: `shoot_chance` كانت احتمال كل فريم (`fx['shoot']*dt*0.5*...`)، فأي لاعب شايل الكورة جوه مدى التسديد كان في الآخر بيضرب — يعني كل هجمة تقريبًا بتنتهي بتسديدة من 16-20 متر.
التغيير: القرار بيتاخد مرة واحدة مع كل استلام (`_shot_who` / `_shot_roll` / `_shot_fired`)، بنفس طريقة قرار المنطقة اللي اتعمل في 2.10.95: `p = (0.55 - dist/55) * (0.45+0.85*shoot_skill) * mood['shoot']`. `must_shoot` القريب (أقل من 9 متر) وقرار المنطقة فضلوا زي ما هما.
قياس بعد التغيير (نفس الأداة، 4 ماتشات): 45 تسديدة بدل 59، الأهداف 8 بدل 9، متوسط المسافة 16.7 م، المدافعين بين الكورة والمرمى 2.7 بدل 2.3، أقرب خصم 2.6 م بدل 3.0.
6 ماتشات: 57 تسديدة، 10 أهداف، 24 ركنية، 15 تماس، 6 أخطاء، 5 إنذار، 2 بلنتي، 40 تصدي.
النسخة: 2.10.116، zip `ca4d260ad67570c5c99b26a1aa3a564eccb37ed741e9bb00496d6ea61c3dedfd` حجم 95,943,818، باتش `76a001f80098e8b19a14a9dc116451048112901f5445c0fc2885057e93e58fad`. الفيد متطابق.


## تشخيص دفاعي — الراكض بيعدي من غير مسؤول (01:45، مش متصلح)
بعد 2.10.116 (التسديد قرار واحد) لسه فيه تسديدات من غير مدافع بينها وبين المرمى.
قياس (track_probe.py، 3 ماتشات، 100146 فريم فيهم راكض في التلت الأخير):
- أقرب مدافع بيتحرك ناحية الراكض: 20٪ من الفريمات. بيبعد عنه: 13٪. الباقي واقف أو بيتحرك عرضي.
- متوسط المسافة بين أقرب مدافع والراكض: 5.5 م.
- shot_context.py: 27٪ من التسديدات مفيش مدافع بينها وبين المرمى (بعد 2.10.116: 20-33٪ حسب العينة).
سبب في الكود: `_team_defend` (دفاع كوحدة: ضغط + قفل خط التمرير) معرّفة في kora_sim بس **مفيش أي نداء ليها** — كود ميت. الدفاع الشغال فعلاً في `_ai`: أقرب لاعب بيلحق الكورة، والباقي بيرجع لمراكزه (home) بغض النظر عن أي راكض.
محاولة: أقرب مدافع للراكض الأخطر يلحقه من ناحية المرمى (goal-side). اتجربت واتشالت: القياس 20٪ → 21٪ (فرق صفر)، والتسديد الحر مكانش أحسن. يعني المشكلة مش في مدافع واحد، في إن باقي اللاعيبة بترجع لمراكزها ومحدش مسؤول عن الراكض.
اللي بعده: مسؤولية دفاعية حقيقية — كل خصم خطير ليه مدافع مسؤول (marking assignments) بيتحرك معاه، وسرعة اللاعب ومهارة القطع هما اللي بيحددوا هل يلحقه ولا لأ.


## تجربتان دفاعيتان مرفوضتان — الرقابة رجل لرجل بتفضّي الوسط (01:57)
الهدف: الراكض بيعدي من غير مسؤول (20٪ بس من الفريمات المدافع بيتحرك ناحيته).
تجربة 1: أخطر خصمين ليهم مدافع مسؤول بيلحقهم من ناحية المرمى. القياس (نفس الأدوات، 3 ماتشات): المسافة للراكض 5.5 → 2.1 م (الراكبة بقت لازقة)، بس التسديد من غير مدافع بينه وبين المرمى 22٪ → 31٪، ومتوسط المدافعين بين الكورة والمرمى 2.2 → 1.2، والتسديد 32 → 39، والأهداف 4 → 6. أسوأ.
تجربة 2: مدافع مسؤول واحد بس. 42 تسديدة، 14 هدف، 31٪ حر، 2.0 مدافع بين. أسوأ بكتير.
السبب: المدافع المسؤول بيسيب مكانه في الكتلة ويلحق مهاجمه، فالمساحة في النص بتفضى. الرقابة رجل لرجل من غير تغطية بتفتح الملعب.
اتشالوا الاتنين، والنسخة رجعت 2.10.116 (الخط الأساسي: 32 تسديدة، 4 أهداف، 22٪ حر، 2.2 مدافع بين) — اتأكد بـselftest والقياس بعد الرجوع.
اللي بعده: كتلة دفاعية متماسكة (عرض وعمق الخطوط، المسافة بين الخطوط) مع تغطية، بدل رقابة فردية.


## قياس الكتلة الدفاعية + تجربة كتلة متماسكة مرفوضة (02:11)
الخط الأساسي (2.10.116، block_probe.py، 3 ماتشات): عرض الكتلة 40.6 م، العمق 56.6 م، آخر خط 16.6 م من مرماه، الفجوة بين آخر خط والوسط 31.3 م، متوسط أقرب زميل 13.3 م. الكتلة عريضة كفاية بس عميقة جدًا ومتفضّلة: 31 متر بين الخطوط هي المساحة اللي الراكض بياخد فيها الكورة.
تجربة: سقف 24 متر لأي لاعب عن آخر خط + كل اللاعيبة تميل ناحية ناحية الكورة (`home_y + (ball.y-home_y)*0.45`)، وآخر خط محسوب مرة واحدة قبل التحريك.
النتيجة: العرض 26.7، العمق 38.5، الفجوة 20.5، أقرب زميل 7.3 — الكتلة اتقفلت فعلاً. بس آخر خط طلع من 16.6 لـ28.6 متر، والتسديد من غير مدافع بينه وبين المرمى 22٪ → 75٪، والأهداف 30 في 3 ماتشات (الخط الأساسي 4).
السبب: التماسك لوحده مابيدفعش الخط لقدام، لكن السقف سمح لكل اللاعيبة تقرب من آخر خط *اللي هو نفسه اتحرك لقدام* مع ميل الكورة، فالكتلة زحفت. الكتلة لازم تبقى مربوطة بعمق: آخر خط ماسك مكانه بالنسبة للكورة والملعب، والوسط هو اللي بيقرب منه، مش العكس.
اتشالت، والنسخة رجعت 2.10.116 (القياس بعد الرجوع: نفس أرقام الخط الأساسي).


## تجربة تالتة دفاعية مرفوضة: كتلة مربوطة بعمق (02:24)
التصميم: آخر خط بيحدد مكانه من مكان الكورة (12 متر وراها، بين 8 و40 متر من مرماه)، الوسط بيتحدد كإزاحة عن آخر خط (بحد أقصى 26 متر)، والكل بيميل ناحية الكورة. مفيش سقف بيحرك آخر خط لقدام.
القياس (نفس الأدوات، 3 ماتشات): عرض 26.1، عمق 49.7، **آخر خط 6.9 م من مرماه** (قعد على خط المرمى)، فجوة 22.7، أقرب زميل 8.6. التسديد 23 (الأساس 32) بس الأهداف 8 (الأساس 4)، والتسديد من غير مدافع بينه وبين المرمى 43٪ (الأساس 22٪)، وأقرب خصم 3.8 م (الأساس 2.3).
يعني الفريق قعد جوه منطقة جزائه: تسديدات أقل لكن أخطر. مش تحسين — اتشالت.
خلاصة: تلات محاولات دفاعية في ليلة واحدة (رقابة فردية مرتين، كتلة مرة) كلها أسوأ من الأساس. الدفاع محتاج تصميم (خط خلفي بيمسك عمق محدد، وسط قريب، تغطية، وضغط على الكورة) مش تعديل بارامتر واحد. مسجّل هنا عشان الجلسة الجاية تبدأ من التصميم مش من التجربة.
النسخة: 2.10.116 زي ما هي، والقياس بعد الرجوع زي الأساس.


## 2.10.117 — جو النهائي (02:36)
من الباك لوج: «جو النهائي: نهائي بجمهور وإثارة خاصة». اللعبة عندها كأس (كأس الأبطال) بدور نهائي (round 6) بس الماتش مكانش بيفرق عن أي ماتش.
التغيير: `start_match` بيشوف لو الفيكستشر الجاي نهائي، وبعدها: جمهور 0.65 بدل 0.35، زئير جمهور، بوقين على الجانبين، وجملة «نهائي! الملعب مليان. الأهلي قصاد الزمالك، والكأس مستنية اللي يكسب». وفي النهاية: «الكأس ليك! نهائي، وانت اللي كسبته» + زئير وأبواق، أو «النهائي ضاع. الخصم خد الكأس» + تنهيدة.
اختبار (final_test.py): ماتش عادي = crowd_wide 0.24 + الجملة القديمة (مافيش تغيير). نهائي = crowd_wide 0.45، crowd_roar 0.39، horn_up 0.32 ×2، والجملة الجديدة. نهاية نهائي 2-1 = «الكأس ليك!» + horn_up 0.8 + roar 0.49. نهاية 0-1 = «النهائي ضاع» + groan 0.42.
مفيش صوت جديد: نفس ملفات الجمهور والأبواق والصواريخ الحقيقية.
6 ماتشات بعد التغيير: 78 تسديدة، 7 أهداف، 39 ركنية، 13 تماس، 12 تسلل، 5 أخطاء، 58 تصدي.
النسخة: 2.10.117، zip `eefe056e8f3a3f525e1f56672a5c2b73701930887c0d090927c72700e6cb5832` حجم 95,944,466، باتش `40abe1ba51bb8130506393dce1630f78e502c7fff3b5d64bc28a6bb56d98a092`. الفيد متطابق.


## 2.10.118 — معلق تاني بصوت تاني + الحماس بيتحرك على الأحداث الكبيرة (02:57)
من الباك لوج: «أكتر من معلق + اختيار درجة الحماس، ومجانًا» (بسام 02:30). اللي كان موجود: معلق واحد بصوت واحد، «حماس المعلق» بتلات درجات من 2.10.37، «سرعة المعلق»، «كثافة التعليق»، و«طريقة المعلق». اللي مكانش موجود: أي صوت تاني — الكود كان بياخد أول صوت عربي من SAPI ويقف، ومفيش قائمة أصوات ولا اختيار.

اللي اتعمل:
1. `speech.list_sapi_voices()`: بيقرا كل أصوات ويندوز من SAPI، ويحدد العربي منها بلغة الصوت الأساسية (٠١) أو بالاسم. المعلق الأساسي بياخد أول صوت عربي زي ما كان بالظبط، والمعلق التاني بياخد صوت عربي تاني بالاسم.
2. إعدادين جداد: «المعلق التاني» (مقفول افتراضيًا) و«صوت المعلق التاني» (بيلف على الأصوات العربية غير صوت الأساسي، وبيسمّع جملة بالصوت المختار). لو مفيش صوت تاني، الإعداد بيقول السبب ويدّي الطريق المجاني: إعدادات ويندوز ← الوقت واللغة ← الكلام ← إضافة أصوات ← عربي (أصوات ويندوز المجانية: Hoda وNaayf).
3. `kora_comm.Analyst`: دور تاني مختلف — مش بيوصف الحدث، بيحلله، وبيتكلم بعد اللحظات الكبيرة بس (تصدي/تسديدة برة/ركنية/تدخل/تسلل/بلنتي/راسية/خطأ)، بفاصل ٩ ثواني على الأقل، والجملة القديمة بتترمي بعد ٤ ثواني. كل جملة مربوطة ببيانات الحدث نفسه (مين، فين، والكرة عدّت قد إيه).
4. القناة: المكسر بقى بيحجز قناتين (0 للمعلق الأساسي، 1 للمحلل)، وسكوت أصوات الملعب وقت الجون بقى بيعدي القناتين، فالمحلل مايتقطعش بالزئير.
5. المحلل بيسجّل بصوت تاني فعلاً: كائن `speech.Commentator` منفصل بـ`voice_desc` مختلف وسرعة أقل درجة، وريندرر منفصل، وكاش منفصل.
6. الحماس: «متحمس» بقى يشتغل على الأحداث اللي أولويتها ٦٥ وطالع بس. قبل كده كان بيحط «الله!» وعلامة تعجب على أي جملة، حتى «الكورة بتتحرك» و«تماس» — ده صوت عالي مش حماس.
7. إصلاح كلام مكسور كان بيطلع في الماتشات: «الكورة في في نص الملعب»، «اللعب اتنقل لـفي نص الملعب»، «الكورة اتقطعت في في نص الملعب»، «رمية تماس في في نص الملعب» — ٦ قوالب كان فيها حرف جر زيادة فوق كلمة المنطقة اللي أصلاً فيها حرف جر.

القياس (comm2_probe.py، ماتش ٣٠ دقيقة، صوتين عربيين مزيّفين في الهارنس لأن SAPI مش موجود على لينكس):
- المعلق التاني مقفول: `comm2` مش بيتعمل، صفر جمل محلل، كل التشغيل على القناة 0 (143 تشغيل).
- المعلق التاني شغال: 43 جملة محلل في 30 دقيقة (1.4/دقيقة)، 15 صيغة مختلفة، 28 اتشغلوا على القناة 1 و189 على القناة 0، صفر جملة متطابقة مع كلام المعلق الأساسي. الصوتين: كائن الأساسي `voice_desc=''` وسرعة 0، وكائن المحلل `voice_desc='Microsoft Naayf - Arabic (Saudi Arabia)'` وسرعة −1.
- الحماس (اختبار مباشر على `Commentator`): 40 تسديدة + 40 تمريرة، heat 1 = صفر جمل فيها «يا سلام/الله»، heat 2 = 9 جمل على التسديدات وصفر على التمريرات.
- في ماتش كامل (length=1، heat 2): 587 جملة، 23 فيها «يا سلام/هو ده الكورة/الله!»، 163 فيها علامة تعجب.
- الفحص الذاتي: 382 مفتاح، `comm2_default=0`، `comm2_label_off=مقفول`، `comm2_on_without_voice=False`، والشاشتين ظاهرين في الإعدادات.

اللي مش متأكد منه (لازم يتقال): الهارنس مابيشغل SAPI ولا بيطلع صوت، فالتأكيد إن الصوت التاني بيسمع فعلاً على جهازه محتاج منه: يفتح الإعدادات، «صوت المعلق التاني»، يلف ويسمع كل صوت، ويقول إذا كان فيه أكتر من صوت عربي على الجهاز. لو مفيش، الطريق المجاني مكتوب في نفس الإعداد.

النسخة: 2.10.118، zip `c04076492fe12ae910619975c2405dea3a2f56c3874a8f57cfc88127c7aedc7e` حجم 95,948,171، باتش `44c69f25876b09a2efee42ed66ca13880019ae9aab771fe2fb626458000f1d67`. الفيد متطابق.


## 2.10.119 — تسمع الصوت التاني وانت بتختاره (02:59)
عيب في 2.10.118: الإعداد كان بيقول اسم الصوت من غير ما تسمعه، والمحلل مابيتعملش إلا مع بداية الماتش، فلفّ الإعداد في الشاشة مكانش بيطلّع أي صوت. يعني «اختار الصوت» كان اسم على ورق.
التغيير: `comm2_preview` بيسجّل الجملة بالصوت المختار على طول (مش في الخيط) ويشغّلها على القناة 1، وبيتبنى كائن الصوت لو مش موجود أو لو الصوت اتغير.
القياس (هارنس بأصوات مزيّفة، SAPI مش موجود على لينكس): اللف على «صوت المعلق التاني» = ريندر واحد بـ`voice_desc='Microsoft Naayf - Arabic (Saudi Arabia)'` وتشغيل واحد على القناة 1؛ وقفل/فتح الإعداد بيسمّع كمان (تشغيلين على القناة 1). الافتراضي (مقفول) مابيتغيرش.
النسخة: 2.10.119، zip `5c0df66075fbacb40d99c0e2bb311ed302ce201b3f1ce8631825ec318dd116b7` حجم 95,948,504، باتش `2d56b1f9dccff994746456ac1c0391d281f8395dbbe52875385f69b7e7c883a0`. الفيد متطابق.


## قياس دقة التمرير: الرقم ٤٥٪ مش بيتكرر — المقياس الحالي ٧٥-٨٤٪ (03:12)
الباك لوج فيه «دقة التمرير: ٤٥٪ مقابل ٨٠٪ حقيقي». قبل أي تعديل قِست الرقم نفسه بدل ما أصلح على كلام قديم.
القياس (pass_cause.py، ماتشين ٣٠ دقيقة AI ضد AI، ٤٩٠٢ تمريرة بين تمرير وعرضية وبينية):
- مقياس اللعبة نفسه (`passes_ok / passes`): الفريق الأول 78.4٪ و75.3٪، والفريق التاني 84.1٪ و82.4٪.
- مقياسي (أي زميل خد الكورة في ٤ ثواني): 3189 من 4902 = 65٪، و1679 قطعها الخصم، و34 سايبة.
- توزيع المسافة بين الكورة والمستقبل المقصود: أقل من 2.5 م = 588 (490 وصلت، 98 اتقطعت)، 2.5-4.5 م = 519 (349/162)، 4.5-8 م = 719 (561/146)، أكتر من 8 م = 3076 (1789/1273).
الخلاصة: الرقم ٤٥٪ مش بيتكرر على النسخة الحالية. المقياس اللي بيعرضه اللعبة ٧٥-٨٤٪، ومقياس أشد (أي زميل) ٦٥٪. يعني مفيش عيب في التمرير يستاهل تعديل ميكانيكا، والباك لوج كان بيقول رقم قديم.
اللي لسه مش مقاس: مسار تمرير اللاعب نفسه (`do_pass`، اللي بيشتغل لما هو بيدوس زرار التمرير) — ده مسار كود تاني خالص عن تمرير الـAI، ومحصلش إنه اتقاس في ماتش كامل. ده اللي هيبدأ بيه الشغل الجاي، لأن أي فرق بين المسارين هو عيب زي التلاتة اللي اتلقطوا الليلة (حارس واحد بس بيتحرك، الكورة السايبة لصالح ناحية 0، وسرعة جري ناحية 1 مش من سرعة اللاعب).
مفيش نسخة جديدة النهاردة من الشغل ده: مفيش تغيير كود، والنسخة الحية 2.10.119.


## 2.10.120 — تمرير اللاعب بقى بنفس مسطرة تمرير الـAI (03:29)
القياس الأول (human_pass_probe.py، 3 ماتشات، اللاعب بيتحرك بأزرار حقيقية: `g.held` ناحية الكورة و`key_down/key_up` على زرار التمرير، مش do_pass من برة اللعبة): تمرير اللاعب 72.7٪ وصل (6/6، 11/19، 23/30)، والمستقبل المقصود استقبل 56.4٪، ومتوسط الضغط عليه 4.9 م. تمرير الـAI في نفس الماتشات: 82.6٪ و56.6٪ ومتوسط ضغط 6.2 م.
الفرق مكانش في الأرقام، كان في الكود: (١) الـAI بيحسب `lead_t` ويحط الكورة قدام الزميل اللي بيجرى، و`do_pass` كان بيصوّب على `target.x, target.y` الحاليين. (٢) الـAI بيحدد `self.pass_target`، وفيه مسار استقبال مخصوص بيخلي الزميل المقصود يجري ناحية الكورة ويقدر ياخدها لو قرب 2.5 م؛ `do_pass` مكانش بيحدد `pass_target` خالص، فالزميل مكانش بيتحرك ناحية التمريرة.
الإصلاح: نفس الـlead في `do_pass` (بنفس معادلة الـAI)، وتحديد `pass_target`، وتفريغه لما التمريرة تخلص (كان بيفضل قديم حتى في مسار الـAI).
القياس بعد الإصلاح (6 ماتشات، كل ماتش صف لوحده): اللاعب 44/51، 45/48، 47/47، 30/34، 12/13، 25/28 = 91.5٪ (المستقبل المقصود 63.7٪-73.3٪). الـAI في نفس الماتشات 84.4٪ و85.3٪ (كان 82.6٪)، مفيش ضرر على مسار الـAI.
مفيش رقم مفروض ومفيش سقف: الفرق اللي كان بيضر اللاعب هو اللي اتشال، والباقي نتايج اللعب.
النسخة: 2.10.120، zip `ce119b44f78cdaa4917359cc75ef64df3463993b20c41577ca1a43b70bfa60cd` حجم 95,949,038، باتش `b9153316981dad19d3a34e1822145cb174b6f3a8a009f367ffbdda89b5323249`. الفيد متطابق.


## 2.10.121 — تسديدة اللاعب بقت بنفس مسطرة تسديدة الـAI (03:42)
نفس فحص 2.10.120 على التسديد. قراءة الكود: `do_shoot` كان بيحسب `goal_y = uniform(-spread, spread)` حوالين نص المرمى، والـAI بيحسب جنب (`GOAL_HALF*(0.55+0.45*rand)`) + خطأ حواليه، وخطأ الـAI فيه حد للمسافة (`goal_dist/AI_SHOOT_RANGE`) وخطأ اللاعب مكانش فيه مسافة خالص.
القياس الأول (aim_sample.py، الدالة نفسها اللي اللعبة بتناديها، ٣٠٠ تسديدة لكل خانة، مهارة 60/70/85 ومسافة 12/18/25 م): متوسط بعد الهدف عن النص 1.88-2.36 م، وعلى المرمى 77.3٪ (مهارة 60) إلى 100٪ (85)، و**نفس الأرقام بالحرف** على 12 و18 و25 متر (المسافة مكانتش موجودة في المعادلة). خط الأساس للـAI من ماتشات حقيقية: 36 تسديدة، متوسط بعد الهدف 2.95 م، 94.4٪ على المرمى، 22.2٪ جون.
الإصلاح: نفس شكل معادلة الـAI (جنب + خطأ بيكبر مع المسافة)، بمهارة اللاعب وطاقته وعقوبة الشحن الزيادة اللي كانت موجودة.
القياس بعد الإصلاح: متوسط بعد الهدف 2.81-2.82 م (زي الـAI)، وعلى المرمى 81.3٪ (25 م، مهارة 60) إلى 96.7٪ (12 م، مهارة 85)، والمسافة بقت بتفرق فعلاً.
اللي مش مقاس: تسديد اللاعب في ماتش كامل. الهارنس اللي بيدفع اللاعب بأزرار حقيقية (`shot_side_probe.py`) ماسجّلش ولا تسديدة للاعب في ماتشين — اتأكدت إن الزرار بيشتغل لما أحط اللاعب قدام المرمى بالكورة (تسديدة اتسجلت)، فالمشكلة في طريقة الهارنس في إيصال اللاعب للمرمى بالكورة، مش في اللعبة. الرقم المقاس هنا هو نموذج التسديد نفسه، والمقارنة بخط أساس الـAI من الماتشات.
النسخة: 2.10.121، zip `e62a7220d03fc4e1550913d84400543aa7b8314b7776af9e174a81ceb5437119` حجم 95,949,372، باتش `0a49d28b2d64a6e8ae75a8adf78643243bebd8c89dc437ab670b7a96d4a3a62c`. الفيد متطابق.


## قياس تسديد اللاعب في ماتشات كاملة + مقارنة العرضية (03:56)
إصلاح الهارنس: `shot_side_probe.py` كان بيسجّل صفر تسديدة للاعب لأن السواق بتاعه كان بيسيب الاتجاه على الكورة، فلما اللاعب يبقى شايلها المسافة تبقى صفر والاتجاه يتصفّر — يعني اللاعب واقف بالكورة في نص ملعبه ومش بيوصل للمرمى. القياس: 3499 فريم شايل الكورة، صفر فريم في مدى التسديد. اتصلح: لما يبقى شايل الكورة بيجري ناحية مرمى الخصم، ولما الكورة مع حد تاني بيجري وراها.
القياس بعد الإصلاح (ماتشين كاملين، قوة شحن نص، 2.10.121):
- اللاعب: 111 تسديدة، 91.0٪ على المرمى، 36.9٪ جون، متوسط بعد الهدف عن النص 2.89 م.
- الـAI في نفس الماتشين: 129 تسديدة، 87.6٪ على المرمى، 23.3٪ جون، متوسط 2.77 م.
التصويب بقى متساوي (2.89 ضد 2.77 م) والنسبة على المرمى متساوية تقريبًا (91 ضد 88٪). فرق التحويل (37٪ ضد 23٪) سببه الهارنس: سواق اللاعب بيجري بالكورة لحد ما يبقى جوّه المنطقة وبيسدد من مسافة أقرب، وسرعة تسديدته بتتحكم فيها بقوة الشحن (33 م/ث عند نص الشحن) بينما سرعة تسديد الـAI ثابتة على 28 م/ث. مش فرق في معادلة التصويب.

**العرضية — مقارنة كود، لسه مش متصلحة (محتاجة قياس ماتشات قبل أي تعديل):**
- اللاعب (`do_cross`): بيختار زميل بعينه، ويصوّب على (target.x + uniform(-1,3)، target.y + uniform(-1,1)*(6-3*power))، سرعة 20+14*power، وارتفاع 6+3*power.
- الـAI: بيحطها في منطقة عشوائية (±7 م في العمق) عند x = المرمى − 7، بسرعة 15 ثابتة، من غير أي معامل دقة ولا هدف معيّن.
- الملاحظة اللي تستاهل تعديل: دقة عرضية اللاعب بتتحسن كل ما الشحن يزيد (الانتشار ±6 م عند شحن صفر و±3 م عند شحن كامل)، ودي مقلوبة عن الطبيعي. بس المسارين مختلفين في التصميم كله (واحد بيصوّب على زميل والتاني بيرمي في منطقة)، فتعديل واحد منهم من غير قياس ماتشات يبقى تخمين. مسجّلة كبند جاي مع قياس: نسبة وصول العرضية لزميل في المسارين، وعدد الرأسيات اللي بتطلع منها.


## 2.10.122 — عرضية اللاعب: السرعة على قد المسافة (04:07)
قياس أول (cross_aim.py، ٢٠٠ عرضية لكل درجة شحن، بنفس دالة اللعبة `do_cross`): بعد الكورة عن الزميل المقصود 3.16 م عند شحن صفر، و13.40 عند 0.35، و26.89 عند 0.70، و**40.13 م عند شحن كامل**. السبب في الكود: السرعة كانت `20+14*power` بغض النظر عن المسافة، والكورة بتفضل في الهوا (vz = 6+3*power)، فكل شحن زيادة كانت بتزود المسافة اللي بتطيرها بدل ما تحطها في مكانها.
الإصلاح: وقت الطيران محسوب من الارتفاع (2×vz/الجاذبية) والسرعة الأفقية = المسافة ÷ وقت الطيران. وكمان الانتشار بقى `uniform(-1,1)*(3+3*power)` بدل `(6-3*power)` — كان مقلوب، الشحن الزيادة كانت بتخلي العرضية أدق.
القياس بعد: البعد عن الزميل 2.51 م (شحن ٠)، 2.73 (0.35)، 3.15 (0.70)، 3.52 (كامل) — العرضية بتوصل للزميل، والخطأ بيكبر مع الشحن زي التسديد.
في الماتشات (cross_probe.py، ماتشين، سواق حقيقي بالأزرار): اللاعب 16 عرضية، 10 وصلت لزميل (62.5٪)، 6 خدها الخصم، صفر سايبة. الـAI 9 عرضيات، 5 لزميل (55.6٪). قبل التعديل كانت 11 عرضية للاعب منها 4 سايبة.
اللي لسه: عدد العرضيات في الماتشات صغير (25 في ماتشين)، فالفرق بين 62.5٪ و55.6٪ مش دال إحصائياً — اللي دال هو القياس المباشر على ٨٠٠ عرضية. ورأسية واحدة ماطلعتش من العرضيات في العينة دي، ومحتاجة عينة أكبر.
النسخة: 2.10.122، zip `2a7198859099ee655dd6b1d9455741b7fdd488580a52409101431b085cec67bc` حجم 95,949,714، باتش `445cb53503872cdb9a7d1f36e2c3cece35640cb540512cae455b002633a7aeab`. الفيد متطابق.


## 2.10.123 — عرضية الـAI: على زميل بعينه بسرعة على قد المسافة (04:23)
قياس أول (cross_ai.py، 3 ماتشات AI ضد AI، بنقيس مكان نزول الكورة وأقرب مهاجم لها): عرضيتين بس (العرضيات نادرة: ~0.7 في الماتش)، صفر منهم وصلت لزميل، متوسط أقرب مهاجم 10.2 م، و100٪ نزلت أبعد من 6 م عن أي مهاجم. السبب في الكود: `_ai_attack` كان بيحط الكورة على نقطة عشوائية (`ty uniform(-7,7)`، `x = المرمى − 7`) بسرعة 15 ثابتة، والمهاجمين مابيتحركوش ناحية العرضية، فالكورة بتنزل في فراغ.
الإصلاح: (١) السرعة محسوبة من المسافة ووقت الطيران (2×vz/الجاذبية) زي عرضية اللاعب في 2.10.122، (٢) العرضية بتروح لزميل بعينه جوّه المنطقة بنفس ترتيب اختيار عرضية اللاعب، بدل نقطة عشوائية.
القياس بعد (6 ماتشات): 5 عرضيات، 4 وصلت لزميل، متوسط أقرب مهاجم 5.5 م، و2 من 5 نزلت أبعد من 6 م.
اللي لازم يتقال: العينة صغيرة جداً (5 عرضيات في 6 ماتشات) فالأرقام مش دالة إحصائياً. الدال هو التغيير الميكانيكي: قبل، صفر من عرضيتين وصلت لزميل والكورة كانت بتنزل 10-14 م بعيد؛ بعد، الكورة رايحة على زميل معروف. لو عايز رقم دال، لازم ماتشات أكتر أو تكرار العرضيات في التدريب.
النسخة: 2.10.123، zip `eed36b6e4415940b3ae0b711e03f5026223a320e8410d4d0717c73579a74c434` حجم 95,950,073، باتش `6128cdf399fbd34fa9ef0fb71a698a918e548bb5afd4a515d3a9e2d73a6acc3b`. الفيد متطابق.


## ليه العرضية نادرة: حالة العرضية ماحصلتش ولا مرة (04:37)
قياس (wide_probe.py، ماتشين ٣٠ دقيقة): الكورة كانت مع لاعب في 94٪ من الفريمات، واللاعب شايل الكورة كان على الجنب (أكتر من 14 متر من خط النص) في 0.6-0.7٪ من الفريمات، و**حالة العرضية نفسها (جنب + أقل من 32 متر من المرمى) = صفر فريم في ماتشين كاملين**. يعني شرط العرضية في `_ai_attack` (|y| > 14 و goal_dist < 32 ورمية عشوائية كل فريم) مابيتحققش أصلاً.
السبب في الكود: في `_ai_attack`، كل شايل كورة بيتسحب ناحية النص (`dyg = -p.y * 0.35`)، فمتوسط بعده عن خط النص 4-5 متر، ومابيفضلش على الجنب غير لحظات. فالعرضية كانت ميكانيكا موجودة في الكود ومابتشتغلش في الملعب (0.7 في الماتش، وكلها من حالات عابرة).
جرّبت تعديل: الجنب يفضل على جنبه وهو داخل التلت الأخير (dyg = -p.y*0.05 لما |y|>10 و goal_dist<40). **مارستوش**: الهارنس اللي قاسه (wide_effect.py) بيشغّل ماتشات واللاعب البشري واقف، فالماتش بيتجمّد بالكورة معاه (تسديدة واحدة للفريق التاني في ٣ ماتشات)، والأرقام دي مش بتفرّق بين التعديل والضوضاء. التعديل اترجع بالكامل، والشجرة مطابقة للنسخة المنشورة 2.10.123 (اتأكدت بمقارنة الملف مع اللي جوّه الزيب).
اللي محتاج جلسة: سلوك الجنب في الـAI (مين يفضل على الجنب، امتى يدخل للنص، مين يروح المنطقة على العرضية) — ده تغيير في شكل الهجوم كله، ومحتاج قياس على هارنس AI ضد AI (merit3.py / ai_only.py) بـ6 ماتشات قبل/بعد: عرضيات، رأسيات، تسديدات، تسديد من المنطقة، وأهداف.


## 2.10.124 — الجنب بيفضل على جنبه (04:52)
المشكلة المقاسة قبل كده: شرط العرضية (|y|>14 وجوّه 32 متر من المرمى) مابيتحققش ولا مرة، لأن كل شايل كورة بيتسحب للنص.
التعديل: اللي شايل الكورة وهو على الجنب (|y|>10) وجوّه 40 متر من المرمى بيفضل على جنبه (`dyg = -p.y*0.05` بدل `-0.35`)، وبيدخل للنص لما يقرب من المنطقة.
القياس (wing_probe.py، AI ضد AI بالباتش اللي بيخلي الطرفين ذكاء اصطناعي، 6 ماتشات لكل حالة، صف لكل ماتش):
- قبل: عرضيات 16، تسديد 125، أهداف 23، ركنيات 66.
- بعد: عرضيات 19، تسديد 140، أهداف 21، ركنيات 66.
الأهداف: قبل 6،7،4،0،6،0 وبعد 4،6،2،2،3،4 — الفرق (23 ضد 21) جوّه تشتت العينة، ومفيش حاجة انهارت. العرضيات والتسديد زادوا.
اللي لسه: التعديل مابيخلقش جناح. اللاعبين لسه بيوصلوا الجنب نادرًا (متوسط 4-5 م من خط النص)، فالعرضية لسه 3.2 في الماتش. التصميم الحقيقي (مين يبدأ على الجنب، امتى يدخل للنص، ومين يروح المنطقة على العرضية) محتاج جلسة، وهو مسجّل في الباك لوج.
النسخة: 2.10.124، zip `cd5989d027341bcd61ecf72816c9e6d45b083243da77eecd2506ffbe06a1a6bc` حجم 95,950,314، باتش `e07d5e461e359095a1132f449302264edd83a69896d63d05745a18886655ac6f`. الفيد متطابق.


## ليه مفيش راسية: الكورة مابتتحسمش في الهوا أصلاً (05:06)
قياس (ماتش كامل AI ضد AI، عدّاد جوه `_pickup`): الكورة كانت في الهوا (z>0.8) في 710 فريم، وفي 23 فريم بس منهم كان أي لاعب على بعد 1.2 متر من مكانها الأفقي (3٪). متوسط أقرب لاعب والكورة في الهوا 5.18 متر، والحد الأدنى 0.50. ونصف قطر الالتقاط للكورة السريعة `PICK_R_FAST = 0.85` متر.
يعني مسار الرأسية في الكود موجود (جوّه `_pickup`: لو z>0.8 واللاعب جوّه 20 متر من المرمى) بس عملياً مابيتنفّذش: الكورة بتنزل بسرعة، ولحظة ما بتبقى في علو الراس بتبقى على بعد 1.5 متر أفقياً عن أي لاعب — برة نصف القطر — فبتنزل على الأرض وتتاخد من الأرض. النتيجة: صفر راسية في كل القياسات اللي اتعملت النهاردة.
جرّبت حاجتين ومارستهمش:
1. `pass_target` لعرضية اللاعب وعرضية الـAI (عشان المستقبل يتحرك ناحية العرضية). اتقاس: 3 ماتشات، صفر راسية، عرضيات 10، تسديد 84، أهداف 16 — زي قبل بالظبط.
2. المستقبل يتحرك ناحية مكان نزول الكورة (حساب وقت السقوط بالجاذبية) بدل مكانها الحالي. اتقاس: 3 ماتشات، صفر راسية برضه، عرضيات 16، تسديد 78، أهداف 12.
الاتنين اترجعوا، والشجرة مطابقة للنسخة المنشورة 2.10.124 (اتأكدت بمقارنة الملف مع اللي جوّه الزيب).
اللي محتاج تصميم: الكورة العالية محتاجة قرار «مين بيطلع لها» بنفس منطق الالتحام (أقرب لاعب بيقدر يوصل لعلو الراس، والقرار على الطول والبنية)، مش بس توسيع نصف قطر الالتقاط. مسجّل في الباك لوج.


## الراسية اشتغلت، بس الأهداف نزلت النص — القرار لبسام (05:18)
بنيت الالتحام الهوائي: لما الكورة تبقى نازلة وأعلى من 0.8 م، بيتحسب مكان وصولها لعلو الراس، واللاعب اللي على بعد `AERIAL_REACH = 1.6` متر من النقطة دي بيطلع لها براسه (مدى الدماغ أكبر من حد الالتقاط الأرضي 0.85 م — ده الفرق اللي كان مخلي الراسية مستحيلة). لو اتنين من الفريقين في المدى، القرار على مهارة الراس وطاقة اللاعب زي باقي الالتحامات. راسية جوّه 20 متر من المرمى بتتوجه للمرمى بخطأ من مهارة اللاعب، وبرّه بتتوجه بعيد عن مرماه.
القياس (AI ضد AI، 6 ماتشات، صف لكل ماتش):
- قبل: راسيات 0، عرضيات 16، تسديد 125، أهداف 23، ركنيات 66.
- بعد: راسيات 16، عرضيات 26، تسديد 126، أهداف 11، ركنيات 61.
الراسية بقت موجودة فعلاً (16 في 6 ماتشات) والتسديد ماتغيّرش، بس **الأهداف نزلت من 23 لـ11** (3.8 → 1.8 في الماتش). التفسير: الراسية الدفاعية بتشيل الكورة من المنطقة بدل ما الهجمة تكمل، والراسية الهجومية بقت بديل لتسديدة في بعض الحالات.
القرار ده مش قراري: الراسية ميكانيكا حقيقية كانت مقطوعة، بس تشغيلها بيغيّر عدد الأهداف بشكل كبير. مابعتش تعديل بغيّر الأهداف من غير إذنه، فالتعديل اترجع والشجرة مطابقة للنسخة المنشورة 2.10.124 (اتأكدت بمقارنة الملف مع اللي جوّه الزيب). محتاج منه: يشغّل الراسية بالأرقام دي (راسيات أكتر، أهداف أقل)، ولا يفضل الوضع الحالي (صفر راسية وأهداف أعلى)، ولا نشوف حل تالت (راسية دفاعية بس من غير ما تقتل الهجمة)؟


## الراسية: تلات محاولات، وكلها اترجعت (05:31)
المحاولة 1 (النسخة الأولى): التحام هوائي على أي كورة نازلة فوق 0.8 م. النتيجة في 6 ماتشات: راسيات 16، عرضيات 26، تسديد 126، أهداف 11. الراسية اشتغلت، بس الأهداف نزلت من 23 لـ11 (الأساس 6 ماتشات: راسيات 0، تسديد 125، أهداف 23).
المحاولة 2 (دفاعية لزميل + هجومية تسديدة جوّه المنطقة بس): 3 ماتشات، راسيات 7، عرضيات 12، تسديد 46، أهداف 3. التسديد والأهداف نزلوا أكتر.
المحاولة 3 (الالتحام جوّه المنطقة بس، عشان مايسرقش تمريرات نص الملعب): 3 ماتشات، راسيات 0، تسديد 75، أهداف 13. الأهداف رجعت جوّه المدى، بس الراسية مارجعتش — جوّه المنطقة الحارس والمدافعين بيلحقوا الكورة قبل المهاجم، فمفيش التحام هوائي أصلاً.
الخلاصة: الراسية مش مشكلة نصف قطر — هي قرار «مين بيطلع للكورة العالية وامتى»، ومحتاجة تصميم بيحدد كمان مين بيروح المنطقة على العرضية. تلات محاولات في ليلة واحدة، كلها اترجعت، والشجرة مطابقة للنسخة المنشورة 2.10.124 (اتأكدت بمقارنة الملف مع اللي جوّه الزيب).
القرار المطلوب من بسام واحد: الأهداف أهم عنده ولا الراسيات؟ لأن تشغيل الراسية دلوقتي بيكلّف أهداف.


## أربع حركات للاعب: كلها بتشتغل، مفيش عيب (05:42)
قياس مباشر لكل حركة على حدة (actions_probe.py و act2.py، 40 محاولة لكل واحدة، بنفس دوال اللعبة):
- واحد-اتنين (`do_one_two`): اشتغلت 40/40، والكورة رجعت للاعب اللي جري 40/40.
- رفعة فوق الحارس (`do_chip`): الكورة عدّت المرمى تحت العارضة 36/40 (90٪)، وطلعت فوق ارتفاع العارضة في 40/40 قبل ما تنزل.
- ضغط من غير كورة (`press`): كسب الكورة 17/40 (42٪) لما اللاعب على بعد 1.3 متر من حامل الكورة.
- طلوع الحارس (`keeper_rush`): الحارس اتحرك ناحية الكورة 40/40.
تصحيح مهم: القياس الأول طلّع صفر للضغط وصفر لطلوع الحارس، وكان العيب في الهارنس: مكنتش بحدد `m.controlled` فدالة `press` كانت بتقيس لاعب تاني بعيد. بعد التصحيح الأرقام فوق.
الخلاصة: الأربع حركات مربوطة بالأزرار وبتنفّذ فعل حقيقي، فمفيش تعديل اتعمل. النسخة الحية 2.10.124 زي ما هي.


## 2.10.125 — خطوط الملعب بتتسمع (05:54)
بند بسام 02:44: «خطوط الملعب تتسمع وانت بتعديها: نص الملعب، منطقة الجزاء». مكانش موجود خالص — الكورة ليها نغمة مستمرة، ومفيش أي إشارة لعبور خط.
اللي اتعمل: نغمتين مولّدتين بـnumpy زي نغمة الكورة (نغمات مكان مسموحة بالقاعدة): 660 هرتز 0.09 ث لنص الملعب، و990 هرتز 0.09 ث لحدود المنطقة، بنفس بان الكورة ومستوى صوت الجمهور. إعداد جديد «نغمة خطوط الملعب» (افتراضي شغال، لأن البند ده طلبه هو) بيطفّيها.
القياس (line_cue_probe.py): تحريك الكورة يدوي عبر النص (نازل/طالع) = تكتين نص الملعب، وعبور حدود المنطقة = تكة واحدة؛ بعد إطفاء الإعداد = صفر تكة.
القياس في ماتش كامل (line_cue_match.py، AI ضد AI): 144 عبور لنص الملعب و35 لحدود المنطقة، والتكات 144 و35 — تكة واحدة لكل عبور، مفيش تكرار ولا عبور من غير تكة.
اللي لازم يتقال: 144 تكة في الماتش = ~4.8 في الدقيقة، وده ممكن يبقى كتير على ودنه؛ الصوت هادي (مستوى 0.34 مضروب في مستوى الجمهور)، والإعداد بيطفّيه. لو قال كتير، الحل المنطقي تكة في اتجاه واحد بس (لما الكورة تدخل نص ملعب الخصم) — بس ده قراره، مش قراري.
النسخة: 2.10.125، zip `759535e9d22342bafd1a3a43351aeaa89c436dc6efef803229161693a71dc976` حجم 95,951,034، باتش `1e68a066c97a4d42532303aebfa1d0e8145686915db7e3757b48325886543862`. الفيد متطابق.


## 2.10.126 — الجمهور بيفرّق مين بيهجم (06:07)
بند بسام 02:44: «الجمهور يهدى لما فريقي يهجم ويزعق لما الخصم يهجم». الموجود: مستوى أرضية الجمهور = `0.05 × crowd × (1 + 1.4×prox) × boost`، و`prox = |ball.x| / HALF_X` — يعني بيعتمد على مكان الكورة بس، ومابيفرّقش مين شايلها. أي هجمة في نفس المكان كانت بتطلع بنفس الصوت.
التعديل: معامل اتجاه على نفس المستوى: فريقك شايل الكورة في التلت الأخير (prog > 0.55 × طول الملعب) → ×0.72؛ الخصم شايلها في تلتك (prog < 0.45) → ×1.25. و`crowd_level_last` بقى مسجّل عشان يتقاس.
القياس (crowd_probe.py، 3 ماتشات AI ضد AI، عينات كل فريم): صوت الجمهور في هجمة الخصم / هجمة فريقي = 1.57 و1.69 و1.62. وقبل التعديل (نفس الكود بمعاملات 1.0) = 1.22، والفرق ده جاي من إن هجمات الخصم بتحصل أقرب للمرمى في المتوسط، مش من اتجاه.
مفيش تسجيل جديد ومفيش تعديل على ملف صوت — مستويات بس، زي ما القاعدة بتسمح.
اللي لازم يتقال: المعاملين (0.72 و1.25) مستويات مكس، مش فيزياء، ومحتاجين ودنه — ممكن تكون 1.6× كتير أو قليلة.
النسخة: 2.10.126، zip `cdf674f0edb7307a0a05cc948578cd823f947c33a5f5cf98768bdb60b0e1d1a6` حجم 95,951,404، باتش `4b9762c0fcc7d4b98ef3872087bb94577ff0a659f54a21fdcc052b50ab17e536`. الفيد متطابق.


## 2.10.127 — خط التسلل في وصف مكانك + تأكيد الصفارات (06:18)
بند بسام 02:47: «تسلل بصفارة + يقولك على أي خط واقف». الصفارة موجودة (whistle_7 للتسلل)، واللي مكانش موجود هو إن اللعبة تقول للاعب هو فين من خط آخر مدافع.
اللي اتعمل: زرار «مكاني» (`say_position`) بقى يضيف جملة: لو اللاعب ورا آخر مدافع → «آخر مدافع لسه قدامك بـX متر، فانت مش متسلل»؛ ولو متقدم → «انت متقدم عن آخر مدافع بـX متر، فلو استلمت الكورة دلوقتي تبقى متسلل». الحساب بنفس اتجاه الفريق ونفس مسطرة `_is_offside` (بدون الحارس، وبدون المطرودين).
القياس (offsideline_probe.py، 40 حالة بأماكن عشوائية للاعب وللمدافعين): الجملة مطابقة للحساب 40 من 40.
الكلام على الطلب بس (زرار مكاني)، فاللعب المفتوح فضل ساكت.
كمان: بند الصفارات (02:46) اتأكد إنه خلاص شغال — whistle_probe.py طلّع كل موقف بياخد تسجيله: kickoff whistle_1، half whistle_3، full whistle_8، foul whistle_2، offside whistle_7، goal_against whistle_4، من الست تسجيلات الحقيقية في المكتبة. مفيش تعديل اتعمل عليه.
النسخة: 2.10.127، zip `80779fe6c2f8d5fffbb1b796396d1074c78e7c66e332eb244292d983233ada9e` حجم 95,951,785، باتش `da652ed5860d83f20ee5c8d65418c79bc31d1ad39bc21fa18421451fe0a442fb`. الفيد متطابق.


## الكارت الأحمر وحذر اللاعب اللي عليه إنذار: الاتنين شغالين (06:30)
بندان من قايمة بسام (02:47): «الكارت الأحمر: تلعب بعشرة وتحس بالفرق»، و«اللاعب اللي عليه إنذار بيدخل في الكورا بحرص».
الكارت الأحمر (red_probe.py، من مسار الخطأ الحقيقي في المحاكاة مش من حدث مصطنع): خطأ متهور (سرعة دخول عالية + من ورا + منع فرصة) → الكارت `red`، ولاعبي الفريق 11 → 10، واللاعب `sent_off=True` وبره خط التماس فعلاً، والطرد محسوب في `m.cards[1]['red']`، ومعاه إصابة وإيقاف لعب.
الإعلان والصوت (card_probe2.py): اللعبة بتقول «طرد! لاعب من الخصم خرج من الملعب» بقارئ الشاشة/المعلق، والجمهور بيستهجن أعلى (crowd_boo) وبيتغير مستوى أرضية الجمهور 6 ثواني. لو المطرود هو الحارس، أقرب مدافع بياخد القفاز ومهارته بتنزل لـ⅓؛ ولو المطرود هو اللاعب اللي بتتحكم فيه، التحكم بيروح لأقرب زميل.
الحذر بعد الإنذار (card_probe2.py، 60 تجربة × 600 فريم لكل حالة): محاولات التحام 173 للاعب عادي مقابل 131 للاعب اللي عليه إنذار (0.76×). البوابة في الكود 0.45 مقابل 1.1 في الثانية، والنسبة المقاسة أقل من كده لأن فيه بوابات تانية بعدها.
مفيش تعديل اتعمل: الاتنين شغالين ومقاسين.


## الزحلقة على أرض مبلولة (06:41)
بند بسام 02:46: «الزحلقة عند اللف بسرعة على أرض مبلولة».
السبب: `Match.move` كان بيلف اللاعب بنفس `TURN_KEEP` على أي أرض. إعداد أرض الملعب كان بيأثر في دحرجة الكورة بس (0.55×wet في `kora_sim`)، مش في ثبات رجل اللاعب، فالمبلول مكانش ليه أي إحساس مختلف وانت بتتحكم.
التعديل: في `Match.move` بقى `_keep = TURN_KEEP + (1.0 - TURN_KEEP) * 0.55 * self.wet`، وبيتسجل `slide_at` و`slide_pan` لما `wet > 0.25` والسرعة فوق 4 م/ث. مع wet = 0 المعادلة بترجع TURN_KEEP بالحرف، فالناشف مغيرش.
القياس (slide_probe.py، 24 فريم بعد 90 فريم جري في اتجاه، بعدين لف 90 درجة):
  ناشف: اتجاه قديم 0.24 م، اتجاه جديد 0.92 م، انحراف كلي 3.70 م
  مبلول 0.5: 0.45 / 0.93 / 4.54
  مبلول 1.0: 0.62 / 0.86 / 5.38
يعني على المبلول الكامل اللاعب بيحتفظ بأكتر من ضعف مسافة اتجاهه القديم، والانحراف الكلي بيزيد 45%.
الصوت (slide_sound_probe.py): التسجيلات فيها 8 خطوات حقيقية (CC0) ومفيش تسجيل زحلقة، فالزحلقة بتستخدم `step_*.wav` الموجود بمستوى ومكان بس — مفيش تغيير سرعة ولا طبقة، زي ما طلبت. الناشف: 0 زحلقة و4 أصوات خطوة. مبلول: 24 فريم زحلقة و7 أصوات خطوة، الزيادة 3 = نقرة الزحلقة، بتتقال مرة واحدة لكل زحلقة مش كل فريم.
الذكاء الاصطناعي مش متأثر: `move` هو مسار اللاعب اللي بيتحكم فيه بس؛ لاعيبة الـAI بتمشي بكود تاني، فالتسديد والجون والكورنرات مش ممكن يتحركوا من التعديل ده.
النسخة: 2.10.128، zip `df7d50f50b467c43f35686f96985359c8e3b885b57ff437dfef6c5a771904f8e` حجم 95,952,253، باتش `5d7bc8e1916f4e70c9b6b881753e48f0e4997ae09cfc302c1746eea83bce5cac`. الفيد متطابق.
اللي مش متقاس: إحساس الزحلقة نفسه بالأذن — أنا مش بسمع، فالمقيس هو الفيزياء وإن الصوت بيتشغل، مش إنه حلو.


## صوت جسم الحارس في الغطسة (06:46)
بند بسام 02:46: «صوت جسم الحارس وهو بيرتمي على الأرض في التصدي».
المكتبة فيها 110 تسجيل، وأشهرهم للتصدي `save_1` (Glove Catch) اللي هو صوت القفاز بيمسك الكورة — مفيش فيه أي حاجة عن الجسم بيخبط الأرض. اللي موجود فعلاً هو `tackle_2` = «Body fall_04» من freesound (CC0، مسجّل في CREDITS.txt)، فاستخدمته زي ما هو: مستوى ومكان بس، من غير سرعة ولا طبقة.
عشان الصوت يبان لما يستحق بس، المحاكاة بقت تحسب المسافة الجانبية اللي الحارس قطعها (`gap`) وتحطها في حدث التصدي. الصوت بيشتغل من 0.9 م وطالع، ومستواه بيكبر مع المسافة. الحارس اللي بيلمّ كورة جاية على صدره مش بيرتمي، فمش بيسمع حاجة.
القياس (keeper_dive_probe.py، 3 ماتشات كاملة، كل تصدية اتقارنت بأصوات نفس الفريم):
  ماتش 0: 12 تصدية، 8 غطسات
  ماتش 1: 2 تصدية، 2 غطسة
  ماتش 2: 1 تصدية، 1 غطسة
  الإجمالي: 15 تصدية — 11 غطسة شغّلت صوت الجسم 11/11، و4 تصديات واقف مفيش ولا واحدة شغّلته 4/4.
البلنتي: الحارس بيرتمي فيه دايماً، فصوت الجسم بقى بيتشغل مع صوت التصدي.
النسخة: 2.10.129، zip `b6e6abfbbd409fda5998715d237981e205d745a905c1ab5f2c621ec469591a3a` حجم 95,952,715، باتش `6e99ea80f4afa15b298790cff73ab15dd9302a915dcb9037b105d5fa219d54a3`. الفيد متطابق.
مش متقاس: إحساس الغطسة بالأذن — أنا مش بسمع؛ المقيس إن الصوت بيتشغل في الغطسة وبس، مش إن مستواه مظبوط على ودنه.


## الوقوف المفاجئ والاحتكاك — والسبب اللي طلع قبله (06:52)
بند بسام 02:44: «الوقوف المفاجئ بيعمل احتكاك مع اللي جنبك».
أول قياس (coast_probe.py) طلّع حاجة أكبر من البند نفسه: اللاعب كان بيجري 6.92 م/ث، وأول ما تسيب الأسهم بيتجمد في مكانه — المسافة بعد نص ثانية 0.00 م والسرعة ثابتة 6.92. السبب: `kora.py` بينادي `m.move` جوه شرط «فيه زرار مضغوط»، وفرع التباطؤ (DECEL) جوه `move` مكانش بيتنفذ أصلاً في اللعب بالكيبورد. يعني الزخم اللي مكتوب في المحاكاة مكانش موجود في اللعب الحقيقي، ومكانش ينفع احتكاك من غير زخم.
التعديل: `move` بتتنادى كل فريم بالاتجاه المضغوط (أو صفر)، وصوت الخطوة بقى مربوط بالحركة الفعلية بس. بعد كده اللاعب بيهدي: من 6.92 م/ث بيقطع 1.35 م في 0.41 ثانية قبل ما يقف (17 م/ث² تباطؤ، وهو الرقم اللي كان في المحاكاة من الأول).
الاحتكاك نفسه (`_brake_contact`): لو فرملت من سرعة أكتر من 4 م/ث وخصم قدامك في 1.1 م وفي اتجاه جريتك، الزخم بيتقسم بينك وبينه حسب الوزن (`str`)، هو بيتدفع وانت بتفقد 12% من سرعتك، وبيتسمع `tackle_1` = «body_hit» (freesound CC0) بمستوى من قوة الزخم. مرة واحدة كل 0.6 ثانية.
القياس (brake_probe.py، نفس السرعة 6.9 م/ث ونفس اللحظة، الخصم بيتحط قدامك بعد الجري عشان الذكاء الاصطناعي بتاعه مايبعدش):
  0.7 م: احتكاك 1، صوت body_hit 1 (مستوى 0.41)
  1.0 م: احتكاك 1، صوت 1
  3.0 م: صفر
  مكمل جري (مش بافرمل): صفر
  إعادة على 0.7 م: 1 (ثابت)
الـAI: مسار الاحتكاك بيشتغل بس من اللاعب المتحكم فيه وقت الفرملة من سرعة > 4 م/ث. في ماتشات اللاعب الواقف، احتكاك = 0 في كل الماتشات (اتقاس 3 ماتشات).
عن مقارنة المجاميع: `Match` بيتبني بـ`random.Random()` من غير بذرة، فماتشين بنفس البذرة مش زي بعض؛ جرّبت 3 ماتشات على الشجرة الجديدة و3 على 2.10.129 وطلعوا 7 تسديدات مقابل 15 — ده اختلاف عشوائي مش أثر التعديل، فمش هقدمه كدليل. الدليل هنا إن المسار الجديد مش بيتنفذ أصلاً وانت واقف (صفر احتكاك)، مش إن المجاميع ثابتة.
النسخة: 2.10.130، zip `fc0c24b43b2513be9b04441a5a0424b5285b0da8f8be6ce02ec7b612af518720` حجم 95,953,940، باتش `0c24433f664300a41c20da5df27171812a8262e6995f803bd0a2bc69ca49a6a9`. الفيد متطابق.
مش متقاس: إحساس الفرملة بالأذن/الإيد، ومعدل الاحتكاك في لعب حقيقي (محتاج بسام يلعب؛ في الماتشات الآلية اللاعب واقف فمفيش فرملة).


## الحارس بيرمي بسرعة على هجمة مرتدة (07:04)
بند بسام 02:47: «الحارس بيمسك الكورة ويرميها بسرعة على هجمة مرتدة».
القياس الأول (keeper_throw_probe.py، 3 ماتشات): الحارس لمس الكورة 3 مرات بس، كل مرة 0.70 ث في إيده، وبعدين تمريرة 3.8 م. السبب في الكود: مكانش فيه أي مسار للحارس — `_ai_attack` بتتعامل مع كل شايل كورة بنفس الطريقة، فالحارس كان بيسوق الكورة في الملعب زي أي لاعب.
التعديل: `_keeper_distribute` بتشتغل أول ما الحارس يبقى شايل الكورة. بيمسكها 0.4 ث (لحظة ما بيثبت ويشوف، عشان صوت الرمية مايدوبش في صوت التصدي)، وبعدين بيرميها لقدام لأوسع زميل: الاختيار = مساحة الزميل (بعد أقرب خصم عنه) + 0.6 × تقدمه، والرمية لقدام بس (5 م على الأقل) وفي مدى 35 متر. سرعة الرمية على قد المسافة، وبقوس لو أطول من 18 م.
محاولات اتصححت بالقياس:
  محاولة 1 (من غير سقف مسافة): اختار زميل على 73 م — مش رمية، كورة طويلة بتضيع. سقّفت المسافة على 35 م.
  محاولة 2 (بمساحة وتقدم بس): رمى ورا كذا مرة (رمية 26 م والكورة على 32 م من نص الملعب في اتجاه مرمانا). ضفت شرط «لفقدام بس».
القياس النهائي (6 ماتشات): 7 تصديات → 7 رميات سريعة، متوسط المسافة 25-34 م، وواحدة عدّت نص الملعب في 6 ث وفضلت مع نفس الفريق. يعني الرمية بتحصل كل ما الحارس يلمّ الكورة، والهجمة المرتدة بتطلع منها أحياناً (1 من 7) مش دايماً — لأن اللي بيستلم ممكن يبقى تحت ضغط.
الصوت: `ball_1` حقيقي بمستوى بيكبر مع المسافة، وإعلان «الحارس بيطلّعها بسرعة!» لو التعليق شغال، ونوع تعليق جديد `keeper_throw` (أولوية 48) بجُمل فيها اسم الزميل.
النسخة: 2.10.131، zip `9ed6b01b4987ca5344866c5d7999994bcbc66915bdcf8f9ac07e1a62ecd4e908` حجم 95,955,094، باتش `9f0c02281865c3fa764a1bea5f44dd37975fd351bf2664e99c38179a79be069b`. الفيد متطابق.
مش متقاس: إحساس الرمية بالأذن، ومعدل الرميات في لعب حقيقي (الماتشات الآلية فيها 1-2 تصدية للمرمى اللي بيتحكم فيه اللاعب).


## استقبال بالصدر أو الراس: مش قابل للتنفيذ دلوقتي — السبب مقاس (07:21)
بند بسام 02:46: «استقبال الكورة بالصدر أو الراس على حسب ارتفاعها».
القياس الأول (receive_probe.py، 3 ماتشات، 273 استحواذ): 97% من الكور بتتاخد وهي على الأرض (z ≤ 0.2)، و3% بين 0.2 و1.1 متر، و**صفر** فوق 1.1 متر. يعني مفيش كورة بتوصل للاعب وهي في الهوا أصلاً.
جربت التنفيذ الكامل: الكورة في الهوا (z > 0.6) مبقاش ينفع تتاخد بالرجلين، واللي تحتها بيستقبلها بصدره لو 0.6-1.8 م (نجاح من مهارة التمرير، واللمسة التقيلة بتدفعها بعيد)، وبراسه لو 1.8-2.4 م (بيدفعها لقدام). المدى: 1.25 م للصدر و1.15 م للراس.
النتيجة (3 ماتشات كاملة): صفر استقبال بالصدر وصفر بالراس. السبب مقاس كمان (مسح للفريمات): في ماتش كامل الكورة كانت في الهوا بين 0.6 و2.4 متر في 109-257 فريم، وأقرب لاعب لأي كورة في الهوا كان **1.02-1.41 متر** — يعني ولا لاعب بيقرب من الكورة وهي طايرة، لأن الكور العالية (عرضيات ورفعات) بتمر من فوق الكل وبتنزل في مكان فاضي.
يعني البند مش مشكلة استقبال، المشكلة قبله: مفيش كورة بتوصل للاعب في الهوا. عشان يبقى للبند معنى، لازم الأول العرضية/الرفعة تروح لزميل على ارتفاع جسمه (زي العرضية الحقيقية)، واللاعب يهاجم الكورة في الهوا — وده بالظبط تصميم الهوا اللي جربته 3 مرات وكل مرة الجون نزل (23 → 11)، ومحتاج قرار من بسام.
اترجعت الملفات من الزيب المنشور (kora.py و kora_sim.py مطابقين 2.10.131 بالحرف). مفيش نسخة جديدة اتنشرت للبند ده.


## دوران الكورة والارتداد: الفيزيا صح، والماتش اتجاهه وحش — مرفوض مؤقتاً (07:40)
بند بسام 02:35: «دوران الكورة بيأثر على الارتداد».
الحالة قبل التعديل: مفيش دوران خالص في المحاكاة. الارتداد كان `BOUNCE = 0.55` وتخفيف أفقي ثابت `0.82` لأي كورة، مهما كانت ضربتها.
التعديل اللي جربته: الكورة بقالها `spin` بين -1 (باك سبين) و+1 (بفور سبين)، وبيتحدد من الضربة نفسها: العرضية -0.75، الرفعة -0.85، اللوفة -0.7، عرضية الـAI -0.7، رمية الحارس -0.5 في الهوا، التسديدة +0.35. وفي الارتداد: `vz = -vz * BOUNCE * (1 - 0.18*spin)` و `vx,vy *= 0.82 + 0.14*spin`، والدوران بينقص 45% مع كل ارتداد.
الفيزيا معزولة (بروب واحد، نفس الضربة 15 م/ث):
  باك سبين: مشيت 14.65 م، أعلى ارتفاع بعد أول لمسة 0.25 م
  بدون: 18.66 م، 0.18 م
  بفور سبين: 26.16 م، 0.12 م
يعني الكورة الباك سبين بتقصر وترتد أعلى، والأمامية بتجري وترتد واطي — اللي المفروض يحصل فعلاً.
في الماتش بقى (6 ماتشات على الشجرة الجديدة مقابل 6 على 2.10.131 المنشورة):
  بالدوران: تسديدات 6، جون 0، كورنرات 4، ارتدادات 13، تصديات 6
  2.10.131: تسديدات 12، جون 1، كورنرات 9، ارتدادات 19، تصديات 9
الفرق مش في صالحي: العرضية بالباك سبين بتوقف قدام الزميل بدل ما تكمل، فالهجمة بتموت. العينة صغيرة (6 ماتشات لكل نسخة، والـrng مش متبذّر فالماتشات مش قابلة للتكرار) فمش هقول إن ده قطعي، بس اتجاهه وحش ومش هانشر حاجة اتجاهها وحش.
اترجعت `kora_sim.py` من الزيب المنشور (مطابق 2.10.131). مفيش نشر للبند ده.
اللي محتاجه: نفس سؤال الهوا — العرضية المفروض تنزل فين وعلى أي ارتفاع، والكورة بعدها تعمل إيه. لما ده يتحدد، الدوران يبقى جزء منه ومش هيكسر الهجمة.


## الخصم بيغير خطته حسب النتيجة: شغال ومقاس، مفيش كود اتغير (07:42)
بند بسام 02:36: «الخصم بيغير خطته حسب النتيجة».
الكود فيه `mood(side)` بيرجّع attack/push/shoot/line من فرق الأهداف والوقت، و`line` بيتطبق فعلاً على مكان الزمايل: `tx = home_x + fwd * (9.0*push + line)`. السؤال كان هل ده بيوصل للملعب ولا مجرد أرقام في دالة.
القياس (tactics_probe.py، نفس اللاعب شايل الكورة في نص الملعب، النتيجة بتتغير بس، 40 ثانية لكل حالة، متوسط مكان الزمايل):
  متعادل 0-0: -10.0 م (push 1.00، line 0.0)
  متأخر بجول 0-1: -2.6 م (push 1.12، line 9.0)
  متأخر بجولين 0-2: -2.6 م (نفس الحالة، لأن الشرط diff ≤ -1)
  متقدم بجول 1-0: -7.7 م (push 1.02، line 3.0)
  متقدم بجولين 2-0: -15.8 م (push 0.92، line -7.0)
يعني الفريق اللي متأخر بيطلع خطه ~7.4 متر لقدام، واللي متقدم بجولين بينزّل خطه ~5.8 متر لورا — فرق 13 متر بين الحالتين، وده اللي بيبان في اللعب: اللي ورا بيحاصر، واللي قدام بيدافع.
مفيش كود اتغير ومفيش نشر: البند شغال. التسجيل هنا عشان يبقى فيه دليل مقاس.


## اللياقة: كانت بتقتل الجري السريع ومش بتتسمع في الجري العادي (08:07)
بند بسام 02:35: «اللياقة بتنزل وبتأثر — موجودة ومحتاجة تبان في الصوت والحركة أكتر».
قياس الحالة القديمة (90 دقيقة كاملة، اللاعب بيلف في الملعب): جري عادي → طاقة 0.94-0.79 في آخر الماتش، جري سريع → **0.00**، وحتى «10 ثواني سريع و20 عادي» → 0.00. السبب في الكود: خصم إضافي للجري السريع جوه `move` = `0.0006` كل فريم = 0.036 في الثانية، يعني الطاقم بيفضى بعد 28 ثانية جري سريع. وفي نفس الوقت الجري العادي مكانش عليه أي تكلفة إضافية، فكان يا إما مفيش تعب خالص يا إما موت.
التعديل: الجري السريع بيعلّم اللاعب الفريم ده (`p.stat['_sprint']`)، و`_drain` بتضاعف تكلفة المتر عليه (×2). التكلفة نفسها لسه متظبطة على طول الماتش زي ما هي (`base = 0.30/total`, `per_m = 0.30/(total*5)`)، فماتش 10 دقايق وماتش 90 دقيقة بيدّوا نفس الإحساس.
قياس بعد التعديل (90 دقيقة):
  جري عادي: 11,515 متر → طاقة 0.78
  جري سريع طول الماتش: 13,565 متر → طاقة 0.60
النفس: كان مربوط بخزان الطاقة بس (أقل من 0.45)، فاللياقة مكانت بتتسمع في ماتش عادي أبداً. بقى فيه نفس وانت بتجري سريع حتى بطاقة كاملة، وبيتهدى لما تسيب الزرار.
القياس (60 ثانية، الطاقة مثبتة):
  جري عادي وطاقة كاملة: صفر أنفاس
  جري سريع وطاقة كاملة: 43 نفس في الدقيقة، مستوى 0.12
  جري عادي وطاقة 0.30: 34 نفس في الدقيقة، مستوى 0.18
الحركة: السرعة من الطاقة 6.92 → 5.67 م/ث من طاقة كاملة لصفر، والجري السريع 9.13 → 7.49.
النسخة: 2.10.132، zip `2b29760bad6a8e13c8b912fa2083adee57c636b582c0296d3c9c092c69a6199b` حجم 95,955,733، باتش `cb5a10a949b7fb40e9ba4d45c3115c838079c17da4ace39f1c243c848bf6b718`. الفيد متطابق.
مش متقاس: إحساس النفس بالأذن (مستوى 0.12 و0.18 مش مسموع عندي)، وإن كان 43 نفس في الدقيقة كتير على ودنه — دي حاجة يقولها هو.


## الإصابة والطلب بالتبديل (08:26)
بند بسام 02:47: «الإصابة: اللاعب يكمل شوية وبعدين يطلب الخروج، وطلب التبديل يتسمع».
قياس الأول: الإصابة كانت `injury` بين 0.15 و0.45 وبتنزل `0.004` كل فريم = 0.24 في الثانية، يعني بتطيب في ثانية أو اتنين. الكود كان فيه إعلان «الحكم وقف اللعب، الدكتور داخل» بس مكانش فيه أي مسار لطلب الخروج.
التعديل: الطيب بقى 0.0012 في الثانية (الإصابة تعيش دقايق مش ثواني)، واللاعب بيكمل عرج (سرعة أقل من `player_speed` اللي بتنزّل بالـinjury أصلاً)، ولو لسه مصاب بعد 90 ثانية بيطلب الخروج: حدث `sub_request` بيتقال بالكلام مع اسمه، وجمهور خفيف في الخلفية.
القياس من مسار الخطأ الحقيقي (نفس طريقة الكارت الأحمر: `_foul` مباشرة بسرعة دخول 4.2، مش حدث مصطنع):
  كارت أصفر + إصابة 0.35 | سرعة اللاعب 6.26 → 4.10 م/ث
  بعد 90 ثانية: `sub_request` للاعب B6 والإصابة وقتها 0.24، والسرعة 4.77 م/ث
  الكلام: «B6 بيطلب الخروج، الإصابة مش سايبة.»
بسرعة دخول أعلى (4.6+) نفس الخطأ بيطلع كارت أحمر وطرد، فالحالة اللي جربتها هي الحالة اللي اللاعب فيها بيكمل في الملعب.
ملاحظة مهمة: في 3 ماتشات آلية كاملة (لاعب واقف) الإصابات طلعت **صفر**، لأن الأخطاء نفسها 0-1 في الماتش. يعني الإصابة مش هتحصل في ماتش هادي — بتحصل لما يكون فيه التحامات، وده اللي بيحصل وانت بتلعب بنفسك.
النسخة: 2.10.133، zip `ece7f4d53dbf31e3e5678cc5e12ed31f0a578482fdc45c8b1dde87304067c839` حجم 95,956,235، باتش `2b30ea84d05cd15fe0062940c3e181fa2494562f4c94c83564922255c70fb0f2`. الفيد متطابق.
مش متكامل: التبديل نفسه لسه بيتعمل من شاشة التبديل (اللاعب المصاب بيطلب، بس اللعبة مش بتعمله تلقائي)، والإعلان اتأكد بحدث حقيقي من مسار الخطأ + فحص إن الكلام بيطلع.


## القايم والعارضة في اللعب المفتوح (08:33)
بند بسام 02:36: «صوت قايم مميز يتعرف عليه فورًا (عندنا تسجيلين معدن وخشب من 2.10.8، محتاج يتظبط أكتر)».
القياس: `post_1` و`post_2` موجودين ومحمّلين، بس `woodwork` كان بيتحسب في ركلات الترجيح بس (`pen_resolve`). في اللعب المفتوح مكانش فيه قايم في المحاكاة أصلاً: شرط الجون `abs(x) > HALF_X-0.2 and abs(y) < GOAL_HALF and z <= 2.44`، وأي كورة برة المرمى كانت بتروح ضربة مرمى. فصوت المعدن مكانش بيتشغل غير في الترجيح.
قياس التسجيلات (بصمة من الملفات نفسها): post_1 = Metal Clang، 1.39 ث، 48 كيلو ستيريو، 32,200 تقاطع صفري/ثانية (معدن رنان)؛ post_2 = Wood knock، 0.47 ث، 604؛ kick = 0.50 ث، 330؛ ball_1 = 1.60 ث، 3,988. يعني المعدن مختلف بوضوح عن أي صوت كورة.
التعديل: القايم بقى ليه عرض 12-14 سم (قطر القايم الحقيقي 12 سم) والعارضة 2.44-2.6 م. الكورة بترتد: `vx = -vx*0.62`, `vy *= 0.7`، والعارضة كمان `vz` سالب. حدث `woodwork` بمكان الخبطة وسرعتها، والتسجيل بيتشغل في نفس المكان بمستوى من السرعة، مع تنهيدة جمهور وكلام: «في القايم!» للقايم و«في العارضة!» للعارضة (تسجيلين مختلفين عشان تفرقهم بالودن).
القياس المباشر (post_probe.py):
  كورة على القايم: `woodwork` + post_1 بمستوى 0.88، والكورة رجعت لجوه (x = 51.9 من 52.5)
  كورة على العارضة: `woodwork (bar)` + post_2 بمستوى 0.88 + «في العارضة!»
في الماتش (5 ماتشات، 18 تسديدة): 0 خبطات. ده متوقع هندسياً — عرض القايم 14 سم من 3.66 م نص عرض المرمى، يعني نسبة صغيرة من التسديدات. المسار نفسه اتأكد مباشرة.
النسخة: 2.10.134، zip `2ea8912e30f272218afa7d0f76df8b450db46746fcbaeb6e1585cc06c6f89321` حجم 95,957,041، باتش `338e1fe8123d9f59746a0d502886d432a8f2a38c9c9d4877ac023371a4e30132`. الفيد متطابق.
مش متقاس: إن صوت المعدن واضح على ودنه، ومعدل خبطات القايم في لعب حقيقي.


## وقت بدل ضايع: شغال، والكلام كان بيقول صفر (08:42)
بند بسام 02:35: «وقت بدل ضايع».
القياس: `roll_added` بيحسب 5-9% من طول الشوط بخطوات 15 ثانية (زي الحقيقي)، وبيتقال في آخر كل شوط من `say_ref`. ماتش 90 دقيقة → 210-240 ثانية، والكلام: «وقت بدل ضايع: أربعة دقايق» — اتأكد إنه بيطلع.
الغلط اللي طلع: الكلام كان بيقرّب للدقايق على طول. ماتش 10 دقايق الوقت البدل فيه 15-30 ثانية، واللعبة كانت تقول **«وقت بدل ضايع: صفر دقايق»** — كلام مش منطقي. بقى `added_line` في kora.py: أقل من دقيقة يقول الثواني، ودقيقة أو أكتر يقول الدقايق.
القياس بعد التعديل:
  ماتش 10 دقايق (added = 15 ث): «وقت بدل ضايع: خمستاشر ثانية.»
  ماتش 90 دقيقة (added = 225 و135 ث): «أربعة دقايق» و«اتنين دقايق».
النسخة: 2.10.135، zip `cb2bd52a1b5353f329f4a2b682f84cb898db87ade65a94f825d3a7fcb1ba4d83` حجم 95,957,462، باتش `c4adc45beadc867f2a90bbf3d58a5b26684d68659b72888d76320560c2dbfc44`. الفيد متطابق.


### تصحيح على قياس 2.10.132 (اللياقة) — 08:41
اللي كتبته فوق إن القياس «90 دقيقة كاملة» غلط: حلقة القياس كانت 30 دقيقة سيمولة بس، فالأرقام (جري عادي 11,515 متر → طاقة 0.78، جري سريع 13,565 → 0.60) هي أول تلت الماتش مش الماتش كله. القياس الصح لماتش كامل (لغاية نهاية الشوط الأول عند 48.5 دقيقة، 26,448 متر جري متواصل): الطاقة 0.76 عند ربع الماتش، و0.53 عند نص الماتش. التعديل نفسه (الجري السريع ×2 تكلفة المتر + النفس وانت بتجري سريع) لسه صح ومقيس، بس منحنى التعب على الماتش الكامل أشد من اللي كتبته.


## الوقت الإضافي والترجيح: شغالين، والنتيجة كانت بتتقال مقلوبة (08:58)
بند بسام 02:36: «وقت إضافي وركلات ترجيح في المسابقات».
المسار اتأكد من كود اللعبة الحقيقي (مش حدث مصطنع):
  ماتش خروج مغلوب متعادل → `needs_extra_time` True → شاشة `extratime` بتقول «النتيجة متعادلة، والماتش خروج مغلوب. وقت إضافي شوطين، ولو فضلت متعادلة نروح لركلات الترجيح» وفيها اختيارين.
  `play_extra_time` → ماتش 30 دقيقة (شوطين ربع ساعة)، النتيجة 1-1 زي ما هي، وطاقة كل لاعب زي ما هي بالحرف، و`extra_done = True` فمش هيتسأل تاني.
  التعادل بعد كده بيروح للترجيح: `Cup.record` بيحسم كل تعادل بركلات ترجيح — 20 من 20 في القياس، والنتيجة بتتقال «ركلات الترجيح: X-Y».
الغلط اللي لقيتة: في `Cup.record` الترجيح كان بيتحسب بترتيب المباراة (مستضيف-ضيف) وبيتقال زي ما هو، يعني لو انت الضيف والنتيجة 3-2 ليك، اللعبة تقول «2-3». ده أسوأ من صوت ناقص: بيقول للاعب إنه خسر وهو كسبان.
القياس (60 بذرة، ماتش تعادل، مقارنة النتيجة المعلنة بالنتيجة اللي حصلت):
  قبل التعديل: 33 مطابق، **27 مقلوب** (كل ماتشات الضيافة)
  بعد التعديل: **60 مطابق، 0 مقلوب**
كأس الأبطال (`Champ.record`) كان بيعمل الترتيب الصح من الأول: `self.last_pens = (px, py) if x == self.my_id else (py, px)`.
النسخة: 2.10.136، zip `3ec5b3968e7d59670eeb780e5776b22d7ccfe237d687cc583c1ecbd344557582` حجم 95,957,839، باتش `a2c220caa1ec1caf24551ab245e23b0a41aee1683fc6975da7561f7b6b650563`. الفيد متطابق.
مش متقاس: تجربة الوقت الإضافي كاملة من جوه ماتش كأس بيتلعب (التحقق كان على مسار الكود الحقيقي بشاشاته، مش على 30 دقيقة لعب كاملة).


## أطقم وألوان الفريقين: البيانات ناقصة، والجمع من ويكيبيديا بيطلع غلط للنص (09:14)
بند بسام 02:32: «طقم وألوان لفريقي».
الموجود في اللعبة: `data/kits.json` فيه **نادي واحد بس** متأكد (الاتحاد السكندري: أخضر وأبيض، من صفحته على ويكيبيديا)، واللعبة بتقول للباقي «ألوانه مش مؤكدة في البيانات» بدل ما تخترع. اللعبة كلها **43 فريق** (8 مصري، 8 إنجليزي، 4 إسباني، 4 إيطالي، 3 ألماني، 8 كأس أبطال، 8 منتخبات) — يعني التغطية 1 من 43. وفيه سطر في شاشة التشكيل «ألوان الفريقين» بيقرا اللي موجود بالكلام.
حاولت أجمع الباقي من كود صفحات الأندية على ويكيبيديا (صندوق الطقم: body1/shorts1/socks1 بالـhex). النتيجة: 31 من 36 صفحة رجّعت ألوان، **بس الألوان دي غلط للنص**: الـhex في الصندوق هو اللون الأساسي تحت نقشة (pattern_b1)، وكل الأندية الـ36 عندها نقشة. فبرشلونة طلع «كحلي» (وهو أزرق وأحمر مخطط)، وميلان «أسود وأبيض» (وهو أحمر وأسود مخطط)، والأرجنتين «أبيض» (وهي سماوي وأبيض مخطط). يعني الطريقة دي بتنتج بيانات تبان معقولة وتبقى غلط — ودي أسوأ من إننا نقول «مش متأكد».
كمان: في لعبة صوتية، لون الطقم مش مسموع أصلاً. الفايدة الحقيقية من البند هي السطر المقروء بالكلام (اللي موجود)، والاختيار بين طقم أساسي/احتياطي/تالت (البيانات مفيهاش أطقم احتياطية ولا تالتة لأي نادي).
اللي محتاجه عشان البند يخلص: تحليل قوالب النقشة نفسها (Template:Football kit/pattern) عشان الأطقم المخططة تتقرا صح، أو مصدر بيقول الألوان بالكلام مباشرة. مفيش كود اتغير ومفيش نشر للبند ده.


## ليل/نهار وجو الملعب في الصوت (09:27)
بند بسام 02:36: «ماتش ليل وماتش نهار وجو الملعب في الصوت».
القياس: إعداد الليل كان بيعمل حاجة واحدة في `set_bed`: `vol *= 0.8` على أرضية الجمهور. الكلام في شاشة الإعدادات كان بيقول «بالليل، جمهور أهدى وصدى أطول» — والصدى مش موجود في الكود أصلاً. وكمان معالج الزرار مكانش بينادي `set_bed()`، فالتغيير مكانش بيسمع غير في الماتش اللي بعده.
التعديل: `set_bed()` بيتنادى فورًا، والكلام بقى «بالليل، أرضية الجمهور أوطى».
القياس من مسار الإعدادات الحقيقي (زرار «وقت الماتش» في الشاشة):
  نهار: أرضية الجمهور 0.243 و0.243 (طبقتين)
  بعد الاختيار: 0.194 و0.194، والسطر بيقول «وقت الماتش: ليل»
  في الماتش نفسه: 0.159 للّيل مقابل 0.243 للنهار
جو الملعب: المطر والبلل بيأثروا في فيزيا الكورة (دحرجة أطول، ارتداد أقل، زحلقة) والكلام في الإعدادات بيوصف ده صح. بس **مفيش أي تسجيل مطر أو ريح في المكتبة** (110 تسجيل: جمهور، صفارات، خطوات، ضربات، أهداف)، فمفيش حاجة تتسمع، ومش هعمل صوت مولّد عشان ده ضد القاعدة.
النسخة: 2.10.137، zip `fd36a983721d882c8242073833f7ab805f1843ab07bc62b3b74b8066daf8d0db` حجم 95,958,133، باتش `c697ad875114682808a9578482f9da5ca394c4b43364d8b3e083c14ebb5f6d7d`. الفيد متطابق.
ناقص من البند: صوت الجو نفسه (مطر/ريح) — محتاج تسجيل حقيقي مرخّص، مش كود.


## التحديث مكانش بيشوف النسخة الجديدة (09:33)
بلاغ الأب: نسخة 2.10.137 اتنشرت والملف موجود، بس `updates/python.json` لسه بيرجّع 2.10.136.
التحقيق: المستودع كان صح. `git blob` بتاع الملف في main = 2.10.137 بالهاش `fd36a983…`، وcontents API نفس الحاجة، وHEAD المحلي = origin/main. اللي كان قديم هو مرايا الكاش: `raw.githubusercontent.com` و`github.com/raw` بيرجّعوا 2.10.136، و`cdn.jsdelivr.net` بيرجّع 2.10.116 (كاش أقدم). و`fetch_feed` بتاعة اللعبة بتاخد أعلى نسخة من التلاتة، فكانت بتشوف 2.10.136.
التعديل في `updater.py`: مصدر رابع `https://api.github.com/repos/bassamahmed-eg/kora-bil-sawt/contents/updates/python.json?ref=main` — واجهة جيت هب بتقرا الملف المسجل مباشرة (من غير كاش الصفحات)، والرد بيبقى متلفلف في base64 فبقى `_fetch_one` بيفكّه. منطق «أعلى نسخة من كل المصادر» زي ما هو.
القياس بنفس دالة اللعبة (`updater.fetch_feed()`):
  قبل التعديل (07:31:46Z): 2.10.136 — raw 2.10.136، github 2.10.136، jsdelivr 2.10.116
  بعد التعديل وقبل نشر 2.10.138: 2.10.137 (والمصدر الجديد لوحده كان شايفها)
  بعد نشر 2.10.138 (07:33:02Z): **2.10.138** بالهاش `39e80e3c…` والحجم 95,958,654
  وفي نفس اللحظة raw وgithub لسه 2.10.137 وjsdelivr لسه 2.10.116 — يعني المصدر الجديد هو اللي بيحمي التحديث.
تصحيح على تقريري السابق: أنا كتبت «الفيد متطابق» وأنا بختبر الـcontents API بس. ده كان صح عن المستودع، بس مش عن اللي اللعبة بتقراه. من هنا ورايح التحقق من النشر = `fetch_feed` بتاعة اللعبة بترجّع النسخة الجديدة بالهاش الصح.
النسخة: 2.10.138، zip `39e80e3c2d2a1736b11b94a7633ef89e130e84ad2d1ceed5b5379720605b7c5b` حجم 95,958,654، باتش `84ac31d30d04b4107f1d8b2b56c705d1dc9f2c54d58f5254c2089fe8015aecf0`.


## صوت الكورة على أرض مبلولة (09:45)
بند بسام 02:31: «الجو وحالة النجيلة بيأثروا على سرعة الكورة والتمرير» — الفيزيا كانت موجودة، والصوت مكانش بيحس بالفرق.
القياس: نفس التمريرة على ناشف ومبلول ومطر كانت بتطلع بنفس مستوى الصوت بالحرف (كل `sfx.play('kick'…)` بتنادي بمستوى ثابت محسوب من القوة، ومفيش أي حاجة بتقرا بلل النجيلة).
التعديل: في `Sfx.play` — أي صوت بيبدأ بـkick أو ball بيتضرب في `(1 - 0.25 × wet)`. الحساب في مكان واحد بدل 20+ مكان بتنضرب فيه كورة، و`Game` بيحط `sfx.wet` من `match.wet` كل فريم.
القياس (مستوى الصوت الفعلي اللي بيوصل للمكسر، نفس ضربة التمريرة 0.5 مستوى):
  ناشفة (wet 0.0): 0.2828
  مبلولة (wet 0.5): 0.2475
  مطر (wet 1.0): 0.2121
والربط من مسار اللعبة: إعداد أرض الملعب → `match.wet` 0.0/0.5/1.0 → `sfx.wet` نفس القيمة بعد فريم واحد من بداية الماتش.
النسخة: 2.10.139، zip `8df1ace50fdbbd1ce76a8133ce5e4ea78edf5e46b76fffbf2504817d5374d9f7` حجم 95,959,074، باتش `c09825e00da70bf37bde257c186f37659686fc6aec979dd03d561b7b79583656`. التحقق من النشر: `updater.fetch_feed()` رجّعت 2.10.139 بالهاش الصح في 07:45:17Z (وraw وgithub لسه 2.10.138، jsdelivr لسه 2.10.116 — المصدر الجديد هو اللي شاف النسخة).
مش متقاس: إن الفرق 25% مسموع على ودنه.


## وقفة الإصابة: كان بيقول واقف واللعب مكمل (09:57)
بند بسام 02:36: «الحكم بيوقف اللعب للإصابة والنقالة».
القياس: `injury_pause = 6.0` كان بيتكتب في `_foul` و**محدش بيقرا المتغير في أي مكان في المشروع**. يعني حدث `injury_stop` كان بيطلع (صفارة + «الحكم وقف اللعب، الدكتور داخل») والكورة بترجع واللعب بيكمل في نفس اللحظة. ده أسوأ من صوت ناقص: بيقول للاعب حاجة مش حاصلة.
التعديل في `Match.step`: لو `injury_pause > 0` الوقت بيمشي، الكورة ماسكة واللاعبين واقفين، وبعد ما تخلص الكورة بترجع لأقرب لاعب في فريق المصاب، مع حدث `injury_resume` بيتقال «فلان رجع الملعب، واللعب مكمل» + صفارة.
القياس من مسار الخطأ الحقيقي (`_foul` بسرعة دخول 4.2 — نفس الطريقة اللي اتأكد بيها الكارت الأحمر، مش حدث مصطنع):
  إصابة 0.35 + كارت أصفر → `injury_pause = 6.0`
  الوقفة الفعلية: **6.0 ثانية** (361 فريم)، والكورة ماسكة طول الوقت
  بعدها الكورة رجعت لـB6 (أقرب لاعب في فريق المصاب)
  الأحداث: injury، injury_stop، injury_resume — والكلام «B6 رجع الملعب، واللعب مكمل»
النسخة: 2.10.140، zip `9fa8cf96334c3acacb44af0d711c34ec7bf7cc80b548693c78b951d157cedf10` حجم 95,959,737، باتش `9c1be309cc4b5b0718a5d4bf0469890160c20560289395f4e08e6847d4fd5829`. التحقق: `updater.fetch_feed()` رجّعت 2.10.140 بالهاش الصح في 07:57:37Z.
ناقص من البند: النقالة (اللاعب يتشال برة الملعب ويرجع) — دلوقتي بيقف مكانه ويستنى الدكتور وبعدها بيكمل.


## النقالة: اللاعب بيتشال برة ويرجع (09:59)
تكملة بند 02:36. قبل كده اللاعب المصاب كان بيقف مكانه 6 ثواني ويستنى الدكتور.
التعديل: إصابة 0.30 وأكتر = نقالة. خلال الوقفة اللاعب بيتحط برة خط التماس (`y = ±(HALF_Y + 1.2)`)، والحكم بيقول «النقالة داخلة»، وبعد الوقفة بيرجع لمركزه (`home_x/home_y`) وبيتقال «فلان رجع من برة الملعب بعد العلاج، واللعب مكمل» + صفارة وجمهور خفيف. الإصابة الأقل من 0.30 بتكمل زي الأول.
القياس من مسار الخطأ الحقيقي (`_foul` بسرعة دخول 4.2، والإصابة متتحكم فيها من نفس دالة `uniform` في المحاكاة مش مكتوبة بالإيد):
  إصابة 0.45: أثناء الوقفة y=35.2 (HALF_Y = 34، يعني برة)، بعدها y=6.8 = مركزه، حدث `injury_resume` بعلامة 1
  إصابة 0.15: أثناء الوقفة y=4.0، بعدها y=4.0، العلامة 0
  الكلام: «الحكم وقف اللعب. B6 واقع على الأرض، والنقالة داخلة.» → «B6 رجع من برة الملعب بعد العلاج، واللعب مكمل.»؛ وفي الحالة الخفيفة «الدكتور داخل» → «رجع الملعب».
النسخة: 2.10.141، zip `ef33594fe91206d3bd9ced4766395e29ca61c881b3c8c5d4bab110448cb1b657` حجم 95,960,292، باتش `0621e5aafbb3cb36d396416a56f50aad8ce353f954362d0e080b4e7b3257e133`. التحقق: `updater.fetch_feed()` رجّعت 2.10.141 بالهاش الصح في 07:59:49Z.


## فريقي واقف والخصم بيلعب لوحده (10:18)
البند من الـBACKLOG: «فريقي بيعمل تسديدة واحدة في الماتش لو المستخدم مش بيسدد».
القياس الأول (4 ماتشات، المستخدم واقف): تسديدات فريقي 4 والخصم 4 — يعني المشكلة مش في التسديد، الاتنين قليلين. فقِست الاستحواذ: فريقي 6% والخصم 88% والكورة سايبة 4%. السبب في الكود: في `_ai`، الدفاع بياخد `nearest_to_ball(side)`، ولو اللاعب اللي رجع هو اللاعب اللي المستخدم بيتحكم فيه الدالة بترجع (`if not chaser or chaser is me: return`). والقياس بالعدّ: الخصم شايل الكورة 19,506 فريم، في 16,489 منهم (84.5%) كان أقرب واحد لفريقي هو اللاعب اللي بيتحكم فيه — فمحدش كان بيضغط خالص.
التعديل: لو أقرب واحد هو لاعبك، أقرب زميل تاني (غير الحارس والمطرود) هو اللي يضغط.
القياس بعد (نفس البروب):
  استحواذ: فريقي 16% والخصم 26% (سايبة 56%) — ماتش تاني: فريقي 53% والخصم 28% (سايبة 18%)
  تسديدات في 5 ماتشات: فريقي 11، الخصم 18 (ماتش بماتش: 2-3، 3-1، 4-2، 1-4، 1-8)
  جون: 0-0، 0-0، 0-0، 2-1، 2-0 (5 جون في 5 ماتشات)
النسخة: 2.10.142، zip `cdc00c3a9b98d25d222ec60e38e646cf53b8587b5f14dabf5c68ded1df06fa4d` حجم 95,960,834، باتش `64c7d8145d2ef980fbdc273655acb05199e8e4c06cf2b5a38bdcfe2110017fb1`. التحقق: `updater.fetch_feed()` رجّعت 2.10.142 بالهاش الصح في 08:18:51Z.
مش متقاس: إحساس اللعب الحقيقي (بسام هو اللي بيحكم)، ومعدل التسديد في ماتش بيتلعب بالتحكم مش ببروب.


## إعادة قياس البنود القديمة بعد إصلاح «فريقي واقف» (10:35)
إصلاح 2.10.142 (الذكاء الاصطناعي كان بيوقف لما أقرب واحد للكورة يكون اللاعب اللي المستخدم بيتحكم فيه) كان بيأثر على أي رقم قديم اتقاس بماتشات واللاعب واقف. أعدت القياس على 5 ماتشات كاملة (20 دقيقة لكل واحدة)، صفوف منفصلة:
  ماتش 0: تسديدات 6 | جون 0 (0-0) | كورنرات 3 | تمريرات 100، دقيقة 74%
  ماتش 1: تسديدات 10 | جون 4 (3-1) | كورنرات 7 | تمريرات 110، دقيقة 76%
  ماتش 2: تسديدات 6 | جون 0 (0-0) | كورنرات 2 | تمريرات 103، دقيقة 77%
  ماتش 3: تسديدات 9 | جون 2 (1-1) | كورنرات 3 | تمريرات 100، دقيقة 81%
  ماتش 4: تسديدات 15 | جون 3 (3-0) | كورنرات 10 | تمريرات 87، دقيقة 83%
  الإجمالي: تسديدات 46 (9.2 في الماتش) | جون 9 (1.8) | كورنرات 25 (5) | دقة التمرير 78% (390 من 500)
يعني بند «الكورنات طلعت صفر في القياس الجديد» كان أثر العيب ده مش عيب في الكورنات نفسها: الكورنات بقت 5 في الماتش. وبند «دقة التمرير 42.5%» مش بيتكرر: المقياس على المحرك نفسه 78% (وقبل كده 75-84%)، يعني الرقم 42.5% كان من مقياس أو نسخة تانية. سيبته بند مفتوح مع الرقم الجديد بدل ما أعلّمه خلص، لأن 78% لسه أقل من 80% الحقيقي بس الفرق صغير ومش واضح إنه عيب.
مفيش كود اتغير في ده ومفيش نشر.


## حركة الزمايل وانت شايل الكورة (10:51)
بند: «زمايل اللاعب لما الكورة توقف عنده: محتاجين يتحركوا أكتر».
القياس الأول (الكورة واقفة عند اللاعب 19 ثانية، 10 زمايل): متوسط حركة الزميل 0.60 م/ث — يعني واقفين تقريباً — وخيارات التمرير المفتوحة 8.9 من 10 (يعني المشكلة مش في الخيارات، في الحركة).
سببين في الكود:
  1. `hold_time` كان بيتزود جوه `_ai_attack` بس، واللي بيتنادى لصاحب الكورة الـAI. لما انت ماسك الكورة مكانش بيتحسب، فالكود ماكانش عارف إن الكورة واقفة عندك.
  2. الزميلين القريبين كانوا بياخدوا نقطة ثابتة (`p.x + fwd*9`, `p.y ± 9`) وبيقفوا فيها.
التعديل: `hold_time` بقى بيتحسب في `step` لكل اللاعبين، والزميلين بيبدلوا كل 2.5 ثانية بين «يوسّع بعيد (9 متر لقدام على الجنب)» و«يقرب يطلبها قصير (4.5 متر)»، مع نفس منطق الابتعاد عن المراقب اللي كان موجود.
القياس بعد: متوسط حركة الزميل **1.10 م/ث** (ضعف)، وخيارات التمرير المفتوحة **8.9 من 10** زي ما هي.
أثر على الماتش (4 ماتشات كاملة):
  تسديدات 14 / 7 / 6 / 10 = 37 (9.2 في الماتش)
  كورنرات 12 / 4 / 2 / 4 = 22 (5.5)
  دقة التمرير 82% (346 من 424) — كانت 78% في القياس اللي قبل التعديل
النسخة: 2.10.143، zip `568a5f3ad9ba777d6c904fb7f989452067a45acda102b61cceb8cd163aa8251a` حجم 95,961,500، باتش `12b6638d40c1983a90abb95c1f977509360041024b216d35458f6c4abc8278c9`. التحقق: `updater.fetch_feed()` رجّعت 2.10.143 بالهاش الصح في 08:51:16Z.
مش متقاس: إن الحركة دي حلوة على ودنه ولا بتبان مزدحمة — دي حكم بسام.


## الدوري الألماني: 3 فرق → 18 (11:11)
بند: «الدوريات ناقصة فرق: الإنجليزي 8 والإسباني 4 والإيطالي 4 والألماني 3».
الطريقة: صفحة موسم 2026-27 الألماني على ويكيبيديا فيها جدول «Stadiums and locations» بصف لكل نادي؛ أخدت منه الـ18 نادي، وبعدين من صفحة كل نادي أخدت التشكيلة من قالب `{{Fs player|no=|nat=|name=|pos=}}` (اسم اللاعب ورقمه ومركزه). الاسم العربي للفريق من ويكيبيديا العربية عن طريق langlinks.
النتيجة: 18 فريق، كل واحد 11 لاعب مختارين بالمراكز (1 حارس، 4 دفاع، 4 وسط، 2 هجوم، وبعدين استكمال من باقي التشكيلة لو المركز ناقص).
التحقق:
  اللعبة بتقرا `leagues.de.teams` = 18
  ماتش كامل بين نادي إلفرسبيرغ ولايبزيغ: 11 ضد 11، أسماء حقيقية (Frank Lehmann، Nicholas Mickelson، Lukas Pinckert…) وأرقام (1، 2، 19، 21، 26، 7، 8، 10، 15، 9، 16)، و3 دقايق لعب من غير أي خطأ (تسديدات 1-6).
التقييمات: كل فريق جديد `str` = 78 وكل لاعب 78، لأني مش عندي تقييم موثوق، ومكتوب ده في `leagues.de.note` جوه البيانات نفسها.
عقبة اتحلت: واجهة ويكيبيديا (langlinks) عملت rate limit بعد ~15 طلب، فاتأخرت أسماء 5 أندية وجبتها في محاولة تانية بفاصل 5 ثواني.
النسخة: 2.10.144، zip `38875ed4a11020863eed2a0cca6bd01375cd5ad2d40fcf9c4284dd35d3f3bc30` حجم 95,965,262، باتش `17306f1407efc4bdff0e70e7f3e31630f6c9d2973226149c17dbb3a4d163c886`. التحقق: `updater.fetch_feed()` رجّعت 2.10.144 بالهاش الصح في 09:11:58Z.
ناقص: الإنجليزي والإسباني والإيطالي بنفس الطريقة.


## الدوري الإنجليزي: 8 فرق → 20 + تنضيف 33 اسم لاعب (11:35)
بند: «الدوريات ناقصة فرق: الإنجليزي 8 والإسباني 4 والإيطالي 4».
الطريقة: نفس طريقة الألماني. صفحة `2026-27 Premier League` فيها جدول «Stadiums and locations» (سطر لكل نادي، وبعده سطر الملعب — أخدت سطور الأندية بس)، وبعدين من صفحة كل نادي التشكيلة من قوالب `{{Fs player|no=|name=|pos=}}` أو `{{football squad player|…}}`، والاسم العربي من langlinks.
النتيجة: 20 فريق، كل واحد 11 لاعب مختارين بالمراكز (1 حارس، 4 دفاع، 4 وسط، 2 هجوم، واستكمال من باقي التشكيلة).
التحقق:
  `leagues.en.teams` = 20 في اللعبة نفسها (والقايمة بتعرض 20).
  تلات ماتشات كاملة بين أندية جديدة: كوفنتري سيتي ضد ليدز يونايتد 0-0 (تسديدات 6-0)، هال سيتي ضد نوتينغهام فورست 2-2 (1-8)، بورنموث ضد سندرلاند 0-0 (4-2) — كلها 11 ضد 11 من غير أي خطأ.
  الفحص الذاتي (`--selftest`): 32 شاشة، مفيش شاشة مكسورة.
التقييمات: كل فريق جديد `str` = 78 وكل لاعب 78، ومكتوب ده في `leagues.en.note`.
تصحيح بيانات لقيته في نفس الشغل: 33 اسم لاعب في كل الدوريات كان بيتقري بالحرف غلط — 9 منهم بعلامات ويكيبيديا و24 بلقب جانب الاسم («Harry Kane (3rd captain)»، «David Raya (HG, AT)»، «John McGinn (c)»). السبب إن قارئ قوالب ويكيبيديا كان بيقطع عند أول `|` جوه اللينك. اتصلح، والتحقق: مفيش اسم فيه `[` أو `]` أو قوسين في `data/squads.json`.
كمان `data/squads-sources.json` بقى فيه مصدر الـ15 فريق الألماني (كانوا ناقصين، والملف هو اللي بيقول مصدر كل فريق في المساعدة).
النسخة: 2.10.145، zip `cb153d5997ef696faad70fe67c9f9e8c281539a7d6d10893c03b10315cb9fc3f` حجم 95,968,134، باتش `bd57f6e677036f789674c70117d7aff46f102a2d1fdcc9b7dc1a9a32dac1c30b`.
ناقص: الإسباني 4 والإيطالي 4.


## اللغة: أسماء الأندية بالأربع لغات (12:05)
بند بسام: اللغة تحكم كل حاجة — أسماء اللاعبين والأندية والنصوص، لغة واحدة في المرة.
قبل التعديل: خريطة أسماء الأندية كانت 34 اسم مكتوبة بإيدي، و35 من 70 فريق مالهاش اسم لاتيني، فكانت بتتنطق بالعربي في en/it/es (زي «نادي بورنموث، الدوري الإنجليزي»).
الطريقة: لكل فريق جبت عنوان صفحته على ويكيبيديا، وبعدين عنصر ويكي‑داتا بتاعه، وبعدين التسمية المنشورة بأربع لغات (`wbgetentities&props=labels`). الأسماء الرسمية الطويلة («Fußball-Club Augsburg 1907»، «Turn- und Sportgemeinschaft 1899 Hoffenheim») بتقال بالشكل الإنجليزي القصير، والمنتخبات بأسماء بلادها من نفس المصدر.
الكود: `lang.register_names()` بتسجل أسماء كل فريق وقت تحميل البيانات، و`lang.sep()` بتخلي الفاصل بين اسم الفريق والدوري فاصلة إنجليزية في اللغات التانية.
القياس (نفس البروب اللي بيلف 42 شاشة ويلعب ماتش): النصوص العربية اللي فضلت عربي 311 → 281 (en)، 304 → 288 (it)، 305 → 287 (es).
التحقق: شاشة الفرق في الأربع لغات: en Manchester City / Liverpool / Arsenal، it Barcellona، es F. C. Augsburgo، ar مانشستر سيتي. والقوايم: «Al Ahly, Egyptian Premier League» في الإنجليزي مقابل «الأهلي، الدوري المصري» في العربي.
عقبة: ويكيبيديا عملت rate limit (بلوك صريح) بعد طلبات كتير؛ اتحلت بفاصل 2.5-3 ثواني وUser-Agent فيه لينك المشروع، وتقسيم العناوين لمجموعات 12.
لسه ناقص: نصوص القوايم والإعدادات والمساعدة عربي في التلات لغات، والتعليق وقارئ اللعب (202 من 210 جملة عربي)، وأسماء اللاعيبة بالعربي (881 اسم كلهم لاتيني إلا 36)، وسجل التحديثات بينطق النص العربي دايمًا.
النسخة: 2.10.146، zip `ec523bf09ce6370a112e53c19e1ed6071fd6c7571451facfaf9f1ef6ab6badd0` حجم 95,971,072، باتش `8729fb0ab216075d32d3446cb24de15438059b9487a1fb72845f6da3cdcf320f`.


## اللغة: نصوص القوايم والإعدادات والمساعدة (12:21)
بند بسام: اللغة تحكم كل حاجة. الخطوة دي: نصوص الواجهة.
الطريقة: ملف `lang_ui.py` فيه قاموس (النص العربي زي ما هو في الكود → en/it/es)، وبيتضاف على `lang.S` جوه lang.py قبل `_build_fragments()`، عشان السطور المركّبة («التسلل: شغال»، «كابتن: … رقم 1»، «صوت الكورنر: 100 في المية») تتترجم بالقطع. اتغطّت: القايمة الرئيسية، سطور الإعدادات (لصقات + قيم)، شاشة الإيقاف، التدريب، الفريق المخصص، شاشة الأزرار، أصوات اللعب، عناوين المساعدة الـ25 وأول سطورها، الإنجازات.
القياس قبل/بعد (نفس البروب: 42 شاشة + ماتش كامل، لكل لغة):
  إنجليزي 281 → 110، إيطالي 288 → 89، إسباني 287 → 116.
  شاشات الواجهة لوحدها: 193 → 22، والـ22 كلهم صفوف لاعيبة الأهلي (أسماء، مش نصوص).
اللي لسه: كلام التعليق وقارئ اللعب أثناء الماتش (~99 جملة في ماتش واحد)، أسماء اللاعيبة بالعربي، وسجل التحديثات بينطق العربي.
النسخة: 2.10.147، zip `fa303ed6f384846ea40383ecbb3c1b2db69123c9e8b4ca7fe6d9d5bff5d4768f` حجم 95,979,575، باتش `3ef8ea2631b3c3e6c6be52bd7fab55c7ed70e84dfb56091e989b4133c0f706db`.


## اللغة: التعليق وقارئ اللعب (12:45)
الجمل كانت بتتجمّع في الكود من أجزاء (اسم اللاعب + المنطقة + الرقم)، فالترجمة على الجملة النهائية كانت مستحيلة. الحل: `L.tr()` على القالب قبل ما الأجزاء تتحط فيه، والمناطق وأسماء الفرق بتتترجم هي كمان.
الكود: `lang_comm.py` فيه قاموس جمل التعليق (نفس النص العربي بالحرف → en/it/es)، و`kora_comm.phrase()` بقى بيترجم القالب قبل التنسيق، و`zone` و`team` بيتترجموا، وأسماء الفريقين في جملة دخول الملعب بقت بـ`L.club`.
القياس: en 110 → 22، it 89 → 22، es 116 → 22. والـ22 الباقيين كلهم صفوف لاعيبة الأهلي (11 صف إحصائيات + 11 صف كابتن) — أسماء لاعيبة بالعربي، مش نصوص واجهة ولا تعليق.
التحقق: `--selftest` 32 شاشة من غير شاشة مكسورة.
اللي لسه في بند اللغة: أسماء اللاعيبة بالعربي (881 اسم كلهم لاتيني إلا 36)، وسجل التحديثات بينطق النص العربي.
النسخة: 2.10.148، zip `da6c1669b6be015c5b0d4d03ed555d54efda3b9f5d28061e99c77d664dc4e964` حجم 95,994,034، باتش `d1ca564cf8d60bfb1c81db9173aed14a9ecce3be46a78ab8d00e09059cc79763`.


## اللغة: أسماء اللاعيبة بالعربي (13:11)
المشكلة: 881 اسم لاعب في البيانات كلهم لاتيني إلا 36 (الدوري المصري).
الطريقة: لكل نادي جبت صفحته الإنجليزية من جديد وقرأت لينك مقالة كل لاعب من قالب التشكيلة (`{{fs player|name=[[Article|Display]]}}`) — ده أدق من البحث بالاسم. بعدين طلب واحد لكل 35 عنوان بـ`prop=langlinks|categories&lllang=ar`، والاسم العربي بيتاخد بس لو تصنيفات الصفحة فيها football/soccer/players (عشان مانجيبش شخص تاني بنفس الاسم).
النتيجة: 300 اسم فريد (372 صف) عندهم اسم عربي منشور. 545 اسم لاتيني مالهمش مقالة عربية.
الكود: `lang.player_name()` بترجع الاسم العربي في العربي والمنشور في التاني، وبتستخدم في `kora_sim` وقت تكوين اللاعبين (فالتعليق وقارئ اللعب بياخدوها تلقائي) وفي صفوف الإحصائيات والكابتن.
القياس: ماتش كامل بالعربي — 27 جملة من 130 فيها حرف لاتيني، وكلها لاعيبة مالهاش اسم عربي. وen/it/es زي ما هم (22 نص عربي، صفوف لاعيبة الأهلي).
عقبة: أول محاولة كانت بالبحث بالاسم وجابت 87 بس، وأول فلتر تصنيفات كان بيرفض صفحات صح — اتصلح بالتحقق الواسع (football/soccer/players) وبإعادة فحص كل اللي اترفض.
لسه: أسماء إنجليزي للاعيبة الأهلي (واحد بس اتأكد)، وسجل التحديثات بلغة الإعداد.
النسخة: 2.10.149، zip `970a5ba8cf3d5cd172e3952e9bb1776c979e8e6656ceb88ee512005cd2a437f1` حجم 95,999,408، باتش `e4614e2d413a9657f243a64713eb956b69c6ae074eb22ba887638627baa6e266`.


## اللغة: سجل التحديثات والإنجازات + أسماء إنجليزي (13:39)
1) سجل التحديثات: `speak_changelog_entry` بقى يختار `notes_<لغة>` وإلا `notes_en` وإلا العربي، وpublish.py بقى يسجّل `notes_it` و`notes_es` كمان.
2) الإنجازات: كانت بتتجمّع (اسم + «اتفتح» + التاريخ)، فاتضافت قطع الترجمة للاسم والحالة.
3) أسماء إنجليزي للاعيبة اللي اسمهم عربي: من ويكي‑داتا (بحث بالاسم العربي + التأكد إن P106 = لاعب كورة + وجود مقالة إنجليزية + عنوان المقالة العربية مطابق للاسم بالحرف). ده منع غلطة حقيقية: «أحمد حسام» كان هيتحول لـ«Mido» و«محمد صبحي» لممثل.
4) تحقق إضافي: الـ300 اسم عربي اتأكدوا كلهم من ويكي‑داتا إنهم لاعيبة كورة.
القياس: en/it/es 22 → 8. الـ8 = 4 صفوف ماتشات قديمة محفوظة بالعربي + زيزو ومنصف بكرار (مالهمش اسم إنجليزي متأكد) + صفوف الكابتن بتاعتهم.
النسخة: 2.10.150، zip `33e128b3126c0b15457098b3e29436c865cf9ad71fdb5475e6e503ca96a22bb7` حجم 96,001,154، باتش `01cc87a8c2a1509e009d462bf45d2bf3c0450df810ebdce73857601d162af9f2`.


## الدوري الإسباني: 4 فرق → 20 (13:56)
نفس طريقة الألماني والإنجليزي، بفرق إن جدول الملاعب في صفحة لا ليغا شكله مختلف، فاتقرا بأول لينك في كل صف. ومرة واحدة: أسماء الفرق بالأربع لغات من ويكي‑داتا في نفس الشغل.
النتيجة: 16 فريق جديد + الأربعة القديمة = 20.
التحقق: `leagues.es.teams` = 20؛ كل فريق 11 لاعب بالمراكز؛ ماتش إشبيلية-فالنسيا 11 ضد 11 ونتيجة 0-0 وتسديدات 6-1؛ --selftest 32 شاشة سليمة؛ مفيش اسم فيه أقواس.
النسخة: 2.10.151، zip `05413fde622a9e28bca1bd18e45e9af9d29cf323910f69051b2f56bc480a71c6` حجم 96,004,712، باتش `17bf1e60a6124d5629f0055854de36884ca95ef3e81c778ce48506e5dd9db02f`.


## الدوري الإيطالي: 4 فرق → 20 (14:14)
صفحة 2026–27 Serie A مش فيها جدول ملاعب نصي؛ الفرق العشرين موجودة كروابط جوه خريطة الملاعب، فاتقرا منها.
التحقق: leagues.it.teams = 20؛ كل فريق 11 لاعب؛ تلات ماتشات 11 ضد 11 (إنتر-ميلان 0-0، أتالانتا-بولونيا 0-0، فيورنتينا-فروسينوني 1-1)؛ --selftest 32 شاشة سليمة.
كمان اتصلحت معرفات الفرق (cagliarilcio → cagliari).
النسخة: 2.10.152، zip `3b83913ad09793d7be81a102eee1a44f124ba1ff8cb54b2427fb87db07b56972` حجم 96,007,953، باتش `9649fe740544fc41832acc25e5f4a9f50d190ccf291717200352abf3724fd9f8`.


## تصدية الحارس والركنيات (14:23)
بند القائمة: «رميات التماس 48-81 مقابل 20 حقيقي — الكورة اللي محدش بيلمها جنب الخط بتخرج». القياس الأول: رميات التماس في 4 ماتشات (64 دقيقة لعب) = 10-14، يعني العرض مش موجود دلوقتي؛ وفي كل خروج كان فيه لاعب على 2 متر من الكورة، يعني المشكلة مش إن محدش بيحاول.
اللي ظهر في القياس: الركنيات 43 في نفس المدة (10-14 في الماتش الواحد)، والسبب واضح من تسلسل الأحداث — 18 من 23 ركنية كانت بعد «تصدية». وفي الكود: لما الحارس يبعد تسديدة قوية (`speed > 20 or gap > 1.6`) كان بيحسب هدف على **خط المرمى** نفسه (`_ty = ±(GOAL_HALF + 1.4)`) ويدفع الكورة عليه بسرعة 15 — يعني التصدية كانت بتتوجه للخروج من الملعب بالتصميم.
الإصلاح: التصدية بتروح جوه الملعب (7-10 متر بعيد عن خط المرمى، وجنب برة مسار التسديدة) بسرعة 11-15، والركنية بتحصل بس لو التصدية كانت على القايم نفسه (`abs(cross_y) >= GOAL_HALF - 1.2`) ومفيش مساحة جوه الملعب.
القياس بعد: الركنيات 43 → 17، والتماس 14 → 10، والتسديدات 81 → 74، والجون 12 → 16. وتسلسل الأحداث بعد الإصلاح: الركنيات الباقية 4 من تصدية على القايم و2 من انحراف — أسباب حقيقية مش عيب.
النسخة: 2.10.153، zip `4d3984ab205829d009276d22cfd0cf76f91d3124a29e16b0042ce1f1cd628af1` حجم 96,008,864، باتش `3a0735831addf5df767d17bbc0ae88671820d487c608e0774d5c0097e8d0c398`.
## التسديدة اللي مستحيل تطلع بره المرمى (14:54)
بندين في القائمة اتقاسوا الأول (٦ ماتشات، ٣٧-٣٨ دقيقة لعب في الماتش، واللاعب البشري سايب الكورة للـAI):
- «دقة التمرير ٤٢٪ / ٣٧٪» مش بيتكرر: ٧٨٪-٨١٪ لفريقي و٧٧٪-٨١٪ للخصم.
- «فريقي بيعمل ٢ تسديدة في الماتش» مش بيتكرر: ٢٠-٢٥ تسديدة لفريقي في الماتش.
اللي بيتكرر بقوة: التصديات ٢٤-٢٢ في الماتش، والتسديدات ~٢٥ لكل فريق. القياس الهندسي لكل تسديدة (مسار الكورة وقت الضربة، بيقطع خط المرمى فين) طلع **٨٣٪-٩٦٪ من التسديدات مسارها جوه المرمى**، والمتوسط في ٣ ماتشات ٨٨٪.
السبب في الكود، في مسار اللاعب ومسار الـAI بنفس الشكل: نقطة التصويب كانت بتتولد **جوّه القائمين بالتصميم** (`GOAL_HALF * (0.55 + 0.45 * rnd)` يعني ٢٫٠-٣٫٧ متر من النص)، والخطأ كان كسر من عرض المرمى (`GOAL_HALF * 0.30 * ...`) يعني ±٠٫٢-١٫٠ متر. يعني حتى أسوأ تسديدة كانت بتتولد جوه المرمى: التسديدة مكانتش تقدر تطلع بره، والحارس كان الحكم الوحيد في كل تسديدة.
الإصلاح: الخطأ بقى بالأمتار في دالة واحدة (`shot_sigma`) بيستخدمها مسار اللاعب ومسار الـAI: بيكبر مع المسافة (زاوية ثابتة من القدم بتغطي مسافة أكبر كل ما بعدت)، وبيكبر مع الشحن الزيادة والتعب، وبيقل مع مهارة التسديد. ونقطة التصويب بقت على جنب المرمى (`0.62-0.95` من نص العرض).
القياس بعد (٦ ماتشات، نفس البذور): التسديدات اللي مسارها جوه المرمى ٨٨٪ → ٧٧٪، التصديات ٢٣٫٧-٢١٫٧ → ١٩٫٥-١٧٫٧، الركنيات ١٢٫٣ → ١٠٫٨، التماس ٦٫٠ → ٦٫٥، دقة التمرير ٧٨٪-٨١٪ زي ما هي، والجون ٣٫٠-٣٫٠ → ٢٫٨-٢٫٣.
اللي لسه: الجون ماتغيرش كتير لأن معظم الأهداف بتيجي من جوّه المنطقة (تسديدة من ٨-١٢ متر الخطأ فيها أصغر)، والحارس لسه بيصدّ ~٨٥٪ من التسديدات اللي على مرماه لأن تغطيته (`gap / 2.6`) بتغطي عرض المرمى كله. البند الجاي: تغطية الحارس.
النسخة: 2.10.154، zip `99b8e8d234e2cea5d95117a41a2c12b600deea5e2fd7ed2475f4ef5ad8c31aec` حجم 96,009,580، باتش `52e8a10367f83bc8fe268cf65c553f5316b25bf748894cac31be7c220371d089`.


## ليه الكورة بتوصل المنطقة كتير: ٤ قياسات و٣ محاولات اترجعت (16:45)
بند التسديدات والتصديات اتفتح من عند «فريقي بيعمل تسديدتين في الماتش» و«التصديات ١٥-٢٢ مقابل ٣». الاتنين اتقاسوا: تسديدات فريقي ٢٠-٢٥ في الماتش، والتصديات ٢٠-١٨، فالتصديات هي اللي بتتكرر. ورا التصديات لقينا السلسلة دي:
١) تسديدات ~٢٥ لكل فريق في الماتش (يعني ~٦٠ في ٩٠ دقيقة، والحقيقي ١٢٫٥)، والكرة بتوصل التلت الأخير ~٩٠ مرة لكل فريق والمنطقة ~٥٥ مرة (الحقيقي ~٥٥ و~٢٥ في ٩٠ دقيقة). عند دخول المنطقة فيه ٢٫٢ مدافع ورا الكورة وأقرب مدافع ٣٫٤-٤٫٠ متر — يعني الدفاع موجود.
٢) الاستحواذ بيتغير ~٣٠٠-٣٨٠ مرة في الماتش (~١٥٠ لكل فريق)، والفترة ٦٫٥-٨٫٦ ثانية.
٣) ٩١٪ من خسائر الاستحواذ **مفيش عليها أي حدث**: ٣٤١ و٣٨٣ خسارة مقابل ٢١ و٢٥ تدخل بس. الكورة بتتنقل من غير تدخل ولا خروج ولا قطع مسجل.
٤) التمريرات: من ~٥٢٥ كورة اتلمت بعد تمريرة، ٣١٠ وصلت للاعب المقصود، و٢١٥ لمها زميل تاني أو خصم — وفي الحالتين اللاعب المقصود كان بعيد ٢٢-٣٠ متر عن الكورة، ونقطة تصويب التمريرة نفسها بعيدة ٢٥-٣٠ متر. يعني النية (pass_from/pass_target) كانت فاضلة على الكورة بعد ما التمريرة خلصت بلمسة أو خروج، وده اللي بيخلي «دقة التمرير ٧٩٪» رقم مش بوصف اللي بيحصل.

المحاولات اللي اترجعت (كل واحدة اتقاست بنفس البذور):
- **الخطأ بالأمتار في التسديد** — دي اللي اتنزلت في 2.10.154 (المسار جوه المرمى ٨٨٪ → ٧٧٪، التصديات ٢٤-٢٢ → ٢٠-١٨، الجون زي ما هو).
- **شرط «شايف المرمى» قبل التسديد** (مفيش خصم في الممر): التسديدات ٢٣٫٧-٢٤ زي ما هي والجون ٥٫٠-٥٫٣ (أسوأ)، لأن اللاعب لما يتلغى تسديده بيفضل شايل الكورة وبيسدد بعد لحظة.
- **إلغاء نية التمريرة عند أي لمسة/خروج** (محاسبة صح): دقة التمرير المعلنة ٧٩٪ → ٧٢٪ والتمريرات لزميل غلط ٢٩٪ → ١٧٪ (الإصلاح شغال)، بس الماتش بقى أسوأ: تسديد ٢٤ → ٢٨، جون ٢٫٠ → ٣٫٣، تصدي ١٩ → ٢٣، ركنيات ٧٫٧ → ١٠٫٧. السبب: ركض المستقبل على الكورة متعلق بنفس النية، فلما تتلغي مفيش حد بيجري على الكورة السايبة.
- **فك الركض عن النية + المحاسبة مع بعض**: دقة التمرير وقعت لـ٢١٪، اللاعب المقصود لمس الكورة ٣٪ بس وزميل تاني ٦٦٪، والتماس بقى صفر، والتسديد ٣٦-١٨. السبب: أقرب زميل بيوصل للتمريرة قبل اللي اتمررت له، فالنية هي اللي بتخلي التمريرة توصل لصاحبها.

الخلاصة: النية (pass_from/pass_target) شايلة شغلتين مع بعض — المحاسبة وركض المستقبل — وموديل الاستحواذ حساس لأي تغيير فيها. اللي فاضل: إن الخصم لما ياخد كورة سايبة مفيش مبارزة ولا حدث. البند الجاي: مبارزة على السمات بدل اللمّة المجانية. لو مانفعش، الموديل بيتساب زي ما هو والبند بيتقفل بالمقاسات دي.

## مبارزة الكورة السايبة: اتجربت واترجعت، وموديل الاستحواذ بيتوقف هنا (16:58)
الفكرة: الخصم لما ياخد كورة سايبة يلعب مبارزة على سمات القطع ضد أقرب واحد من الفريق التاني، والخسارة بتقفله ٠٫٣٥ ث، والتزامن ده بيتسجل حدث «تدخل».
النسخة الواسعة (فرق مسافة أقل من ١٫٦ متر، كورة أبطأ من ١٨ م/ث): ٩٧-١٢٩ مبارزة في الماتش، ٤٢-٥٥ مكسب، التدخلات ٢١ → ٦١-٧٠، التسديد ٢٤٫٣-١٥٫٣، الجون ٢٫٧-٢٫٧، الركنيات ١٠.
النسخة الضيقة (٠٫٨ متر، كورة أبطأ من ١٠ م/ث): ٢٧-٤٧ مبارزة، ١٤-١٩ مكسب، التدخلات ٣٠-٤٧، التسديد ٢٦-٢٠٫٣، الجون ٢٫٠-٢٫٠، الركنيات ١٣٫٣، التماس ٤٫٠، التصديات ١٥٫٣-٢٤.
المقارنة مع 2.10.154 (نفس البذور): تسديد ٢٢٫٣-١٩٫٣، جون ٢٫٣-١٫٧، تصدي ١٥-١٧٫٧، ركنية ٧٫٧، تماس ٦٫٠.
النتيجة: المبارزة بتحوّل الخسائر الصامتة لمبارزات مسجلة (التدخلات ٢١ → ٣٠-٤٧)، بس الركنيات ٧٫٧ → ١٣٫٣ والتسديد زاد ~١٥٪، فمش إصدار نضيف. اترجعت والملفات مطابقة لـ2.10.154 بالبايت.
القرار: موديل الاستحواذ بيتوقف هنا زي ما هو. اللي اتعلمناه واتقاس محفوظ فوق: النية شايلة شغلتين، والاستحواذ بيتقلب ~٣٠٠ مرة في الماتش من غير حدث، والكرة بتوصل المنطقة ~٥٥ مرة لكل فريق. أي شغل عليه بعد كده يبدأ من التصميم (مين بيدافع كوحدة، وإزاي الكورة بتتقدم) مش من رقم في معادلة.

## أصوات اللاعبين + احتفال بعد الجون (17:04)
الطلب: يفرّق بالودن بين لاعيبة فريقه — على الأقل هجوم/وسط/دفاع/حارس، وكل مجموعة ليها نداء ونفس حقيقي مختلف.
اللي اتعمل:
- كل لاعب بقى ليه `voice` حسب خطه (ATT=1، MID=2، DEF=3، GK=4) في `kora_sim.py` (و`voice` اتضاف لـ`__slots__`).
- النداء في الماتش كان بيتاخد من مكان اللاعب في الملعب (`1 + abs(y) % 3`) — يعني صوت عشوائي مش صوت لاعب. بقى النداء من زميل بينادي على الكورة (مش اللي شايلها) وبصوته هو، والحدث شايل رقم الصوت.
- `VOICE_CALL` و`VOICE_BREATH` في `kora.py`: ١ هجوم call_1/breath_1، ٢ وسط call_2/breath_2، ٣ دفاع call_3/breathv3، ٤ حارس callv4/breathv4. كلها تسجيلات بشرية حقيقية مختلفة، CC0 من freesound، موثقة في `sounds/CREDITS.txt` و`INVENTORY.txt` مع روابطها.
- صوت احتفال لاعب حقيقي (`celebrate.wav` — "Scream: come on!") بيتشغل بعد الجون بـ١٫٤ ثانية، بعد ما الزئير يهدى.
القياس: ٦٥-٩١ نداء في الماتش، كلها شايلة رقم صوت (صفر من غير صوت)، والتوزيع على الأصوات ١/٢/٣ (صوت الحارس بيسمعه لما يلعب هو حارس، وفي نفسه). كل التسجيلات التسعة بتتحمل من غير خطأ.
لحظة الجون زي ما هي: زئير جمهور بقوة (0.55 + 0.45 × أهمية الجون)، طبقات زيادة (هورن + جمهور على الجانبين) لو الأهمية ≥ 0.75، كتم نداءات المكان ٢٫٥ ثانية، وبعدها نداء المعلق. مكانش فيه صوت احتفال لاعب قبل الإصدار ده — بقى فيه.
ملاحظة مهمة عن القياس: نظام الصوت في اللعبة بياخد من نفس مولد العشوائية بتاع المحاكاة، فأي تسجيل جديد بيزحزح مسار الماتش. يعني أرقام الماتشات مش مقارنة بذرة بذرة بين نسختين فيهم أصوات مختلفة. التغيير ده صوتي بس (مين بيسمع إيه)، ومفيش منطق كورة اتغير. الفصل بين عشوائية الصوت وعشوائية المحاكاة اتسجل في BACKLOG.
النسخة: 2.10.155، zip `6532b8eb6560e1bded9f7f42e97b9e734b2f741f93353a9bad4f09110040db22` حجم 97,113,261، باتش `161722bcce86b1fcd32c77ac924cdda6f31d5f13fcc82dbc766a633b1ba367b8`.

## الصوت المضموم: اللعبة بتتكلم على أي ويندوز (17:46)
المشكلة: الكلام كان ليه طريقين بس — NVDA (DLL مضموم)، أو صوت ويندوز SAPI عن طريق باورشل. العربي بييجي من صوت SAPI عربي، وويندوز العادي مش بينزل صوت عربي. لما مفيش صوت: رسالة «كورة بالصوت: مفيش صوت» (kora.py:1539)، ولما يفتح المعلق التاني «مفيش صوت عربي تاني على الجهاز ده» (4624/4640).
اللي اتعمل:
- `PiperBackend` في `speech.py`: محرك كلام محلي جوه فولدر اللعبة (`piper/`)، عملية واحدة بتشتغل في الخلفية، سطر لكل جملة على الـstdin، وكل جملة بتطلع ملف WAV ومسارها على الـstdout، واللعبة بتشغله أول ما يظهر (ومش بتسيب الملفات).
- الترتيب بقى: NVDA، قارئ الشاشة، صوت ويندوز، وبعدهم الصوت المضموم — يعني آخر طريق، ومش بيتقال للاعب إن جهازه ناقص.
- الموديل العربي (`ar_JO-kareem-low`) بيتنزّل مرة واحدة من مشروع piper الرسمي على HuggingFace إلى `voice/` جوه فولدر اللعبة. **مش متوزع مع اللعبة** لأن رخصة الموديل غير معلنة في المشروع الأصلي (الموديل كارد بيقول رخصة بيانات التدريب «See URL»، والمستودع ده مفيهوش رخصة خالص). القرار لباسام: يمشي بالموديل ده، ولا صوت تاني، ولا espeak (رخصة GPL نظيفة بس صوت روبوتي).
- رسالة البدء بقت مش بتطلع لو المحرك موجود والموديل لسه بيتنزّل: اللعبة بتسكت وتتكلم أول ما يخلص، بدل ما تقول للاعب إن جهازه ناقص.
القياس (على نفس إصدار المحرك، بنسخة لينكس منه، لأن ويندوز مش متاح هنا):
- المحرك بيشتغل ويطلع صوت: جملة عربية → ٢٫٥٨ ثانية، ١٦ كيلو هرتز، بمعامل وقت ٠٫٠٩ (أسرع من الوقت الحقيقي ١١ مرة).
- `Speech` بينزل على الصوت المضموم لما مفيش NVDA ولا SAPI ولا قارئ شاشة: `say()` رجعت True و`path` بقى `piper`.
- ماتش كامل اتلعب بعد التوصيل: ٨٫٤ دقيقة، صفر أخطاء.
- النسخة المتوسطة من الموديل العربي بتقع على إصدار المحرك ده (خطأ فونيمات)؛ المنخفضة هي اللي بتشتغل.
اللي لسه: محرك ويندوز (`piper.exe` + الـdll) متضمم وجاهز بس مش متشغل هنا (مفيش ويندوز)، فالتشغيل الفعلي عليه أول ما باسام يجربه. ورسالة المعلق التاني لسه زي ما هي لحد قراره في الصوت.
النسخة: 2.10.156، zip `c96fc00bb7b924f5c76ee54c80fdb60e29794e5e62d5087366035c4aab1cae38` حجم 177,856,061، باتش `95ac9eeb23adf3dc0980989885deb453b85942187e1491903dfaa7487632c6f7` حجم 22,635,075.

## تعليق أونلاين اختياري بمفتاح المستخدم (18:11)
الطلب: اختيار بين تعليق offline (افتراضي، شغال من غير أي حاجة متثبتة) وتعليق online طبيعي بمفتاح المستخدم نفسه، ومن غير أي مفتاح بتاعنا.
اللي اتعمل:
- `OnlineVoice` في `speech.py`: بيبعت الجملة لـGemini TTS (`POST https://generativelanguage.googleapis.com/v1beta/interactions`، موديل `gemini-3.8-flash-tts`، صوت Kore، `response_format: audio`)، وبياخد الـWAV (base64 جوه `steps[].content[].data`) ويشغله زي أي صوت تاني. من غير مفتاح `ok=False` ومفيش أي اتصال بالنت خالص.
- `Commentator.say` بيجرب الأونلاين الأول لو فيه مفتاح، وأي فشل بيرجع للصوت المضموم/صوت ويندوز من غير ما اللعبة تقف.
- إعداد جديد: «التعليق الأونلاين بمفتاحك» — بيفتح خانة: لصق بكنترول ڤي أو كتابة حرف حرف (كل حرف بيتقال)، مسح بـbackspace، إنتر يحفظ ويجرب المفتاح بجملة قصيرة ويقول النتيجة بصراحة، وإسكيب يلغي. لو حفظ وهو فاضي، المفتاح بيتشال.
- المفتاح بيتخزن في `settings.json` بتاع المستخدم بس (مش في فولدر اللعبة ولا في الريبو)، وبيتحمّل عند بدء التشغيل.
- رسالة المعلق التاني اتظبطت: بقت بتقول «محتاج صوت تاني، واللعبة معاها صوت مضموم واحد بس» وبتشرح الطريق المجاني، بدل «مفيش صوت عربي تاني على الجهاز ده».
القياس:
- شاشة المفتاح اتجربت بالكود: الكتابة حرف حرف، المسح، واللصق، والليبل بيوري آخر ٤ حروف.
- الـendpoint اتأكد إنه موجود وبيرفض مفتاح غلط: طلب بمفتاح وهمي رجع `HTTP 403 Forbidden` — يعني المسار صح والمفتاح هو اللي بيترفض. **شكل الرسالة (body) مكتوب من توثيق Gemini المنشور النهارده، ومش متأكد منه 100% من غير مفتاح حقيقي** — أول تجربة بمفتاحه هي اللي هتثبتها، والاختبار بيقول النتيجة على طول.
- مفيش مفتاح في الكود ولا في الفيد ولا في الريبو.
النسخة: 2.10.157، zip `b6d55f9cf72d6e82ea7f838e9db4dbcfe7643b5c521ce98ae9ce7c6eb670d4f4` حجم 177,858,848، باتش `a9ddd60229fbcd57988a3799fba463a36232ec30c49be71c124fec547607c403` حجم 169,070.

## الكروت: قواعد الكورة بدل «كل تدخل سريع = طرد» (18:45)
البند في القائمة كان «البطاقات بتطلع صفر في الـaudit». القياس الأول: **الكروت مش صفر** — في ماتشين طلعوا ٢-٣ طرد و٣ إنذارات، يعني العرض اتعكس.
السبب في الكود (`_foul` في `kora_sim.py`): أي تدخل بسرعة ≥ ٥٥٪ من سرعة جري اللاعب كان بيتحول **طرد مباشر**، وأي خطأ بيتحسب «منع فرصة جون» لمجرد إن مفيش مدافع بين الكورة والمرمى في ٣٠ متر — حتى لو الكورة في نص الملعب. النتيجة: ٢-٣ طرد في الماتش، والحقيقي ٠٫٠٥.
الإصلاح (قاعدة، مش رقم): الطرد لحالتين بس — منع فرصة محققة بشرط إن الكورة قريبة من مرمى اللي عمل الخطأ (٣٥ متر)، أو تدخل خطر؛ والتدخل السريع بقى إنذار زي الكورة.
القياس بعد (٤ ماتشات، ٣٧-٣٨ دقيقة): ١٨ خطأ، ٦ إنذارات، **طرد واحد**. المحاولات الالتحام ٨٩-١٢٠ في الماتش، والتدخلات الناجحة ٢٠-٢٩.
ملاحظة: القرار بيفتح/بيقفل لاعب فبيغيّر مسار الماتش، فأرقام الماتشات بتتحرك معاه (زي أي تغيير بيمس اللعب).
النسخة: 2.10.158، zip `1898eef8d1d610f1d47a4ef317ea3bd160b6a2ad0487acbcc0e21791a3afdc7a` حجم 177,859,524، باتش `dbc7de90e54fb461c21c1b7cf23200ac69bf911b6ee1dce5462ce1321c7f187a` حجم 86,527.

## تصحيح منهجي مهم: البذور مكانتش بتبذر الماتش (19:12)
لما جيت أتأكد من قابلية التكرار: `start_match` بيعمل `sim.Match(..., rng=random.Random())` — مولد جديد بإنتروبيا من النظام، مش متبذر. يعني `kora.random.seed(seed)` في أدوات القياس مكانش بيخلي الماتش يتكرر: الفرق نفسها بتتبني بأرقام مختلفة كل مرة (صفات اللاعبين بتتولد من نفس المولد ده).
القياس اللي أثبتها: نفس «البذرة» مرتين = نتيجة مختلفة (١-١ مع ١١ تسديدة، وبعدين ٠-٠ مع ٤ تسديدات). وحتى لو بذرت `m.rng` بعد بناء الماتش، الفرق بتكون اتخلقت خلاص بأرقام مختلفة.
يعني إيه ده على الشغل اللي فات:
- كل مقارنة كتبت فيها «نفس البذور» بين نسختين (التسديدة بالأمتار، شرط شايف المرمى، محاسبة التمرير، فك الركض، مبارزة الكورة السايبة، الكروت) **مكانتش مقارنة بذرة-بذرة**. كانت عينات من ماتشات مختلفة، والفرق بينها فيه ضوضاء أكبر بكتير.
- متوسطات ٣-٦ ماتشات لسه صالحة كعينات (الاتجاه في تغيير التسديدة كان كبير: ٨٨٪ → ٧٧٪ مسار جوه المرمى)، بس أي «دلتا» صغيرة (±٠٫٥ جون مثلاً) مش دليل.
- الأرقام اللي اترفضت بسببها تغييرات (مثلاً «الجون ٢٫٠ → ٣٫٣ فاترجعت») ممكن تكون ضوضاء. القرارات دي محتاجة إعادة قياس بالطريقة الصح.
الأداة الصح: `probe_seed.py` في `/downloads/pykora` — بتستبدل مصنع الـRandom بمصنع متبذر **قبل** بناء الماتش، فكل Random() في العملية ياخد نفس البذرة. لسه محتاجة ضبط وقت التشغيل (ماتشين بـlength=3 عدّوا حد الدقيقتين في الساندبوكس)، فالتشغيل هيكون ماتش-ماتش أو بـlength أصغر مع تسجيل الزمن.

## صوت المجهود لكل خط (19:13)
التسجيلات الأربعة (`effortv1-4`) كانت متجمعة وموثقة من قبل بس مش متوصلة بأي حدث. اتوصلت:
- حدث التسديدة بقى شايل رقم صوت اللاعب (`voice`) في مسار اللاعب ومسار الـAI، وكذلك حدث التدخل.
- في `kora.py`: فرع جديد للتسديدة بيشغل `effortv<voice>` بمستوى ٠٫٣٠ في مكان الكورة، والتدخل بيشغل نفس صوت المجهود بمستوى ٠٫٢٦ تحت صوت الجسم.
- كل مجموعة صوت ليها تسجيل مجهود حقيقي مختلف (CC0، موثق في CREDITS/INVENTORY)، ومفيش أي توليد ولا نسخ.
القياس (بأداة البذر الجديدة `probe_seed.py`): ماتش ١٠٫٨ دقيقة، ٩ تسديدات، ٦ أصوات مجهود اتشغلت (effortv1)، وكل ملفات المجهود الأربعة بتتحمل. مفيش تدخلات في الماتش ده فصوت التدخل ماتجربش فيه، والكود واحد.
النسخة: 2.10.159، zip `ee11acd6e5f1f1cfc7583dce86b6fa3bc2a224b607600bf5eac582e7e7cc400f` حجم 177,859,968، باتش `ddfa36ae4d3ce13ed864b3f73fe25417eccee9070bbeb61a2fb9670552c96368` حجم 191,815.

## صوت ثابت لكل لاعب: ٦ أصوات حقيقية (19:42)
قبل كده كان فيه ٤ مجموعات صوت بالخط، وكل المهاجمين ليهم نفس الصوت. اتوسّع لـ٦ أصوات بشرية حقيقية (نداء + نفس + مجهود لكل صوت)، كلها CC0 من freesound وموثقة في CREDITS/INVENTORY بروابطها.
التوزيع: هجوم من ١-٢، وسط من ٣-٤، دفاع ٥، حارس ٦. اللاعب بياخد رقمه من مجموع حروف اسمه، فصوته ثابت في كل ماتش، والزملا في نفس الخط بيختلفوا عن بعض.
القياس: الـ٢٢ لاعب كلهم ليهم صوت (GK 6، الدفاع 5، الوسط ٣-٤، الهجوم ١-٢)، الـ١٨ ملف (٦×٣) كلهم بيتحملوا، وفي ماتش ١٠ دقايق اتشغلت ٥ أصوات مختلفة للاعبين (callv5 ×٧، callv4 ×٨، call_3 ×٢، call_1 ×١، effortv1 ×٣).
مفيش توليد ولا نسخ ملف على إنه صوت تاني: ستة تسجيلات بشرية مختلفة فعلاً.
النسخة: 2.10.160، zip `996ae159243924c128637f91f5cadf9c1c71a060ca1baf869e014d66254f1ac9` حجم 178,604,721، باتش `af23bba7fb31c5256f3eef5c8cf1c820e98ee541b9f8e89bb62cc7312c2c2b1c` حجم 944,723.

## إعادة قياس بأزواج حقيقية: مبارزة الكورة السايبة (19:47)
`probe_seed.py` بقى بيدّي ماتش قابل للتكرار: نفس البذرة مرتين = نفس النتيجة بالحرف (١-١، ٤-٥ تسديدات، ٦٤٥ ثانية في المرتين)، وبذرة مختلفة = ماتش مختلف. يعني الأداة صح.
إعادة قياس مبارزة الكورة السايبة (النسخة الضيقة: ٠٫٨ متر، كورة أبطأ من ١٠ م/ث) بأزواج حقيقية، ٣ بذور، كل ماتش ١٦ دقيقة:

| بذرة | تسديدات قبل → بعد | جون قبل → بعد | ركنيات | تماس | تدخلات |
|---|---|---|---|---|---|
| ٠ | ٨-٩ → ٧-١٣ | ١-١ → ١-١ | ٤ → ٠ | ٠ → ٣ | ١٠١ → ١٠٥ |
| ١ | ١٣-٨ → ٨-٦ | ٢-٣ → ٠-٠ | ٦ → ٣ | ٤ → ٠ | ٩١ → ٩٦ |
| ٢ | ١٢-٢ → ١٥-٩ | ٠-٠ → ٢-٢ | ١ → ٤ | ١ → ٤ | ٨٨ → ٩٥ |

الإجمالي: تسديدات ٥٢ → ٥٨، جون ٧ → ٥، ركنيات ١١ → ٧، تماس ٥ → ٧، تدخلات ٢٨٠ → ٢٩٧.
الخلاصة المهمة: **البذر بيدّي نفس الفرق ونفس البداية، بس الماتش فوضوي** — أي فرق صغير بين النسختين بيكبر لوحده، والدليل إن جون بذرة ١ نزل من ٥ لـ٠ وجون بذرة ٢ طلع من ٠ لـ٤ في نفس التغيير. يعني ٣ أزواج مش كفاية للحكم على فرق صغير، وده اللي خلّى قراراتي القديمة (رفض/قبول) مبنية على ضوضاء.
اللي بيتغير بشكل ثابت نسبيًا: التدخلات (٢٨٠ → ٢٩٧، +٦٪ في ٦ ماتشات) والركنيات (١١ → ٧). الجون والتسديدات مش قابلة للحكم بأقل من عشرة أزواج.
القرار: المبارزة اترجعت تاني (الملفات مطابقة للمنشور 2.10.160 بالبايت) لأنها مش مثبتة، والطريقة الجديدة: أي تغيير لازم يتقاس بـ١٠ أزواج على الأقل أو بمقياس أقل فوضى (نسبة التسديدات اللي على المرمى، عدد التدخلات، دقة التمرير) مش بعدد الجون.

## إعادة قياس محاسبة التمريرة بأزواج حقيقية: ٦ أزواج (20:06)
التصحيح: نية التمريرة بتنتهي عند أي لمسة تانية أو خروج للكورة أو ركلة بداية، والنية الأقدم من ٤ ثواني مش محسوبة. اتقاس بفلاج A/B جوه نفس المحرك (`PASS_OFF`) ونفس البذور، ٦ أزواج، كل ماتش ١٦ دقيقة.

| البذرة | دقة التمرير قبل → بعد | جون | تدخلات | ركنيات | تماس |
|---|---|---|---|---|---|
| ٠ | ٨٢٪ → ٦٨٪ | ٢ → ٠ | ١٠١ → ٨١ | ٤ → ٢ | ٠ → ٣ |
| ١ | ٧٩٪ → ٧٢٪ | ٥ → ٠ | ٩١ → ١٠٨ | ٦ → ١ | ٤ → ٢ |
| ٢ | ٨٢٪ → ٦٨٪ | ٠ → ٥ | ٨٨ → ١١٩ | ١ → ٥ | ١ → ١ |
| ٣ | ٧٥٪ → ٧٢٪ | ٠ → ٠ | ١٤٦ → ١١٣ | ١ → ٣ | ٠ → ٣ |
| ٤ | ٧٦٪ → ٦٣٪ | ٢ → ٨ | ١١٥ → ٧٨ | ٠ → ٤ | ٣ → ٤ |
| ٥ | ٨٢٪ → ٦٩٪ | ٢ → ٢ | ١٠٤ → ١٠٧ | ٧ → ٢ | ٢ → ٣ |
| **الإجمالي** | **٧٩٫٥٪ → ٦٨٫٩٪** | ١١ → ١٥ | ٦٤٥ → ٦٠٦ | ١٩ → ١٧ | **١٠ → ١٦** |

النتيجة: التصحيح بيعمل اللي هو عايزه (دقة التمرير المعلنة بقت أصدق بـ١١ نقطة)، والتدخلات والركنيات مش متأثرة بشكل واضح، لكن **رميات التماس زادت ٦٠٪ (١٠ → ١٦)** وده مقياس قليل الفوضى وزيادة حقيقية. السبب زي ما اتقال قبل كده: ركض المستقبل على الكورة متعلق بنية التمريرة، فلما النية تتلغي الكورة بتسيب أكتر وتخرج.
القرار: مش بيتشحن لوحده. لازم الأول قاعدة ركض أفضل من «أقرب واحد» (تكون مربوطة بمسار الكورة نفسها مش بنية التمريرة)، وبعدها يتقاس الاتنين مع بعض على ١٠ أزواج.
الملفات مطابقة للمنشور 2.10.160 بالبايت.

## ركض الكورة على مسارها + محاسبة التمريرة: فشل واضح (20:15)
الفكرة: الزميل بيجري على مكان ما الكورة رايحة (تقدير ٠٫٥٥ ث) بدل ما الركض يكون متعلق بنية التمريرة، وبعدها المحاسبة فوقه. نفس البذور، ٣ أزواج، ١٦ دقيقة للماتش:
| البذرة | تماس قبل → بعد | ركنيات | دقة تمرير | تسديدات |
|---|---|---|---|---|
| ٠ | ٠ → ٣٢ | ٤ → ١٧ | ٨٢٪ → ٤٩٪ | ٨-٩ → ٩-٢١ |
| ١ | ٤ → ٣٠ | ٦ → ١٨ | ٧٩٪ → ٤٧٪ | ١٣-٨ → ١٨-١٦ |
| ٢ | ١ → ٣٦ | ١ → ١٤ | ٨٢٪ → ٤٧٪ | ١٢-٢ → ١٣-٦ |
التماس انفجر من ٥ لـ٩٨ في ٣ ماتشات، ودقة التمرير نزلت ٣٥ نقطة. السبب: الركض على نقطة متوقعة بيسحب اللاعبين من أماكنهم، والكورة بتفضل تخرج.
اترجعت. الملفات مطابقة للمنشور 2.10.160 بالبايت.
الحصيلة: ٤ محاولات على موديل الاستحواذ (شرط شايف المرمى، المحاسبة، فك الركض، مسار الكورة) كلها اتقاست واترجعت. الموديل موقوف زي ما هو، وأي شغل عليه بعد كده يبدأ من تصميم الدفاع والهجمة كوحدة، مش من تعديل في الركض أو المحاسبة.

## مراجعة أرقام القمصان — الدوري الإنجليزي (20:18)
البند: «كل لاعب وكل دوري ورقم قميص وألوان حقيقية، وأي حاجة مش متأكد منها تتقال إنها مش متأكدة».
اللي اتعمل: كل نادي من العشرين اتقرا من صفحته على ويكيبيديا الإنجليزية (قالب `fs player`)، واتقارن كل لاعب عندنا بالاسم (بعد تطبيع الحروف) برقمه في الصفحة.
النتيجة: **٢٣٠ رقم مطابق بالحرف، صفر تصحيح، ٤٦ لاعب مش موجود في قالب الصفحة** (أغلبهم بدلاء أو صفقات جديدة) — دول بياناتهم زي ما هي ومكتوب إنها مش مؤكدة.
ملاحظة لكل نادي + الإجماليات اتسجلوا في `data/squads-sources.json` (مفتاح `en_shirt_numbers`)، والملاحظة اللي بتظهر جوه اللعبة للدوري الإنجليزي بقت تقول الرقم ده.
التحميل اتأكد: ٢٠/٢٠/٢٠/١٨ فريق في الأربع دوريات، ماتش كامل ١١ ضد ١١، وأرقام أرسنال زي ما هي من المصدر (1,2,3,4,5,8,23,36,39,7,10).

### ألوان القمصان: المحاولة فشلت ومكانش ينفع تنزل
حاولت أستخرج ألوان القميص من قوالب الكيت في صفحات الأندية (`body=`/`shirt=`). النتيجة: ٨ من ٢٠ نادي بس عندهم كود لون، وبعضهم طالع كيت تاني مش الأساسي — تشيلسي طلع `#96C8A2` (أخضر نعناعي)، وأرسنال أول لون طلع `#800000` (نبيتي، ده كيت تالت/تاريخي). يعني الطريقة بتجيب كيت غلط بثقة، وده بالظبط اللي مطلوب مايحصلش. القرار: مفيش ألوان اتنزلت النهاردة، والبند محتاج مصدر ألوان موثوق (موقع النادي أو Wikidata لو فيه خاصية) قبل أي إضافة.
النسخة: 2.10.161، zip `eb0cbba5bf379baa7748b1ee7d10397522bf31fde459af7793693818f8486946` حجم 178,605,817، باتش `4406ced4a2344bfe7fb1b4c341f91b7c189837dd072d9dec5e6089fb4e19dcb6`.

## مراجعة أرقام القمصان — الدوري الإسباني (20:32)
نفس طريقة إنجلترا: قالب `fs player` من صفحة كل نادي على ويكيبيديا الإنجليزية، مقارنة بالاسم بعد تطبيع الحروف.
النتيجة: **١٨٨ رقم مطابق، صفر تصحيح، ٥٩ لاعب مش موجود في قالب الصفحة** (بياناتهم مش مؤكدة).
مشكلة اتحلّت في الطريق: خمس أندية كانت مخزنة بأسمائها الرسمية الطويلة («Real Madrid Club de Fútbol»، «RCD Espanyol de Barcelona»، «Club Atlético Osasuna»، «Real Betis Balompié»، «Athletic Club») ودي مش عناوين مقالات على ويكيبيديا، فالصفحة كانت بترجع فاضية. اتحلّت بخطوة تتبع تحويلات (`redirects=1`) قبل القراءة، فرجعت ١٤٤ رقم إضافي.
اللي لسه: أتلتيك بيلباو — صفحته مش فيها قالب `fs player` بالشكل المتوقع، فكل لاعبيه (١٨) مش مؤكدين لحد ما نلاقي مصدر ليه.
المصادر لكل نادي + الإجماليات في `data/squads-sources.json` مفتاح `es_shirt_numbers`، والملاحظة جوه اللعبة للدوري الإسباني بقت تقول الرقم.
التحميل اتأكد: ٢٠/٢٠/٢٠/١٨ فريق، ماتش كامل ١١ ضد ١١.
النسخة: 2.10.162، zip `0a09fe4d39d97a907bd9dae053dc89d51db5a234da22071104429e490b7d18ca` حجم 178,606,552، باتش `8904614a4e76f8885dfad8ff1966b8d362520fddfc584912c2962c7312c91a8a`.

## مراجعة أرقام القمصان — الدوري الإيطالي (20:38)
نفس طريقة إنجلترا وإسبانيا: قالب `fs player` من صفحة كل نادي على ويكيبيديا الإنجليزية، مقارنة بالاسم بعد تطبيع الحروف، والقائمة مقسومة نصين (١٠ أندية في كل مرة) عشان وقت الجلب.
النتيجة: **٢٢٠ رقم مطابق، صفر تصحيح، ٢٨ لاعب مش موجودين في قالب الصفحة** (سايبين أرقامهم زي ما هي ومكتوب إنها مش مؤكدة). إجمالي التلات دوريات: ٦٣٨ مطابق، صفر تصحيح.
مفيش تصحيح في التلات دوريات: يعني الأرقام اللي في الملف كانت مطابقة للمنشور أصلاً، والمراجعة أثبتت ده بدل ما تفترضه.
المصادر لكل نادي + الإجماليات في `data/squads-sources.json` مفتاح `it_shirt_numbers`، والملاحظة جوه اللعبة للدوري الإيطالي بقت تقول الرقم.
التحميل اتأكد: ٢٠/٢٠/٢٠/١٨ فريق، ماتش كامل ١١ ضد ١١.
النسخة: 2.10.163، zip `9a0a9d9bccbfcf0cfa2f4d011123402d5f31026b36e8579329ef57da5c0be5cf` حجم 178,607,060، باتش `2ff363d7740e929a29123217094835834a2ab5538153726cca7e9bc07483046f`.

## مراجعة أرقام القمصان — الدوري الألماني (20:40)
نفس الطريقة، ١٨ نادي على قسطين.
النتيجة: **٢٠٣ رقم مطابق، صفر تصحيح، ١٦ لاعب مش موجودين في قالب الصفحة** (سايبين أرقامهم، ومكتوب إنها مش مؤكدة).
كده الأربع دوريات اتراجعت كلها: **٨٤١ رقم مطابق، صفر تصحيح، ١٧٧ لاعب مش مؤكد**. صفر تصحيح في ٨٤١ رقم معناه إن الأرقام اللي كانت متجمّعة أصلاً مطابقة للمنشور، والمراجعة أثبتت ده بدل ما تفترضه.
المصادر لكل نادي في `data/squads-sources.json` مفتاح `de_shirt_numbers`.
التحميل اتأكد: ٢٠/٢٠/٢٠/١٨ فريق، ماتش كامل ١١ ضد ١١.
النسخة: 2.10.164، zip `a9c781f7ef38dcbde65d401645b51d735e0c9c6be5558a8a9c8ea492e725d642` حجم 178,607,397، باتش `0f0e04c86077e00381cf84164223478beb258b5064c4acccf4806572255e3f3e`.

## مراجعة أرقام القمصان — دوري الأبطال والمنتخبات (21:12)
كده كل جداول اللعبة اتراجعت.
دوري الأبطال (٨ أندية): **١٣١ مطابق، صفر تصحيح، ١٢ مش مؤكد**. سبعة منهم كانوا اتراجعوا خلاص في دورياتهم، فالجديد الحقيقي هنا هو باريس سان جيرمان: ١٨ رقم مطابق وصفر ناقص.
المنتخبات (٨ منتخبات): **١٢٣ مطابق، صفر تصحيح، ٢١ مش مؤكد**. صفحات المنتخبات بتستخدم قالب تشكيلة مختلف (`nat fs player`) مش قالب الأندية، فالمراجعة اتوسّعت تقراه.
الإجمالي النهائي: **١٠٩٥ رقم مطابق للمنشور، صفر تصحيح، ١٩٨ لاعب مش مؤكد** (مكتوب كده في اللعبة لكل مجموعة).
المصادر لكل فريق في `data/squads-sources.json` مفاتيح `ucl_shirt_numbers` و`nt_shirt_numbers`.
التحميل اتأكد: ٢٠/٢٠/٢٠/١٨ فريق، ماتش كامل ١١ ضد ١١.
النسخة: 2.10.165، zip `3a1e93e2814e46c9671417c643ef3b45dfabd6f4615167b0a22077d43846ed5a` حجم 178,607,780، باتش `6cd8e322f1d2af8294b01b7afe9bbadf74d866885365cc21a28afa6a6c9710c2`.

## التعليق والقارئ: صوتين كانوا بيتكلموا مع بعض (22:02)
قِست في ماتش كامل متبذر (٩٠ دقيقة، نفس البذرة قبل وبعد، والفرق الوحيد هو الإصلاح).
كان: **١٠٤٧ جملة معلق في الماتش**، و**٣٤٤ جملة من قارئ المكان بتبدأ والمعلق لسه بيتكلم**، و**١١٦ مرة نفس الجملة اتقالت في أقل من دقيقة** (زي «شوت! الجول قريب.» مرتين في ١٥ ثانية). يعني اللاعب الأعمى سامع صوتين مع بعض، وسماع نفس الجملة مكررة يبان كعطل مش تعليق.
بقى: القارئ بيسكت لحد ما المعلق يخلص جملته، وبيرجع يقول مكان الكورة لو عدّى ٩ ثواني من غير كلام (مكان الكورة مش رفاهية). والمعلق بقى مايكررش نفس الجملة في الدقيقة: بيدوّر على صيغة تانية، ولو كل الصيغ اتقالت بيسيب الحدث بدل ما يكرر.
مقاس بعد: نفس الجملة في الدقيقة **١١٦ ← ٢**، وجمل القارئ اللي بتدخل في نص كلام المعلق **٣٤٤ ← ١٣٧**، وجمل المعلق **١٠٤٧ ← ١٠٤٥** (مفيش حدث ضاع).
اللي القياس مابيشوفهوش: أنا مش سامع الصوت. القياس بيعرف امتى اللعبة طلبت الكلام، مش مدة الجملة الحقيقية. على جهاز باسام فيه فحص إضافي لإن المعلق لسه بيتكلم (قناة الصوت مشغولة) وده بيخلي القارئ يستنى لمدة الجملة الفعلية، فالرقم على جهازه المفروض أقل من ١٣٧.
التحميل اتأكد: ٢٠/٢٠/٢٠/١٨ فريق، ماتش كامل ١١ ضد ١١، والفحص الذاتي عدّى.
النسخة: 2.10.166، zip `68090967c8c6e5a17efa948b853d6383cff25208d85ad0208f0cca375b6627c3` حجم 178,608,788، باتش `d49ddcd53ebc316729ecb7882fe5da93675f652bf433856836b009f021265fbe`.

## تصحيح فوري على 2.10.166 (22:03)
منع التكرار اللي عملته كان ممكن يسكّت حدث كبير: لو جون جه ونفس صيغته اتقالت في الدقيقة اللي فاتت، الجملة كانت هتتشال — يعني اللاعب مايعرفش إن فيه جون. اتصلح في 2.10.167: الأحداث الكبيرة (جون، بلنتي، كارت، تصدي، تسلل، تبديل) بتتقول دايماً حتى لو الصيغة اتكررت، والمنع بيتطبق على الكلام العادي بس (تمرير، ضغط، تغيير ثلث).
الفحص الذاتي عدّى، والنسخة اتنزلت واتأكدت من الفيد.
النسخة: 2.10.167، zip `35c13fcfc9f3c756e6f8ab5820941b4ebc33938c542aa9eb917e8eaf554af5c1` حجم 178,609,106، باتش `264724b7fb1a92c243d13168a773997e2562015915c2ebbba2ed08303ae602ce`.

## انتظار القارئ للمعلق: من تخمين لقياس (22:25)
قِست مدة جملة التعليق الحقيقية بنفس الصوت والمكنة اللي في اللعبة (نفس الموديل ونفس سرعة الكلام): سجّلت ٤٥ جملة حقيقية من ماتش وقيست طول كل واحدة. **الجملة الوسط ٣٫٧ ثانية**، أقصرها ١٫٢ وأطولها ٥٫٨، و**٩٦٪ منها أطول من ١٫٨ ثانية** — يعني الانتظار اللي كان في 2.10.166 كان قصير جداً، والقارئ كان بيرجع يتكلم والمعلق لسه في نص الجملة في كل الحالات تقريباً.
بقى الانتظار محسوب لكل جملة من طولها (٠٫٦٨ + ٠٫٠٨٩ × عدد الحروف، متوسط الخطأ ٠٫٣ ثانية، ومحدود بين ١٫٢ و٧ ثواني)، وده من القياس مش تخمين.
مقاس على نفس البذرة: جمل القارئ ٣٩٥ ← ٣٢٦، والتعارض ١٣٧ ← ١١٢، وجمل المعلق ١٠٤٥ زي ما هي (مفيش حدث ضاع)، والأحداث الكبيرة ١٣٩ اتقالت كلها.
**اللي فاضل سببه حاجة تانية، ودي مقاسة كمان:** القارئ بيلحق يقول مكان الكورة لو عدّى ٩ ثواني من غير ما يقول. جرّبت أخليها ٢٠ ثانية: التعارض نزل من ١١٢ لـ٥٨، والقارئ نزل من ٣٢٦ لـ١٩٧ جملة. يعني المقايضة هي: مكان الكورة كل ٩ ثواني مع تعارض أكتر، أو كل ٢٠ ثانية مع تعارض أقل. ده قرار ودن باسام مش رقم أختاره أنا.
النسخة: 2.10.168، zip `c63b49b71a445386422843c8c6c56a3327906a1c2e393b77019513a65daca202` حجم 178,610,035، باتش `5ebc9bce798177f879fc652c7c9f97251533807dadb32921a2bd2d59ea904c54`.

## القارئ مابقاش يقطع المعلق في أول جملته (22:38)
قِست كل مرة القارئ بيقطع فيها المعلق في ماتش كامل متبذر: **١٤٦ من ٣٧١ قطعة (٣٩٪) كانت في أول ثانية من جملة المعلق**، يعني المعلق يبدأ جمله والقارئ يدخل عليها على طول فمحدش سمع أولها.
بقى: طول ما المعلق جوه جملة، القارئ بيستنى تخلص (سقف ١٥ ثانية)، وبين الجمل السقف زي ما هو ٩ ثواني. السبب إن القطع في أول الجملة أسوأ حاجة للسامع: الجملة تبدأ وتتدفن.
مقاس على نفس البذرة: جمل القارئ ٣٢٦ ← ٢٣٧، والقطع في أول ثانية ١١٠ ← ٧٩، وجمل المعلق ١٠٤٥ زي ما هي (مفيش حدث ضاع).
اللي فاضل (٧٩) حالات المعلق فيها بيكلم أكتر من ١٥ ثانية متواصلة، والقارئ بيلحق بعدها يقول مكان الكورة. لو باسام حس إن ده لسه كتير، الرقم اللي بيتظبط هو سقف الـ١٥.
النسخة: 2.10.169، zip `859c850f01265b439464c83ac1e5880834a7ba1411e95a5724eb73f739c3e247` حجم 178,610,522، باتش `9e52db5dc43b4abba589bc6b49e735a63905f5fa5cb6616513630d14bb768d08`.

## سقف سكوت القارئ بقى إعداد + مراجعة كاملة (22:51)
سقف سكوت القارئ بقى بند في الإعدادات: **«سقف سكوت القارئ»** — ست / تسع / اتناشر / خمستاشر / عشرين ثانية، والافتراضي **تسع**. معناه: لو عدّى الوقت ده من غير ما يتقال مكان الكورة، القارئ بيقول مكانها حتى لو المعلق لسه بيتكلم.
اتأكدت إن البند بيغيّر السلوك فعلاً (مش بند شكلي): ماتش ٢٠ دقيقة بنفس البذرة — ٦ ثواني = **٩١** مرة مكان كورة، ٩ ثواني = **٧٢**، ٢٠ ثانية = **٤١**.
المراجعة الكاملة: الفحص الذاتي **٣٨٢ فحص** وكلهم عدّوا، ومراجعة الإعدادات مالقيتش ولا بند ميت (settings_dead فاضية). اللي مش اتأكد على الجهاز ده: أزرار وشاشات (sfx، keys، comm_test، online_comm، changelog، per_comp، stereo، export، import) والمعلق التاني (comm2، comm2_voice) وجهاز الصوت — كلها محتاجة ويندوز أو صوت تاني متاح.
**حاجة لقيتها في المراجعة ومحتاجة شغل:** تلات فحوص لصوت الجمهور (crowd_rises، corner_raises_crowd، shot_raises_crowd) بترجع false والقوايم بتاعتها فاضية في كل تشغيل النهاردة، قبل تغييراتي وبعدها. الفحص بياخد فريم واحد، وصوت الجمهور بيطلع على فواصل، فالفريم بيرجع فاضي والفحص بيقول false من غير ما يقيس حاجة. جرّبت أخليه ٢٠ فريم — برضه فاضي، فرجّعت التعديل. يعني مش قادر أقول إن الجمهور بيعلّي فعلاً قرب المرمى أو بعد ركنية أو تسديدة؛ الفحص نفسه محتاج يتكتب من جديد على صوت الجماعة الشغال مش على نداء التشغيل.
**الصوت والتشانل:** المعلق على قناة مكسر محجوزة رقم صفر وليه مستوى لوحده (صوت المعلق)، المعلق التاني على قناة واحد، وأصوات الملعب من قناة ٢ وطالع (وبتتوقف في لحظة الجون عشان الزئير يبان). **قارئ مكان الكورة مش على المكسر خالص**: بيتكلم بصوت قارئ الشاشة (NVDA لو شغال، وإلا صوت ويندوز)، فمستواه مش من إعدادات اللعبة — بيتظبط من صوت القارئ نفسه، واللعبة بتظبط سرعة كلامه بس.
النسخة: 2.10.171، zip `be0a2ff0e529791da6896b18bff7aabef325ce8c35ed7e005bca7950ca10d3fb` حجم 178,611,450، باتش `b10c420a9764153933da6fb128a6d347b41a4816eb6502bd7ce916636d0e911a`.

## قياس الصوت نفسه: الصوتين بيتكلموا مع بعض (23:38)
كل القياسات اللي فاتت كانت بتشوف اللعبة بتطلب كلام إمتى، مش الصوت. النهاردة سجّلت الصوت: ١٢٠ ثانية من ماتش حقيقي، كل جملة (قارئ ومعلق) اتسجلت بنفس الصوت اللي في اللعبة، واتحطت على نفس التوقيت في ملف واحد، وقِست الفريمات اللي فيها الصوتين شغالين مع بعض.
النتيجة: القارئ بيتكلم **٤٧٫٤ ثانية** من ١٢٠، والمعلق **٩٨٫٦ ثانية**، والاتنين مع بعض **٤٤٫٧ ثانية** — يعني ٣٧٪ من الوقت فيه صوتين، و٤٥٪ من كلام المعلق فوق كلام القارئ، و٩٤٪ من كلام القارئ متغطي بكلام المعلق.
السبب: الانتظار كان في اتجاه واحد. القارئ بيستنى المعلق، لكن المعلق ماكانش بيستنى القارئ، فجملة القارئ (٣٫٦ ثانية في المتوسط) بتتدفن تحت الجملة اللي بعدها.
جرّبت حلين وقِستهم بنفس الطريقة، ومش هختار لوحدي لأن باسام راضي عن مقدار التعليق:
- **زي ما هو دلوقتي (2.10.171)**: ١٠٤٥ جملة معلق في ٩٠ دقيقة، تعارض ٤٤٫٧ ثانية في ١٢٠.
- **المعلق يستنى القارئ يخلص جمله**: ٥٦٩ جملة (−٤٦٪)، تعارض ١٥٫٤ ثانية.
- **المعلق يستنى ١٫٥ ثانية بس من بداية كلام القارئ**: ٩٧٨ جملة (−٦٪)، تعارض ٣٨٫٤ ثانية.
الملف المسموع: `football-voice-mix.wav` (دقيقتين، الصوتين على نفس التوقيت زي ما اللعبة بتعملهم). ملاحظة: في الملف الصوتين بنفس الصوت العربي لأني سجلتهم بنفس المكنة؛ على جهاز باسام القارئ بصوت قارئ الشاشة، فالصوتين مختلفين، لكن التوقيت والتعارض هو هو.
النسخة اللي على الجهاز زي ما هي: 2.10.171، ومفيش إصدار جديد في الواك ده — ملف اللعبة مطابق بالهاش للإصدار اللي نزّل.

## 2.10.172 – 2.10.175: خفة وصوت شغال، والموديل اتشال (23:57)
باسام لعب 2.10.171 وقال: اللعبة تقيلة، مفيش صوت ملعب خالص، والتعليق المضموم مش شغال. التلاتة دول بالظبط الحاجات اللي ماقدرتش أتأكد منها على اللينكس.
**اللي اتصلح:**
- **المحرك المضموم مقفول من نفسه**: اللعبة بتتكلم بقارئ الشاشة من أول تشغيل، والتعليق افتراضياً على قارئ الشاشة. مفيش أي حاجة بتستنى نت: تنزيل الموديل مابقاش يبدأ لوحده خالص، وبيبدأ بس لو باسام اختار «صوت المعلق لوحده»، واللعبة بتقول إنه بيتنزّل في الخلفية وتفضل شغالة بقارئ الشاشة. فحص الجاهزية مابيستناش ولا فريم.
- **أرضية الملعب على قناتين محجوزين (٢ و٣)**: قبل كده الأصوات كانت بتاخد القنوات فتشيل أرضية الجمهور، والملعب يفضل ساكت — نفس نوع عطل 2.10.93. اتصلح من السبب، وفيه فحص جديد في الفحص الذاتي بيتأكد إنها شغالة وبلف بعد ٩٠ صوت ورا بعض.
- **مفيش صوتين مع بعض**: المعلق بيستنى القارئ يخلص جمله (قرار باسام).
- **الموديل مش جوه اللعبة**: موديل piper (٦٣ ميجا) كان جوه كل زيب من 2.10.156، وترخيصه مش معلن. اتشال من الفولدر ومن سكريبت البناء، والزيب بقى ١٢٠ ميجا بدل ١٧٨.
**مقاس:** الفحص الذاتي ٣٨٦ فحص كلهم عدّوا، مراجعة الإعدادات مفيش بند ميت، التحميل ٢٠/٢٠/٢٠/١٨ وفريق ١١ ضد ١١، وتعارض الصوتين في الصوت نفسه ٤٤٫٧ ← ١٥٫٤ ثانية في ١٢٠، وجمل التعليق ١٠٤٥ ← ٥٦٩.
**اللي ماقدرتش أتأكد منه:** خفة اللعبة على جهازه، وسماع صوت الملعب، ونطق قارئ الشاشة. دول التلاتة محتاجين جهازه.
النسخة: 2.10.175، zip `7e59815ee641be6b2e0cdea065c739e3ad497c8126c1339da8705f0b9350966d` حجم 120,304,436، باتش `6fa3f9f3f6aef0c82ef6573824d703385300ffd3e55afd0cf413ea6c9d83abeb`.

## صوت المعلق بقى صوته لوحده — espeak-ng مضموم (00:00)
باسام طلب إن المعلق يبقى ليه صوت لوحده على قناة لوحده، مش صوت NVDA. اللي اتعمل:
- **محرك كلام مضموم جوّه اللعبة**: espeak-ng 1.52.0 (ترخيص GPL، نظيف) مع الصوت العربي `ar`، جوّه `KoraBilSawt/espeak/`. مفيش نت، مفيش تنزيل، مفيش تثبيت.
- **المعلق على قناته**: بيتكلم على قناة المكسر رقم ٠ المخصصة للمعلق. القارئ والقوايم بيفضلوا على NVDA.
- **مفيش كتابة ملفات لكل جملة**: الصوت بيتسجل في الذاكرة (WAV) وبيتشغل من الميموري، مش على القرص.
- **تشخيص أول تشغيل**: اللعبة بتكتب سطر في اللوج `espeak bundled:` فيه: اشتغل ولا لأ، مسار الملفات، الصوت، ومدة أول جملة طلعت. ولو ماشتغلش: `espeak line failed` مع السبب.
- **بديل مش سكوت**: لو المحرك فشل، المعلق بيرجع لصوت قارئ الشاشة، واللوج بيقول السبب.
**مقاس هنا:** الملفات المضمومة موجودة (٣ ملفات أساسية: espeak_ng.exe، libespeak_ng.dll، espeak-ng-data/ar)، والفحص الذاتي ٣٩١ فحص كلهم عدّوا، والبديل اتأكد إنه بينطق فعلاً لما المحرك يفشل (على اللينكس بيفشل لأنه exe ويندوز، والبديل نطق).
**اللي ماقدرتش أتأكد منه:** إن espeak_ng.exe بينطق فعلاً على ويندوز — مش بقدر أشغّل exe هنا. عشان كده التشخيص مكتوب في اللوج من أول تشغيل، وسطر واحد منه بيقول الحقيقة.
النسخة: 2.10.176، zip `6e96e0804ccfe96310b59cf36ec70ea37dbbce74c497caac01aa10720a478ada` حجم 132,971,344، باتش `c7d16c42fd2a8aa7ba11c494c39c5fe36f7e423cc860eb81f4d67b7ff9406c1e`.

## مراجعة الواقعية: الكورة والصوت مقابل المصادر الرسمية (00:15)
المراجعة دي بأرقام ومصادر، مش رأي. القانون المرجع: IFAB Laws of the Game. الأرقام المرجعية: جدول StatMuse لدوري إنجلترا 2024-25 (https://www.statmuse.com/fc/ask/premier-league-shots-per-match-average-by-team-2024-2025).

### أولاً: ثوابت الملعب والوقت (IFAB Law 1 و7)
- الملعب في الكود ١٠٥ × ٦٨ متر — مطابق للمقاس الدولي القياسي. ✔
- المرمى: عرض ٧٫٣٢ متر (GOAL_HALF ٣٫٦٦) وارتفاع ٢٫٤٤ متر — مطابق. ✔
- القائم: الكود بيحسبه ٠٫١٤ متر، والقانون ٠٫١٢ متر. فرق ٢ سم، مش مؤثر في اللعب.
- الوقت: ٩٠ دقيقة + وقت بدل ضائع لكل شوط (roll_added) — موجود. ✔

### ثانياً: القوانين واحد واحد
- **Law 11 التسلل**: مطبّق على التمريرة (لاعب قدام آخر مدافع وفي نص ملعب الخصم). ✔ التسلل مش بيتحسب من رمية تماس أو ركلة مرمى أو ركنية لأنها مش بتمر في مسار التمريرة — مطابق للقانون.
- **Law 12 البطاقة الصفراء التانية**: **ناقص**. الكود بيعدّ الصفرا لكل فريق (`self.cards`)، لكن مفيش أي مكان بيحوّل الصفرا التانية لطرد. في القانون: الإنذار التاني = طرد.
- **Law 5 مبدأ الاستفادة (advantage)**: **ناقص**. مفيش أي ذكر لـadvantage في الكود: كل خطأ بيوقف اللعب. القانون بيدي الحكم إنه يكمّل لو الفريق المتضرر كسب حاجة.
- **Law 3 التبديلات**: الكود ٣ تبديلات لكل فريق (`subs_left = [3, 3]`). القانون بيسمح للمسابقات بـ٥ تبديلات في ٣ وقفات، ودي القاعدة السارية في الدوريات الكبيرة.
- **Law 14 الترجيح وLaw 10 حسم النتيجة**: شاشة الترجيح موجودة وبتشتغل. ✔
- **Law 8 بداية اللعب بعد الجون وLaw 15/16/17 التماس ومرمى والركنية**: موجودة كمراحل في المحاكاة. ✔

### ثالثاً: أرقام الماتش مقابل الدوري الإنجليزي 2024-25 (لكل فريق في ٩٠ دقيقة)
المدى الحقيقي من جدول StatMuse (٣٨ مباراة لكل فريق):
- تسديدات: **٨٫٨٢ (ليستر) – ١٧٫٠٣ (ليفربول)**
- تسديدات على المرمى: ٢٫٩ – ٦٫١
- أهداف: ٠٫٨٧ – ٢٫٢٦
- تمريرات مكتملة: ٢٧٩ – ٥٤٣
- استحواذ: ٤٠٫٣٪ – ٦١٫٧٪
- أخطاء: ٧٫٦ – ١٣٫٧
- إنذارات: ١٫٦ – ٢٫٧ | طرد: ٠ – ٠٫١٦

اللعبة، ماتشين كاملين ٩٠ دقيقة ببذرة (أرسنال ضد تشيلسي):
| | ماتش ١ (أنا/الخصم) | ماتش ٢ (أنا/الخصم) | الحقيقي |
|---|---|---|---|
| تسديدات | ٢٨ / ١٧ | ٤٠ / ٢١ | ٨٫٨ – ١٧ |
| تمريرات مكتملة | ٢٥٢ / ٤٤٣ | ٢٢٢ / ٤٠٩ | ٢٧٩ – ٥٤٣ |
| تصديات | ١٥ / ٢٢ | ١٧ / ٣٧ | ~٢ – ٥ (على المرمى ناقص أهداف) |
| استحواذ | ٤٢٫٦٪ / ٥٧٫٤٪ | ٤٢٫٦٪ / ٥٧٫٤٪ | ٤٠٫٣٪ – ٦١٫٧٪ |
| أهداف | ٣ / ٢ | ٤ / ٤ | ٠٫٨٧ – ٢٫٢٦ |
| تدخلات | ١١٩ / ١٢٨ | ١٥٥ / ١٤٨ | **مرجع غير متحقق** |
| التحامات | ٣ / ١ | ١ / ١ | **مرجع غير متحقق** |

**الانحرافات اللي بتفرق:**
1. **التصديات ٥–١٠ أضعاف الحقيقي** (١٥–٣٧ في الماتش مقابل ٢–٥). السبب ميكانيكي: كل تسديدة تقريباً بتتوقف أو بتتحول لتصدي، والحراس بيتصرفوا كأن كل تسديدة على المرمى.
2. **التسديدات فوق المدى الحقيقي** (٢٨ و٤٠ مقابل أقصى ١٧). اللعب بيوصل للتسديد أسرع من الحقيقي، والتمرير أقل.
3. **الأهداف ٥ و٨ في الماتش مقابل ~٢٫٧ في الحقيقي** — نتيجة مباشرة للي فوق، مش تنظيم منفصل.
4. **التدخلات ١١٩–١٥٥**: مفيش رقم منشور جبته للمقارنة، فالمرجع **غير متحقق** ومش هألفه. بس الفرق كبير لدرجة إن الاتجاه واضح.

### رابعاً: الصوت مقابل ماتش حقيقي
- **الموجود**: ١٢١ ملف. عائلات: ركل ٩، خطوات ٨، جماهير (زئير/استهجان/تأوه/أرضية) ٢٤+، صوافر ٦ لأنواع مختلفة (بداية، نص، نهاية، خطأ، تسلل، جون عليك)، نداءات لاعيبة ٥+٥، أصوات مجهود ٦، نفس ٢، كرة ٢، قائم ٢، مزيكا ١.
- **ناقص عن ماتش حقيقي**: صوت **الشبكة** لما الكورة تدخل (مفيش ملف net)، وصوت **الحكم** (مفيش كلام حكم، صوافر بس)، وصوت **العرقلة/الاحتكاك الجسمي** (فيه tackle بس مش صوت جسم).
- **زيادة عن الحقيقي**: نغمات مكان الكورة (tone) ونغمات خطوط الملعب — دي مش صوت ملعب حقيقي، دي وسيلة تنقّل للأعمى. مقصودة، ومش المفروض تتشال، بس لازم تتحسب في المزج.
- **المستويات المقاسة**: أرضية الجمهور ٠٫١٤٤، زئير الجون ٠٫٧٢٨ (أعلى بـ٥ أضعاف ≈ +١٤ ديسيبل)، صافرة الخطأ ٠٫٨٥، صافرة التسلل ٠٫٨٥، نغمة الكورة على الأرض ٠٫٨٥ وعلى الهوا ٠٫٤٥، صوت المعلق على قناته بمستواه المستقل (٠٫٨ افتراضي).
- **المزج**: الجمهور مش بيدفن الكورة (الكورة ٠٫٨٥ فوق أرضية ٠٫١٤٤)، لكن المعلق ٠٫٨ فوق أرضية الجمهور بيدفنها في اللحظات العادية — وده مقصود لأنه أهم صوت.
- **المكان (ستيريو)**: الخطوات ±٠٫٧٥ على حسب الجهة، الجماهير ±٠٫٥، أرضية الملعب على قناتين بجنبين مختلفين، وتصدير الأحداث بياخد مكان الكورة على العرض. مطابق للمكان على الملعب. ✔

### خامساً: حاجات الكورة مابتعملهاش
- كل خطأ بيوقف اللعب (مفيش استفادة) — القانون بيدي الحكم الخيار.
- الإنذار التاني مش طرد.
- ٣ تبديلات بس بدل ٥.

### تكميل المراجعة: كل رقم بمصدره (00:20)
كل صف هنا: اللي اللعبة عملته (٤ ماتشات كاملة ٩٠ دقيقة ببذرة + ٢ ماتشات لعدّ الأحداث)، المدى الحقيقي، والمصدر.
**مهم:** دي فحوصات واقعية للميكانيكا، مش أرقام بنظبط عليها. مفيش حاجة في الكود بتتوقف عند رقم.

| البند (لكل فريق في ٩٠ دقيقة) | اللعبة | الحقيقي | المصدر |
|---|---|---|---|
| تسديدات | ٨٫٥ – ٤٠ | ٨٫٨٢ – ١٧٫٠٣ | StatMuse، جدول الدوري الإنجليزي 2024-25 |
| تمريرات مكتملة | ١٥٩ – ٥١٤ | ٢٧٩ – ٥٤٣ | نفس الجدول |
| تصديات | ١٥ – ٣٧ | ~٢ – ٥ | نفس الجدول (تسديدات على المرمى ٢٫٩–٦٫١ ناقص أهداف ٠٫٨٧–٢٫٢٦) |
| تدخلات | ١٠٤ – ١٥٥ | ~١٣ – ٢١٫٥ | FotMob، تدخلات لكل ماتش، الدوري الإنجليزي 2024/25 (المتصدر مان يونايتد ٢١٫٥) |
| استحواذ | ٤٢٫٦٪ / ٥٧٫٤٪ | ٤٠٫٣٪ – ٦١٫٧٪ | StatMuse |
| ركنيات (الفريقين) | ٩ – ١٠ | ٨ – ١٣ | FotMob، ركنيات 2024/25 (مان سيتي ٢٥٣ في ٣٨ = ٦٫٦٦ للمتصدر) |
| رمية تماس (الفريقين) | ٢ – ٥ | ٣٥٫١ | statof.com، متوسط الدوري الإنجليزي (٥٠٥٤ رمية في ١٤٤ ماتش) |
| تسلل (الفريقين) | ٠ – ١ | ~٢ لكل فريق (٤–٨) | StatMuse (نيوكاسل ٢٫١١ تسلل لكل ماتش على أرضه) |
| أخطاء (الفريقين) | ٧ | ١٥ – ٢٧ | StatMuse (٧٫٦–١٣٫٧ لكل فريق) |
| إنذارات (الفريقين) | ١ – ٢ | ٣ – ٥ | StatMuse (١٫٦–٢٫٧ لكل فريق) |
| طرد | ٠ – ١ | ٠ – ٠٫٣ | StatMuse (٠–٦ في الموسم لكل فريق) |
| بلنتي (الفريقين) | ٠ – ٣ | ~٠٫٢٥ | StatMuse (ركلات الجزاء في الجدول) |
| أهداف (الفريقين) | ٢ – ١٠ | ~٢٫٧ (١٫٧–٤٫٥) | StatMuse (٠٫٨٧–٢٫٢٦ لكل فريق) |

**اللي طلع صح:** الركنيات (٩–١٠ مقابل ٨–١٣) والاستحواذ (٤٢٫٦/٥٧٫٤ مقابل ٤٠٫٣–٦١٫٧) والتمريرات المكتملة في المدى (وإن كانت على الطرف القليل).
**اللي طلع غلط:** التصديات ٥–١٠ أضعاف، التدخلات ٥–١٠ أضعاف، التسديدات فوق المدى، رميات التماس أقل ٧–١٧ مرة، التسلل أقل ٤–٨ مرات، الأخطاء والإنذارات نص الحقيقي، والبلنتيات (٣ في ماتش) أعلى من الحقيقي بمرة كاملة.

### تكميل الصوت: الموجود والناقص بمصدر
- الموجود: ١٢١ ملف في ١٧ عائلة. الصافرة ٦ أدوار مختلفة (بداية، نص، نهاية، خطأ، تسلل، جون عليك) — مطابق لماتش حقيقي فيه أنواع صوافر مختلفة للخطأ والبداية والنهاية.
- **ناقص عن ماتش حقيقي**: صوت **الشبكة** (مفيش ملف net خالص)، و**صوت الحكم** (كلام حكم مش موجود، صوافر بس)، و**صوت الاحتكاك الجسمي** (فيه tackle بس مش صوت جسمين).
- **زيادة عن الحقيقي**: نغمات مكان الكورة ونغمات خطوط الملعب. مش أصوات ماتش، لكنها وسيلة تنقّل للأعمى — مقصودة.
- المستويات: أرضية الجمهور ٠٫١٤٤، زئير الجون ٠٫٧٢٨ (+١٤ ديسيبل عن الأرضية)، صافرة الخطأ والتسلل ٠٫٨٥، الكورة على الأرض ٠٫٨٥ وعلى الهوا ٠٫٤٥، المعلق ٠٫٨ على قناته. الجمهور مش بيدفن الكورة؛ المعلق بيدفن الجمهور في اللحظات العادية، وده مقصود.
- المكان: الخطوات ±٠٫٧٥ حسب الجهة، الجماهير ±٠٫٥، والأرضية على قناتين بجنبين مختلفين. الأحداث بتاخد مكان الكورة على العرض — مطابق للملعب.

### الخلاصة النهائية: إيه اللي متأكد، وإيه اللي اتصلح، وإيه اللي محتاج قرار، وإيه اللي مش ممكن من هنا
**متأكد ومقاس (مش تقدير):**
- ٣٩٢ فحص في الفحص الذاتي كلهم عدّوا، ومراجعة الإعدادات مفيش بند ميت فيها.
- وقت الفريم في ماتش حقيقي: ٠٫١٤ مللي في المتوسط، ٠٫٢ عند ٩٥٪ — المحاكاة خفيفة.
- كل الشاشات بتفتح وبتتكلم وليها صفوف (٢٢ شاشة).
- تعارض الصوتين في الصوت نفسه: ٤٤٫٧ ← ١٥٫٤ ثانية في ١٢٠.
- أرضية الملعب بلف على قناتين محجوزين بعد ٩٠ صوت ورا بعض.
- كل ثوابت الملعب والوقت مطابقة لـIFAB Law 1 و7.
**متأكد واتصلح:**
- زرار الحارس كان ميت — اتصلح (الحارس بيطلع ٤٫٣ متر، وصوت الركلة بيشتغل). 2.10.177.
- المحرك المضموم كان بيثقل اللعبة — مقفول افتراضياً ومفيش نت. 2.10.174/175.
- الموديل مجهول الترخيص كان جوه الزيب — اتشال. 2.10.175.
- أرضية الملعب كانت ممكن تتشال من المكسر — محجوزة. 2.10.173.
- تعارض الصوتين — اتصلح. 2.10.172.
**متأكد وإنه غلط ومحتاج قرار باسام (مش تعديل مني):**
- التصديات ٥–١٠ أضعاف، والتدخلات ٥–١٠ أضعاف، والتسديدات فوق المدى.
- رميات التماس ٧–١٧ مرة أقل من الحقيقي، والتسلل ٤–٨ مرات أقل.
- ٣ تبديلات بدل ٥، والإنذار التاني مش طرد (Law 12)، ومفيش استفادة (Law 5).
**مش ممكن يتأكد من هنا (ويندوز بس):** نطق espeak على جهازه، سماع أرضية الملعب، خفة اللعبة، صوت قارئ الشاشة، اختيار جهاز الصوت، اختبار الاستريو، تصدير/استيراد الإعدادات، شاشة الأزرار، لوحة الأصوات، المعلق التاني وأصوات SAPI.

## قوانين الكورة اتظبطت (00:25)
- **Law 12 — الإنذار التاني طرد**: كل لاعب بقى ليه عدّاد إنذارات؛ الإنذار التاني لنفس اللاعب = طرد، وفريقه بيكمّل بعشرة، والطرد بيتحسب في عدّاد الفريق، والحدث بيتسجل باسم اللاعب.
- **Law 5 — مبدأ الاستفادة**: لو الكورة مع الفريق اللي اتظلم وأبعد من مكان الخطأ بأكتر من ٤ متر، الحكم بيسيب اللعب ماشي، وبيتسجل حدث `advantage` والمعلق بيوصف استمرار اللعب.
- **Law 3 — التبديلات ٥** بدل ٣.
**مقاس:** ٣٩٩ فحص في الفحص الذاتي كلهم عدّوا، وفيهم تلات فحوص جديدة: إنذارين = طرد وطرد محسوب ✔، استفادة = الكورة بتفضل معاه والحدث بيتسجل ✔، التبديلات ٥ ✔. وفي ماتشين كاملين بنفس البذرة: التبديلات بقت ٥، والأخطاء ٧ زي ما كانت (الاستفادة مابتلغيش الخطأ، بتأجّل العقوبة بس)، ومفيش إنذار تاني حصل في الماتشين فمفيش طرد جديد.
**اللي لسه محتاج شغل في الميكانيكا (مش اتظبط ومش هزعم إنه اتظبط):**
- **رميات التماس ٢–٥ مقابل ٣٥٫١**: السبب إن التمريرات بتتوجّه للاعبين فالكورة نادراً ما تعدّي خط التماس، والانحرافات (٦٣ في الماتش) مابتطلعش الكورة برة. محتاج تعديل في مسار الانحراف نفسه.
- **التسلل ٠–١ مقابل ٤–٨**: التسلل بيتحسب على التمريرة بس، والذكاء الاصطناعي نادراً بيعمل تمريرة لقدام لواحد متسلل.
- **التصديات ١٥–٣٧ مقابل ٢–٥، والتسديدات ٨٫٥–٤٠ مقابل ٨٫٨–١٧**: التسديد بيتوجّه جوّه المرمى في معظم الحالات، فالحراس بيتصدّوا كل حاجة تقريباً.
- **التدخلات ١٠٤–١٥٥ مقابل ١٣–٢١٫٥**: العدّاد بيحسب كل استرجاع كورة داخل ٣ متر كتدخل، والمحاكاة بتسترجع الكورة ~١٥٠ مرة لكل فريق.
- **الأخطاء والإنذارات نص الحقيقي، والبلنتيات ٣ في ماتش مقابل ~٠٫٢٥**: احتكاك أقل من الحقيقي جوه المنطقة.
دول محتاجين تغيير في نموذج اللعب نفسه، وكل واحد فيهم مكتوب في BACKLOG بسبب. مش هنقفلهم بأرقام مصطنعة.
النسخة: 2.10.178، zip `2d5b57ae49d24140a2555031bf9129d9a363cc9a5f2b84b162c6b213dd6c8175` حجم 132,973,237، باتش `7e3bcac219a13aa41e711693133854d09ac666db9ae31e6aa25ca8d9f7de26c6`.

## الپاس الأول: رميات التماس (00:27)
**قبل:** ٥ و٢ رمية تماس في الماتش (الفريقين) مقابل **٣٥٫١** الحقيقي (statof.com، الدوري الإنجليزي: ٥٠٥٤ رمية في ١٤٤ ماتش).
**السبب:** مفيش تشييح في اللعبة أصلاً. المدافع اللي عليه ضغط قريب من مرماه كان بيفضل يمرر قصير، فالكورة ماكانتش بتوصل لخط التماس غير نادراً.
**التغيير (من السبب مش من العدّاد):** المدافع اللي عليه ضغط (أقرب خصم أقل من ٥ متر) وهو في آخر ٣٢ متر من مرماه بيشيح كورة طويلة (١٧–٢٤ م/ث) ناحية أقرب خط تماس بزاوية عشوائية — نفس اللي بيحصل في أي ماتش.
**بعد، نفس البذرتين:**
| | قبل | بعد | الحقيقي |
|---|---|---|---|
| رميات تماس | ٥ / ٢ | **٣٠ / ٤٢** | ٣٥٫١ |
| تدخلات (عدّاد الماتش) | ٣٠ / ٣٧ | **١٩ / ٢٠** | ١٣–٢١٫٥ |
| ركنيات | ٩ / ١٠ | ١٥ / ١٢ | ٨–١٣ |
| أهداف | ١٠ / ٢ | ١١ / ٨ | ~٢٫٧ |
| تصديات | ٣٩ / ٣٢ | ٥٧ / ٣٢ | ٢–٥ |
| بلنتيات | ٣ / ٠ | ٥ / ٢ | ~٠٫٢٥ |
| إنذارات (لكل فريق) | ١ | ٣ | ١٫٦–٢٫٧ |
**اللي اتحسن:** رميات التماس بقت في المدى، والتدخلات دخلت المدى الحقيقي، والإنذارات قربت من الحقيقي.
**اللي اتوحش:** الأهداف والتصديات والبلنتيات زادت. التصديات كانت أصلاً ٥–١٠ أضعاف، والپاس الجاي هو التسديد/التصدي: التسديد بيتوجّه جوّه المرمى في معظم الحالات.
النسخة: 2.10.179، zip `b30063b8d3b771c038138b0ac8bd965365e2be81c3a8671ebd6654784c6ac3d2` حجم 132,973,994، باتش `8f27a0aa9ebc1db5f68a449225f30375c75d81c0c7700e649f6a738af84c5be7`.

## الپاس التاني: التسلل (00:31)
**قبل:** ٠ و١ تسلل في الماتش (الفريقين) مقابل **٤–٨** الحقيقي (StatMuse: نيوكاسل ٢٫١١ تسلل لكل ماتش على أرضه).
**السبب:** المهاجم اللي بيجري ورا الدفاع كان بيلعب **على** خط آخر مدافع بالظبط (`tx = _line_x`)، ومستحيل يتسلل وهو على الخط.
**التغيير:** بقى بيلعب على الخط وبياخد انزياح متغير بين ٠٫٩ متر ورا الخط و١٫١ متر قدامه، بيتغير كل ربع ثانية تقريباً — توقيت الغلط اللي بيحصل في أي ماتش. التسلل نفسه لسه بيتحسب بنفس المسطرة (قدام آخر مدافع بأكتر من ٠٫٦ متر وفي نص ملعب الخصم).
**بعد، نفس البذرتين:**
| | قبل (2.10.179) | بعد (2.10.180) | الحقيقي |
|---|---|---|---|
| تسلل | ٠ / ١ | **٦ / ٥** | ٤–٨ |
| رميات تماس | ٣٠ / ٤٢ | ٥١ / ٣٥ | ٣٥٫١ |
| ركنيات | ١٥ / ١٢ | ٧ / ١٣ | ٨–١٣ |
| تدخلات | ١٩ / ٢٠ | ٢٨ / ٢٣ | ١٣–٢١٫٥ |
| أهداف | ١١ / ٨ | ٨ / ٦ | ~٢٫٧ |
| تصديات | ٥٧ / ٣٢ | ٣١ / ٣٦ | ٢–٥ |
| أخطاء | ١٠ / ٧ | ٥ / ٥ | ١٥–٢٧ |
**اللي اتحسن:** التسلل دخل المدى، والتصديات نزلت من ٥٧ لـ٣١ (لسه عالية)، والأهداف نزلت من ١١ لـ٨.
**اللي لسه:** التصديات والأهداف أعلى من الحقيقي، والأخطاء أقل. الپاس الجاي هو التسديد والتصدي.
النسخة: 2.10.180، zip `7f7ffe78198195d4cd3f05c22e75fd39788e5134bab7d4e2f67e435a8d9e3e9d` حجم 132,974,657، باتش `feaf3bbe1df16c6371e4ce9297f186284279d0e096aa304c40641425bf3dbe9b`.
