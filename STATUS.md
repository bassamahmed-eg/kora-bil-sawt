# حالة الشغل — 2026-12-11 14:58 EET

## المنشور
- الفيد بيخدم 2.9.33 (زيب 71,741,641 بايت، sha256 90f5845caa6712b32f4f4306a0ed5d17d25903d185f7ce72c784b233a0125ec8، باتش 819452f3bd7ad81eb24633ac126f8cce4a7166d0665eb36b3102d986a0f4d349).
- أصوات حقيقية: 22 من 74 (اتضاف في 2.9.33: whistle_1..3، horn_up..horn_up_3، كلها CC0 من Openverse).
- الجرد والكريدتس محدثين: sounds/INVENTORY.txt و sounds/CREDITS.txt.

## التحقق
- feature_check.py: 42 فحص، 0 فشل (على 2.9.33).
- selftest: 195 فحص.
- updater_test.py: تحديث جزئي حقيقي 2.9.31 → 2.9.32 = 264,858 بايت في 1.17 ثانية، بصمات مطابقة، والتشغيل التاني «latest».
- 2.9.32 → 2.9.33 رجع للزيب الكامل (71.7 ميجا) لأن كاش جيت هب لسه بيخدم نسخة قديمة من ملفات files_all، والبصمة مش مطابقة. الرجوع التلقائي شغال زي ما هو مصمم. أعِد الاختبار بعد ما الكاش يهدى:
  `python3 /downloads/pykora/updater_test.py 32d5ca1` — المتوقع 13 ملف (~4.5 ميجا) بدل الزيب.

## متبقّي
1. بلاغ 2.9.33 لسه ماوصلش للأب (agent_message بيرجع object not found). محفوظ في /tmp/report33.txt و outbox/report33.txt.
2. 52 ملف صوت لسه مش تسجيلات حقيقية: crowd_1..3, crowd_groan, crowd_roar, crowd_wide وأشباهها، flourish_*, horn_low_*, kick_*, whistle_4..6, whistle_wide, music, cue_my/opp (نغمات تنبيه).
   Openverse بطيء جداً من هنا (سيرش + تنزيل بياخدوا أكتر من ١٠٠ ثانية للعائلة). الفلتر الحالي: لازم اسم التسجيل يحتوي كلمة الصوت نفسه + طول معقول، عشان مانشحنش صوت غلط.
3. تشكيلة باريس سان جيرمان لسه مش متأكدة.

## أدوات
- `python3 /downloads/pykora/feature_check.py` — فحص شامل.
- `python3 /downloads/pykora/fetch_real_sfx.py <family...>` — جلب CC0 من Openverse إلى /tmp/newsfx + /tmp/sound-batch.json.
- `python3 /downloads/pykora/updater_test.py <git-ref>` — تحديث حقيقي من نسخة قديمة على الفيد الحي.
- `make_manifest.py` بيبني الفهرسة من الزيب نفسه (بعد build.sh دايماً).
