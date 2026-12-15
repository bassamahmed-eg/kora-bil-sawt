# -*- coding: utf-8 -*-
"""محرك الماتش: حداشر ضد حداشر على ملعب ١٠٥ في ٦٨، بالكورة والتمرير والتسديد والجول.

كله أرقام صافية من غير أي مكتبة، عشان يتجرّب من غير شاشة ولا صوت.
الإحداثيات: x من -٥٢.٥ (مرماك) لـ +٥٢.٥ (مرمى الخصم)، y من -٣٤ لـ +٣٤.
"""
import math
import random

import lang as L

# الزخم والكورة: أرقام فيزيائية مقاسة في selftest
ACCEL = 13.0        # تسارع اللاعب م/ث² (بيتعدل بالسرعة والوزن)
DECEL = 17.0        # تباطؤ لما تسيب الأسهم
TURN_KEEP = 0.55    # نسبة السرعة اللي بتفضل بعد لفة حادة
GRAVITY = 9.81
BOUNCE = 0.55       # معامل ارتداد الكورة على النجيلة
ROLL_FRICTION = 0.9975  # دحرجة على النجيلة (كل إطار ٦٠)   # دحرجة على النجيلة (كل إطار ٦٠)
AIR_DRAG = 0.996        # مقاومة الهوا في الطيران

PITCH_X = 105.0
PITCH_Y = 68.0
BOX_DEPTH = 16.5       # عمق منطقة الجزاء من خط المرمى
# قواعد الماتش اللي بتتغير من الإعدادات: صرامة الحكم، التسلل، مستوى الحارس.
RULES = {'strict': 1, 'offside': True, 'keeper': 1.0}

HALF_X = PITCH_X / 2.0
HALF_Y = PITCH_Y / 2.0
GOAL_HALF = 3.66

# مراكز التشكيلات كنسبة من نص الملعب (x موجب = ناحية مرمى الخصم)
FORMATIONS = {
    '442': [(-0.92, 0.0), (-0.72, -0.55), (-0.72, -0.18), (-0.72, 0.18), (-0.72, 0.55),
            (-0.34, -0.60), (-0.34, -0.20), (-0.34, 0.20), (-0.34, 0.60),
            (0.28, -0.22), (0.28, 0.22)],
    '433': [(-0.92, 0.0), (-0.72, -0.55), (-0.72, -0.18), (-0.72, 0.18), (-0.72, 0.55),
            (-0.36, -0.35), (-0.36, 0.0), (-0.36, 0.35),
            (0.26, -0.62), (0.30, 0.0), (0.26, 0.62)],
    '352': [(-0.92, 0.0), (-0.70, -0.34), (-0.72, 0.0), (-0.70, 0.34),
            (-0.34, -0.66), (-0.34, -0.24), (-0.34, 0.0), (-0.34, 0.24), (-0.34, 0.66),
            (0.28, -0.20), (0.28, 0.20)],
    '532': [(-0.92, 0.0), (-0.70, -0.62), (-0.72, -0.30), (-0.74, 0.0), (-0.72, 0.30), (-0.70, 0.62),
            (-0.30, -0.36), (-0.30, 0.0), (-0.30, 0.36),
            (0.26, -0.20), (0.26, 0.20)],
}

PLAN_SHIFT = {'def': -0.12, 'bal': 0.0, 'att': 0.12}
# المستوى: سرعة الخصم، شراسته في القطع، وقد إيه بيشوط ويمرر
PICK_R_FAST = 0.85
PICK_SKIP = 0.35
AI_SHOOT_RANGE = 24.0
# أقل احتمال جون بتتسدد عشانه الكورة. القرار نفسه مقارنة بينه وبين قيمة التمريرة.
AI_SHOOT_MIN = 0.055


def shot_sigma(dist, skill, power=0.5, fatigue=0.0):
    """خطأ التسديدة الجانبي بالأمتار.

    الضربة بتتوجه بزاوية من القدم، فالخطأ الجانبي بيكبر مع المسافة (زاوية
    ثابتة بتغطي مسافة أكبر كل ما بعدت). الشحن الزيادة والتعب بيزودوه، ومهارة
    التسديد بتقلله. قبل كده الخطأ كان كسر صغير من عرض المرمى، فالتسديدة مكانت
    تقدر تطلع بره المرمى أصلاً والحارس كان الحكم الوحيد في كل تسديدة.
    """
    sigma = 0.41 + 0.098 * dist
    sigma *= 1.55 - 0.85 * max(0.0, min(1.0, skill))
    sigma += 1.3 * max(0.0, power - 0.55)
    sigma += 0.8 * max(0.0, fatigue)
    return sigma
WIDE_HOLD = True     # الجنب بيفضل على جنبه وهو داخل التلت الأخير
AI_LEAD = 0.55       # ثانية قد إيه المدافع بياخد في حسابه وهو بيلحق كورة متحركة
KEEPER_DIVE = True   # الحارس بيتحرك ناحية مكان ما الكورة هتعدي المرمى
LEVEL_FX = {'easy': {'sp': 5.2, 'tackle': 0.5, 'shoot': 0.22, 'pass': 0.30, 'dribble': 3.4},
            'normal': {'sp': 6.6, 'tackle': 1.0, 'shoot': 0.55, 'pass': 0.45, 'dribble': 4.4},
            'hard': {'sp': 7.8, 'tackle': 1.7, 'shoot': 0.34, 'pass': 0.62, 'dribble': 5.4}}


# تقييمات كل لاعب مفصّلة من تقييمه العام ومركزه، زي ما ألعاب الكورة بتعمل:
# مش بيانات جديدة من عندنا، بس تفصيل الرقم اللي في الفريق لست مهارات.
ROLE_FX = {
    'GK':  {'pace': -8, 'shoot': -30, 'pass': -16, 'tackle': -18, 'stam': -4, 'keep': 0},
    'DEF': {'pace': 0, 'shoot': -10, 'pass': -2, 'tackle': 7, 'stam': 3, 'keep': -40},
    'MID': {'pace': 2, 'shoot': 1, 'pass': 6, 'tackle': 2, 'stam': 4, 'keep': -40},
    'ATT': {'pace': 5, 'shoot': 7, 'pass': -1, 'tackle': -7, 'stam': 1, 'keep': -40},
}


def attributes_for(overall, role):
    """ست مهارات من التقييم العام والمركز، بين 40 و99."""
    fx = ROLE_FX.get(role, ROLE_FX['MID'])
    base = int(overall or 70)
    out = {
        'pace': base + fx['pace'],
        'shoot': base + fx['shoot'],
        'pass': base + fx['pass'],
        'tackle': base + fx['tackle'],
        'stam': base + fx['stam'],
        'keep': base + fx['keep'] if role == 'GK' else 30,
    }
    for k in out:
        out[k] = max(40, min(99, out[k]))
    return out


class Player:
    __slots__ = ('i', 'side', 'name', 'num', 'str', 'x', 'y', 'home_x', 'home_y', 'role',
                 'stat', 'energy', 'injury', 'attr', '_lx', '_ly', 'vx', 'vy', 'sent_off',
                 'booked', 'voice')

    def __init__(self, i, side, name, num, strength, x, y):
        self.i = i
        self.side = side
        self.name = name
        self.num = num
        self.str = strength
        self.x = x
        self.y = y
        self.home_x = x
        self.sent_off = False
        self.booked = False
        self.home_y = y
        self.role = 'GK' if i == 0 else ('DEF' if i <= 4 else ('MID' if i <= 8 else 'ATT'))
        # صوت اللاعب: مجموعة لكل خط، وجوه كل خط من أصوات حقيقية مختلفة.
        # الاختيار ثابت على اسم اللاعب، فاللاعب صوته واحد في كل ماتش،
        # والزملا في نفس الخط بيختلفوا عن بعض (هجوم ١-٢، وسط ٣-٤، دفاع ٥، حارس ٦).
        _pool = {'ATT': (1, 2), 'MID': (3, 4), 'DEF': (5,), 'GK': (6,)}.get(self.role, (3,))
        _h = sum((i + 1) * ord(c) for i, c in enumerate(str(name)))
        self.voice = _pool[_h % len(_pool)]
        self.stat = {'passes': 0, 'passes_ok': 0, 'shots': 0, 'goals': 0, 'tackles': 0,
                     'saves': 0, 'lost': 0}
        self.energy = 1.0
        self.injury = 0.0
        self.attr = attributes_for(strength, self.role)
        self.vx = 0.0
        self.vy = 0.0
        self._lx, self._ly = x, y


class Match:
    def __init__(self, me_team, opp_team, minutes=90, form='442', opp_form='442',
                 plan='bal', opp_plan='bal', level='normal', rng=None,
                 training=0, assist=True, captain=9, skill=False):
        self.rng = rng or random.Random(7)
        self.minutes = minutes
        self.level = level
        self.clock = 0.0            # ثواني ماتش حقيقية
        self.score = [0, 0]
        self.players = [[], []]
        self.form = [form, opp_form]
        # اتجاه المرميين: مرماك ومرمى الخصم. الشوط التاني بيبدلهم.
        self.comm_feed = []          # أحداث التعليق: المعلق بيقراها ويحوّلها كلام
        self.my_goal_x = -HALF_X
        self.opp_goal_x = HALF_X
        self.pan_sign = 1.0
        self.plan = [plan, opp_plan]
        self.ball = {'x': 0.0, 'y': 0.0, 'vx': 0.0, 'vy': 0.0, 'z': 0.0, 'vz': 0.0, 'owner': None}
        self.controlled = 9
        self.last_touch = None
        self.events = []
        self.stats = {'shots': [0, 0], 'passes': [0, 0], 'tackles': [0, 0], 'saves': [0, 0],
                      'possession': [0, 0], 'tussles': [0, 0], 'behind': False}
        self.phase = 'play'
        # البلنتي بيتسابلك انت تضربه لما تكون الواجهة شغالة (الماتش العادي)
        self.penalty_ui = False
        self.ai_vel = {}
        self.contact_at = -9.0
        self.contact_pan = 0.0
        self.contact_power = 0.0
        self.keeper_roll = None
        # التصدي: قرار واحد لكل تسديدة. قبل كده كان بيترمي كل فريم والكورة
        # بتعدّي آخر ٤.٥ متر (حوالي ١٠ فريمات)، فاحتمال ٦٠٪ كان بيبقى مضمون.
        self.shot_id = 0
        self.save_shot_id = -1
        self.save_roll = 1.0
        self.user_keeper = False
        # الملعب المبلول: الكورة بتجري أسرع وبتزحلق، والارتداد بيقل
        self.wet = float(RULES.get('wet', 0.0))
        self.ai_chaser = {}
        self.kick_cool = 0.0
        self.bench = [[], []]
        # Law 3: المسابقات بتسمح بـ٥ تبديلات في ٣ وقفات
        self.subs_left = [5, 5]
        self.cards = [{'yellow': 0, 'red': 0}, {'yellow': 0, 'red': 0}]
        self.pass_from = None
        self.pass_ok_events = 0
        self.last_goal_scorer = ''
        self.training = 0
        self.skill = False
        self.assist = True
        self.captain = 9
        self.foul_cool = 0.0
        # وقت بدل ضايع: دقيقة لـ٤ في كل شوط، زي الحقيقي
        self.added = [0.0, 0.0]
        self.foul_count = 0
        self.act_cool = {'pass': 0.0, 'shoot': 0.0, 'tackle': 0.0, 'dribble': 0.0,
                         'loft': 0.0, 'cross': 0.0, 'press': 0.0}
        self.sprint = False          # زرار الجري مضغوط
        self.one_two = None          # واحد-اتنين شغال
        self.chip_t = -1.0           # آخر رفعة فوق الحارس
        self.names = [me_team.get('name', 'فريقي'), opp_team.get('name', 'الخصم')]
        self.training = int(training or 0)   # عدد المدافعين في وضع التدريب، صفر = ماتش عادي
        self.skill = bool(skill)             # اختبار التمرير: عشر تمريرات وبنعد الصح
        self.assist = bool(assist)
        self.captain = max(0, min(10, int(captain if captain is not None else 9)))
        self._build(me_team, opp_team)
        if self.training:
            self._trim_for_training(self.training)
        if 0 <= self.captain < len(self.players[0]):
            cap = self.players[0][self.captain]
            cap.attr['stam'] = min(99, cap.attr.get('stam', 70) + 3)
        self.roll_added()
        self._kickoff(0)

    @property
    def half_at(self):
        """نهاية الشوط الأول بالوقت البدل."""
        return self.minutes * 30.0 + self.added[0]

    @property
    def full_at(self):
        """نهاية الماتش بالوقت البدل في الشوطين."""
        return self.minutes * 60.0 + self.added[0] + self.added[1]

    def roll_added(self):
        """الحكم بيحدد الوقت البدل: ١ لـ٤ دقايق في كل شوط."""
        # الوقت البدل على قد طول الشوط: ٤ لـ٩ في المية من نص الماتش، زي الحقيقي
        def one():
            sec = self.minutes * 30.0 * self.rng.uniform(0.05, 0.09)
            return max(15.0, round(sec / 15.0) * 15.0)
        self.added = [one(), one()]

    @property
    def dir(self):
        """اتجاه هجومك: ‎+1 لو بتهجم ناحية +X، و‎-1 بعد تبديل المرامي."""
        return 1.0 if self.opp_goal_x > 0 else -1.0

    def swap_ends(self):
        """تبديل المرامي في نص الماتش: كل حاجة بتتعكس في اتجاه الملعب."""
        for side in (0, 1):
            for p in self.players[side]:
                p.x = -p.x
                p.vx = -p.vx
                p.home_x = -p.home_x
        b = self.ball
        b['x'] = -b['x']
        b['vx'] = -b['vx']
        self.my_goal_x, self.opp_goal_x = -self.my_goal_x, -self.opp_goal_x
        self.pan_sign = -self.pan_sign
        self.keeper_roll = None
        self.ai_vel = {}
        self.ai_chaser = {}

    def apply_form(self, side, form):
        """تغيير التشكيل أثناء الماتش: نفس اللاعيبة، مراكز جديدة."""
        raw = form
        if isinstance(raw, dict):
            raw = raw.get('pos') or '442'
        if isinstance(raw, (list, tuple)) and len(raw) >= 11:
            coords = [(float(a), float(b)) for a, b in raw[:11]]
        else:
            coords = FORMATIONS.get(raw, FORMATIONS['442'])
        shift = PLAN_SHIFT.get(self.plan[side], 0.0) * (1.0 if side == 0 else -1.0)
        for i, p in enumerate(self.players[side][:11]):
            fx, fy = coords[i]
            if side == 1:
                fx, fy = -fx, -fy
            p.x = max(-HALF_X + 1, min(HALF_X - 1, (fx + shift) * HALF_X))
            p.y = max(-HALF_Y + 1, min(HALF_Y - 1, fy * HALF_Y))
            p.vx = p.vy = 0.0
        self.form[side] = form

    # ---------- التجهيز ----------

    def _build(self, me, opp):
        for side, team in ((0, me), (1, opp)):
            raw = self.form[side]
            if isinstance(raw, dict):
                raw = raw.get('pos') or '442'
            if isinstance(raw, (list, tuple)) and len(raw) >= 11:
                form = [(float(a), float(b)) for a, b in raw[:11]]
            else:
                form = FORMATIONS.get(raw, FORMATIONS['442'])
            shift = PLAN_SHIFT.get(self.plan[side], 0.0) * (1.0 if side == 0 else -1.0)
            squad = team.get('players') or []
            for i in range(11):
                base = squad[i] if i < len(squad) else {'name': 'لاعب %d' % (i + 1), 'num': i + 1, 'str': 70}
                fx, fy = form[i]
                if side == 1:
                    fx, fy = -fx, -fy
                x = (fx + shift) * HALF_X
                y = fy * HALF_Y
                self.players[side].append(
                    Player(i, side, L.player_name(base), base.get('num', i + 1),
                           base.get('str', 70), x, y))
            for b in (team.get('bench') or []):
                self.bench[side].append({'name': b.get('name', ''), 'num': b.get('num', 0),
                                         'str': b.get('str', 70), 'pos': b.get('pos', ''), 'used': False})

    def _trim_for_training(self, defenders):
        """وضع التدريب: الخصم بيبقى حارس وشوية مدافعين واقفين، والباقي بيخرج."""
        keep = 1 + max(0, int(defenders))
        self.players[1] = self.players[1][:keep]
        self.bench[1] = []
        self.training = keep

    def set_plan(self, side, plan):
        """تغيير الخطة أثناء الماتش: الفريق بيتحرك قدام أو ورا على طول."""
        old = PLAN_SHIFT.get(self.plan[side], 0.0) * (1.0 if side == 0 else -1.0)
        new = PLAN_SHIFT.get(plan, 0.0) * (1.0 if side == 0 else -1.0)
        self.plan[side] = plan
        dx = (new - old) * HALF_X
        for p in self.players[side]:
            p.home_x += dx
            p.x += dx
        return dx

    def _kickoff(self, side):
        self.ai_vel = {}
        self.keeper_roll = None
        self.ai_chaser = {}
        b = self.ball
        b['x'], b['y'] = 0.0, 0.0
        b['vx'], b['vy'] = 0.0, 0.0
        b['z'], b['vz'] = 0.0, 0.0
        b['owner'] = None
        for s in (0, 1):
            for p in self.players[s]:
                p.x, p.y = p.home_x, p.home_y
        # فريق البداية بيبدأ بالكورة عند لاعب في النص
        starter = self.players[side][9]
        starter.x, starter.y = 0.0, 0.0
        b['owner'] = starter
        self.controlled = 9 if side == 0 else self.controlled

    # ---------- أدوات ----------

    def owner_player(self):
        return self.ball['owner']

    def controlled_player(self):
        return self.players[0][self.controlled]

    def nearest_to_ball(self, side):
        b = self.ball
        best, bd = None, 1e9
        for p in self.players[side]:
            if getattr(p, 'sent_off', False):
                continue
            d = (p.x - b['x']) ** 2 + (p.y - b['y']) ** 2
            if d < bd:
                best, bd = p, d
        return best, math.sqrt(bd)

    # ---------- الإدخال ----------

    def move(self, dx, dy, dt, sprint=False):
        """حركة بزخم: تسارع، تباطؤ، واللفة بتكلّف سرعة.

        اللاعب التقيل بيتسارع أبطأ، والسريع بيوصل لأقصى سرعة أسرع. الأرقام
        مقاسة في selftest: زمن الوصول لأقصى سرعة، والمسافة اللي بيقطعها في اللفة.
        """
        if self.phase != 'play':
            return
        p = self.controlled_player()
        _sp_before = math.hypot(p.vx, p.vy)
        cap = self.player_speed(p, sprint=sprint)
        # التعب بيتحسب في _drain من المسافة. الجري السريع بيعلّم اللاعب
        # الفريم ده، و_drain بتضاعف تكلفة المتر عليه. قبل كده كان فيه خصم
        # لوحده هنا 0.036 في الثانية، يعني أي جري سريع بيفرّغ الطاقم في نص
        # دقيقة، والجري العادي مكانش بيكلف حاجة.
        if sprint:
            p.stat['_sprint'] = 1
        if dx or dy:
            n = math.hypot(dx, dy) or 1.0
            tx, ty = dx / n * cap, dy / n * cap
            cur = math.hypot(p.vx, p.vy)
            if cur > 0.6:
                dot = (p.vx * tx + p.vy * ty) / max(0.001, cur * cap)
                if dot < 0.35:
                    # لفة حادة: بيفقد سرعة قبل ما يبنيها في الاتجاه الجديد.
                    # على أرض مبلولة النعل مابيمسكش، فبيفضل ماشي شوية في
                    # اتجاهه القديم (زحلقة). نفس معامل البلل اللي الكورة
                    # بتستخدمه، مش رقم جديد.
                    _keep = TURN_KEEP + (1.0 - TURN_KEEP) * 0.55 * self.wet
                    p.vx *= _keep
                    p.vy *= _keep
                    if self.wet > 0.25 and cur > 4.0:
                        self.slide_at = self.clock
                        self.slide_pan = p.y
            acc = self.accel(p)
            dvx, dvy = tx - p.vx, ty - p.vy
            dv = math.hypot(dvx, dvy)
            if dv > 0.001:
                k = min(1.0, acc * dt / dv)
                p.vx += dvx * k
                p.vy += dvy * k
        else:
            sp = math.hypot(p.vx, p.vy)
            dec = DECEL * dt
            if sp <= dec:
                p.vx = p.vy = 0.0
            else:
                p.vx -= p.vx / sp * dec
                p.vy -= p.vy / sp * dec
        p.x = max(-HALF_X + 1, min(HALF_X - 1, p.x + p.vx * dt))
        p.y = max(-HALF_Y + 1, min(HALF_Y - 1, p.y + p.vy * dt))
        # فرملة مفاجئة وزخمك لسه عالي: النعل بيزحف في اللي جنبك، فبيتدفع
        if not (dx or dy) and _sp_before > 4.0:
            self._brake_contact(p, _sp_before, dt)
        if self.ball['owner'] is p:
            # الكورة بتفضل قدام رجل اللاعب شوية في اتجاه جريته،
            # عشان مكانها يتسمع في نغمة الكورة لما يلف
            sp = math.hypot(p.vx, p.vy)
            lead = 0.0 if sp < 0.4 else min(0.9, 0.18 * sp)
            if sp > 0.01:
                self.ball['x'] = p.x + p.vx / sp * lead
                self.ball['y'] = p.y + p.vy / sp * lead
            else:
                self.ball['x'], self.ball['y'] = p.x, p.y

    def _brake_contact(self, p, speed, dt):
        """الوقوف المفاجئ: الزخم اللي لسه فيك بيتنقل للي جنبك، مش بيختفي.

        مش رقم عشوائي: الزخم = السرعة اللي كانت معاك لحظة الفرملة، والاتجاه
        هو اتجاه جريتك. اللي واقف بعيد مبيتأثرش، واللي جنبك بيتزق قدامك
        بنسبة من سرعتك، وانت بتفقد جزء من سرعتك عشان رد الفعل.
        """
        if speed < 0.01:
            return
        # احتكاك واحد لكل فرملة، مش صوت كل فريم وانت لسه بتزحف عليه
        if self.clock - getattr(self, 'contact_at', -9.0) < 0.6:
            return
        mx, my = p.vx, p.vy
        m = math.hypot(mx, my)
        if m < 0.5:
            return
        mx, my = mx / m, my / m
        for q in self.players[1 - p.side]:
            if getattr(q, 'sent_off', False):
                continue
            dx, dy = q.x - p.x, q.y - p.y
            d = math.hypot(dx, dy)
            if d > 1.1 or d < 0.001:
                continue
            if (dx * mx + dy * my) / d < 0.35:
                continue          # جنبك أو وراك، مش قدامك
            # الزخم بيقسّم بين الاتنين حسب الوزن
            wa = (p.str or 70)
            wb = (q.str or 70)
            share = wa / float(wa + wb)
            push = min(0.45, 0.06 * speed) * share * 2.0
            q.x = max(-HALF_X + 1, min(HALF_X - 1, q.x + mx * push))
            q.y = max(-HALF_Y + 1, min(HALF_Y - 1, q.y + my * push))
            q.vx += mx * speed * 0.35 * share
            q.vy += my * speed * 0.35 * share
            p.vx *= 0.88
            p.vy *= 0.88
            self.events.append(('contact', p.side, round(self.clock, 1),
                                round(speed, 1), round(q.y, 1), q.name))
            self.contact_at = self.clock
            self.contact_pan = q.y
            self.contact_power = speed
            break

    def accel(self, p):
        """التسارع من سرعة اللاعب ووزنه: التقيل بيتسارع أبطأ."""
        pace = p.attr.get('pace', 70)
        weight = p.str or 70
        a = ACCEL * (0.75 + (pace - 60) * 0.006)
        a *= (1.18 - (weight - 60) * 0.0035)
        return max(5.0, min(20.0, a))

    def tap_step(self, dx, dy, dist=0.72):
        """خطوة واحدة بالظبط مع ضغطة الزرار: مسافة ثابتة في اتجاه الضغط."""
        if self.phase != 'play':
            return 0.0
        p = self.controlled_player()
        if not p:
            return 0.0
        n = math.hypot(dx, dy) or 1.0
        nx, ny = dx / n, dy / n
        x0, y0 = p.x, p.y
        p.x = max(-HALF_X + 1, min(HALF_X - 1, p.x + nx * dist))
        p.y = max(-HALF_Y + 1, min(HALF_Y - 1, p.y + ny * dist))
        if self.ball.get('owner') is p:
            self.ball['x'], self.ball['y'] = p.x, p.y
        return math.hypot(p.x - x0, p.y - y0)

    def player_speed(self, p, sprint=False):
        """السرعة من مهارة الجري، والطاقة، والإصابة، وزرار الجري."""
        if getattr(p, 'sent_off', False):
            return 0.0
        base = 5.6 + (p.attr.get('pace', 70) - 60) * 0.055
        base *= 0.82 + 0.18 * max(0.0, p.energy)
        if sprint:
            base *= 1.32
        if p.injury > 0:
            base *= max(0.55, 1.0 - p.injury)
        return max(3.0, min(9.2, base))

    def _ready(self, what, gap):
        if self.act_cool.get(what, 0.0) > 0:
            return False
        self.act_cool[what] = gap
        return True

    def do_pass(self, power=0.5):
        """تمرير بقوة من ضغط الزرار: الخفيف لأقرب زميل، واللي بتشحنه لقدام."""
        if self.phase != 'play' or not self._ready('pass', 0.28):
            return None
        b = self.ball
        if b['owner'] is None or b['owner'].side != 0:
            return None
        src = b['owner']
        mates = [p for p in self.players[0] if p is not src]
        if self.assist:
            # مساعدة التمرير: بتختار الزميل اللي قدامه مساحة أحسن، مش الأقرب لمرمى الخصم بس
            mates.sort(key=lambda p: (p.x - src.x) * self.dir * 0.6 - abs(p.y - src.y) * 0.6
                       - abs(p.home_y - p.y) * 0.4, reverse=True)
        else:
            mates.sort(key=lambda p: (p.x - src.x) * self.dir - abs(p.y - src.y) * 0.3, reverse=True)
        if not mates:
            return None
        power = max(0.0, min(1.0, power))
        idx = int(round((1.0 - power) * (len(mates) - 1)))
        target = mates[idx]
        d = math.hypot(target.x - src.x, target.y - src.y)
        if RULES.get('offside', True) and self._is_offside(src, target):
            self._award_offside(0, target.x, target.y)
            return 'offside'
        # دقة التمرير: مفيش تمريرة مثالية، والخطأ بيكبر مع المسافة والقوة
        acc = (src.attr.get('pass', 70) - 60) / 100.0
        err = max(0.0, (1.05 - acc)) * (0.35 + 0.5 * power) * min(2.5, d / 18.0)
        # التعب: الغلط بيكتر في آخر الماتش لما الطاقة تقل
        err *= 1.0 + 1.1 * (1.0 - max(0.0, min(1.0, src.energy)))
        # ضغط: أقرب خصم جنبك بيقلل دقة التمريرة (0.9 على الصفر متر، صفر على 6 متر)
        near_opp = 99.0
        for q in self.players[1 - src.side]:
            dd = math.hypot(q.x - src.x, q.y - src.y)
            if dd < near_opp:
                near_opp = dd
        if near_opp < 6.0:
            err *= 1.0 + 0.9 * (6.0 - near_opp) / 6.0
        self._comm('pass', who=src.name, to=target.name, side=src.side,
                   long=(d > 25.0), bad=(err > 0.9), zone=self._zone_key(src.x))
        speed = 13.0 + 18.0 * power
        # التمريرة بتتحط قدام الزميل وهو بيتحرك، مش في المكان اللي كان فيه
        # وقت التمرير. تمرير الـAI كان بيعمل ده، وتمرير اللاعب مكانش،
        # فالكورة كانت بتوصل وراه وهو بيجرى.
        tvx = (target.x - getattr(target, '_lx', target.x)) * 60.0
        tvy = (target.y - getattr(target, '_ly', target.y)) * 60.0
        lead_t = min(0.9, d / max(6.0, speed))
        lead_x = target.x + tvx * lead_t
        lead_y = target.y + tvy * lead_t
        aim_x = lead_x + self.rng.uniform(-err, err)
        aim_y = lead_y + self.rng.uniform(-err, err)
        self.last_pass_error = round(math.hypot(aim_x - lead_x, aim_y - lead_y), 2)
        b['owner'] = None
        b['vx'] = (aim_x - src.x) / max(d, 0.1) * speed
        b['vy'] = (aim_y - src.y) / max(d, 0.1) * speed
        b['x'], b['y'] = src.x, src.y
        self.stats['passes'][0] += 1
        src.stat['passes'] += 1
        self.pass_from = src
        # المستقبل المقصود: من غيره الزميل مابيجريش ناحية الكورة، ومابيقدرش
        # يستقبلها غير لو جت في حجره بالضبط. تمرير الـAI كان بيحدده، وتمرير
        # اللاعب مكانش، فكان بيتحاسب بمسطرة تانية.
        self.pass_target = target
        self.last_touch = src
        self.kick_cool = 0.35
        return target

    def _is_offside(self, src, target):
        """تسلل مبسّط: تمريرة لقدام لزميل ورا آخر مدافع، وهو في نص ملعب الخصم.

        الحساب بيتعمل بناحية الفريق اللي بيمرر نفسه، عشان الاتنين يتقاسوا بنفس المسطرة.
        """
        _side = getattr(src, 'side', 0)
        _dir = self.dir if _side == 0 else -self.dir
        _own = self.my_goal_x if _side == 0 else self.opp_goal_x
        ahead = (target.x - src.x) * _dir
        if ahead <= 0:
            return False
        if (target.x - _own) * _dir < PITCH_X / 2:
            return False
        defenders = [(p.x - _own) * _dir for p in self.players[1 - _side] if p.role != 'GK']
        if not defenders:
            return False
        last = max(defenders)
        return (target.x - _own) * _dir > last + 0.6

    def _award_offside(self, side, x, y):
        """تسلل: الحكم بيصفّر، والكورة بترجع للفريق المدافع في مكان الوقفة."""
        self.events.append(('offside', side, round(self.clock, 1), round(x, 1), round(y, 1)))
        self._comm('offside', side=1 - side)
        self.ball['owner'] = None
        self.ball['vx'] = self.ball['vy'] = 0.0
        self.ball['x'], self.ball['y'] = x, y
        taker = self.nearest_to_ball(1 - side)[0]
        if taker:
            taker.x, taker.y = x, y
            self.ball['owner'] = taker
        self.offside_watch = None

    def do_shoot(self, high=False, power=0.5):
        """تسديدة بقوة من مدة الضغط: كل ما تشحن أكتر، الكورة أسرع وبتحتاج دقة أكتر."""
        if self.phase != 'play' or not self._ready('shoot', 0.45):
            return None
        b = self.ball
        if b['owner'] is None or b['owner'].side != 0:
            return None
        src = b['owner']
        power = max(0.0, min(1.0, power))
        # التصويب زي الـAI بالظبط: على جنب المرمى مش في نصه (الحارس واقف في النص)،
        # والخطأ بالأمتار بيكبر مع المسافة والقوة والتعب ويقل مع مهارة التسديد.
        _dist_goal = math.hypot(self.opp_goal_x - src.x, src.y)
        _skill = max(0.0, min(1.0, (src.attr.get('shoot', 60) - 45.0) / 45.0))
        _sigma = shot_sigma(_dist_goal, _skill, power, 1.0 - max(0.0, src.energy))
        _aim_sign = 1.0 if self.rng.random() < 0.5 else -1.0
        _aim = GOAL_HALF * (0.62 + 0.33 * self.rng.random())
        self._comm('shot', who=src.name, side=src.side, zone=self._zone_key(src.x),
                    voice=src.voice)
        goal_y = _aim_sign * _aim + self.rng.gauss(0.0, _sigma)
        dx = self.opp_goal_x - src.x
        dy = goal_y - src.y
        d = math.hypot(dx, dy)
        b['owner'] = None
        speed = (34.0 if high else 22.0) + 22.0 * power
        b['vx'] = dx / d * speed
        b['vy'] = dy / d * speed
        b['x'], b['y'] = src.x, src.y
        self.stats['shots'][0] += 1
        self.shot_id += 1
        src.stat['shots'] += 1
        self.last_touch = src
        self.kick_cool = 0.35
        return True

    def do_dribble(self):
        """مراوغة: دفعة سريعة لقدام بالكورة، بتخليك تعدي أقرب مدافع."""
        if self.phase != 'play' or not self._ready('dribble', 0.55):
            return False
        b = self.ball
        if b['owner'] is None or b['owner'].side != 0:
            return False
        p = b['owner']
        boost = 6.0 + (p.attr.get('pace', 70) - 60) * 0.08
        p.x = max(-HALF_X + 1, min(HALF_X - 1, p.x + boost))
        b['x'], b['y'] = p.x, p.y
        self.last_touch = p
        return True

    def do_loft(self):
        """رفعة: كورة طويلة عالية لقدام، بتعدي المدافعين."""
        if self.phase != 'play' or not self._ready('loft', 0.7):
            return None
        b = self.ball
        if b['owner'] is None or b['owner'].side != 0:
            return None
        src = b['owner']
        mates = [p for p in self.players[0] if p is not src and p.x > src.x + 4.0]
        mates.sort(key=lambda p: (p.x - src.x) * self.dir, reverse=True)
        target = mates[0] if mates else None
        if not target:
            return None
        d = math.hypot(target.x - src.x, target.y - src.y) or 1
        b['owner'] = None
        b['vx'] = (target.x - src.x) / d * 26.0
        b['vy'] = (target.y - src.y) / d * 26.0
        b['x'], b['y'] = src.x, src.y
        self.stats['passes'][0] += 1
        src.stat['passes'] += 1
        self.pass_from = src
        self.last_touch = src
        self.kick_cool = 0.4
        return target

    def _knock_loose(self, p, owner):
        """الكورة بتفلت بين اتنين بيتخانقوا عليها، في اتجاه عشوائي."""
        b = self.ball
        b['owner'] = None
        ang = self.rng.uniform(0.0, 2.0 * math.pi)
        spd = 4.0 + 5.0 * self.rng.random()
        b['vx'] = math.cos(ang) * spd
        b['vy'] = math.sin(ang) * spd
        self.stats.setdefault('tussles', [0, 0])
        self.stats['tussles'][0 if p.side == 0 else 1] += 1
        p.stat['tussles'] = p.stat.get('tussles', 0) + 1
        self.events.append(('tussle', p.side, round(self.clock, 1)))
        self._comm('tussle', who=p.name, side=p.side, zone=self._zone_key(p.x))

    def do_tackle(self, power=0.5):
        """عرقلة بقوة من الضغط: كل ما تمسك أطول، الدخلة أقوى وأنجح."""
        if self.phase != 'play' or not self._ready('tackle', 0.5):
            return False
        power = max(0.0, min(1.0, power))
        p = self.controlled_player()
        b = self.ball
        if b['owner'] is not None and b['owner'].side == 1:
            d = math.hypot(b['owner'].x - p.x, b['owner'].y - p.y)
            if d < 3.0:
                chance = 0.42 + (p.attr.get('tackle', 70) - b['owner'].attr.get('tackle', 70)) / 160.0 \
                         + (p.energy - b['owner'].energy) * 0.2 + 0.18 * power
                if self.rng.random() < chance:
                    b['owner'] = p
                    self.stats['tackles'][0] += 1
                    p.stat['tackles'] += 1
                    return True
                # احتكاك: دخلة قريبة ما خدتش الكورة بتبوّظها وتبقى كورة سايبة
                # بين الاتنين، مش الكورة تفضل مع اللي شايلها زي ما مفيش حاجة حصلت
                if d < 1.9 and self.rng.random() < 0.5:
                    self._knock_loose(p, b['owner'])
                    return 'loose'
                # قطع فاشل في نص ملعبك = خطأ محتمل، وبطاقة محتملة
                if p.x * self.dir < 0 and self.rng.random() < 0.18:
                    self._foul(0, b['owner'].x, b['owner'].y, p,
                               self._tackle_ctx(p, b['owner']))
        return False

    # ---------- تحكم بي إي إس: عرضية، رفعة فوق الحارس، بينية، واحد-اتنين، ضغط، تغيير لاعب ----------

    def _own(self):
        """الكورة مع فريقك؟ بيرجع اللاعب اللي شايلها، أو مفيش."""
        b = self.ball
        if b['owner'] is None or b['owner'].side != 0:
            return None
        return b['owner']

    def do_cross(self, power=0.5, accurate=False):
        if self.phase == 'play':
            self._comm('cross', who=self.players[0][self.controlled].name,
                       zone=self._zone_key())
        """عرضية على منطقة الجزاء. الأدق بتحطها على زميل بعينه، والعادية فيها أخطاء."""
        if self.phase != 'play' or not self._ready('cross', 0.5):
            return None
        src = self._own()
        if src is None:
            return None
        power = max(0.0, min(1.0, power))
        mates = [p for p in self.players[0] if p is not src and p.role != 'GK' and p.x * self.dir > 2.0]
        if not mates:
            return self.do_pass(power)
        mates.sort(key=lambda p: p.x * self.dir * 0.6 - abs(p.y) * 0.4, reverse=True)
        target = mates[0]
        if accurate:
            aim_x, aim_y = target.x + 1.0, target.y
        else:
            aim_x = target.x + self.rng.uniform(-1.0, 3.0)
            # الانتشار بيكبر مع الشحن زي التسديد، مش بيقل: العرضية المشحونة
            # أقوى بس أقل دقة.
            aim_y = target.y + self.rng.uniform(-1.0, 1.0) * (3.0 + 3.0 * power)
        d = math.hypot(aim_x - src.x, aim_y - src.y) or 1.0
        b = self.ball
        b['owner'] = None
        b['z'] = 0.3
        b['vz'] = 6.0 + 3.0 * power
        # سرعة الكورة على قد المسافة والوقت اللي بتقعد فيه في الهوا. قبل كده
        # السرعة كانت بتكبر مع الشحن من غير ما تبص للمسافة، فعرضية مشحونة
        # كاملة كانت بتطير 40 متر بعد الزميل اللي في المنطقة.
        _flight = 2.0 * b['vz'] / GRAVITY
        speed = d / max(0.4, _flight)
        b['vx'] = (aim_x - src.x) / d * speed
        b['vy'] = (aim_y - src.y) / d * speed
        b['x'], b['y'] = src.x, src.y
        self.stats['passes'][0] += 1
        src.stat['passes'] += 1
        self.pass_from = src
        self.last_touch = src
        self.kick_cool = 0.4
        return target

    def do_chip(self, power=0.5):
        """رفعة فوق الحارس: تسديدة عالية من فوقه، والحارس مش بيلحقها بسهولة."""
        if self.phase != 'play' or not self._ready('shoot', 0.5):
            return None
        src = self._own()
        if src is None:
            return None
        power = max(0.0, min(1.0, power))
        acc = (src.attr.get('shoot', 70) - 60) / 100.0 - (1.0 - max(0.0, src.energy)) * 0.25
        spread = GOAL_HALF * max(0.30, 1.10 - acc)
        goal_y = self.rng.uniform(-spread, spread)
        dx, dy = self.opp_goal_x - src.x, goal_y - src.y
        d = math.hypot(dx, dy) or 1.0
        speed = 26.0 + 12.0 * power
        b = self.ball
        b['owner'] = None
        b['vx'] = dx / d * speed
        b['vy'] = dy / d * speed
        b['z'] = 0.4
        b['vz'] = 7.0 + 3.0 * power
        b['x'], b['y'] = src.x, src.y
        self.chip_t = self.clock + 1.4
        self.stats['shots'][0] += 1
        src.stat['shots'] += 1
        self.last_touch = src
        self.kick_cool = 0.35
        return True

    def _comm(self, kind, **kw):
        """تسجيل حدث للمعلق: النوع واللاعب والمنطقة."""
        ev = {'kind': kind, 'clock': round(self.clock, 1)}
        ev.update(kw)
        self.comm_feed.append(ev)

    def _zone_key(self, x=None):
        b = self.ball
        xx = b['x'] if x is None else x
        prog = (xx - self.my_goal_x) * self.dir
        if prog < PITCH_X / 3:
            return 'def'
        if prog < PITCH_X * 2 / 3:
            return 'mid'
        return 'att'

    def _toward_goal(self, x, margin=2.0):
        """بيمنع الكورة إنها تعدي خط مرمى الخصم: بيقف قبل الخط بـmargin."""
        lim = self.opp_goal_x - self.dir * margin
        return min(x, lim) if self.dir > 0 else max(x, lim)

    def do_through(self, power=0.5):
        """بينية عالية: الكورة في المساحة قدام أسرع زميل طالع."""
        if self.phase != 'play' or not self._ready('loft', 0.7):
            return None
        src = self._own()
        if src is None:
            return None
        power = max(0.0, min(1.0, power))
        mates = [p for p in self.players[0] if p is not src and p.role != 'GK']
        if not mates:
            return None
        mates.sort(key=lambda p: p.x * self.dir, reverse=True)
        target = mates[0]
        aim_x = self._toward_goal(target.x + self.dir * (8.0 + 8.0 * power), 2.0)
        aim_y = target.y
        d = math.hypot(aim_x - src.x, aim_y - src.y) or 1.0
        speed = 22.0 + 10.0 * power
        b = self.ball
        b['owner'] = None
        b['vx'] = (aim_x - src.x) / d * speed
        b['vy'] = (aim_y - src.y) / d * speed
        b['z'] = 0.3
        b['vz'] = 5.5 + 2.5 * power
        b['x'], b['y'] = src.x, src.y
        self.stats['passes'][0] += 1
        src.stat['passes'] += 1
        self.pass_from = src
        self.last_touch = src
        self.kick_cool = 0.4
        return target

    def do_one_two(self, power=0.5):
        """واحد-اتنين: تمريرة قصيرة والكورة بترجع لك في المساحة اللي جريت فيها."""
        if self.phase != 'play' or not self._ready('pass', 0.3):
            return None
        src = self._own()
        if src is None:
            return None
        power = max(0.0, min(1.0, power))
        mates = [p for p in self.players[0] if p is not src and p.role != 'GK']
        if not mates:
            return None
        mates.sort(key=lambda p: math.hypot(p.x - src.x, p.y - src.y))
        mate = mates[0]
        d = math.hypot(mate.x - src.x, mate.y - src.y) or 1.0
        speed = 14.0 + 8.0 * power
        b = self.ball
        b['owner'] = None
        b['vx'] = (mate.x - src.x) / d * speed
        b['vy'] = (mate.y - src.y) / d * speed
        b['x'], b['y'] = src.x, src.y
        self.stats['passes'][0] += 1
        src.stat['passes'] += 1
        self.pass_from = src
        self.last_touch = src
        self.kick_cool = 0.3
        self.one_two = {'mate': mate, 'runner': src, 't': 0.35, 'give_up': self.clock + 2.5}
        return mate

    def _one_two_step(self, dt):
        """الزميل بيرجّع الكورة للاعب اللي جري قدام."""
        o = self.one_two
        if not o:
            return
        o['t'] -= dt
        if o['t'] > 0:
            return
        b = self.ball
        if b['owner'] is not o['mate']:
            if self.clock > o['give_up']:
                self.one_two = None
            return
        mate, runner = o['mate'], o['runner']
        aim_x = self._toward_goal(runner.x + self.dir * 7.0, 2.0)
        aim_y = runner.y
        d = math.hypot(aim_x - mate.x, aim_y - mate.y) or 1.0
        b['owner'] = None
        b['vx'] = (aim_x - mate.x) / d * 19.0
        b['vy'] = (aim_y - mate.y) / d * 19.0
        b['x'], b['y'] = mate.x, mate.y
        self.pass_from = mate
        self.last_touch = mate
        self.kick_cool = 0.2
        self.one_two = None

    def press(self, players_n=1, power=0.5):
        """الضغط على حامل الكورة: انت لوحدك، أو انت ومعاك زميل. القوة من الضغط."""
        if self.phase != 'play' or not self._ready('press', 0.35):
            return False
        power = max(0.0, min(1.0, power))
        p = self.controlled_player()
        b = self.ball
        owner = b['owner']
        if owner is None or owner.side != 1:
            return False
        helpers = [p]
        if players_n >= 2:
            others = [q for q in self.players[0] if q is not p and q.role != 'GK']
            others.sort(key=lambda q: math.hypot(q.x - owner.x, q.y - owner.y))
            if others:
                helpers.append(others[0])
        for h in helpers:
            d = math.hypot(owner.x - h.x, owner.y - h.y) or 1.0
            if d > 1.4:
                step = min(d - 1.2, self.player_speed(h, sprint=True) * (0.18 + 0.26 * power))
                h.x += (owner.x - h.x) / d * step
                h.y += (owner.y - h.y) / d * step
        d = math.hypot(owner.x - p.x, owner.y - p.y)
        if d < 3.2:
            chance = (0.40 + (p.attr.get('tackle', 70) - owner.attr.get('tackle', 70)) / 160.0
                      + (p.energy - owner.energy) * 0.2)
            chance += 0.16 * power
            if players_n >= 2:
                chance *= 1.45
            if self.rng.random() < max(0.05, min(0.92, chance)):
                b['owner'] = p
                self.stats['tackles'][0] += 1
                p.stat['tackles'] += 1
                self.last_touch = p
                self.kick_cool = 0.2
                return True
            # احتكاك من الخصم: كورة سايبة بين الاتنين
            if d < 1.9 and self.rng.random() < 0.5:
                self._knock_loose(p, owner)
                return 'loose'
        return False

    def switch_player(self):
        """تغيير اللاعب اللي بتتحكم فيه: أقرب واحد للكورة، زي بي إي إس."""
        if self.phase != 'play':
            return None
        b = self.ball
        if b['owner'] is not None and b['owner'].side == 0:
            return None
        best, bd = None, 1e9
        for p in self.players[0]:
            if p.role == 'GK' or p.i == self.controlled or getattr(p, 'sent_off', False):
                continue
            d = math.hypot(p.x - b['x'], p.y - b['y'])
            if d < bd:
                bd, best = d, p
        if best is None:
            return None
        self.controlled = best.i
        return best

    def _team_defend(self, dt):
        """دفاع كوحدة: ضغط على صاحب الكورة + قفل خط التمرير ناحية مرماك."""
        b = self.ball
        carrier = b['owner']
        me = self.controlled_player()
        mine = [p for p in self.players[0]
                if p is not me and p.role != 'GK' and not getattr(p, 'sent_off', False)]
        if not mine:
            return
        gx, gy = self.my_goal_x, 0.0
        # ترتيب اللاعيبة بقربهم من صاحب الكورة
        mine.sort(key=lambda q: math.hypot(q.x - carrier.x, q.y - carrier.y))
        pressers = mine[:2]
        rest = mine[2:]
        for i, q in enumerate(pressers):
            tx, ty = carrier.x, carrier.y
            if i == 1:
                # التاني بيقفل ناحية المرمى، مش ورا الأول بالظبط
                tx = carrier.x * 0.7 + gx * 0.3
                ty = carrier.y * 0.7
        # نقاط التغطية: على الخط بين الكورة والمرمى، قريبة من أقرب خصم
        for q in rest:
            fx = carrier.x + (gx - carrier.x) * 0.45
            fy = carrier.y + (gy - carrier.y) * 0.45
            # أقرب خصم ليه: نقف بينه وبين المرمى
            opps = [o for o in self.players[1] if o.role != 'GK']
            if opps:
                near = min(opps, key=lambda o: math.hypot(o.x - q.x, o.y - q.y))
                fx = (fx + near.x) / 2.0
                fy = (fy + near.y) / 2.0
            d = math.hypot(fx - q.x, fy - q.y) or 1.0
            step = min(d, self.player_speed(q) * 0.9 * dt)
            q.x += (fx - q.x) / d * step
            q.y += (fy - q.y) / d * step
        for i, q in enumerate(pressers):
            tx = carrier.x
            ty = carrier.y
            if i == 1:
                tx = carrier.x * 0.7 + gx * 0.3
            d = math.hypot(tx - q.x, ty - q.y) or 1.0
            step = min(d, self.player_speed(q, sprint=True) * dt)
            q.x += (tx - q.x) / d * step
            q.y += (ty - q.y) / d * step

    def _keeper_react(self, dt):
        """الحارس بيغطي المكان اللي الكورة هتعدي منه المرمى، بسرعة غطسة.

        الاتنين بيتحركوا بنفس المسطرة: كل حارس بيتحرك لما الكورة تبقى جاية
        على مرماه هو. قبل كده كان حارس ناحية واحدة بس هو اللي بيتحرك.
        """
        if not KEEPER_DIVE:
            return
        b = self.ball
        if b['owner'] is not None or not b['vx']:
            return
        sp = math.hypot(b['vx'], b['vy'])
        if sp < 8.0:
            return
        for side in (0, 1):
            if not self.players[side]:
                continue
            # لو انت ماسك الحارس بنفسك، هو مش بيتحرك لوحده
            if side == 0 and getattr(self, 'user_keeper', False):
                continue
            gk = self.players[side][0]
            goal_x = self.my_goal_x if side == 0 else self.opp_goal_x
            if (goal_x - b['x']) * b['vx'] <= 0:
                continue
            t = (goal_x - b['x']) / b['vx']
            if not (0.0 < t < 1.3):
                continue
            if t < 0.15:
                continue
            cross_y = b['y'] + b['vy'] * t
            if abs(cross_y) > GOAL_HALF + 6.0:
                continue
            ty = max(-GOAL_HALF - 1.5, min(GOAL_HALF + 1.5, cross_y))
            d = ty - gk.y
            if abs(d) < 0.05:
                continue
            # الغطسة مش جري: الحارس بيوصل 2.5 متر في ثانية، مش المرمى كله.
            # سرعة 0.55 من الجري كانت بتخليه يغطي القايمين كلهم، فمكانش حد بيسجل.
            step = min(abs(d), self.player_speed(gk, sprint=True) * 0.30 * dt)
            gk.y += math.copysign(step, d)

    def keeper_rush(self, power=0.5):
        """الحارس بيطلع من مرماه ناحية الكورة. كل ما تمسك أطول، بيطلع أبعد."""
        if self.phase != 'play':
            return False
        power = max(0.0, min(1.0, power))
        gk = self.players[0][0]
        b = self.ball
        limit = self.my_goal_x + self.dir * (6.0 + 16.0 * power)
        near = self.my_goal_x + self.dir * 3.0
        tx = min(max(near, b['x']), limit) if self.dir > 0 else max(min(near, b['x']), limit)
        ty = max(-16.0, min(16.0, b['y']))
        d = math.hypot(tx - gk.x, ty - gk.y)
        moved = False
        if d > 0.6:
            step = min(d, self.player_speed(gk, sprint=True) * 0.55)
            gk.x += (tx - gk.x) / d * step
            gk.y += (ty - gk.y) / d * step
            moved = True
        if b['owner'] is None:
            dd = math.hypot(b['x'] - gk.x, b['y'] - gk.y)
            if dd < 2.6:
                b['owner'] = gk
                b['vx'] = b['vy'] = 0.0
                self.last_touch = gk
                self.stats['saves'][0] += 1
                gk.stat['saves'] += 1
                return True
        # الحارس اتحرك فعلاً = العملية نجحت. قبل كده كانت بترجع False وهو بيمشي،
        # فصوت الركلة اللي مع خروج الحارس ماكانش بيتشغل أبداً.
        return moved

    def _tackle_ctx(self, q, own):
        """سياق التدخل من حركة اللاعب الحقيقية: سرعة الدخول، من ورا، ومنع فرصة.

        مش من زهر ومن مش من رقم ثابت: نفس المسطرة للمدافع الآلي ولاعبك.
        """
        vx = q.stat.get('_vx', 0.0)
        vy = q.stat.get('_vy', 0.0)
        cx, cy = own.x - q.x, own.y - q.y
        cl = math.hypot(cx, cy) or 1.0
        closing = max(0.0, (vx * cx + vy * cy) / cl)
        ovx = own.stat.get('_vx', 0.0)
        ovy = own.stat.get('_vy', 0.0)
        behind = (cx * ovx + cy * ovy) > 0.0
        gx = self.opp_goal_x if own.side == 0 else self.my_goal_x
        denied = False
        if abs(gx - own.x) < 30.0:
            blockers = sum(1 for o in self.players[1 - own.side]
                           if o.role != 'GK' and not getattr(o, 'sent_off', False)
                           and abs(gx - o.x) < abs(gx - own.x))
            denied = (blockers == 0)
        return {'closing': closing, 'behind': behind, 'denied': denied}

    def _foul(self, side, x, y, offender, ctx=None):
        # مفيش سقف ولا كوتة: الخطأ بيطلع من اللعب نفسه. المهلة دي بس
        # عشان مايتحسبش خطأين في نفس اللحظة على نفس الكورة.
        if self.foul_cool > 0:
            return 'none'
        # مش سقف على الأخطاء: مهلة صغيرة بس عشان مايتحسبش نفس التدخل مرتين
        self.foul_cool = 0.6
        self.foul_count += 1
        card = 'none'
        # الكارت نتيجة طبيعة التدخل نفسها، مش زهر:
        # سرعة الدخول، هل كان من ورا، وهل كان بيمنع فرصة جون محققة
        closing = float((ctx or {}).get('closing', 0.0) or 0.0)
        behind = bool((ctx or {}).get('behind'))
        denied = bool((ctx or {}).get('denied'))
        # مش السرعة لوحدها: قد إيه دخل بأقصى سرعته هو. الداخل على نص سرعته
        # ده التحام عادي مش تهور، والداخل بكل قوته ومكسر هو اللي بياخد كارت.
        _sp = 1.0
        if offender is not None:
            _sp = max(1.0, self.player_speed(offender, sprint=True))
        # مقاسة على سرعة الجري في المحرك نفسه (p50 للدخول 2.1 م/ث، p90 3.3،
        # والجري الأقصى 8.4): الداخل بأكتر من تلت سرعته بسرعة عالية داخل بجسمه،
        # وفوق نص سرعته ده اندفاع متهور. بنقصّ على سرعة الجري عشان أي قفزة
        # في مكان اللاعب (تبديل، ركلة بداية) ما تتحسبش طرد.
        rel = min(1.0, max(0.0, closing) / _sp)
        # مرمى الفريق اللي عمل الخطأ: هو ده اللي كان بيتattack
        _def_goal = self.my_goal_x if side == 0 else self.opp_goal_x
        # الطرد لحالتين بس زي الكورة الحقيقية: منع فرصة جون محققة (واللي
        # بيعمل الخطأ هو آخر واحد، والكورة قريبة من مرماه)، أو تدخل خطر.
        # قبل كده أي تدخل بسرعة عالية كان بيتحول طرد مباشرة، وأي خطأ بعيد
        # عن المرمى كان بيتحسب «منع فرصة» لمجرد إن مفيش مدافع جنبه —
        # فالنتيجة كانت ٢-٣ طرد في الماتش.
        _dogso = denied and abs(_def_goal - x) < 35.0
        if _dogso:
            card = 'red'
            self.cards[side]['red'] += 1
            self._send_off(side, offender)
        elif rel >= 0.42 or (behind and rel >= 0.30):
            # داخل بسرعة أو من ورا بسرعة: إنذار
            card = 'yellow'
            self.cards[side]['yellow'] += 1
            if offender is not None:
                # اتحذّر: بيلعب حذر بعد كده، مش بيخاطر بخطأ تاني
                offender.booked = True
                # Law 12: الإنذار التاني لنفس اللاعب = طرد
                try:
                    offender.stat['yellows'] = int(offender.stat.get('yellows', 0)) + 1
                except Exception:
                    offender.stat['yellows'] = 1
                if offender.stat.get('yellows', 0) >= 2 and not getattr(offender, 'sent_off', False):
                    card = 'red'
                    self.cards[side]['yellow'] -= 1
                    self.cards[side]['red'] += 1
                    self._send_off(side, offender)
                    self.events.append(('second_yellow', side, round(self.clock, 1),
                                        offender.name))
        if offender is not None and rel >= 0.5:
            offender.injury = max(offender.injury, self.rng.uniform(0.15, 0.45))
            offender.stat['_inj_since'] = self.clock
            self.events.append(('injury', side, round(self.clock, 1), offender.name))
            self._comm('injury', who=offender.name, side=side)
            # الإصابة بتوقف اللعب: الحكم بيوقف، والدكتور بيدخل
            self.injury_side = side
            self.injury_who = offender.name
            # إصابة قوية: بيتشال برة خط التماس للعلاج ويرجع
            self.injury_stretcher = offender.injury >= 0.30
            self.injury_player = offender
            self.events.append(('injury_stop', side, round(self.clock, 1), offender.name))
            # اللعب واقف بسبب الإصابة (injury_pause) — مش محتاجين قفل على الركل
            self.injury_pause = 6.0
            self.ball['owner'] = None
            self.ball['vx'] = self.ball['vy'] = 0.0
        # Law 5: مبدأ الاستفادة. لو الكورة مع الفريق اللي اتظلم وفي وضع أحسن
        # من مكان الخطأ، الحكم بيسيب اللعب ماشي وبيتحفظ على الخطأ.
        try:
            _vic = self.ball.get('owner')
            if (_vic is not None and _vic.side == 1 - side and card == 'none'
                    and (_vic.x - x) * self.dir * (1 if _vic.side == 0 else -1) > 4.0):
                self.events.append(('advantage', 1 - side, round(self.clock, 1),
                                    _vic.name, round(x, 1)))
                self._comm('flow', team=self.names[_vic.side], zone=self._zone_key())
                return 'advantage'
        except Exception:
            pass
        self.events.append(('foul', side, round(self.clock, 1), card, round(x, 1), round(y, 1)))
        # الكورة بترجع للفريق اللي اتظلم
        victim_side = 1 - side
        # الخطأ جوّه منطقة جزاء اللي عمل الخطأ = بلنتي، مش ضربة حرة
        _def_goal = self.my_goal_x if side == 0 else self.opp_goal_x
        if abs(_def_goal - x) <= 16.5 and abs(y) <= 20.16:
            self._take_penalty(victim_side)
            return card
        self.ball['owner'] = None
        self.ball['vx'] = self.ball['vy'] = 0.0
        self.ball['x'], self.ball['y'] = x, y
        taker = self.nearest_to_ball(victim_side)[0]
        if taker:
            taker.x, taker.y = x, y
            self.ball['owner'] = taker
        return card

    def _send_off(self, side, offender):
        """الطرد: اللاعب بيخرج من الملعب فعلاً، وفريقه بيكمّل بعشرة."""
        if offender is None:
            return
        offender.sent_off = True
        offender.energy = 0.0
        # بره خط التماس، بعيد عن أي كورة
        offender.x = HALF_X + 8.0
        offender.y = HALF_Y + 8.0
        if not hasattr(self, 'sent_off_count'):
            self.sent_off_count = [0, 0]
        self.sent_off_count[side] += 1
        # الحارس اتحط: أقرب مدافع بياخد القفاز مكانه
        if offender.role == 'GK':
            rest = [q for q in self.players[side]
                    if q.role != 'GK' and not getattr(q, 'sent_off', False)]
            if rest:
                gk = min(rest, key=lambda q: math.hypot(q.x - offender.home_x, q.y - offender.home_y))
                gk.role = 'GK'
                gk.home_x, gk.home_y = offender.home_x, offender.home_y
                # مش حارس حقيقي: تصدياته أقل بكتير
                gk.attr['keep'] = max(20, int(gk.attr.get('keep', 30)) // 3)
                self.events.append(('keeper_change', side, round(self.clock, 1), gk.name))
        # لو اللي خرج هو اللاعب اللي بتتحكم فيه، التحكم بيروح لأقرب زميل
        if side == 0 and self.controlled_player() is offender:
            self.controlled = None
            self.switch_player()
            if self.controlled is None:
                self.controlled = 9

    def substitute(self, side, slot, bench_idx):
        if self.subs_left[side] <= 0:
            return {'ok': False, 'msg': 'مفيش تبديلات فاضلة.'}
        if slot < 0 or slot > 10:
            return {'ok': False, 'msg': 'اختار لاعب من الحداشر.'}
        bench = self.bench[side]
        if bench_idx < 0 or bench_idx >= len(bench) or bench[bench_idx]['used']:
            return {'ok': False, 'msg': 'اللاعب ده مش متاح.'}
        out_p = self.players[side][slot]
        if out_p.role == 'GK' and bench[bench_idx]['pos'] != 'GK':
            return {'ok': False, 'msg': 'الحارس ميتغيرش بغير حارس.'}
        if out_p.role != 'GK' and bench[bench_idx]['pos'] == 'GK':
            return {'ok': False, 'msg': 'الحارس مينزلش مكان لاعب في الملعب.'}
        incoming = bench[bench_idx]
        out_name = out_p.name
        out_p.name, out_p.num, out_p.str = incoming['name'], incoming['num'], incoming['str']
        incoming['used'] = True
        self.subs_left[side] -= 1
        self.events.append(('sub', side, round(self.clock, 1), incoming['name']))
        return {'ok': True, 'in': incoming['name'], 'in_num': incoming['num'], 'out': out_name,
                'left': self.subs_left[side]}

    def available_bench(self, side):
        return [(i, b) for i, b in enumerate(self.bench[side]) if not b['used']]

    # ---------- خطوة ----------

    def step(self, dt):
        if self.phase != 'play':
            return None
        # اللعب واقف للعلاج: الكورة ماسكة، واللاعبين واقفين، والحكم بيوقف
        # الوقت لحد ما الدكتور يخلص. القيمة دي كانت بتتكتب ومحدش بيقراها،
        # يعني الإعلان كان بيطلع واللعب مكمل عادي.
        if getattr(self, 'injury_pause', 0.0) > 0.0:
            self.clock += dt          # الوقت بيمشي واللعب واقف
            self.injury_pause = max(0.0, self.injury_pause - dt)
            b = self.ball
            b['owner'] = None
            b['vx'] = b['vy'] = b['vz'] = 0.0
            b['z'] = 0.0
            _inj = getattr(self, 'injury_player', None)
            if _inj is not None and getattr(self, 'injury_stretcher', False):
                # برة خط التماس، جنب مكانه، لحد ما الدكتور يخلص
                _side = 1.0 if _inj.y >= 0 else -1.0
                _inj.x = max(-HALF_X + 2, min(HALF_X - 2, _inj.x))
                _inj.y = _side * (HALF_Y + 1.2)
                _inj.vx = _inj.vy = 0.0
            if self.injury_pause <= 0.0:
                # الدكتور خلص: الكورة بترجع لأقرب لاعب للفريق اللي كانت معاه
                side = getattr(self, 'injury_side', 0)
                who = self.nearest_to_ball(side)[0]
                if who is not None:
                    b['owner'] = who
                    b['x'], b['y'] = who.x, who.y
                    self.events.append(('injury_resume', side, round(self.clock, 1),
                                        getattr(self, 'injury_who', ''),
                                        1 if getattr(self, 'injury_stretcher', False) else 0))
                    self._comm('injury_resume', who=getattr(self, 'injury_who', ''), side=side)
                if _inj is not None and getattr(self, 'injury_stretcher', False):
                    # رجع لمركزه في الملعب
                    _inj.x, _inj.y = _inj.home_x, _inj.home_y
                    _inj.vx = _inj.vy = 0.0
                self.injury_player = None
                self.injury_stretcher = False
            return None
        self.clock += dt
        # مدة الحمل: الكورة عند نفس اللاعب من امتى. قبل كده كانت بتتحسب جوه
        # _ai_attack بس، يعني لما انت شايل الكورة (مش الـAI) مكانتش بتزيد
        # خالص، فحركة الزمايل والضغط ماكانوش بيعرفوا إنك ماسكها.
        _own_now = self.ball['owner']
        if _own_now is not None and _own_now is getattr(self, '_hold_prev', None):
            self.hold_time = getattr(self, 'hold_time', 0.0) + dt
        else:
            self.hold_time = 0.0
        self._hold_prev = _own_now
        # تغيّر التلت: المعلق بيحكي مرحلة اللعب، مش بس الأحداث
        _z = self._zone_key()
        if _z != getattr(self, 'last_third', None):
            self.last_third = _z
            if self.clock - getattr(self, 'last_third_at', -99.0) >= 12.0:
                self.last_third_at = self.clock
                _own = self.ball['owner']
                self._comm('third', side=(_own.side if _own is not None else None),
                           zone=_z,
                           team=(self.names[_own.side] if _own is not None else None))
        if self.kick_cool > 0:
            self.kick_cool = max(0.0, self.kick_cool - dt)
        if self.foul_cool > 0:
            self.foul_cool = max(0.0, self.foul_cool - dt)
        for k in self.act_cool:
            if self.act_cool[k] > 0:
                self.act_cool[k] = max(0.0, self.act_cool[k] - dt)
        b = self.ball
        # الاستحواذ: بنعد كل لحظة مين معاه الكورة
        own = b['owner']
        if own is not None:
            self.stats['possession'][own.side] += 1
        if self.score[1] > self.score[0]:
            self.stats['behind'] = True
        # الكورة ماشية لوحدها
        if b['owner'] is None:
            b['x'] += b['vx'] * dt
            b['y'] += b['vy'] * dt
            if b.get('z', 0.0) > 0.0 or b.get('vz', 0.0) > 0.0:
                # طيران: جاذبية ومقاومة هوا، وبيرتد لما يلمس النجيلة
                b['vz'] -= GRAVITY * dt
                b['z'] = b.get('z', 0.0) + b['vz'] * dt
                b['vx'] *= AIR_DRAG
                b['vy'] *= AIR_DRAG
                if b['z'] <= 0.0:
                    b['z'] = 0.0
                    if abs(b['vz']) > 0.9:
                        b['vz'] = -b['vz'] * BOUNCE
                        b['vx'] *= 0.82
                        b['vy'] *= 0.82
                        self.events.append(('bounce', None, round(self.clock, 1),
                                            round(abs(b['vz']), 1)))
                    else:
                        b['vz'] = 0.0
            else:
                # دحرجة على النجيلة: بتفقد سرعتها أسرع من الطيران
                b['z'] = 0.0
                # أرض مبلولة: الكورة بتزحلق أطول، فبتفقد سرعتها أبطأ
                _rf = ROLL_FRICTION + (1.0 - ROLL_FRICTION) * 0.55 * self.wet
                b['vx'] *= _rf
                b['vy'] *= _rf
            if abs(b['vx']) < 0.2 and abs(b['vy']) < 0.2 and b.get('z', 0.0) <= 0.0:
                b['vx'] = b['vy'] = 0.0
            self._keeper_react(dt)
            self._pickup()
        else:
            b['x'], b['y'] = b['owner'].x, b['owner'].y
            self._keeper_claim()
            self._challenge(dt)
        # سرعة اللاعبين الحقيقية، قبل أي قرار
        self._sample_velocities(dt)
        # الذكاء البسيط: الفريقين بيتحركوا، والخصم بيلحق ويمرر ويشوط
        self._ai(0, dt)
        self._ai(1, dt)
        self._one_two_step(dt)
        self._drain(dt)
        # الجول
        # القايم والعارضة: الكورة بترتد من المعدن. قبل كده مكانش فيه قايم في
        # اللعب المفتوح أصلاً — الكورة كانت يا جوه يا برة، فصوت القايم مكانش
        # بيتشغل غير في ركلات الترجيح.
        if abs(b['x']) > HALF_X - 0.2 and b.get('vx', 0.0) * b['x'] > 0:
            _z = b.get('z', 0.0)
            _post = GOAL_HALF <= abs(b['y']) <= GOAL_HALF + 0.14 and _z <= 2.5
            _bar = abs(b['y']) < GOAL_HALF and 2.44 < _z <= 2.6
            if _post or _bar:
                _hit_side = 0 if b['x'] * self.dir > 0 else 1
                b['x'] = (HALF_X - 0.3) * (1.0 if b['x'] > 0 else -1.0)
                _sp = math.hypot(b['vx'], b['vy'])
                b['vx'] = -b['vx'] * 0.62
                b['vy'] = b['vy'] * 0.7
                if _bar:
                    b['vz'] = -abs(b.get('vz', 0.0)) * 0.5
                self.events.append(('woodwork', _hit_side, round(self.clock, 1),
                                    round(b['y'], 1), round(_sp, 1),
                                    'post' if _post else 'bar'))
                return 'woodwork'
        if abs(b['x']) > HALF_X - 0.2 and abs(b['y']) < GOAL_HALF and b.get('z', 0.0) <= 2.44:
            # الكورة عدّت خط مرمى الخصم = جون لك، وخط مرماك = جون عليك
            side = 0 if b['x'] * self.dir > 0 else 1
            self.score[side] += 1
            if self.last_touch is not None and self.last_touch.side == side:
                self.last_touch.stat['goals'] += 1
                self.last_goal_scorer = self.last_touch.name
            self.events.append(('goal', side, round(self.clock, 1)))
            self._kickoff(1 - side)
            return 'goal%d' % side
        # خرجت من الملعب؟ ركنية أو ضربة مرمى أو تماس
        if abs(b['x']) > HALF_X or abs(b['y']) > HALF_Y:
            # الفريق اللي بيحمي الخط ده: x موجب = مرمى الخصم
            defending = 1 if b['x'] * self.dir > 0 else 0
            last = self.last_touch.side if self.last_touch is not None else 0
            if abs(b['x']) > HALF_X:
                # لمسة المدافع = ركنية، لمسة المهاجم = ضربة مرمى
                kind = 'corner' if last == defending else 'goalkick'
                if kind == 'corner':
                    self._comm('corner')
                # كورة طلعت جنب المرمى: الجمهور بيتنهد
                if abs(b['y']) < 12.0 and last != defending:
                    self.events.append(('near_miss', last, round(self.clock, 1),
                                        round(abs(b['y']), 1)))
                    self._comm('miss', who=(self.last_touch.name if self.last_touch else ''),
                               side=last, wide=round(abs(b['y']), 1))
            else:
                kind = 'throwin'
            # المعلق بيحكي التوقف ده كمان، مش الحكم بس
            if kind == 'throwin':
                self._comm('throwin', side=last, zone=self._zone_key(b['x']))
            elif kind == 'goalkick':
                self._comm('goalkick', side=defending)
            self.events.append((kind, last, round(self.clock, 1)))
            self.ball['owner'] = None
            self.ball['vx'] = self.ball['vy'] = 0.0
            b['x'] = max(-HALF_X + 2, min(HALF_X - 2, b['x']))
            b['y'] = max(-HALF_Y + 2, min(HALF_Y - 2, b['y']))
            if kind == 'corner':
                taker_side = 1 - defending
            elif kind == 'goalkick':
                taker_side = defending
            else:
                taker_side = last
            taker = self.nearest_to_ball(taker_side)[0]
            if taker:
                taker.x, taker.y = b['x'], b['y']
                self.ball['owner'] = taker
        if not self.training and self.clock >= self.full_at:
            self.phase = 'end'
            self.events.append(('end', None, round(self.clock, 1)))
            return 'end'
        return None


    def _drain(self, dt):
        """الطاقة بتقل على طول الماتش، وأسرع لو اللاعب بيجري، وبترجع شوية لو واقف.

        المعدل متظبط على طول الماتش نفسه، فماتش عشر دقايق وماتش تسعين دقيقة
        بيخلصوا بنفس الإحساس: اللاعب اللي بيجري طول الوقت بيخلص الماتش تعبان.
        """
        total = max(120.0, float(self.minutes) * 60.0)
        base = 0.30 / total
        per_m = 0.30 / (total * 5.0)
        recover = 0.08 / total
        for side in (0, 1):
            for p in self.players[side]:
                dx = p.x - p._lx
                dy = p.y - p._ly
                moved = math.hypot(dx, dy)
                p._lx, p._ly = p.x, p.y
                stam = p.attr.get('stam', 70)
                hard = 1.0 + max(0.0, (70 - stam)) * 0.006
                if self.phase == 'play':
                    # الجري السريع بيكلف أكتر من ضعف تكلفة المتر العادي:
                    # الشدة العالية بتستهلك أكتر من قد السرعة.
                    _intensity = 2.0 if p.stat.pop('_sprint', 0) else 1.0
                    cost = dt * base * hard + moved * per_m * hard * _intensity
                    if moved < 0.02:
                        cost -= dt * recover
                    if p is self.controlled_player():
                        cost *= 1.1
                    p.energy = max(0.0, min(1.0, p.energy - cost))
                if p.injury > 0:
                    # الإصابة مش بتطيب في ثانيتين: اللاعب بيكمل وهو عرجان،
                    # ولو لسه مش قادر بعد شوية بيطلب الخروج.
                    p.injury = max(0.0, p.injury - 0.00002 * dt * 60)
                    if (p.injury > 0.15 and not p.stat.get('wants_off')
                            and p.stat.get('_inj_since') is not None
                            and self.clock - p.stat['_inj_since'] > 90.0
                            and self.phase == 'play'):
                        p.stat['wants_off'] = True
                        self.events.append(('sub_request', p.side, round(self.clock, 1),
                                            p.name))
                        self._comm('sub_request', who=p.name, side=p.side)

    def energy_report(self, side=0):
        """طاقة الفريق: الأقل طاقة الأول، عشان تعرف مين محتاج يخرج."""
        rows = []
        for p in self.players[side]:
            rows.append({'name': p.name, 'num': p.num, 'role': p.role,
                         'energy': round(p.energy * 100), 'injury': round(p.injury * 100),
                         'goals': p.stat['goals'], 'passes': p.stat['passes'],
                         'passes_ok': p.stat['passes_ok'], 'shots': p.stat['shots'],
                         'tackles': p.stat['tackles'], 'saves': p.stat['saves']})
        rows.sort(key=lambda r: r['energy'])
        return rows

    def _offside_pos(self, side, t):
        """هل اللاعب ده متسلل لحظة التمريرة؟ (متقدم عن آخر مدافع بمسافة واضحة)."""
        goal_x = self.my_goal_x if side == 1 else self.opp_goal_x
        dirx = 1.0 if goal_x > 0 else -1.0
        if t.x * dirx <= 0.0:
            return False          # في نص ملعبه: مفيش تسلل
        if t.x * dirx <= self.ball['x'] * dirx:
            return False          # ورا الكورة: مفيش تسلل
        defs = [o.x * dirx for o in self.players[1 - side] if o.role != 'GK']
        if not defs:
            return False
        last = max(defs)
        return (t.x * dirx) > last + 1.2

    def _offside_check(self, side, t):
        if self._offside_pos(side, t):
            self.offside_watch = (side, t, round(self.clock, 1))
        else:
            self.offside_watch = None

    def _offside_whistle(self, player):
        """الحكم بيصفّر التسلل: كورة للخصم في مكان اللاعب."""
        w = getattr(self, 'offside_watch', None)
        if not w or w[1] is not player:
            return False
        self.offside_watch = None
        self.events.append(('offside', w[0], round(self.clock, 1)))
        self._comm('offside', side=w[0])
        b = self.ball
        b['owner'] = None
        b['vx'] = b['vy'] = 0.0
        b['x'], b['y'] = player.x, player.y
        self.last_touch = None
        return True

    def _sample_velocities(self, dt):
        """سرعة كل لاعب من حركته الحقيقية في الفريم اللي فات.

        بتتقاس كل فريم في الماتش، مش بس في الفريمات اللي الالتحام شغال فيها،
        عشان سرعة الدخول ما تبقاش صفر بعد أي لمسة أو ركلة.
        """
        if dt <= 0.0:
            return
        for sd in (0, 1):
            for p in self.players[sd]:
                px = p.stat.get('_px')
                py = p.stat.get('_py')
                if px is None:
                    p.stat['_vx'] = p.stat['_vy'] = 0.0
                else:
                    p.stat['_vx'] = (p.x - px) / dt
                    p.stat['_vy'] = (p.y - py) / dt
                p.stat['_px'] = p.x
                p.stat['_py'] = p.y

    def _challenge(self, dt):
        """مدافع قريب من صاحب الكورة بيحاول ياخدها: قطع نضيف، أو خطأ."""
        b = self.ball
        own = b['owner']
        if own is None or self.kick_cool > 0.0:
            return
        for q in self.players[1 - own.side]:
            if q.role == 'GK' or getattr(q, 'sent_off', False):
                continue
            d = math.hypot(q.x - own.x, q.y - own.y)
            _qvx = q.stat.get('_vx', 0.0)
            _qvy = q.stat.get('_vy', 0.0)
            _tcx, _tcy = own.x - q.x, own.y - q.y
            _tcl = d or 1.0
            _close = max(0.0, (_qvx * _tcx + _qvy * _tcy) / _tcl)
            # مسافة الوصول: واقف = 1.15 م، جاي بسرعة = اندفاع أطول
            _reach = 1.15 + min(0.9, _close * 0.16)
            if d > _reach:
                continue
            booked = getattr(q, 'booked', False)
            # اللاعب اللي معاه كارت أصفر بيدخل في الالتحام أقل من نص المرات
            if self.rng.random() > (0.45 if booked else 1.1) * dt:
                continue
            q.stat['ch_att'] = q.stat.get('ch_att', 0) + 1
            tack = max(0.0, min(1.4, (q.attr.get('tackle', 60) - 45.0) / 45.0))
            drib = max(0.0, min(1.4, (own.attr.get('pace', 60) - 45.0) / 45.0))
            # سرعة دخول المدافع ناحية صاحب الكورة: دي اللي بتحدد الخطأ والكارت
            _ctx = self._tackle_ctx(q, own)
            _closing = _ctx['closing']
            _behind = _ctx['behind']
            win = max(0.04, min(0.7, 0.28 + 0.18 * tack - 0.14 * drib))
            if _behind:
                win *= 0.6
            # جوّه منطقة جزاء نفسه: أي خطأ هنا بلنتي، فالمدافع مايدخلش غير وهو
            # واثق إنه هياخد الكورة. قبل كده كان بيدخل بنفس الشراسة في المنطقة
            # زي نص الملعب، فكان فيه بلنتي كل ماتش تقريباً.
            _own_goal = self.my_goal_x if q.side == 0 else self.opp_goal_x
            if abs(_own_goal - own.x) <= 16.5 and abs(own.y) <= 20.16 and win < 0.5:
                # جوّه منطقته بيدخل بس وهو واثق، لكن ساعات بيتسرّع ويدخل
                # متأخر — ودي اللي بتعمل البلنتي. قبل كده كان بيمتنع دايماً،
                # فمكانش فيه بلنتي خالص (٠ في الماتش مقابل ٠٫٢٥).
                if self.rng.random() > 0.04:
                    continue
                win = min(win, 0.12)
            roll = self.rng.random()
            if roll < win:
                b['owner'] = q
                b['vx'] = b['vy'] = 0.0
                self.stats['tackles'][q.side] += 1
                q.stat['tackles'] += 1
                self.last_touch = q
                self.pass_from = None
                self.kick_cool = 0.25
                self._comm('tackle', who=q.name, zone=self._zone_key(), voice=q.voice)
                self.events.append(('tackle', q.side, round(self.clock, 1),
                                    round(q.x, 1), round(q.y, 1)))
                return
            # الخطأ بيجي من تدخل متسرع: المدافع اللي داخل بسرعة بيكسر أكتر
            _dv = math.hypot(q.stat.get('_vx', 0.0), q.stat.get('_vy', 0.0))
            # نسبة الخطأ في الالتحام. ٢٪ كانت بتطلع ٨٫٨ خطأ في الماتش
            # مقابل ١٥-٢٧ في الحقيقي، وأغلب الالتحامات الحقيقية بتحصل فيها
            # خبطة على الرجل أو الجسم.
            _foul_p = 0.09 + 0.12 * min(1.0, max(0.0, (_closing - 2.0) / 7.0))
            if _behind:
                _foul_p += 0.05
            if booked:
                _foul_p *= 0.4
            if roll < win + _foul_p:
                if self._foul(q.side, own.x, own.y, q, _ctx) != 'none':
                    self.kick_cool = 0.4
                return
            # احتكاك حقيقي: الدخلة ما خدتش الكورة، فالكورة بتفلت بين الاتنين
            # بدل ما اللاعب يفضل شايلها كأن مفيش حد لمسه
            _contact = 1.0 if d < 0.9 else 0.6
            _loose_p = (0.10 + 0.05 * min(1.0, _closing / 6.0)) * _contact
            if self.rng.random() < _loose_p:
                self._knock_loose(q, own)
                self.kick_cool = 0.25
                return

    def _take_penalty(self, att):
        """بلنتي: مهارة تسديد الراكل ضد مهارة تصدي الحارس. مفيش نتيجة مكتوبة."""
        dfn = 1 - att
        gx = self.opp_goal_x if att == 0 else self.my_goal_x
        _atk = [p for p in self.players[att] if p.role != 'GK' and not getattr(p, 'sent_off', False)]
        if not _atk or not self.players[dfn]:
            return
        taker = max(_atk, key=lambda p: p.attr.get('shoot', 60))
        gk = self.players[dfn][0]
        acc = max(0.0, min(1.2, (taker.attr.get('shoot', 60) - 55.0) / 45.0))
        keep = max(0.0, min(1.2, (gk.attr.get('keep', 60) - 55.0) / 45.0))
        # مكان التصويب من مهارة الراكل، والغلط بيكبر كل ما المهارة تقل
        _sign = 1.0 if self.rng.random() < 0.5 else -1.0
        aim = _sign * GOAL_HALF * (0.45 + 0.45 * acc) + self.rng.gauss(0.0, (1.15 - acc) * 1.5)
        dive = self.rng.uniform(-1.0, 1.0) * GOAL_HALF * 0.95
        reach = 0.7 + 0.7 * keep
        self.ball['owner'] = None
        self.ball['vx'] = self.ball['vy'] = 0.0
        self.ball['x'], self.ball['y'] = gx - self.dir * 11.0, 0.0
        self.events.append(('penalty', att, round(self.clock, 1), taker.name))
        self._comm('penalty', who=taker.name, side=att)
        # بلنتي فريقك انت اللي بتضربه: اللعب بيستنى لحد ما تضربها بنفسك
        if att == 0 and getattr(self, 'penalty_ui', False) and not self.training \
                and self.controlled_player() is not None:
            self.pending_penalty = att
            self.ball['owner'] = None
            self.ball['vx'] = self.ball['vy'] = 0.0
            self.ball['x'], self.ball['y'] = gx - self.dir * 11.0, 0.0
            return
        if abs(aim) > GOAL_HALF:
            self.events.append(('miss', att, round(self.clock, 1), round(abs(aim), 1)))
            self._comm('miss', who=taker.name, side=att, wide=round(abs(aim), 1))
            self._kickoff(dfn)
            return
        if abs(aim - dive) <= reach:
            self.stats['saves'][dfn] += 1
            gk.stat['saves'] = gk.stat.get('saves', 0) + 1
            self.events.append(('save', dfn, round(self.clock, 1)))
            self._comm('save', who=gk.name, side=dfn)
            self.last_touch = gk
            self._kickoff(dfn)
            return
        self.score[att] += 1
        taker.stat['goals'] = taker.stat.get('goals', 0) + 1
        self.last_goal_scorer = taker.name
        self.events.append(('goal', att, round(self.clock, 1)))
        self._kickoff(dfn)

    def resolve_penalty(self, aim, power):
        """الضربة اللي انت ضربتها: اتجاهك وقوتك، ضد مهارة الحارس.

        التصويب الجانبي والقوة الزيادة بيزوّدوا الغلط، والحارس بيغطس على قد مهارته.
        """
        att = getattr(self, 'pending_penalty', None)
        if att is None:
            return None
        self.pending_penalty = None
        dfn = 1 - att
        aim = max(-1.0, min(1.0, float(aim)))
        power = max(0.0, min(1.0, float(power)))
        _atk = [p for p in self.players[att] if p.role != 'GK' and not getattr(p, 'sent_off', False)]
        if not _atk or not self.players[dfn]:
            return None
        taker = max(_atk, key=lambda p: p.attr.get('shoot', 60))
        gk = self.players[dfn][0]
        acc = max(0.0, min(1.2, (taker.attr.get('shoot', 60) - 55.0) / 45.0))
        keep = max(0.0, min(1.2, (gk.attr.get('keep', 60) - 55.0) / 45.0))
        target = aim * GOAL_HALF * 0.95
        # القوة الزيادة والتصويب على القايم بيزوّدوا الغلط، زي الضربة الحقيقية
        err = (1.2 - acc) * 1.3 + max(0.0, power - 0.72) * 3.5 + max(0.0, abs(aim) - 0.85) * 1.5
        aim_y = target + self.rng.gauss(0.0, max(0.05, err))
        dive = self.rng.uniform(-1.0, 1.0) * GOAL_HALF * 0.95
        reach = 0.7 + 0.7 * keep
        if abs(aim_y) > GOAL_HALF:
            self.events.append(('miss', att, round(self.clock, 1), round(abs(aim_y), 1)))
            self._comm('miss', who=taker.name, side=att, wide=round(abs(aim_y), 1))
            self._kickoff(dfn)
            return 'miss'
        if abs(aim_y - dive) <= reach:
            self.stats['saves'][dfn] += 1
            gk.stat['saves'] = gk.stat.get('saves', 0) + 1
            self.events.append(('save', dfn, round(self.clock, 1)))
            self._comm('save', who=gk.name, side=dfn)
            self.last_touch = gk
            self._kickoff(dfn)
            return 'save'
        self.score[att] += 1
        taker.stat['goals'] = taker.stat.get('goals', 0) + 1
        self.last_goal_scorer = taker.name
        self.events.append(('goal', att, round(self.clock, 1)))
        self._kickoff(dfn)
        return 'goal'

    def _keeper_claim(self):
        """الحارس بيطلع على اللي شايل الكورة جوّه منطقة الجزاء وياخدها منه."""
        b = self.ball
        if b['owner'] is None:
            return False
        for side in (0, 1):
            if not self.players[side]:
                continue
            gk = self.players[side][0]
            goal_x = self.my_goal_x if side == 0 else self.opp_goal_x
            if b['owner'].side == side:
                continue
            if abs(goal_x - b['x']) < 6.5 and abs(gk.y - b['y']) < 3.0 and abs(gk.x - b['x']) < 6.0:
                if self.rng.random() < 0.15:
                    b['owner'] = gk
                    b['vx'] = b['vy'] = 0.0
                    self.events.append(('claim', side, round(self.clock, 1)))
                    self._comm('save', who=gk.name, side=side)
                    self.last_touch = gk
                    self.keeper_roll = None
                    return True
        return False

    def _pickup(self):
        """أي لاعب قريب ياخد الكورة — الحارس مش بيمسك أي حاجة سريعة."""
        b = self.ball
        speed = math.hypot(b['vx'], b['vy'])
        # الحارس بيصد التسديدة اللي جاية على مرماه، حتى لو مفيش مدافع أقرب للكورة
        if speed >= 12.0 and b['vx']:
            for side in (0, 1):
                if not self.players[side]:
                    continue
                gk = self.players[side][0]
                goal_x = self.my_goal_x if side == 0 else self.opp_goal_x
                # كورة بقت أقرب للخط من الحارس نفسه: عدّته خلاص، مفيش غطسة
                ball_to_line = abs(goal_x - b['x'])
                gk_to_line = abs(goal_x - gk.x)
                if ball_to_line < 3.0 and ball_to_line < gk_to_line:
                    continue
                if (goal_x - b['x']) * b['vx'] <= 0:
                    continue
                tt = (goal_x - b['x']) / b['vx']
                if not (0.0 < tt < 1.5):
                    continue
                # التصدي بيحصل قدام المرمى، مش من نص الملعب
                if abs(goal_x - b['x']) > 4.5:
                    continue
                cross_y = b['y'] + b['vy'] * tt
                if abs(cross_y) > GOAL_HALF + 1.2:
                    continue
                gap = abs(cross_y - gk.y)
                # نفس معادلة الحارس اللي قرار التسديد بيقيس بيها
                chance = self._keeper_save_chance(side, cross_y, speed)
                # رمية واحدة لكل تسديدة: الكورة بتعدي آخر ٤.٥ متر في كام فريم،
                # والرمية المتكررة كانت بتخلي التصدي شبه مضمون.
                if self.save_shot_id != self.shot_id:
                    self.save_shot_id = self.shot_id
                    self.save_roll = self.rng.random()
                if self.save_roll < max(0.05, min(0.85, chance)):
                    # التصدي بيتحسب لما الكورة كانت داخلة المرمى فعلاً؛ اللمسة
                    # اللي برة القايم مش تصدية، ومابتتحسبش في العدّاد.
                    if abs(cross_y) <= GOAL_HALF + 0.05:
                        self.stats['saves'][side] += 1
                        gk.stat['saves'] += 1
                    # المسافة الجانبية اللي الحارس قطعها: منها بيبان إذا كان ارتمى
                    self.events.append(('save', side, round(self.clock, 1), round(gap, 2)))
                    self._comm('save', who=gk.name, side=side)
                    self.last_touch = gk
                    self.keeper_roll = None
                    # تصدية بعيدة أو تسديدة قوية: الحارس بيبعدها **جوه الملعب** ناحية
                    # برة القائم، مش على خط المرمى — التصدية اللي بتتوجه للخط بتخرج
                    # ركنية كل مرة، والحارس الحقيقي بيبعدها لمساحة يلحقها الدفاع
                    if speed > 20.0 or gap > 1.6:
                        _away = 1.0 if goal_x > 0 else -1.0      # ناحية نص الملعب
                        _side = 1.0 if cross_y >= 0.0 else -1.0
                        # تصدية على القايم: مفيش مساحة جوه الملعب، فالحارس بيبعدها
                        # برة القائم وبتطلع ركنية زي ما بتحصل في الملعب
                        if abs(cross_y) >= GOAL_HALF - 1.2:
                            _tx = goal_x + _away * 0.8
                            _ty = _side * (GOAL_HALF + 1.6)
                        else:
                            # تصدية في مساحة: بعيد عن مرماه وجنب، مش في نص المنطقة
                            _tx = goal_x - _away * self.rng.uniform(7.0, 10.0)
                            _ty = _side * min(HALF_Y - 2.0,
                                              abs(cross_y) + self.rng.uniform(3.0, 6.0))
                        _dx, _dy = _tx - b['x'], _ty - b['y']
                        _dd = math.hypot(_dx, _dy) or 1.0
                        b['owner'] = None
                        b['vx'] = _dx / _dd * self.rng.uniform(11.0, 15.0)
                        b['vy'] = _dy / _dd * self.rng.uniform(11.0, 15.0)
                        b['z'] = 0.4
                        b['vz'] = 1.0
                    else:
                        b['owner'] = gk
                        b['vx'] = b['vy'] = 0.0
                    return
        # الاستقبال: الزميل اللي اتمررتله الكورة بيلاقيها لو قريبة منه،
        # زي الكورة الحقيقية، بدل ما يخسر السباق مع أي خصم قريب
        tgt = getattr(self, 'pass_target', None)
        if tgt is not None and self.pass_from is not None and tgt.side == self.pass_from.side:
            if math.hypot(tgt.x - b['x'], tgt.y - b['y']) < 2.5:
                touch = (tgt.attr.get('pass', 70) - 60) / 100.0
                hold = 0.75 + touch * 0.45 - (1.0 - max(0.0, tgt.energy)) * 0.25
                if self.rng.random() < max(0.3, min(0.96, hold)):
                    b['owner'] = tgt
                    b['vx'] = b['vy'] = 0.0
                    b['z'] = 0.0
                    b['vz'] = 0.0
                    self.keeper_roll = None
                    self.pass_from.stat['passes_ok'] += 1
                    self.pass_ok_events += 1
                    self.pass_from = None
                    self.pass_target = None
                    self.last_touch = tgt
                    if self._offside_whistle(tgt):
                        return
                    return
        # أقرب لاعب من الفريقين هو اللي بياخد الكورة، مش لاعب الناحية 0 الأول.
        # الترتيب الثابت كان بيدي ناحية 0 أولوية في كل كورة سايبة.
        _cands = []
        for _sd in (0, 1):
            _p, _d = self.nearest_to_ball(_sd)
            if _p is not None:
                _cands.append((_d, _sd, _p))
        _cands.sort(key=lambda t: t[0])
        for d, side, p in _cands:
            # مهارة القطع بتوسّع مدى اللاعب: اللي بيقطع كويس بيوصل للكورة قبل غير
            tack = (p.attr.get('tackle', 60) - 60.0) * 0.012
            radius = (1.1 + tack) if speed < 18.0 else (PICK_R_FAST + tack * 0.6)
            # كورة عالية: اللاعب بينط لها براسه من مترين، مش بيستناها تنزل
            # على رجله. المدى ده كان واحد للكورة الأرضية والعالية، فالرأسية
            # مكانتش بتحصل أصلاً (٠٫٢ في الماتش مقابل رأسيات في كل عرضية).
            if b.get('z', 0.0) > 0.8 and p.role != 'GK':
                radius += 1.3
            # كورة في الهوا من تمريرة: الخصم بيعترضها لو بيتحرك ناحية مسارها
            if self.pass_from is not None and p.side != self.pass_from.side:
                radius *= 0.55
                _pvx = (p.x - getattr(p, '_lx', p.x)) * 60.0
                _pvy = (p.y - getattr(p, '_ly', p.y)) * 60.0
                _bl = math.hypot(b['vx'], b['vy']) or 1.0
                _along = (_pvx * b['vx'] + _pvy * b['vy']) / _bl
                if _along < -0.5 and d > 0.45:
                    continue
            if d > radius:
                continue
            if p is self.last_touch and self.kick_cool > 0:
                continue
            if p.role == 'GK' and speed > 10.0:
                keep = (p.attr.get('keep', 60) - 60) / 140.0
                # رمية واحدة لكل كورة سريعة ناحية المرمى
                if self.keeper_roll is not None:
                    continue
                sp_b = speed or 1.0
                gx, gy = p.x - b['x'], p.y - b['y']
                gap = abs(gx * b['vy'] - gy * b['vx']) / sp_b
                # كورة جاية من جنب: المهم المسافة لمكان عبورها المرمى، مش ميل خطها
                if b['vx'] * self.dir < -0.1:
                    tt = (self.my_goal_x - b['x']) / b['vx']
                    if 0.0 < tt < 2.0:
                        cross_y = b['y'] + b['vy'] * tt
                        gap = min(gap, abs(cross_y - p.y) + 0.3)
                chance = max(0.0, 1.0 - gap / 1.6) * (1.0 - min(0.40, (sp_b - 10.0) / 70.0))
                self.keeper_roll = self.rng.random() < max(0.05, min(0.92, chance + keep * 0.3))
                if not self.keeper_roll:
                    continue
                self._comm('save', who=p.name)
                if self.clock < self.chip_t:
                    chance *= 0.30
                if self.rng.random() < chance:
                    b['owner'] = p
                    b['vx'] = b['vy'] = 0.0
                    self.last_touch = p
                    # الكورة دي كانت داخلة المرمى؟ التصدي بيتحسب للكورة اللي
                    # كانت داخلة بس؛ كورة سايبة اتلمت دي استلام مش تصدّي.
                    _gx = self.my_goal_x if p.side == 0 else self.opp_goal_x
                    _on_t = False
                    if b.get('vx'):
                        _tt = (_gx - b['x']) / b['vx']
                        if _tt > 0.0:
                            _cy = b['y'] + b['vy'] * _tt
                            _on_t = abs(_cy) <= GOAL_HALF + 0.05 and b.get('z', 0.0) <= 2.44
                    if _on_t:
                        self.stats['saves'][p.side] += 1
                        p.stat['saves'] += 1
                        self.events.append(('save', p.side, round(self.clock, 1)))
                    else:
                        self.events.append(('claim', p.side, round(self.clock, 1)))
                    break
                continue
            if p.role == 'GK' and speed > 6.0:
                # الحارس مابيمسكش كورة سريعة غير من رمية التصدي فوق
                continue
            # مفيش زهر: اللي يقدر يوصل للكورة السريعة بيلعبها، والمسافة هي الحكم
            # كورة سريعة جاية على مرماه: المدافع بيصدها بجسمه، وممكن تطلع ركنية
            own_goal = self.my_goal_x if p.side == 0 else self.opp_goal_x
            if speed >= 14.0 and (own_goal - b['x']) * b['vx'] > 0 and self.rng.random() < 0.45:
                b['owner'] = None
                b['x'], b['y'] = p.x, p.y
                if self.rng.random() < 0.35:
                    # تصدية الكورة بجسمه لبرة خط المرمى = ركنية. دي أكتر
                    # الركنيات في الكورة الحقيقية، وكانت مش موجودة خالص هنا
                    # (٣٫٦ في الماتش مقابل ٨-١٣): كل تصدية كانت بترجع جوه.
                    _sy = 1.0 if p.y >= 0 else -1.0
                    b['y'] = _sy * (GOAL_HALF + 2.5)
                    b['vx'] = (1.0 if own_goal > 0 else -1.0) * self.rng.uniform(7.0, 12.0)
                    b['vy'] = _sy * self.rng.uniform(2.0, 5.0)
                else:
                    ang = math.atan2(b['vy'], b['vx']) + self.rng.uniform(-1.1, 1.1)
                    spd = speed * self.rng.uniform(0.25, 0.55)
                    b['vx'] = math.cos(ang) * spd
                    b['vy'] = math.sin(ang) * spd
                b['z'] = 0.0
                b['vz'] = 0.0
                self.last_touch = p
                self.events.append(('deflect', p.side, round(self.clock, 1)))
                self.kick_cool = 0.2
                return
            # رأسية: كورة في الهوا جوّه المنطقة بتتضرب بالراس ناحية المرمى
            if b.get('z', 0.0) > 0.8 and p.role != 'GK':
                goal_x = self.opp_goal_x if p.side == 0 else self.my_goal_x
                if abs(goal_x - p.x) < 20.0:
                    # الرأسية تسديدة زي أي تسديدة: بتتصوّب على جنب المرمى،
                    # وبتتحسب في عدّاد التسديدات، والحارس بيقرر عليها بنفس
                    # معادلته. قبل كده كانت بتطلع جول من غير ما تتحسب تسديدة
                    # أصلاً، فالتسديدات كانت أقل من الحقيقي والجول أكتر.
                    hd = math.hypot(goal_x - p.x, p.y)
                    head_sk = max(0.0, min(1.0, (p.attr.get('shoot', 60) - 45.0) / 45.0))
                    _hs = shot_sigma(hd, head_sk, 0.45, 1.0 - max(0.0, p.energy)) * 1.6
                    _aim_sign = 1.0 if self.rng.random() < 0.5 else -1.0
                    gy = (_aim_sign * GOAL_HALF * (0.62 + 0.33 * self.rng.random())
                          + self.rng.gauss(0.0, _hs))
                    dx = goal_x - p.x
                    dy = gy - p.y
                    d = math.hypot(dx, dy) or 1
                    b['owner'] = None
                    b['x'], b['y'] = p.x, p.y
                    b['vx'] = dx / d * 14.0
                    b['vy'] = dy / d * 14.0
                    b['z'] = 0.4
                    b['vz'] = 0.0
                    self.stats['shots'][p.side] += 1
                    self.shot_id += 1
                    self.events.append(('header', p.side, round(self.clock, 1), p.name))
                    self._comm('header', who=p.name, side=p.side, zone='att')
                    self.last_touch = p
                    self.kick_cool = 0.3
                    return
            # لمسة أولى: كورة سريعة ممكن تتلمس تقيل وتنط قدامه
            # الكورة الأسرع أصعب في التحكم، مش أسهل: كان الحد بيرجّع العكس
            touch = (p.attr.get('pass', 70) - 60) / 100.0
            heavy = 0.12 - touch + min(0.30, max(0.0, speed - 6.0) / 30.0)
            # اللاعب التعبان بيسيطر على الكورة أقل
            heavy += (1.0 - max(0.0, min(1.0, p.energy))) * 0.25
            if speed > 8.0 and self.rng.random() < max(0.03, heavy):
                # اللمسة التقيلة بتمشي في اتجاه الكورة الأصلية مع انحراف،
                # مش في اتجاه عشوائي خالص: كورة بتفلت قدامه أو على خط التماس
                base_ang = math.atan2(b['vy'], b['vx'])
                ang = base_ang + self.rng.uniform(-0.9, 0.9)
                b['owner'] = None
                b['vx'] = math.cos(ang) * (3.0 + speed * 0.12)
                b['vy'] = math.sin(ang) * (3.0 + speed * 0.12)
                b['x'], b['y'] = p.x, p.y
                self.last_touch = p
                self.events.append(('touch_heavy', p.side, round(self.clock, 1),
                                    round(speed, 1)))
                return
            # تدخل: مبارزة — القرب لوحده مش بياخد الكورة، والخطأ بيتحسب مع كل احتكاك
            prev = b['owner']
            if prev is not None and prev.side != p.side and speed < 18.0:
                tack_sk = max(0.0, min(1.4, (p.attr.get('tackle', 60) - 45.0) / 45.0))
                drib_sk = max(0.0, min(1.4, (prev.attr.get('pace', 60) - 45.0) / 45.0))
                foul_chance = max(0.02, 0.14 - 0.06 * tack_sk + 0.04 * drib_sk)
                if self.rng.random() < foul_chance:
                    if self._foul(p.side, prev.x, prev.y, p,
                                  self._tackle_ctx(p, prev)) != 'none':
                        return
                lock = getattr(self, '_duel_lock', None)
                if lock is None:
                    lock = self._duel_lock = {}
                if self.clock < lock.get(id(p), 0.0):
                    continue
                # الضغط بيزيد مع الوقت اللي شايل فيه الكورة قدام مدافعين
                pressure = min(1.5, max(0.0, getattr(self, 'hold_time', 0.0)))
                win = max(0.20, min(0.80, 0.42 + 0.20 * (tack_sk - drib_sk) + 0.20 * pressure))
                if self.rng.random() > win:
                    lock[id(p)] = self.clock + 0.35
                    continue
                self._comm('tackle', who=p.name, zone=self._zone_key())
                self.events.append(('tackle', p.side, round(self.clock, 1),
                                    round(p.x, 1), round(p.y, 1)))
            b['owner'] = p
            b['vx'] = b['vy'] = 0.0
            b['z'] = 0.0
            b['vz'] = 0.0
            self.keeper_roll = None
            if self.pass_from is not None and p is not self.pass_from and p.side == self.pass_from.side:
                self.pass_from.stat['passes_ok'] += 1
                self.pass_ok_events += 1
            self.pass_from = None
            # التمريرة خلصت: مفيش مستقبل مقصود بعد كده، عشان زميل قديم
            # مايفضلش يجري ورا كورة مش ليه
            self.pass_target = None
            self.last_touch = p
            if self._offside_whistle(p):
                break
            break

    def mood(self, side):
        """حالة الفريق حسب النتيجة: اللي خسران بيهجم أكتر، واللي كسبان بيدافع."""
        diff = self.score[side] - self.score[1 - side]
        left = max(0.0, self.minutes * 60.0 - self.clock)
        late = 1.0 if left < self.minutes * 60.0 * 0.25 else 0.0
        # line: الفريق بيقدّم أو يأخّر خطه بالمتر حسب النتيجة والوقت.
        # اللي خسران بيدفع خطه لقدام عشان يلحق، واللي كسبان بينزّل خطه.
        if diff <= -1:
            return {'attack': 1.30 + 0.20 * late, 'push': 1.12, 'shoot': 1.35,
                    'line': 9.0 + 5.0 * late}
        if diff >= 2:
            return {'attack': 0.80, 'push': 0.92, 'shoot': 0.75, 'line': -7.0}
        if diff == 1:
            return {'attack': 1.05, 'push': 1.02, 'shoot': 1.0, 'line': 3.0}
        return {'attack': 1.0, 'push': 1.0, 'shoot': 1.0, 'line': 0.0}

    def _keeper_save_chance(self, dfn_side, cross_y, speed):
        """احتمال إن حارس الفريق المدافع يوصل لكورة هتعدّي خط المرمى عند cross_y.

        المسافة بين الحارس ومكان العبور هي الحاكم، ومعاها مهارته وسرعة الكورة.
        قرار التسديد بيتحسب بنفس المعادلة، فاللاعب مابيقررش على حاجة غير اللي
        بتتنفذ فعلاً.
        """
        if not self.players[dfn_side]:
            return 0.0
        gk = self.players[dfn_side][0]
        gap = abs(cross_y - gk.y)
        keep = (gk.attr.get('keep', 60) - 60) / 140.0
        chance = 0.84 - 0.11 * max(0.0, gap - 1.2)
        chance -= min(0.30, max(0.0, (speed - 18.0) / 90.0))
        chance += keep * 0.18
        return max(0.05, min(0.93, chance))

    def _shot_chance(self, p, side, goal_x, goal_dist):
        """احتمال الجون من تسديدة من مكان اللاعب ده، بالتصويب والخطأ الحقيقيين."""
        sk = max(0.0, min(1.0, (p.attr.get('shoot', 60) - 45.0) / 45.0))
        sg = shot_sigma(goal_dist, sk, 0.5, 1.0 - max(0.0, p.energy))
        aim = GOAL_HALF * 0.80
        margin = GOAL_HALF - aim + 0.10
        p_on = math.erf(margin / (sg * math.sqrt(2.0)))
        cross_y = aim * (1.0 if p.y >= 0 else -1.0)
        p_save = self._keeper_save_chance(1 - side, cross_y, 28.0)
        lane = 1.0
        for o in self.players[1 - side]:
            if o.role == 'GK':
                continue
            _vx, _vy = goal_x - p.x, cross_y - p.y
            _ln = math.hypot(_vx, _vy) or 1.0
            _ox, _oy = o.x - p.x, o.y - p.y
            _t = (_ox * _vx + _oy * _vy) / _ln
            if 0.0 < _t < _ln - 1.0 and abs(_ox * _vy - _oy * _vx) / _ln < 1.1:
                lane = min(lane, 0.55)
        return p_on * (1.0 - p_save) * lane

    def _ai_attack(self, side, p, dt, fx):
        """هجوم الفريق بالكورة: جري ناحية المرمى، تمرير لقدام، وتسديد لما يقرّب."""
        b = self.ball
        goal_x = self.my_goal_x if side == 1 else self.opp_goal_x
        if p.role == 'GK':
            # الحارس مش بيسوق الكورة زي أي لاعب: بيمسكها وبطلّعها بسرعة على أول
            # زميل عنده مساحة، ودي اللي بتعمل الهجمة المرتدة.
            self._keeper_distribute(side, p, goal_x)
            return
        # المدافع اللي عليه ضغط وهو قريب من مرماه بيشيح الكورة بعيد ناحية الجنب،
        # زي ما بيحصل في أي ماتش. قبل كده ماكانش فيه تشييح خالص، والكورة
        # ماكانتش بتعدّي خط التماس غير نادراً: ٢–٥ رميات في الماتش مقابل
        # ٣٥٫١ في الدوري الإنجليزي (statof.com).
        _own_goal = self.my_goal_x if side == 0 else self.opp_goal_x
        _deep = abs(_own_goal - p.x) < 32.0
        if _deep:
            _press_c = min((math.hypot(o.x - p.x, o.y - p.y)
                            for o in self.players[1 - side] if o.role != 'GK'), default=99.0)
            if _press_c < 5.0 and self.kick_cool <= 0 and self.rng.random() < 0.55 * dt:
                # اتجاه التشييح: لقدام وعلى طول الخط ناحية أقرب جنب. الزاوية
                # العالية كانت بترمي الكورة برة خط التماس كل مرة (١٦٠ تشييح
                # في الماتش و٩٩ رمية تماس مقابل ٣٥٫١ في الحقيقي).
                _fwd = 1.0 if goal_x > p.x else -1.0
                _side = 1.0 if p.y >= 0 else -1.0
                _ang = self.rng.uniform(0.12, 0.42) * _side
                _spd = self.rng.uniform(14.0, 20.0)
                b['owner'] = None
                b['x'], b['y'] = p.x, p.y
                b['vx'] = math.cos(_ang) * _spd * _fwd
                b['vy'] = math.sin(_ang) * _spd
                b['z'] = 0.0
                b['vz'] = 1.2
                self.last_touch = p
                self.kick_cool = 0.35
                self.events.append(('clear', side, round(self.clock, 1)))
                return
        # مدة الحمل بقت بتتحسب في step لكل اللاعبين (اللاعب والـAI)
        dxg = goal_x - p.x
        dyg = -p.y * 0.35
        if WIDE_HOLD and abs(p.y) > 10.0 and abs(goal_x - p.x) < 40.0:
            dyg = -p.y * 0.05
        dg = math.hypot(dxg, dyg) or 1
        # سرعة الجري بالكورة من مهارات اللاعب نفسه: السريع بيعدّي، البطيء بيتلحق
        mood = self.mood(side)
        run_spd = self.player_speed(p) * (fx['dribble'] / 4.4) * 0.92 * mood['attack']
        p.x += dxg / dg * run_spd * dt
        p.y += dyg / dg * run_spd * dt
        goal_dist = abs(goal_x - p.x)
        # عرضية من الجنب: كورة عالية جوّه المنطقة، واللي يوصلها بيلعبها بالراس
        if abs(p.y) > 14.0 and goal_dist < 32.0 and self.rng.random() < 1.1 * dt:
            self._comm('cross', who=p.name, side=side, zone='att')
            # العرضية بتروح لزميل بعينه جوّه المنطقة، مش لنقطة عشوائية: قبل
            # كده الكورة كانت بتنزل في مكان مفيش فيه حد (قياس: ١٠-١٤ متر بعيد
            # عن أقرب مهاجم).
            _inbox = [q for q in self.players[side]
                      if q is not p and q.role != 'GK' and not getattr(q, 'sent_off', False)]
            if _inbox:
                _tgt = max(_inbox, key=lambda q: -abs(q.x - goal_x) - abs(q.y) * 0.4)
                tx = _tgt.x
                ty = _tgt.y
            else:
                ty = self.rng.uniform(-7.0, 7.0)
                tx = goal_x - 7.0 * (1.0 if goal_x > p.x else -1.0)
            dxc, dyc = tx - p.x, ty - p.y
            dc = math.hypot(dxc, dyc) or 1
            b['owner'] = None
            b['z'] = 0.6
            b['vz'] = 7.5
            # نفس منطق عرضية اللاعب: السرعة على قد المسافة ووقت الطيران.
            # السرعة الثابتة 15 كانت بتخلي الكورة تنزل ١٠ متر بعيد عن أي مهاجم.
            _cflight = 2.0 * b['vz'] / GRAVITY
            _cspeed = dc / max(0.4, _cflight)
            b['vx'] = dxc / dc * _cspeed
            b['vy'] = dyc / dc * _cspeed
            self.events.append(('cross', side, round(self.clock, 1)))
            self.last_touch = p
            self.kick_cool = 0.3
            return
        self.shot_cool = max(0.0, getattr(self, 'shot_cool', 0.0) - dt)
        # قرار التمرير من الحالة: تحت ضغط، أو فيه زميل في وضع أحسن بكتير
        _press = min((math.hypot(o.x - p.x, o.y - p.y)
                      for o in self.players[1 - side] if o.role != 'GK'), default=99.0)
        _mates = [q for q in self.players[side]
                  if q is not p and q.role != 'GK' and not getattr(q, 'sent_off', False)]
        if _mates:
            _best = max(_mates, key=lambda q: min(
                (math.hypot(o.x - q.x, o.y - q.y)
                 for o in self.players[1 - side] if o.role != 'GK'), default=99.0))
            _best_space = min((math.hypot(o.x - _best.x, o.y - _best.y)
                               for o in self.players[1 - side] if o.role != 'GK'), default=99.0)
        else:
            _best, _best_space = None, 0.0
        # قرار التمرير بتقييم الخيارات: قدّام، مساحة، وممر مفتوح
        _fwd = 1.0 if goal_x > p.x else -1.0
        _opps = [o for o in self.players[1 - side] if o.role != 'GK']

        def _lane_clear(q):
            # أقرب خصم لخط التمريرة p -> q
            vx_, vy_ = q.x - p.x, q.y - p.y
            ln = math.hypot(vx_, vy_) or 1.0
            best = 99.0
            for o in _opps:
                ox, oy = o.x - p.x, o.y - p.y
                t_ = max(0.0, min(ln, (ox * vx_ + oy * vy_) / ln))
                best = min(best, math.hypot(ox - vx_ / ln * t_, oy - vy_ / ln * t_))
            return best

        _best, _best_score = None, -99.0
        for q in _mates:
            prog = (q.x - p.x) * _fwd
            space = min((math.hypot(o.x - q.x, o.y - q.y) for o in _opps), default=9.0)
            lane = _lane_clear(q)
            dist = math.hypot(q.x - p.x, q.y - p.y)
            sc = (0.45 * max(-10.0, min(25.0, prog)) + 0.9 * min(space, 8.0)
                  + 1.6 * min(lane, 6.0) - 0.12 * dist)
            if sc > _best_score:
                _best, _best_score = q, sc
        want_pass = False
        if _best is not None and goal_dist > 16.0:
            if _press < 2.5:
                # تحت ضغط: بيمرر لو فيه خيار معقول وممره مش مسدود بخصم
                want_pass = (self.hold_time > 0.35 and _best_score > 12.0
                             and _lane_clear(_best) > 1.6)
            else:
                # مش تحت ضغط: بيمرر لو فيه خيار قدّام وممره مفتوح
                want_pass = (self.hold_time > 0.7 and _best_score > 20.0)
        # قرار التسديد: تقدير احتمال الجون من التسديدة دي (المسافة، خطأ التصويب،
        # الحارس ومكانه، والمدافع في الممر) ومقارنته بقيمة أحسن تمريرة متاحة.
        # القرار بيتاخد مرة واحدة مع كل استلام، زي ما اللاعب بيقرر وهو بيستلم،
        # مش كل فريم: قبل كده كان رمية ثابتة ٦٠٪ جوّه المنطقة وخطر ٣ في الثانية
        # من ٩ متر، يعني مفيش أي تقدير للفرصة أصلاً.
        if getattr(self, '_shot_who', None) is not p:
            self._shot_who = p
            self._shot_fired = False
            _shot_p = self._shot_chance(p, side, goal_x, goal_dist) * mood['shoot']
            if _mates:
                _pass_p = min(0.9, max(0.0, _best_score - 6.0) / 42.0) * 0.30
            else:
                _pass_p = 0.0
            self._shot_ok = (_shot_p >= AI_SHOOT_MIN and _shot_p >= _pass_p
                             and goal_dist < AI_SHOOT_RANGE)
        _shoot_now = bool(getattr(self, '_shot_ok', False)) and not getattr(self, '_shot_fired', False)
        if self.shot_cool <= 0.0 and _shoot_now and self.hold_time >= 0.25:
            self._comm('shot', who=p.name, side=side, zone='att', voice=p.voice)
            # نفس معادلة اللاعب: تصويب على جنب المرمى، وخطأ بالأمتار بيكبر مع
            # المسافة، فالتسديدة من بعيد ممكن تطلع بره المرمى فعلاً
            _sigma = shot_sigma(goal_dist, min(1.0, max(0.0, min(1.4, (p.attr.get('shoot', 60) - 45.0) / 45.0))), 0.5,
                                1.0 - max(0.0, p.energy))
            aim_sign = 1.0 if self.rng.random() < 0.5 else -1.0
            aim = GOAL_HALF * (0.62 + 0.33 * self.rng.random())
            gy = aim_sign * aim + self.rng.gauss(0.0, _sigma)
            dx = goal_x - p.x
            dy = gy - p.y
            d = math.hypot(dx, dy) or 1
            b['owner'] = None
            b['vx'] = dx / d * 28.0
            b['vy'] = dy / d * 28.0
            self._shot_fired = True
            self.stats['shots'][side] += 1
            self.shot_id += 1
            self.shot_cool = 0.35
            self.last_touch = p
            self.kick_cool = 0.35
        elif want_pass:
            if self.rng.random() < (0.25 if side == 0 else 0.12):
                # النداء من زميل بينادي على الكورة، مش من اللي شايلها: أغلب
                # النداءات من المهاجمين والوسط، وكل واحد بصوته
                _caller = p
                _mates_call = [q for q in self.players[side]
                               if q is not p and q.role != 'GK' and not getattr(q, 'sent_off', False)]
                if _mates_call:
                    # اختيار ثابت على الساعة بدل رمية زهر: الصوت مش لازم
                    # يغيّر مسار العشوائية في المحاكاة كلها
                    _caller = _mates_call[int(self.clock * 10) % len(_mates_call)]
                self.events.append(('call', side, round(self.clock, 1),
                                    round(_caller.y, 1), _caller.voice))
            mates = [q for q in self.players[side] if q is not p and q.role != 'GK']
            pick = [mates[self.rng.randrange(len(mates))] for _ in range(4)] if mates else []
            opps = self.players[1 - side]
            def _space(q):
                # اللاعب الحر: أبعد مسافة عن أقرب خصم، وبعيد عن الكورة شوية،
                # ومش لازق في خط التماس (التمريرة هناك بتخرج من الملعب)
                near = min((math.hypot(o.x - q.x, o.y - q.y) for o in opps), default=9.0)
                prog = (q.x - p.x) * (1.0 if goal_x > p.x else -1.0)
                edge = max(0.0, abs(q.y) - (HALF_Y - 6.0)) * 1.5
                return near + 0.12 * max(-6.0, min(12.0, prog)) - edge
            t = max(pick, key=_space) if pick else p
            d = math.hypot(t.x - p.x, t.y - p.y) or 1
            self._comm('pass', who=p.name, to=t.name, side=side,
                       long=(d > 25.0), zone=self._zone_key(p.x))
            self._offside_check(side, t)
            b['owner'] = None
            # كرة بينية: التمريرة بتتسبق الزميل الجاي من ورا، مش على رجله
            through = False
            real_t = t
            if self.rng.random() < 0.18:
                lead = (6.0 + 6.0 * self.rng.random()) * (1.0 if goal_x > t.x else -1.0)
                t = type('_Ahead', (), {'x': t.x + lead, 'y': t.y * 0.7,
                                        'name': getattr(t, 'name', ''), 'role': 'ATT',
                                        'side': side})()
                through = True
            # كورة بينية للمهاجم اللي عامل رِكض ورا الخط: لو اتعملت متأخر، الحكم بيصفّر
            _beyond = [q for q in self.players[side]
                       if q is not p and q.role != 'GK' and not getattr(q, 'sent_off', False)
                       and self._is_offside(p, q)]
            if _beyond and self.rng.random() < 0.45:
                _r = max(_beyond, key=lambda q: abs(q.x - p.x))
                t = _r
                real_t = _r
                through = False
            _chk = real_t if through else t
            if RULES.get('offside', True) and self._is_offside(p, _chk):
                self._award_offside(side, _chk.x, _chk.y)
                return
            # سرعة التمريرة على قد المسافة، ودقتها من مهارة التمرير
            pspeed = max(6.5, min(18.0, 5.5 + d * 0.45))
            pass_skill = max(0.0, min(1.3, (p.attr.get('pass', 60) - 45.0) / 45.0))
            miss = (1.25 - 0.95 * pass_skill) * (0.6 + d / 40.0)
            # التمريرة بتتحط قدام الزميل وهو بيتحرك، مش في المكان اللي كان فيه
            # وقت التمرير. من غير كده الكورة بتوصل وهو بعد عنها أمتار.
            tvx = (t.x - getattr(t, '_lx', t.x)) * 60.0
            tvy = (t.y - getattr(t, '_ly', t.y)) * 60.0
            lead_t = min(0.9, d / max(6.0, pspeed))
            tx = t.x + tvx * lead_t
            ty = t.y + tvy * lead_t

            ang = math.atan2(ty - p.y, tx - p.x) + self.rng.uniform(-miss, miss) * 0.06
            b['vx'] = math.cos(ang) * pspeed
            b['vy'] = math.sin(ang) * pspeed
            self.stats['passes'][side] += 1
            p.stat['passes'] += 1
            self.pass_from = p
            # الكرة البينية بتتلعب لزميل حقيقي بيجري وراها، مش لنقطة في الهوا
            self.pass_target = real_t if through else t
            self.pass_at = self.clock
            self.last_touch = p
            self.kick_cool = 0.35

    def _keeper_distribute(self, side, gk, goal_x):
        """الحارس بطلّع الكورة بسرعة: أوسع زميل لقدام، وإلا يشتها بعيد.

        الاختيار من المساحة اللي حوالين الزميل والتقدم بتاعه، مش رقم ثابت:
        كل ما الزميل أبعد عن أقرب خصم وأقرب لمرمى الخصم، هو الأولى.
        """
        b = self.ball
        # الحارس بيمسك الكورة الأول لحظة قبل ما يطلّعها: مش رمية في نفس فريم
        # التصدي، عشان اللي بيسمع يفرّق بين الصوتين.
        _h = getattr(self, '_gk_hold', None)
        if _h is None or _h[0] is not gk:
            self._gk_hold = (gk, self.clock)
            return
        if self.clock - _h[1] < 0.4:
            return
        atk = 1.0 if goal_x > gk.x else -1.0
        mates = [q for q in self.players[side]
                 if q is not gk and q.role != 'GK' and not getattr(q, 'sent_off', False)]
        # الرمية بتروح لزميل في مدى الرمي (٣٥ متر أقصى للرمية الطويلة) —
        # قبل كده كان بيختار أبعد زميل حتى لو على ٧٣ متر، ودي مش رمية، دي
        # كورة طويلة بتضيع.
        best, best_score = None, -1e9
        for q in mates:
            dq = math.hypot(q.x - gk.x, q.y - gk.y)
            if dq > 35.0:
                continue
            prog = (q.x - gk.x) * atk
            if prog < 5.0:
                continue          # الرمية لقدام بس، مش لف teammate واقف ورا
            space = min((math.hypot(o.x - q.x, o.y - q.y)
                         for o in self.players[1 - side] if o.role != 'GK'), default=99.0)
            score = space + 0.6 * prog
            if score > best_score:
                best_score, best = score, q
        if best is None:
            return
        dx, dy = best.x - gk.x, best.y - gk.y
        d = math.hypot(dx, dy) or 1.0
        _air = d > 18.0
        b['owner'] = None
        b['x'], b['y'] = gk.x, gk.y
        b['z'] = 0.5 if _air else 0.2
        b['vz'] = 3.2 if _air else 0.0
        # الرمية على قد المسافة: القريبة أرضية هادية، والبعيدة أسرع وبقوس
        spd = min(26.0, 9.0 + 0.55 * d)
        b['vx'] = dx / d * spd
        b['vy'] = dy / d * spd
        self.events.append(('keeper_throw', side, round(self.clock, 1),
                            round(d, 1), best.name))
        self._comm('keeper_throw', who=gk.name, side=side, to=best.name)
        self.last_touch = gk
        self.kick_cool = 0.4

    def _ai(self, side, dt):
        b = self.ball
        if self.training and side == 1:
            # المدافعين في التدريب واقفين في مكانهم: التدريب على الحركة والتمرير مش على الهجوم
            return
        fx = LEVEL_FX.get(self.level, LEVEL_FX['normal'])
        me = self.controlled_player() if side == 0 else None
        # المستقبل بيتحرك ناحية الكورة الجاية له، زي أي لاعب حقيقي
        if b['owner'] is None and getattr(self, 'pass_target', None) is not None:
            t = self.pass_target
            if t.side == side and t is not me and not getattr(t, 'sent_off', False):
                dd = math.hypot(b['x'] - t.x, b['y'] - t.y)
                if dd > 0.6:
                    st = min(dd, self.player_speed(t, sprint=True) * dt)
                    t.x += (b['x'] - t.x) / dd * st
                    t.y += (b['y'] - t.y) / dd * st
        # صاحب الكورة
        if b['owner'] is not None and b['owner'].side == side:
            p = b['owner']
            if side in (0, 1):
                # زمايلك بيتحركوا لوحدهم: اللي قريب بيدعم، والباقي بيرجع لمركزه
                fwd = 1.0 if (self.my_goal_x if side == 1 else self.opp_goal_x) > 0 else -1.0
                _own_goal = self.my_goal_x if side == 0 else self.opp_goal_x
                # مهاجم بيجرى ورا آخر مدافع: الرِكض اللي بيخلق الكورة البينية والتسلل.
                # بيبدأ يجري لما صاحب الكورة يعدّي نص الملعب، مش واقف متسلل طول الوقت.
                # أقرب اتنين لصاحب الكورة هما اللي بيدعموا قدام وعلى الجنب؛
                # الباقي بيفضل في مراكزه عشان الفريق مايتفلشش ويفضل متماسك.
                _near_two = []
                if len(self.players[side]) > 1:
                    _sorted_mates = sorted(
                        (q for q in self.players[side]
                         if q is not p and q.role != 'GK' and not getattr(q, 'sent_off', False)),
                        key=lambda q: math.hypot(q.x - p.x, q.y - p.y))
                    _near_two = _sorted_mates[:2]
                _runner = None
                _line_x = None
                if (p.x - _own_goal) * fwd > PITCH_X * 0.08:
                    _cands = [q for q in self.players[side]
                              if q is not p and q is not me and q.role != 'GK'
                              and not getattr(q, 'sent_off', False)]
                    _defs = [(d.x - _own_goal) * fwd for d in self.players[1 - side]
                             if d.role != 'GK' and not getattr(d, 'sent_off', False)]
                    if _cands and _defs:
                        _runner = max(_cands, key=lambda q: (q.x - _own_goal) * fwd)
                        # التوقيت مش مظبوط كل مرة: الرِكض ورا الخط بيطلع ساعات
                        # متأخر وساعات متقدم. كان دايماً ٠٫٤ متر جوه الخط،
                        # فمكانش فيه تسلل أصلاً (٠ في الماتش مقابل ٤-٨).
                        _line_x = _own_goal + fwd * (max(_defs) + self.rng.uniform(-1.2, 1.45))
                for q in self.players[side]:
                    if q is me or getattr(q, 'sent_off', False):
                        continue
                    if q.role == 'GK':
                        # الحارس بيفضل في مرماه، مش بيطلع مع الهجمة
                        q.x += (q.home_x - q.x) * 0.6 * dt
                        q.y += (q.home_y - q.y) * 0.6 * dt
                        continue
                    # الزمايل بتطلع قدام عشان يبقى فيه حد تتمرر له
                    _md = self.mood(side)
                    tx = q.home_x + fwd * (9.0 * _md['push'] + _md.get('line', 0.0))
                    ty = q.home_y
                    if q in _near_two:
                        # دعم حقيقي: واحد قدام الكورة وواحد على الجنب،
                        # بدل ما الزمايل كلهم يزاحموا على نفس المكان
                        # طول ما انت شايل الكورة وواقف، الاتنين بيبدلوا:
                        # واحد يوسّع بعيد والتاني يقرب يطلبها قصير، وكل شوية
                        # العكس — عشان يفضلوا بيتحركوا ويقدموا خيارات مختلفة
                        # بدل ما يقفوا في نقطة واحدة (كانوا بيتحركوا 0.6 م/ث).
                        _cycle = 2.5
                        _swap = int((getattr(self, 'hold_time', 0.0)) / _cycle) % 2
                        _lat = (9.0 if (q.i % 2) else -9.0) * (1 if _swap == 0 else -1)
                        _fwd = 9.0 if _swap == 0 else 4.5
                        tx = p.x + fwd * _fwd
                        ty = p.y + _lat
                    # طلب الكورة في مساحة: الزميل بيبعد عن اللي بيراقبه عشان
                    # يبقى فيه خيار تمرير حقيقي، مش واقف ورا ظهر المدافع
                    if self.players[1 - side]:
                        _no = min(self.players[1 - side],
                                  key=lambda o: math.hypot(o.x - q.x, o.y - q.y))
                        _nd = math.hypot(_no.x - q.x, _no.y - q.y)
                        if 0.1 < _nd < 6.0:
                            _push = (6.0 - _nd) * 1.2
                            tx -= (_no.x - q.x) / _nd * _push
                            ty -= (_no.y - q.y) / _nd * _push
                    if q is _runner and _line_x is not None:
                        # بيسرّع ورا الخط، والكورة لو جتله متأخرة يبقى متسلل
                        tx = _line_x
                        _sp = self.player_speed(q, sprint=True)
                        _dx = tx - q.x
                        q.x += math.copysign(min(abs(_dx), _sp * dt), _dx)
                        _ty = max(-GOAL_HALF * 2.0, min(GOAL_HALF * 2.0, -q.y * 0.4))
                        q.y += _ty * 0.6 * dt
                        continue
                    q.x += (tx - q.x) * 0.5 * dt
                    q.y += (ty - q.y) * 0.5 * dt
                # الزميل اللي شايل الكورة بيلعب هو كمان: بيمرر ويسدد، مش بيمشي ورا الكورة
                if p is not me:
                    self._ai_attack(side, p, dt, fx)
                return
            if side in (0, 1):
                self._ai_attack(side, p, dt, fx)
            return
            return
        # دفاع الفريق كوحدة: لما الخصم شايل الكورة، اللاعيبة بتقفل المساحة
        # بين الكورة ومرماك، وأقرب اتنين بيضغطوا صاحب الكورة.
        # مفيش بلوك منفصل: الفريقين بيدافعوا بنفس الطريقة (أقرب واحد بيضغط)
        # من غير كورة: أقرب واحد يلحق (اللاعب اللي بتتحكم فيه مش بيتحرك لوحده)
        chaser, d = self.nearest_to_ball(side)
        # لو أقرب واحد للكورة هو اللاعب اللي المستخدم بيتحكم فيه، الذكاء
        # الاصطناعي مايقدرش يعتمد عليه: قبل كده كان بيخرج من الدالة كلها
        # (chaser is me → return) والباقي واقف، فالخصم كان بيلعب لوحده —
        # قياس: استحواذ فريقي 6% مقابل 88% للخصم. دلوقتي أقرب زميل تاني بيضغط.
        if me is not None and chaser is me:
            best = None
            for q in self.players[side]:
                if q is me or q.role == 'GK' or getattr(q, 'sent_off', False):
                    continue
                dd = math.hypot(q.x - b['x'], q.y - b['y'])
                if best is None or dd < best[0]:
                    best = (dd, q)
            if best is not None:
                chaser, d = best[1], best[0]
        # اللي بدأ يلحق بيفضل يلحق: من غير كده أقرب واحد بيتغيّر كل فريم
        keep = self.ai_chaser.get(side)
        if keep is not None and keep < len(self.players[side]) and chaser is not None:
            kp = self.players[side][keep]
            if kp is not me:
                kd = math.hypot(kp.x - b['x'], kp.y - b['y'])
                if kd < d + 1.5:
                    chaser, d = kp, kd
        if chaser is not None and chaser is not me:
            self.ai_chaser[side] = chaser.i
        if not chaser or chaser is me:
            return
        # بنلحق النقطة اللي الكورة هتكون فيها، مش مكانها الحالي
        spd_ball = math.hypot(b['vx'], b['vy'])
        if b['owner'] is None and spd_ball > 2.0:
            d0 = math.hypot(b['x'] - chaser.x, b['y'] - chaser.y)
            lead = min(AI_LEAD, d0 / max(2.0, spd_ball))
            tx, ty = b['x'] + b['vx'] * lead, b['y'] + b['vy'] * lead
        else:
            tx, ty = b['x'], b['y']
        dx, dy = tx - chaser.x, ty - chaser.y
        dist = math.hypot(dx, dy) or 1
        # سرعة اللحاق من سرعة اللاعب نفسه، للفريقين. قبل كده ناحية 1 كانت بتاخد
        # رقم ثابت من إعداد الصعوبة، فمهارة الجري بتاعتها مكانتش بتتحسب أصلاً.
        sp = self.player_speed(chaser)
        # الإغلاق بقى له تعجيل حقيقي ووزن: التقيل بياخد وقت أطول يطلع سرعته،
        # ولما يقرب بيهدي عشان مايعديش الكورة.
        vel = self.ai_vel.get((side, chaser.i))
        if vel is None:
            vel = [0.0, 0.0]
            self.ai_vel[(side, chaser.i)] = vel
        want = sp * min(1.0, 0.55 + 0.45 * (dist / 6.0))
        if dist < 2.5:
            want *= max(0.25, dist / 2.5)
        dvx = dx / dist * want - vel[0]
        dvy = dy / dist * want - vel[1]
        dl = math.hypot(dvx, dvy)
        step_max = self.accel(chaser) * dt
        if dl > step_max and dl > 0:
            dvx *= step_max / dl
            dvy *= step_max / dl
        vel[0] += dvx
        vel[1] += dvy
        chaser.x += vel[0] * dt
        chaser.y += vel[1] * dt
        # محاولة قطع: من غيرها الكورة مش بتتغير من رجلك غير لما انت تدوس
        owner = b['owner']
        if owner is not None and owner.side != side and dist < 1.9:
            chance = (0.55 + (chaser.str - owner.str) / 200.0) * fx['tackle'] * dt * 2.2
            if self.rng.random() < max(0.0, chance):
                b['owner'] = chaser
                self.stats['tackles'][side] += 1
                self.last_touch = chaser
                self.kick_cool = 0.2
                return
        # الباقي بيرجع لمراكزه
        for p in self.players[side]:
            if p is chaser or p is me:
                continue
            # اللي بطّل يلحق بيهدي بوزنه بدل ما يفضل ماشي بسرعة قديمة
            vel = self.ai_vel.get((side, p.i))
            if vel and (abs(vel[0]) > 0.01 or abs(vel[1]) > 0.01):
                spd = math.hypot(vel[0], vel[1])
                ns = max(0.0, spd - self.accel(p) * dt)
                vel[0] *= ns / spd
                vel[1] *= ns / spd
                p.x += vel[0] * dt
                p.y += vel[1] * dt
            p.x += (p.home_x - p.x) * 0.6 * dt
            p.y += (p.home_y - p.y) * 0.6 * dt



    # ---------- حفظ الماتش والرجوع له ----------

    def to_dict(self):
        def pj(p):
            return {'i': p.i, 'side': p.side, 'name': p.name, 'num': p.num, 'str': p.str,
                    'x': round(p.x, 3), 'y': round(p.y, 3), 'home_x': round(p.home_x, 3),
                    'home_y': round(p.home_y, 3), 'role': p.role, 'stat': dict(p.stat),
                    'energy': round(p.energy, 4), 'injury': round(p.injury, 4)}
        owner = self.ball['owner']
        return {
            'names': list(self.names), 'form': list(self.form), 'plan': list(self.plan),
            'level': self.level, 'minutes': self.minutes, 'clock': self.clock,
            'score': list(self.score), 'phase': self.phase, 'controlled': self.controlled,
            'training': self.training, 'skill': self.skill, 'assist': self.assist,
            'captain': self.captain, 'stats': dict(self.stats), 'cards': [dict(c) for c in self.cards],
            'subs_left': list(self.subs_left), 'bench': [[dict(b) for b in side] for side in self.bench],
            'ball': {'x': round(self.ball['x'], 3), 'y': round(self.ball['y'], 3),
                     'vx': round(self.ball['vx'], 3), 'vy': round(self.ball['vy'], 3),
                     'z': round(self.ball.get('z', 0.0), 3),
                     'vz': round(self.ball.get('vz', 0.0), 3),
                     'owner': [owner.side, owner.i] if owner is not None else None},
            'players': [[pj(p) for p in side] for side in self.players],
            'pass_ok': self.pass_ok_events, 'last_goal_scorer': self.last_goal_scorer,
        }

    @classmethod
    def from_dict(cls, d):
        me = {'name': (d.get('names') or ['فريقي'])[0], 'players': []}
        opp = {'name': (d.get('names') or ['', 'الخصم'])[-1], 'players': []}
        m = cls(me, opp, minutes=d.get('minutes', 90), form=(d.get('form') or ['442'])[0],
                opp_form=(d.get('form') or ['442', '442'])[-1], level=d.get('level', 'normal'),
                training=d.get('training', 0), assist=d.get('assist', True),
                captain=d.get('captain', 9), skill=d.get('skill', False))
        m.names = list(d.get('names') or m.names)
        m.form = list(d.get('form') or m.form)
        m.plan = list(d.get('plan') or m.plan)
        m.clock = float(d.get('clock', 0.0))
        m.score = list(d.get('score') or [0, 0])
        m.phase = d.get('phase', 'play')
        m.controlled = int(d.get('controlled', 9))
        m.stats = dict(d.get('stats') or m.stats)
        m.cards = [dict(c) for c in (d.get('cards') or m.cards)]
        m.subs_left = list(d.get('subs_left') or m.subs_left)
        m.bench = [[dict(b) for b in side] for side in (d.get('bench') or m.bench)]
        m.pass_ok_events = int(d.get('pass_ok', 0))
        m.last_goal_scorer = d.get('last_goal_scorer', '')
        m.players = [[], []]
        for side, rows in enumerate(d.get('players') or []):
            for row in rows:
                p = Player(row['i'], row['side'], row['name'], row['num'], row['str'],
                           row['x'], row['y'])
                p.home_x, p.home_y = row['home_x'], row['home_y']
                p.role = row.get('role', p.role)
                p.stat = dict(row.get('stat') or p.stat)
                p.energy = float(row.get('energy', 1.0))
                p.injury = float(row.get('injury', 0.0))
                p.attr = attributes_for(p.str, p.role)
                p._lx, p._ly = p.x, p.y
                m.players[side].append(p)
        b = d.get('ball') or {}
        m.ball = {'x': b.get('x', 0.0), 'y': b.get('y', 0.0), 'vx': b.get('vx', 0.0),
                  'vy': b.get('vy', 0.0), 'z': b.get('z', 0.0), 'vz': b.get('vz', 0.0),
                  'owner': None}
        own = b.get('owner')
        if own:
            try:
                m.ball['owner'] = m.players[int(own[0])][int(own[1])]
            except Exception:
                m.ball['owner'] = None
        return m

    # ---------- اللي بيغذّي الأذن ----------

    def ball_eta(self):
        """ثواني لغاية ما الكورة توصل للاعب اللي بتتحكم فيه. None لو مش جاية ناحيته."""
        p = self.controlled_player()
        b = self.ball
        if b['owner'] is p:
            return 0.0
        dx, dy = p.x - b['x'], p.y - b['y']
        d = math.hypot(dx, dy)
        if d < 1e-6:
            return 0.0
        sp = math.hypot(b['vx'], b['vy'])
        if b['owner'] is not None or sp < 2.0:
            return None
        vx, vy = b['vx'] / sp, b['vy'] / sp
        closing = (dx * vx + dy * vy) / d
        if closing < 0.35:
            return None
        return d / sp

    def ball_distance(self):
        """المسافة الحقيقية للكورة، بارتفاعها كمان: كورة عالية بتبقى أبعد."""
        p = self.controlled_player()
        b = self.ball
        flat = math.hypot(p.x - b['x'], p.y - b['y'])
        z = max(0.0, float(b.get('z') or 0.0))
        return math.hypot(flat, z)

    def ball_height(self):
        return max(0.0, float(self.ball.get('z') or 0.0))

    def zone(self):
        """وصف مكان الكورة لكلام اللعب: ناحية، وثلث الملعب، ومين معاه."""
        b = self.ball
        me = self.controlled_player()
        prog = (b['x'] - self.my_goal_x) * self.dir
        third = ('دفاعك' if prog < PITCH_X / 3 else
                 ('وسط الملعب' if prog < PITCH_X * 2 / 3 else 'دفاع الخصم'))
        if b['y'] < -HALF_Y / 3:
            side = 'على الشمال'
        elif b['y'] > HALF_Y / 3:
            side = 'على اليمين'
        else:
            side = 'في النص'
        owner = b['owner']
        if owner is not None and owner.side == 0 and owner is me:
            who = 'عندك'
        elif owner is not None and owner.side == 0:
            who = 'مع زميلك'
        elif owner is not None:
            who = 'مع الخصم'
        else:
            who = 'سايبة'
        return {'third': third, 'side': side, 'who': who,
                'dist': self.ball_distance(), 'eta': self.ball_eta(),
                'opp_goal_dist': abs(self.opp_goal_x - b['x'])}

    # ---------- الصوت ----------

    def audible(self, radius=26.0):
        """أقرب خمس لاعيبة ليك + الكورة، بمسافاتهم واتجاههم."""
        me = self.controlled_player()
        b = self.ball
        out = []
        for side in (0, 1):
            for p in self.players[side]:
                d = math.hypot(p.x - me.x, p.y - me.y)
                if d <= radius:
                    out.append({'kind': 'player', 'side': side, 'name': p.name,
                                'dist': d, 'pan': self._pan(p.x, p.y, me),
                                'depth': p.x - me.x, 'x': p.x, 'y': p.y})
        out.sort(key=lambda o: o['dist'])
        out = out[:5]
        out.append({'kind': 'ball', 'dist': math.hypot(b['x'] - me.x, b['y'] - me.y),
                    'pan': self._pan(b['x'], b['y'], me), 'depth': b['x'] - me.x,
                    'x': b['x'], 'y': b['y']})
        return out

    def _pan(self, x, y, me):
        """اتجاه الصوت: شمال ويمين حسب موقع الحاجة بالنسبة لك."""
        rel = y - me.y
        depth = x - me.x
        if abs(depth) < 0.5:
            return max(-1.0, min(1.0, rel / 30.0))
        return max(-1.0, min(1.0, rel / (abs(depth) + 6.0)))
