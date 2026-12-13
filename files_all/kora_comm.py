# -*- coding: utf-8 -*-
"""المعلق: بيحوّل أحداث الماتش لجُمل زي معلق راديو حقيقي.

مش إعلانات كل شوية — كل حدث في الملعب ليه جملة، والجُمل بتتبدل ببعض عشان
مش كل مرة نفس الكلام. الترتيب بالأهمية: الجون والتسديدة والتصدي قبل
التمريرة القصيرة.
"""
import random

import lang as L

# أولوية كل نوع: الأعلى بيتقال الأول
PRIORITY = {
    'goal': 100,
    'chance': 85,
    'time': 55,
    'tension': 60,
    'warn': 65,
    'shot': 70,
    'save': 75,
    'miss': 70,
    'foul': 55,
    'corner': 50,
    'cross': 45,
    'tackle': 40,
    'long': 35,
    'pass': 20,
    'build': 30,
    'flow': 25,
    'throwin': 30,
    'goalkick': 30,
    'keeper_throw': 48,
    'header': 65,
    'injury': 80,
    'tussle': 38,
    'sub': 45,
    'kickoff': 60,
    'third': 40,
    'penalty': 96,
}

# كثافة التعليق: أقصى حد بين الجُمل، وأقل نوع بيتقال
DENSITY = {
    0: ('هادي', 7.0, 45),        # الأحداث المهمة بس
    1: ('عادي', 4.0, 35),
    2: ('غزير', 2.2, 0),         # كل حاجة، زي معلق راديو
}

ZONE_WORD = {'def': 'في دفاعك', 'mid': 'في نص الملعب', 'att': 'في دفاع الخصم'}



# جُمل زيادة لكل نوع: عشان المعلق ما يكررش نفسه كل شوية في الماتش
EXTRA = {
    'shot': ['تسديدة من {who}!', '{who} بيجرب حظه!', 'الكورة قدام {who} وبيسدد بقوة!',
             '{who} بيضربها من بره المنطقة!', 'تسديدة {who} ناحية المرمى!'],
    'save': ['الحارس بيتصدى لها!', 'تصدي حقيقي من الحارس!', 'الحارس بيطير وبيبعدها!',
             'الكورة في إيد الحارس!', 'الحارس بيحرم {who} من الجون!'],
    'miss': ['وجنب القايم!', 'برة! قريبة أوي.', 'الكورة عدّت بعيدة عن المرمى.',
             'كانت فرصة، والكورة ضاعت.', 'مش مظبوطة، وراحت برة.'],
    'pass': ['الكورة لـ{to}.', '{who} بيمرر لـ{to}.', 'تمريرة قصيرة لـ{to}.',
             '{who} بيوصلها لـ{to} {zone}.', 'تبادل سريع، والكورة عند {to}.'],
    'tackle': ['{who} بياخدها منه!', 'استخلاص قوي من {who}!', 'الكورة اتقطعت {zone}.',
               '{who} بيدخل في الوقت الصح وياخد الكورة!', 'دفاع قوي، والكورة اتحولت.'],
    'cross': ['عرضية من {who}!', '{who} بيرفعها على منطقة الجزاء!',
              'كورة عرضية خطيرة!', '{who} بيحطها في العمق!'],
    'corner': ['ركنية، والملعب بيستنى.', 'كورة ركنية!', 'ركنية لفريقك، خدها بنفسك.'],
    'throwin': ['تماس.', 'الكورة خرجت، تماس سريع.', 'رمية تماس {zone}.'],
    'goalkick': ['ضربة مرمى.', 'الحارس بيبدأ اللعب من ورا.', 'ضربة مرمى، والكورة بترجع للملعب.'],
    'keeper_throw': ['الحارس بيطلّعها بسرعة على {to}!', 'رمية سريعة من الحارس لـ{to}!',
                     'الحارس بيبدأ الهجمة بسرعة، والكورة عند {to}.'],
    'header': ['راسية!', '{who} بيطلع لها براسه!', 'كورة عالية، وراسية من {who}!'],
    'injury': ['{who} واقع، واللعب واقف.', 'إصابة، والدكتور جوه الملعب.', '{who} مش قادر يكمل.'],
    'tussle': ['احتكاك، والكورة سايبة!', 'الاتنين بيتخانقوا على الكورة!', 'الكورة بتفلت بين الاتنين!'],
    'third': ['الكورة {zone}.', 'اللعب اتنقل {zone}.', '{team} بيدخل {zone}.'],
    'flow': ['الكورة بتتحرك.', '{team} بيلعبوا {zone}.', 'لعب هادي {zone}.'],
    'warn': ['خد بالك!', 'الخصم بيقرب!', '{who} جاي عليك!', 'انتبه، فيه ضغط!'],
    'offside': ['تسلل!', 'الراية اترفعت، تسلل.', 'تسلل، والهجمة اتلغت.'],
    'penalty': ['بلنتي!', 'الحكم بيشاور على النقطة، بلنتي!', 'بلنتي، والملعب كله واقف!'],
    'time': ['الوقت بيمشي.', 'الدقايق بتعدي.', 'فاضل شوية على النهاية.'],
    'chance': ['فرصة!', 'دي فرصتك!', 'قدامك مساحة، هجم!'],
    'tension': ['ارفع!', 'شوت دلوقتي!', 'المرمى قريب!'],
}


class Analyst:
    """المعلق التاني: بيحلل اللحظة الكبيرة بعد ما المعلق الأساسي يوصفها.

    مش معلق تاني بيقول نفس الحاجة: ده اللي بيقف على الحدث ويقول ليه حصل إيه،
    زي معلق ومحلل في نقل حقيقي. بيسكت في اللعب المفتوح، وكل جملة مربوطة
    بحدث حصل فعلًا في الملعب (مين، فين، والكرة عدّت قد إيه).
    """

    KINDS = ('save', 'miss', 'corner', 'tackle', 'offside', 'penalty', 'header', 'foul')
    GAP = 9.0            # مش أقل من كده بين جملتين: التحليل مش تعليق مستمر
    STALE = 4.0          # بعد ٤ ثواني التحليل بقى كلام قديم

    def __init__(self, rng=None, gap=None):
        self.rng = rng or random.Random(11)
        self.gap = float(self.GAP if gap is None else gap)
        self.pending = None
        self.last_at = -99.0
        self.last_text = ''
        self.said = 0

    def feed(self, ev, now):
        if not ev:
            return
        if ev.get('kind') not in self.KINDS:
            return
        text = self.phrase(ev)
        if not text:
            return
        if text == self.last_text:
            alt = self.phrase(ev)
            if alt and alt != text:
                text = alt
        self.pending = (PRIORITY.get(ev.get('kind'), 0), now, text)

    def next_line(self, now):
        if not self.pending:
            return None
        pri, ts, text = self.pending
        if now - self.last_at < self.gap:
            return None
        if now - ts > self.STALE:
            self.pending = None
            return None
        self.pending = None
        self.last_text = text
        self.last_at = now
        self.said += 1
        return text

    def phrase(self, ev):
        k = ev.get('kind')
        who = ev.get('who') or ''
        zone = L.tr(ZONE_WORD.get(ev.get('zone') or 'mid', 'في نص الملعب'))
        if k == 'save':
            if not who:
                return L.tr('تصدي في وقته، والكرة ماعدّتش.')
            return self.rng.choice([
                L.tr('الحارس %s وقف في المكان الصح، وده اللي منع الجون.') % who,
                L.tr('تصدي %s في وقته، والكرة ماعدّتش.') % who,
                L.tr('%s قفل مرماه في اللحظة دي.') % who])
        if k == 'miss':
            wide = ev.get('wide')
            if wide is not None:
                return L.tr('التسديدة عدّت جنب القايم، والكرة خرجت برة المرمى.') \
                    if float(wide) < 4.0 else \
                    'التسديدة بعيدة عن المرمى، والكرة ضاعت.'
            return self.rng.choice([
                'التسديدة مامشيتش على المرمى، والفرصة ضاعت.',
                'الكورة طلعت برة، والهجمة خلصت.'])
        if k == 'corner':
            return self.rng.choice([
                'الركنية بتدّي فرصة تانية، والكرة لسه في الملعب.',
                'الكورة بقت في الركن، والضغط مستمر.'])
        if k == 'tackle':
            if not who:
                return L.tr('الكورة اتقطعت %s، والهجمة وقفت.') % zone
            return self.rng.choice([
                L.tr('%s قطع الكورة %s، والهجمة وقفت.') % (who, zone),
                L.tr('تدخل %s وقّف الهجمة قبل ما تكبر.') % who])
        if k == 'offside':
            return self.rng.choice([
                'التسلل ده وقّف الهجمة، والدفاع لعبها صح.',
                'الراية اترفعت، والهجمة راحت.'])
        if k == 'penalty':
            return L.tr('بلنتي، ودي لحظة بتغيّر الماتش.')
        if k == 'header':
            return L.tr('رأسية، والكرة قربت من المرمى.')
        if k == 'foul':
            return L.tr('الحكم وقّف اللعب، والهجمة اتلغت.')
        return None


class Commentator:
    """طابور جُمل: بياخد أحداث، وبيطلّع جملة واحدة كل ما يكون فاضي."""

    HEAT_TAIL = {0: '', 1: '', 2: '!'}

    def __init__(self, density=2, rng=None, heat=1):
        self.rng = rng or random.Random(7)
        self.density = density
        self.heat = heat          # ٠ هادي، ١ عادي، ٢ متحمس
        self.queue = []
        self.last_at = -99.0
        self.said = 0
        self.last_text = ''
        self.streak_side = None
        self.streak = 0
        self.recent = []      # (وقت, جملة) آخر الجُمل اللي اتقالت

    def gap(self):
        return DENSITY.get(self.density, DENSITY[1])[1]

    def floor(self):
        return DENSITY.get(self.density, DENSITY[1])[2]

    def feed(self, ev, now):
        """حدث من المحاكاة: بيتحوّل لجملة وبيتحط في الطابور."""
        if not ev:
            return
        kind = ev.get('kind')
        pri = PRIORITY.get(kind, 0)
        if pri < self.floor():
            return
        # بناء هجمة: ٣ تمريرات ورا بعض لنفس الفريق
        if kind == 'pass' and ev.get('side') is not None and not ev.get('bad'):
            if ev.get('side') == self.streak_side:
                self.streak += 1
            else:
                self.streak_side = ev.get('side')
                self.streak = 1
            if self.streak == 3:
                team = ev.get('team') or ('فريقك' if ev.get('side') == 0 else 'الخصم')
                self.queue.append((PRIORITY['build'], now,
                                   self.rng.choice([
                                       L.tr('بناء هجمة منظمة من %s.') % team,
                                       L.tr('%s بيفضل يمرر ويلعب في المساحات.') % team])))
        text = self.phrase(ev)
        if not text:
            return
        # نفس الجملة مرتين ورا بعض مملة: بندوّر على صيغة تانية
        if text == self.last_text:
            alt = self.phrase(ev)
            if alt and alt != text:
                text = alt
        # التكرار القريب: نفس الجملة في الدقيقة بتسمع زي عطل، فبندوّر على صيغة
        # تانية، ولو كل الصيغ اتقالت قبل كده بنسيب الحدث بدل ما نكرر
        if self.recent_hit(text, now):
            alt = None
            for _ in range(4):
                cand = self.phrase(ev)
                if cand and not self.recent_hit(cand, now):
                    alt = cand
                    break
            if alt is None:
                # الأحداث الكبيرة (جون، بلنتي، كارت، تصدي) مالهاش بديل: التكرار
                # أهون بكتير من إن اللاعب مايسمعش إن فيه جون أو طرد
                if kind not in self.MUST_SAY:
                    return
                alt = text
            text = alt
        # لو نفس الحدث اتكرر كلام كتير، الطابور ميزحمش
        if len(self.queue) > 6:
            self.queue = sorted(self.queue, key=lambda q: -q[0])[:4]
        self.queue.append((pri, now, text))

    RECENT_WINDOW = 60.0
    MUST_SAY = ('goal', 'penalty', 'warn', 'save', 'miss', 'offside', 'sub',
                'kickoff', 'third')

    def recent_hit(self, text, now):
        """الجملة دي اتقالت في آخر دقيقة؟"""
        self.recent = [r for r in self.recent if now - r[0] <= self.RECENT_WINDOW]
        return any(t == text for _, t in self.recent)

    def next_line(self, now):
        """الجملة الجاية لو الدور جه، وإلا None."""
        if not self.queue:
            return None
        if now - self.last_at < self.gap():
            return None
        self.queue = [q for q in self.queue if now - q[1] < 2.5]   # القديم مبقاش مهم
        if not self.queue:
            return None
        self.queue.sort(key=lambda q: (-q[0], q[1]))
        pri, ts, text = self.queue.pop(0)
        text = self.heat_up(text, pri)
        self.last_text = text
        self.last_at = now
        self.said += 1
        self.recent.append((now, text))
        return text

    BIG = 65          # من هنا وطالع حدث كبير: عليه الحماس بيتحرك

    def heat_up(self, text, pri=None):
        """درجة الحماس: نفس الجملة بتتقال بشكل هادي أو متحمس.

        الحماس بيتحرك على الأحداث الكبيرة (تسديدة، تصدي، جون، إنذار) مش على
        كل تمريرة. معلق متحمس حقيقي مابيصوتش على رمية تماس، والصوت العالي
        على كل جملة بيبقى ضوضاء مش حماس.
        """
        heat = int(getattr(self, 'heat', 1) or 0)
        if not text:
            return text
        if heat <= 0:
            return text.replace('!', '.').replace('جووول', 'جون')
        if pri is None:
            pri = 100
        if heat >= 2 and pri >= self.BIG:
            if text.endswith('.'):
                text = text[:-1] + '!'
            if self.rng.random() < 0.35:
                text = self.rng.choice(['يا سلام! ', 'هو ده الكورة! ', 'الله! ']) + text
        return text

    # كل نوع حدث لازم يبقى ليه جملة: مفيش لحظة سكوت في الملعب
    KINDS = ('goal', 'chance', 'time', 'tension', 'warn', 'shot', 'save', 'miss',
             'foul', 'corner', 'cross', 'tackle', 'long', 'pass', 'flow',
             'throwin', 'goalkick', 'header', 'injury', 'tussle', 'sub', 'kickoff',
             'third', 'offside', 'penalty')

    def phrase(self, ev):
        k = ev.get('kind')
        who = ev.get('who') or L.tr('اللاعب')
        to = ev.get('to') or L.tr('زميله')
        zone = L.tr(ZONE_WORD.get(ev.get('zone') or 'mid', 'في نص الملعب'))
        # نص الجُمل من المخزون الزيادة، عشان التكرار يقل
        pool = EXTRA.get(k)
        if pool and self.rng.random() < 0.5:
            line = L.tr(self.rng.choice(pool))
            try:
                return line.format(who=who, to=to, zone=zone,
                                   team=L.club(ev.get('team') or L.tr('الفريق')))
            except Exception:
                return line
        if k == 'pass':
            if ev.get('bad'):
                return self.rng.choice([
                    L.tr('%s بيغلط في التمريرة والكورة بتضيع.') % who,
                    L.tr('تمريرة %s مقطوعة.') % who,
                    L.tr('%s بيدّي كورة مش مظبوطة.') % who])
            if ev.get('long'):
                return self.rng.choice([
                    L.tr('كورة طويلة من %s ناحية %s.') % (who, to),
                    L.tr('%s بيرفعها لقدام ناحية %s.') % (who, to)])
            return self.rng.choice([
                L.tr('%s بيمرر لـ%s %s.') % (who, to, zone),
                L.tr('الكورة من %s لـ%s.') % (who, to),
                L.tr('%s بيوصلها لـ%s %s.') % (who, to, zone),
                L.tr('%s بيدوّر على %s %s.') % (who, to, zone),
                L.tr('%s بيلعبها قصيرة لـ%s.') % (who, to),
                L.tr('تمريرة من %s، و%s بيستلم %s.') % (who, to, zone),
                L.tr('%s بيحافظ على الكورة ويمررها لـ%s.') % (who, to)])
        if k == 'cross':
            return self.rng.choice([
                L.tr('عرضية من %s على منطقة الجزاء!') % who,
                L.tr('%s بيرفع عرضية في الهوا!') % who,
                L.tr('كورة عالية من %s ناحية القائم البعيد!') % who,
                L.tr('%s بيحطها في منطقة الخطر!') % who])
        if k == 'shot':
            return self.rng.choice([
                L.tr('تسديدة من %s!') % who,
                L.tr('%s بيشوط ناحية المرمى!') % who,
                L.tr('فرصة! %s بيسدد!') % who,
                L.tr('%s بيضربها قوية!') % who,
                L.tr('الكورة قدام %s، وبيسدد!') % who])
        if k == 'miss':
            wide = ev.get('wide')
            if wide is not None and wide < 4.0:
                return self.rng.choice([
                    'الكورة جنب القائم! كانت قريبة جدًا.',
                    'بعيدة شبرين عن القائم!',
                    'يا سلام لو كانت جوه! جنب القائم.'])
            return self.rng.choice([
                'تسديدة بعيدة عن المرمى.',
                'الكورة عدّت جنب المرمى.',
                L.tr('%s شاطها بره.') % who])
        if k == 'save':
            return self.rng.choice([
                'الحارس بيبعدها بصعوبة!',
                'تصدي! الحارس بيطير لها.',
                'الحارس بيحطها ورا القائم.',
                'تصدي كبير من الحارس!',
                'الحارس بيلمّها في صدره.'])
        if k == 'tackle':
            return self.rng.choice([
                L.tr('%s بيقطع الكورة.') % who,
                L.tr('تدخل من %s والكورة بتتغير.') % who,
                L.tr('%s بياخدها منه بقوة!') % who,
                L.tr('استخلاص من %s في نص الملعب.') % who])
        if k == 'build':
            return None
        if k == 'flow':
            team = ev.get('team') or L.tr('الخصم')
            return self.rng.choice([
                L.tr('الكورة %s، %s بيتبادلوا التمرير.') % (zone, team),
                L.tr('لعب هادي %s، والكرة مع %s.') % (zone, team),
                L.tr('%s بيدوّروا على فتحة %s.') % (team, zone),
                L.tr('الكورة بتتحرك %s بين لاعيبة %s.') % (zone, team)])
        if k == 'time':
            state = ev.get('state') or 'level'
            if state == 'level':
                return self.rng.choice([
                    'الوقت بيخلص والنتيجة متعادلة، لازم جون.',
                    'آخر الدقايق والنتيجة زي ما هي، محتاجين جون.',
                    'الوقت بيمشي، والنتيجة متعادلة.'])
            if state == 'behind':
                return self.rng.choice([
                    'الوقت بيخلص وانت متأخر، لازم تندفع.',
                    'آخر الدقايق وانت ورا، كل حاجة لقدام.'])
            return self.rng.choice([
                'فاضل شوية وانت قدام، حافظ على الكورة.',
                'الوقت بيخلص وانت متقدم، هدّي اللعب.'])
        if k == 'chance':
            return self.rng.choice([
                'فرصة! انت لوحدك قدام الحارس!',
                'مفيش حد جنبك، هجم!',
                'دي فرصتك، انت في مساحة فاضية!',
                'المرمى قدامك ومحدش بيعترضك!'])
        if k == 'tension':
            return self.rng.choice([
                'ارفع! انت قريب من المرمى.',
                'شوت! الجول قريب.',
                'قدامك مرمى، اضرب!',
                'انت في منطقة الخطر، شوت.'])
        if k == 'warn':
            return self.rng.choice([
                'خد بالك، الخصم جاي عليك!',
                'الخصم بيقرب من مرماك!',
                'ارجع! الخصم في منطقتك.',
                L.tr('انتبه، %s معاه الكورة وبيقرب.') % who,
                L.tr('الخصم بيضغط، %s على الكورة.') % who,
                L.tr('خد بالك من %s، جاي ناحية مرماك.') % who])
        if k == 'corner':
            return self.rng.choice(['ركنية.', 'الكورة خرجت ركنية.'])
        if k == 'foul':
            return self.rng.choice(['الحكم بيوقف اللعب، خطأ.', 'خطأ، والحكم بيعدّ.'])
        if k == 'throwin':
            return self.rng.choice([
                'الكورة خرجت، رميه تماس.',
                'تماس، والكورة بترجع للملعب.',
                'الخط الجانبي وقّف الهجمة، رميه تماس.'])
        if k == 'goalkick':
            return self.rng.choice([
                'ضربة مرمى، الحارس بيبدأ من ورا.',
                'الكورة عدّت خط المرمى، ضربة مرمى.',
                'ضربة مرمى، والفرقة بتطلع من دفاعها.'])
        if k == 'header':
            return self.rng.choice([
                L.tr('رأسية من %s!') % who,
                L.tr('%s بيضربها براسه!') % who,
                L.tr('كورة عالية و%s بيطلع لها براسه!') % who])
        if k == 'injury':
            return self.rng.choice([
                L.tr('%s واقع على الأرض، والدكتور داخل.') % who,
                L.tr('%s بيمسك في رجله، اللعب واقف.') % who,
                L.tr('إصابة لـ%s، والحكم بيوقف اللعب.') % who])
        if k == 'penalty':
            return self.rng.choice([
                L.tr('بلنتي! %s بياخد الكورة وبيحطها على النقطة.') % who,
                L.tr('الحكم بيشاور على نقطة الجزاء، و%s واقف ورا الكورة.') % who,
                L.tr('بلنتي لـ%s، والملعب كله بيحبس أنفاسه.') % who])
        if k == 'tussle':
            return self.rng.choice([
                'خناقة على الكورة بين الاتنين، والكورة سايبة!',
                L.tr('%s بيتخانق على الكورة، ومحدش خدها.') % who,
                'احتكاك قوي، والكورة بتفلت منهم.' ])
        if k == 'sub':
            who_in = ev.get('in') or ''
            who_out = ev.get('out') or who
            if who_in:
                return L.tr('تبديل: %s داخل مكان %s.') % (who_in, who_out)
            return L.tr('تبديل في صفوف %s.') % (ev.get('team') or L.tr('الفريق'))
        if k == 'kickoff':
            return self.rng.choice([
                'الحكم بيصفر، والماتش بدأ.',
                'الكورة بتتحرك، بداية الماتش.',
                'أول لمسة في الماتش، يلا بينا.'])
        if k == 'third':
            team = ev.get('team') or ('فريقك' if ev.get('side') == 0 else 'الخصم')
            return self.rng.choice([
                L.tr('%s بيدخل التلت الأخير.') % team,
                L.tr('الكورة وصلت التلت الأخير مع %s.') % team,
                L.tr('%s بيبني هجمة في التلت الأخير.') % team])
        if k == 'long':
            return self.rng.choice([
                L.tr('كورة طويلة من %s ناحية %s.') % (who, to),
                L.tr('%s بيرفعها طويلة على %s.') % (who, to)])
        if k == 'offside':
            return self.rng.choice([
                'تسلل! الراية اترفعت.',
                'الحكم المساعد بيرفع الراية، تسلل.',
                'تسلل، والهجمة اتلغت.'])
        if k == 'goal':
            scorer = ev.get('who') or ''
            if scorer:
                return L.tr('جووول! %s بيسجل!') % scorer
            return L.tr('جووول!')
        return None
