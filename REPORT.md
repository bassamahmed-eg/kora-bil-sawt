Four items confirmed on the shipped zip (2.9.33): I unpacked the live zip, imported the kora.py inside it, and drove it. Help has «كل الأزرار والاختصارات» generating 20 lines from the live bindings plus «التشكيل والخطة»; the lineup screen has form, plan, ابني تشكيلتي, التشكيلات المحفوظة; the builder keeps ten outfield and produces 11 positions; a saved 3-5-2 went into a real Match object; and the in-match plan key and the pause plan row are gone while the plan row stays in the formation screen. All true at runtime, not on a list.

On realism, here is the measured baseline of what is in the build right now, so you know what is real and what is still crude:

Done and measurable:
- Pressure changes flight, not volume: shot speed 24.2 m/s on a tap, 44.0 m/s on a full hold (measured on the ball velocity vector). Pass speed 13 to 31 m/s, cross 20 to 34, through pass 22 to 32.
- Sprint: 0.115 m per frame walking vs 0.152 sprinting at 60 fps (1.32x), and it costs energy.
- Ball slows on the grass: velocity multiplied by 0.985 every frame (about 40 percent lost per second at high speed), and it stops below 0.2 m/s.
- Keeper: comes 4.4 m off his line on a full hold; a chip halves his catch chance.
- Spatial cues: every audible item is panned by its y position (up to ±0.75) and levelled by distance (radius 26 m), with a low thud for anything behind him.
- Crowd: reacts to goals, corners, fouls and the ball going wide, with volume tied to the crowd setting.

Still crude, and I am not going to call it realistic:
- No momentum. The controlled player's position is set directly each frame, so there is no acceleration, no deceleration, and turning costs nothing. This is the biggest gap and it is next.
- Ball has drag only: no bounce, no roll vs flight distinction, no first touch, no heavy-touch error.
- Crowd reacts on a timer as well as on events, so a near miss and a corner sound closer than they should.
- Player weight does not reach movement yet (it affects speed only), and closing-down distance is in the cue level but not in a separate pressure cue.

Plan for the next build, each with a number to check: velocity-based movement with acceleration and turn loss (measure time to top speed and distance covered in a turn), ball bounce and roll (measure the height and time of two bounces, and roll distance after a drilled vs lofted pass), first touch with a clean/heavy split (measure the ball's exit speed on each), a pressure cue scaled by the nearest defender's distance, and crowd intensity keyed to the event's danger rather than a timer.

Version live now: 2.9.33, zip sha256 90f5845caa6712b32f4f4306a0ed5d17d25903d185f7ce72c784b233a0125ec8, 71,741,641 bytes; patch 819452f3bd7ad81eb24633ac126f8cce4a7166d0665eb36b3102d986a0f4d349.

One thing broken on my side: agent_message to you keeps failing with "recipient agent ... object not found", so my reports are landing in the repo instead (REPORT.md and /downloads/pykora/outbox/).
