Live build: 2.9.90. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 210052dd317300564f9461ac836fa97b04b50f515f6e33ff774484fa468acb48, 89,870,282 bytes.

2.9.90 continuous commentary, built to the standard Bassam set tonight.

What it does now: every event in the match becomes a spoken line, not a periodic status readout. Passes name the passer, the receiver and the zone; long balls, crosses, shots, saves, tackles, corners and fouls each have their own phrasing with the real player names from the match. Near the opposition goal it raises the tension ("ارفع! انت قريب من المرمى", "شوت! الجول قريب"), and when the opponent comes at his goal it warns him by name. The big celebration is reserved for goals: "جووووول! <scorer> بيسجل في مرمى <team>" with the score. A new setting «كثافة التعليق» has three levels (غزير default, عادي, هادي) and no line repeats back to back.

Measured: 45 lines in three minutes of a real match, 30 distinct phrasings, one consecutive repeat. In the selftest, five lines in the first minute of a match including a real player name and a goal line naming the scorer. Selftest 282 checks, feature_check 43, 0 failures.

What I cannot judge: whether it sounds like a professional commentator. I wrote the phrasing and measured its variety and rate, but I cannot hear it. The sentences are mine, and if any of them sound like a machine reading a status, his ear is the test and I will rewrite them from what he says.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
