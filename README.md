# كورة بالصوت — KoraBilSawt (Windows build)

لعبة كورة كاملة بالصوت للكيبورد، ١١ ضد ١١، بالعربي المصري.
Full audio-first football game for blind players, keyboard only, Egyptian Arabic.

## التشغيل / How to run
1. نزّل KoraBilSawt-win64.zip
2. فك الضغط (Extract All)
3. افتح فولدر KoraBilSawt ودوس دبل كليك على KoraBilSawt.exe

No install, no internet needed. Settings are saved inside the program.

إذا ظهر تحذير SmartScreen: More info ثم Run anyway (البرنامج مش موقّع).

## مكتبة الأصوات (Sound library) — الإصدار 1.2.1

كل صوت في اللعبة تسجيل حر مرخّص للاستخدام المجاني، والملفات كلها 48 كيلوهرتز Opus ومدمجة جوه اللعبة (بتشتغل أوفلاين، مفيش نت).
الترخيص والمصدر لكل صوت مكتوبين في `src/kora-assets.js` جوه `window.KORA_LIB`، وبيتقالوا بالصوت في شاشة المساعدة جوه اللعبة.

| المفتاح | الوصف | الترخيص | المؤلف | المصدر |
|---|---|---|---|---|
| whistle | صافرة الحكم | CC0 | SpliceSound | https://commons.wikimedia.org/wiki/File:218318_splicesound_referee-whistle-blow-gymnasium.wav |
| crowd_1..3 | جمهور الاستاد | CC BY-SA 4.0 | Kj1595 | https://commons.wikimedia.org/wiki/File:Arrowhead_Stadium_crowd_noise.wav |
| kick | لمسة الكورة | CC BY-SA 3.0 | Frogfriend99 | https://commons.wikimedia.org/wiki/File:Soccer_kick_effect.ogg |
| horn_up / horn_low | بوق الجول | CC BY-SA 4.0 | Fog signal Bremerhaven | https://commons.wikimedia.org/wiki/Category:Fog_signals |
| flourish | أجراس الجول | CC0 + CC BY-SA 4.0 | Timpani 64-c-p5 / Schrauber5 | https://commons.wikimedia.org/wiki/Category:Timpani |
| cue_my_1..5 | تنبيه لاعيبتك | PD / CC0 / CC BY-SA 4.0 | Clave, LatinTriangle, Headless tambourine, Blok music, Castanuelas | https://commons.wikimedia.org/wiki/Category:Percussion_instruments |
| cue_opp_1..5 | تنبيه الخصم | PD / CC0 / CC BY-SA 4.0 | نفس المجموعة | https://commons.wikimedia.org/wiki/Category:Percussion_instruments |
| music | مزيكا المينيو | CC BY 4.0 | Scott Buckley — "Clarion" | https://www.scottbuckley.com.au/library/clarion/ |

مفيش أي صوت مدفوع، ومفيش تقليد لصوت شخص حقيقي.

## الحكم (Referee) — الإصدار 1.4.x

الحكم بينفخ صافرة قصيرة، وبعدها بيعلن اللي حصل بصوت أعمق من صوت اللعبة (نفس محرك الكلام، نغمة 0.72 وسرعة 0.95). النداءات: ركنية، تماس، ضربة مرمى، تسلل، خطأ (حرة)، إنذار (بطاقة صفراء بنسبة ١٤٪ من الأخطاء)، بينالتي، ونهاية الماتش.

لو اللاعب مختار «قارئ الشاشة» في الإعدادات، النداء بيتكتب في المنطقة الحية ومبيتكلمش، فمفيش تعارض مع قارئ الشاشة.

قواعد جديدة في المحاكاة عشان النداءات تبقى حقيقية: الكورة بتخرج من خط المرمى (ركنية أو ضربة مرمى حسب آخر لمسة)، ومن خط الجنب (تماس)، والتدخّل الفاشل على لاعب معاه الكورة بيتحسب خطأ أو بينالتي لو جوه المنطقة، والتسلل بيتحسب وقت التمرير. مفيش بطاقة حمراء لسه.

## الكيبورد والقوايم — الإصدار 1.5.x

اللعبة بتسمع الكيبورد على مستوى الصفحة كلها (مرحلة الالتقاط)، مش على عنصر واحد، فمفيش حاجة تقدر تبلع الزرار. الصفحة معرّفة `role="application"` عشان قارئ الشاشة (NVDA) يسيب الأسهم والإنتر للعبة بدل ما يمسكهم لمؤشر القراءة. الإنتر و NumpadEnter والمسافة كلهم بيعملوا نفس الحاجة بره الملعب، والمسافة جوّه الملعب لسه تمرير. التركيز بيرجع جوه اللعبة أوتوماتيك بعد كل شاشة وبعد ما النافذة ترجع.
