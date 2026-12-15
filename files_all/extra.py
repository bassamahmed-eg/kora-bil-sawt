"""سجل الماتشات، الإنجازات، تحليل ما بعد الماتش، واقتراح الصعوبة.

كل الدوال هنا بتشتغل على بيانات عادية (dict) من غير pygame ولا صوت،
عشان تتجرب لوحدها بسهولة.
"""

import json
import os
import time


# ---------- ملفات ----------

def load(path, default):
    try:
        with open(path, encoding='utf-8') as fh:
            data = json.load(fh)
        if isinstance(data, dict) and isinstance(default, dict):
            out = dict(default)
            out.update(data)
            return out
        if isinstance(data, list) and isinstance(default, list):
            return data
        # نوع مختلف (نص أو رقم أو بوليان): بنرجع الافتراضي بدل ما نسمّم اللعبة
        return default
    except Exception:
        return default


def save(path, data):
    try:
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
        return True
    except Exception:
        return False


# ---------- سجل الماتشات ----------

def match_record(m, my_name, opp_name, mode, level):
    """ملخص ماتش واحد بيتحفظ في السجل."""
    st = getattr(m, 'stats', {}) or {}

    def pair(key):
        v = st.get(key) or [0, 0]
        try:
            return [int(v[0]), int(v[1])]
        except Exception:
            return [0, 0]

    pos = pair('possession')
    total = pos[0] + pos[1]
    mine_share = round(100.0 * pos[0] / total) if total else 50
    rec = {
        'ts': time.time(),
        'date': time.strftime('%Y-%m-%d %H:%M'),
        'my': my_name,
        'opp': opp_name,
        'goals': [int(m.score[0]), int(m.score[1])],
        'shots': pair('shots'),
        'passes': pair('passes'),
        'tackles': pair('tackles'),
        'saves': pair('saves'),
        'possession': mine_share,
        'behind': bool(st.get('behind')),
        'mode': mode or 'friendly',
        'level': int(level),
    }
    if rec['goals'][0] > rec['goals'][1]:
        rec['result'] = 'win'
    elif rec['goals'][0] < rec['goals'][1]:
        rec['result'] = 'loss'
    else:
        rec['result'] = 'draw'
    return rec


RESULT_WORD = {'win': 'فوز', 'draw': 'تعادل', 'loss': 'خسارة'}


def archive_rows(records, limit=12):
    """آخر الماتشات، الأحدث الأول."""
    rows = []
    for rec in list(records)[-limit:][::-1]:
        rows.append('%s: %s %s، %s %s، %s' % (
            rec.get('date', ''), rec.get('my', ''),
            _num(rec['goals'][0]), rec.get('opp', ''),
            _num(rec['goals'][1]), RESULT_WORD.get(rec.get('result'), '')))
    return rows or ['مفيش ماتشات متسجلة لسه.']


_UNITS = ['صفر', 'واحد', 'اتنين', 'تلاتة', 'أربعة', 'خمسة', 'ستة', 'سبعة', 'تمانية', 'تسعة']
_TEENS = ['عشرة', 'حداشر', 'اتناشر', 'تلاتاشر', 'أربعتاشر', 'خمستاشر', 'ستاشر',
          'سبعتاشر', 'تمنتاشر', 'تسعتاشر']
_TENS = ['', '', 'عشرين', 'تلاتين', 'أربعين', 'خمسين', 'ستين', 'سبعين', 'تمنين', 'تسعين']


def _num(v):
    """رقم بالكلام لحد تسعة وتسعين، وأي رقم أكبر بيتقال زي ما هو."""
    try:
        v = int(v)
    except Exception:
        return str(v)
    if v < 0:
        return 'سالب ' + _num(-v)
    if v < 10:
        return _UNITS[v]
    if v < 20:
        return _TEENS[v - 10]
    if v < 100:
        t, u = divmod(v, 10)
        return _TENS[t] if u == 0 else _UNITS[u] + ' و' + _TENS[t]
    return str(v)


def _times(n):
    if n == 1:
        return 'مرة واحدة'
    if n == 2:
        return 'مرتين'
    if 3 <= n <= 10:
        return _num(n) + ' مرات'
    return _num(n) + ' مرة'


def _goals(n):
    if n == 1:
        return 'هدف واحد'
    if n == 2:
        return 'هدفين'
    return _num(n) + ' أهداف'


def _saves(n):
    if n == 1:
        return 'كرة واحدة'
    if n == 2:
        return 'كرتين'
    return _num(n) + ' كرات'


# ---------- تحليل ما بعد الماتش ----------

def analyse(rec, streak=0):
    """إيه اللي حصل، وإيه اللي محتاج يتحسن. كل سطر مبني على رقم متسجل."""
    out = []
    goals, opp = rec['goals']
    shots, shots_opp = rec['shots']
    passes = rec['passes'][0]
    tackles = rec['tackles'][0]
    saves = rec['saves'][0]
    poss = rec['possession']
    if rec['result'] == 'win':
        out.append('كسبت ' + _num(goals) + ' مقابل ' + _num(opp) + '.')
    elif rec['result'] == 'loss':
        out.append('خسرت ' + _num(goals) + ' مقابل ' + _num(opp) + '.')
    else:
        out.append('تعادلت ' + _num(goals) + ' مقابل ' + _num(opp) + '.')
    if rec.get('behind') and rec['result'] == 'win':
        out.append('كنت متأخر ورجعت وكسبت، ده أحسن حاجة في الماتش.')
    # التسديد
    if shots == 0:
        out.append('ماسددتش ولا مرة. لما تقرب من مرماهم جرب التسديد.')
    elif goals and shots > 0 and shots >= goals * 3:
        out.append('سددت ' + _times(shots) + ' وجبت ' + _goals(goals) + '. التسديد محتاج يكون أقرب للمرمى.')
    elif goals >= shots and shots > 0:
        out.append('سددت ' + _times(shots) + ' وجبت ' + _goals(goals) + '. كفاءة عالية، كمل كده.')
    # التمرير
    if passes <= 5:
        out.append('تمريراتك قليلة، ' + _num(passes) + ' تمريرة بس. جرب تمرر أكتر بدل ما تجري لوحدك.')
    elif passes >= 25:
        out.append('مررت ' + _times(passes) + '، لعبك متماسك.')
    # العرقل
    if tackles >= 15:
        out.append('عرقلت ' + _times(tackles) + '، ده كتير. استنى الخصم يقرب منك بدل ما تجري عليه.')
    # الاستحواذ
    if poss < 40:
        out.append('الكورة كانت مع الخصم أكتر، استحواذك ' + _num(poss) + ' في المية.')
    elif poss >= 60:
        out.append('استحواذك ' + _num(poss) + ' في المية، انت اللي ماسك اللعب.')
    # حارسك
    if saves >= 3:
        out.append('حارسك أنقذ ' + _saves(saves) + '، لولاها كانت النتيجة أسوأ.')
    elif shots_opp >= 5 and saves <= 1 and opp >= 2:
        out.append('الخصم سدد ' + _times(shots_opp) + '. جرب تقفل وسط الملعب أكتر.')
    if streak >= 3:
        out.append('ده ' + _num(streak) + ' فوز ورا بعض.')
    return out


def half_time(rec):
    """ملخص نص الماتش."""
    return ['نص الماتش. النتيجة %s مقابل %s.' % (_num(rec['goals'][0]), _num(rec['goals'][1])),
            'سددت %s، الخصم سدد %s. الكورة معاك %s في المية.' % (
                _times(rec['shots'][0]), _times(rec['shots'][1]), _num(rec['possession']))]


# ---------- الإنجازات ----------

def _streak(records):
    n = 0
    for rec in reversed(records):
        if rec.get('result') == 'win':
            n += 1
        else:
            break
    return n


ACHIEVEMENTS = [
    ('first_win', 'أول فوز ليك', lambda recs, rec: rec['result'] == 'win'),
    ('three_goals', 'تلاتة في ماتش واحد', lambda recs, rec: rec['goals'][0] >= 3),
    ('clean_sheet', 'شبكة نظيفة', lambda recs, rec: rec['goals'][1] == 0 and rec['result'] != 'loss'),
    ('comeback', 'رجعت وكسبت', lambda recs, rec: rec.get('behind') and rec['result'] == 'win'),
    ('five_streak', 'خمس فوزات ورا بعض', lambda recs, rec: _streak(recs) >= 5),
    ('ten_matches', 'عشر ماتشات', lambda recs, rec: len(recs) >= 10),
    ('twenty_goals', 'عشرين هدف', lambda recs, rec: sum(r['goals'][0] for r in recs) >= 20),
    ('win_by_three', 'فوز بفارق تلاتة', lambda recs, rec: rec['goals'][0] - rec['goals'][1] >= 3),
    ('cup_win', 'كسبت الكأس', lambda recs, rec: False),
    ('champ_win', 'كسبت كأس الأبطال', lambda recs, rec: False),
]


def grant(state, key, label):
    """بيفتح إنجاز من برّه الماتش (زي الفوز ببطولة). بيرجّع الاسم لو اتفتح دلوقتي."""
    got = state.setdefault('got', {})
    if key in got:
        return None
    got[key] = time.strftime('%Y-%m-%d')
    return label


def check_achievements(state, records, rec):
    """بيرجّع أسماء الإنجازات اللي اتفتحت دلوقتي، وبيحدّث الحالة."""
    got = state.setdefault('got', {})
    newly = []
    for key, label, test in ACHIEVEMENTS:
        if key in got:
            continue
        try:
            ok = bool(test(records, rec))
        except Exception:
            ok = False
        if ok:
            got[key] = rec.get('date', time.strftime('%Y-%m-%d'))
            newly.append(label)
    return newly


def achievement_rows(state):
    got = state.get('got', {})
    rows = []
    for key, label, _ in ACHIEVEMENTS:
        rows.append((label + ('، اتفتح ' + got[key] if key in got else '، لسه') ))
    return rows or ['مفيش إنجازات.']


# ---------- الصعوبة المتغيرة ----------

def adaptive_suggestion(records, level, levels_count):
    """لو بيكسب دايماً يقترح مستوى أعلى، ولو بيخسر دايماً يقترح أقل."""
    last = [r.get('result') for r in list(records)[-5:]]
    if len(last) < 3:
        return 0, ''
    if all(r == 'win' for r in last[-3:]) and level + 1 < levels_count:
        return 1, 'كسبت آخر تلات ماتشات. تحب أرفع المستوى؟'
    if all(r == 'loss' for r in last[-3:]) and level - 1 >= 0:
        return -1, 'خسرت آخر تلات ماتشات. تحب أنزّل المستوى شوية؟'
    return 0, ''


# ---------- نتايج باقي الجولة ----------

def other_results(season, round_no, name_of, limit=3):
    """نتايج ماتشات تانية في نفس الجولة، من جدول الموسم الحقيقي."""
    if not season or not round_no:
        return []
    try:
        fixtures = season.rounds[round_no - 1]
    except Exception:
        return []
    out = []
    for a, b in fixtures:
        if season.my_id in (a, b):
            continue
        res = season.results.get(a + '|' + b)
        if not res:
            continue
        out.append('في نفس الجولة، %s %s، %s %s.' % (
            name_of(a), _num(res[0]), name_of(b), _num(res[1])))
        if len(out) >= limit:
            break
    return out


def opponent_preview(season, opp_id, name_of, my_id=None):
    """آخر نتايج الخصم في الدوري، قبل الماتش."""
    if not season:
        return ['مفيش بيانات عن الخصم.']
    rows = []
    played = 0
    for key, res in season.results.items():
        a, b = key.split('|')
        if a == opp_id:
            rows.append((name_of(a), _num(res[0]), name_of(b), _num(res[1])))
            played += 1
        elif b == opp_id:
            rows.append((name_of(b), _num(res[1]), name_of(a), _num(res[0])))
            played += 1
    if not played:
        return ['الخصم ده لسه ملاعبش في الدوري.']
    out = ['الخصم لعب %s ماتش.' % _num(played)]
    for mine, mg, other, og in rows[-3:]:
        out.append('%s %s، %s %s.' % (mine, mg, other, og))
    return out
