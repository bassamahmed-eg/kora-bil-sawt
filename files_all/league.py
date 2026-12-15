# -*- coding: utf-8 -*-
"""الدوري والكأس: جدول، مباريات، ترتيب، وحفظ التقدم على الجهاز.

كله بيانات صافية، عشان يتجرّب من غير شاشة.
"""
import json
import os
import random


def shootout(rng, rounds=5):
    """ركلات ترجيح: ٥ لكل فريق وبعدين ترجيح واحد بواحد. بترجع (أ, ب)."""
    a = b = 0
    for i in range(rounds):
        if rng.random() < 0.76:
            a += 1
        if rng.random() < 0.76:
            b += 1
    tries = 0
    while a == b and tries < 20:
        if rng.random() < 0.76:
            a += 1
        if rng.random() < 0.76:
            b += 1
        tries += 1
    if a == b:
        a += 1
    return a, b


class Season:
    """دوري من دور واحد: كل فريق يلعب مع كل فريق مرة."""

    def __init__(self, teams, my_id, rng=None):
        self.rng = rng or random.Random(1)
        self.teams = list(teams)                 # [{'id','name'}]
        self.my_id = my_id
        self.results = {}                        # 'a|b' -> [goals_a, goals_b]
        self.rounds = self._fixtures()
        self.round_idx = 0

    def _fixtures(self):
        ids = [t['id'] for t in self.teams]
        if len(ids) % 2:
            ids.append(None)                     # فريق فاضي لو العدد فردي
        n = len(ids)
        rounds = []
        arr = ids[:]
        for _ in range(n - 1):
            pairs = []
            for i in range(n // 2):
                a, b = arr[i], arr[n - 1 - i]
                if a and b:
                    pairs.append((a, b) if (i % 2 == 0) else (b, a))
            rounds.append(pairs)
            arr = [arr[0]] + [arr[-1]] + arr[1:-1]
        return rounds

    def table(self):
        rows = {}
        for t in self.teams:
            rows[t['id']] = {'id': t['id'], 'name': t['name'], 'played': 0, 'won': 0,
                             'drawn': 0, 'lost': 0, 'gf': 0, 'ga': 0, 'points': 0}
        for key, (ga, gb) in self.results.items():
            a, b = key.split('|')
            if a not in rows or b not in rows:
                continue
            rows[a]['played'] += 1
            rows[b]['played'] += 1
            rows[a]['gf'] += ga
            rows[a]['ga'] += gb
            rows[b]['gf'] += gb
            rows[b]['ga'] += ga
            if ga > gb:
                rows[a]['won'] += 1
                rows[a]['points'] += 3
                rows[b]['lost'] += 1
            elif ga < gb:
                rows[b]['won'] += 1
                rows[b]['points'] += 3
                rows[a]['lost'] += 1
            else:
                rows[a]['drawn'] += 1
                rows[b]['drawn'] += 1
                rows[a]['points'] += 1
                rows[b]['points'] += 1
        out = sorted(rows.values(), key=lambda r: (-r['points'], -(r['gf'] - r['ga']), -r['gf']))
        for i, r in enumerate(out):
            r['pos'] = i + 1
        return out

    def my_position(self):
        for r in self.table():
            if r['id'] == self.my_id:
                return r
        return None

    def next_fixture(self):
        """المباراة الجاية ليك: (خصم, جولة) أو None."""
        for ri in range(self.round_idx, len(self.rounds)):
            for a, b in self.rounds[ri]:
                if self.my_id in (a, b):
                    key = a + '|' + b
                    if key not in self.results:
                        opp = b if a == self.my_id else a
                        return {'opp': opp, 'round': ri + 1, 'home': a == self.my_id}
        return None

    def record(self, my_goals, opp_goals, fixture=None):
        fx = fixture or self.next_fixture()
        if not fx:
            return {'ok': False, 'msg': 'مفيش مباراة جاية.'}
        a, b = (self.my_id, fx['opp']) if fx['home'] else (fx['opp'], self.my_id)
        ga, gb = (my_goals, opp_goals) if fx['home'] else (opp_goals, my_goals)
        self.results[a + '|' + b] = [ga, gb]
        # نتايج باقي الجولة بسرعة
        for x, y in self.rounds[fx['round'] - 1]:
            key = x + '|' + y
            if key in self.results:
                continue
            if self.my_id in (x, y):
                continue
            self.results[key] = [self.rng.randint(0, 3), self.rng.randint(0, 3)]
        self.round_idx = fx['round'] - 1
        while self.round_idx < len(self.rounds):
            if any((a2 + '|' + b2) not in self.results for a2, b2 in self.rounds[self.round_idx]):
                break
            self.round_idx += 1
        # عدد فرق فردي = فيه دور اللاعب بيقعد فيه: لولا كده الجدول بيخلص ناقص.
        # بنملا بس الأدوار اللي قبل ماتشك الجاي، عشان جدول الفرق مايبقاش قدامك
        # بماتشات لسه ماتلعبتهاش (كان بيبان إن الخصوم لعبوا أكتر منك).
        _nxt = self.next_fixture()
        _upto = (_nxt['round'] - 1) if _nxt else len(self.rounds)
        for rd in self.rounds[:_upto]:
            if any(self.my_id in (x, y) for x, y in rd):
                continue
            for x, y in rd:
                key = x + '|' + y
                if key not in self.results:
                    self.results[key] = [self.rng.randint(0, 3), self.rng.randint(0, 3)]
        pos = self.my_position()
        return {'ok': True, 'position': pos['pos'] if pos else None,
                'points': pos['points'] if pos else 0,
                'played': pos['played'] if pos else 0,
                'total': len(self.rounds)}

    def finished(self):
        return self.next_fixture() is None

    def to_dict(self):
        return {'teams': self.teams, 'my_id': self.my_id, 'results': self.results,
                'round_idx': self.round_idx}

    @classmethod
    def from_dict(cls, d):
        s = cls(d['teams'], d['my_id'])
        s.results = {k: v for k, v in d['results'].items()}
        s.round_idx = d.get('round_idx', 0)
        return s


class Cup:
    """كأس خروج المغلوب: ٨ فرق، ٣ أدوار."""

    def __init__(self, teams, my_id, rng=None):
        self.rng = rng or random.Random(2)
        self.teams = list(teams)
        self.my_id = my_id
        self.rounds = []            # [[(a,b,score?)...]]
        self.round_idx = 0
        self.done = False
        self.champion = None
        self.ids = [t['id'] for t in self.teams]
        self._draw(self.ids)

    def _draw(self, ids):
        ids = ids[:]
        self.rng.shuffle(ids)
        if len(ids) % 2 and ids[-1] == self.my_id and len(ids) > 2:
            # الباي مش لفريقي، والتبديل قبل بناء الأدوار عشان فريقي مايتشالش من القرعة
            ids[0], ids[-1] = ids[-1], ids[0]
        pairs = [(ids[i], ids[i + 1]) for i in range(0, len(ids) - 1, 2)]
        if len(ids) % 2:
            # عدد فردي: فريق بيكمل للدور اللي بعده من غير مباراة (bye)
            pairs.append((ids[-1], None))
        self.rounds = [pairs]
        self.round_idx = 0

    def name_of(self, tid):
        for t in self.teams:
            if t['id'] == tid:
                return t['name']
        return tid

    def next_fixture(self):
        if self.round_idx >= len(self.rounds):
            return None
        for row in self.rounds[self.round_idx]:
            a, b = row[0], row[1]
            if b is None:
                continue
            if self.my_id in (a, b) and not self._played(a, b):
                return {'opp': b if a == self.my_id else a, 'round': self.round_idx + 1,
                        'home': a == self.my_id}
        return None

    def _played(self, a, b):
        return any(len(r) > 2 and set(r[:2]) == {a, b} for r in self.rounds[self.round_idx])

    def record(self, my_goals, opp_goals, fixture=None):
        fx = fixture or self.next_fixture()
        if not fx:
            return {'ok': False, 'msg': 'مفيش مباراة جاية.'}
        a, b = (self.my_id, fx['opp']) if fx['home'] else (fx['opp'], self.my_id)
        ga, gb = (my_goals, opp_goals) if fx['home'] else (opp_goals, my_goals)
        cur = self.rounds[self.round_idx]
        my_pens = None
        for i, row in enumerate(cur):
            if set(row[:2]) == {a, b}:
                if ga == gb:
                    # الترجيح بيتحسب بترتيب (أ, ب) اللي هو ترتيب المباراة،
                    # واللي بيتقال للاعب لازم يبقى بترتيبه هو: قبل كده لو كنت
                    # بره أرضك كانت النتيجة بتتقال مقلوبة (2-3 وانت كسبان 3-2).
                    _ab = shootout(self.rng)
                    cur[i] = (a, b, ga, gb, _ab[0], _ab[1])
                    my_pens = (_ab[0], _ab[1]) if fx['home'] else (_ab[1], _ab[0])
                else:
                    cur[i] = (a, b, ga, gb)
        # باقي مباريات الدور
        winners = []
        for row in cur:
            if row[1] is None:
                winners.append(row[0])
                continue
            if len(row) > 2:
                x, y, gx, gy = row[0], row[1], row[2], row[3]
            else:
                x, y = row[0], row[1]
                gx, gy = self.rng.randint(0, 3), self.rng.randint(0, 3)
                pens = None
                if gx == gy:
                    pens = shootout(self.rng)
                cur[cur.index(row)] = (x, y, gx, gy) if not pens else (x, y, gx, gy, pens[0], pens[1])
            winners.append(x if gx > gy else (y if gy > gx else
                            (x if len(row) > 4 and row[4] > row[5] else y)))
        if self.my_id not in winners:
            self.done = True
            return {'ok': True, 'eliminated': True, 'round': self.round_idx + 1,
                    'pens': my_pens}
        if len(winners) == 1:
            self.done = True
            self.champion = winners[0]
            return {'ok': True, 'champion': winners[0] == self.my_id,
                    'round': self.round_idx + 1, 'finished': True, 'pens': my_pens}
        if len(winners) % 2 and winners[-1] == self.my_id and len(winners) > 1:
            # الباي مش لفريقي: بنلف الترتيب عشان ألعب أنا
            winners = winners[1:] + winners[:1]
        nxt = [(winners[i], winners[i + 1]) for i in range(0, len(winners) - 1, 2)]
        if len(winners) % 2:
            nxt.append((winners[-1], None))
        self.rounds.append(nxt)
        self.round_idx += 1
        return {'ok': True, 'advanced': True, 'round': self.round_idx, 'pens': my_pens}

    def finished(self):
        return self.done or self.round_idx >= len(self.rounds)

    def to_dict(self):
        return {'teams': self.teams, 'my_id': self.my_id,
                'rounds': [[list(r) for r in rd] for rd in self.rounds],
                'round_idx': self.round_idx, 'done': self.done, 'champion': self.champion}

    @classmethod
    def from_dict(cls, d):
        c = cls(d['teams'], d['my_id'])
        c.rounds = [[tuple(r) for r in rd] for rd in d['rounds']]
        c.round_idx = d.get('round_idx', 0)
        c.done = d.get('done', False)
        c.champion = d.get('champion')
        return c


class Progress:
    """حفظ الموسم والكأس في ملف جوه فولدر اللعبة."""

    def __init__(self, path):
        self.path = path

    def load(self):
        try:
            with open(self.path, encoding='utf-8') as fh:
                data = json.load(fh)
            # نوع غلط (قايمة أو نص) = مفيش تقدّم، مش كراش عند القراءة
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def save(self, data):
        """كتابة آمنة: ملف مؤقت واستبدال، فمافيش موسم بيتقطع في نص الكتابة."""
        tmp = self.path + '.tmp'
        try:
            with open(tmp, 'w', encoding='utf-8') as fh:
                json.dump(data, fh, ensure_ascii=False, indent=1)
                try:
                    fh.flush()
                    os.fsync(fh.fileno())
                except Exception:
                    pass
            os.replace(tmp, self.path)
            return True
        except Exception:
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except Exception:
                pass
            return False

    def clear(self):
        try:
            os.remove(self.path)
        except Exception:
            pass


class ChampionsCup:
    """كأس على طريقة دوري الأبطال: ١٦ فريق، ٤ مجموعات، دورين مجموعة،
    وبعدين خروج المغلوب: ربع، نص نهائي، نهائي (مباراة واحدة لكل دور)."""

    GROUPS = ('A', 'B', 'C', 'D')

    def __init__(self, teams, my_id, rng=None):
        self.rng = rng or random.Random(3)
        self.teams = list(teams)
        self.my_id = my_id
        self.results = {}                 # 'a|b' -> [ga, gb]
        self.stage = 'group'              # group أو ko
        self.ground = 0                   # جولة المجموعات اللي إحنا فيها
        self.koidx = 0
        self.ko = []                      # [[[a,b], ...], ...]
        self.done = False
        self.champion = None
        self.last_pens = None
        ids = [t['id'] for t in self.teams]
        self.rng.shuffle(ids)
        n = len(ids)
        self.ngrp = 4 if n >= 12 else (2 if n >= 6 else 1)
        per = max(1, n // self.ngrp)
        self.groups = {}
        for gi, gid in enumerate(self.GROUPS[:self.ngrp]):
            self.groups[gid] = ids[gi * per:(gi + 1) * per]
        self.gfixtures = self._group_fixtures()

    def _group_fixtures(self):
        """كل فريق يلعب مع كل فريق في مجموعته مرة، على ٣ جولات (طريقة الدايرة)."""
        per_group = {}
        for gid in self.groups:
            ids = list(self.groups[gid])
            n = len(ids)
            if n < 2:
                per_group[gid] = []
                continue
            if n % 2:
                ids.append(None)
            rounds = []
            arr = ids[:]
            for _ in range(len(ids) - 1):
                pairs = []
                for i in range(len(arr) // 2):
                    a, b = arr[i], arr[len(arr) - 1 - i]
                    if a and b:
                        pairs.append((a, b))
                rounds.append(pairs)
                arr = [arr[0]] + [arr[-1]] + arr[1:-1]
            per_group[gid] = rounds
        total = max([len(v) for v in per_group.values()] or [0])
        out = []
        for r in range(total):
            pairs = []
            for gid in self.groups:
                rd = per_group[gid]
                if r < len(rd):
                    pairs.extend(rd[r])
            out.append(pairs)
        return out

    def name_of(self, tid):
        for t in self.teams:
            if t['id'] == tid:
                return t['name']
        return tid

    def group_of(self, tid):
        for gid, ids in self.groups.items():
            if tid in ids:
                return gid
        return ''

    def table_of(self, gid):
        ids = self.groups.get(gid, [])
        rows = {i: {'id': i, 'name': self.name_of(i), 'played': 0, 'won': 0, 'drawn': 0,
                    'lost': 0, 'gf': 0, 'ga': 0, 'points': 0} for i in ids}
        for key, (ga, gb) in self.results.items():
            a, b = key.split('|')
            if a not in rows or b not in rows:
                continue
            for me, mine, theirs in ((a, ga, gb), (b, gb, ga)):
                rows[me]['played'] += 1
                rows[me]['gf'] += mine
                rows[me]['ga'] += theirs
                if mine > theirs:
                    rows[me]['won'] += 1
                    rows[me]['points'] += 3
                elif mine < theirs:
                    rows[me]['lost'] += 1
                else:
                    rows[me]['drawn'] += 1
                    rows[me]['points'] += 1
        out = sorted(rows.values(), key=lambda r: (-r['points'], -(r['gf'] - r['ga']), -r['gf']))
        for i, r in enumerate(out):
            r['pos'] = i + 1
        return out

    def my_group_row(self):
        gid = self.group_of(self.my_id)
        for r in self.table_of(gid):
            if r['id'] == self.my_id:
                return r
        return None

    def _played(self, a, b):
        return (a + '|' + b) in self.results or (b + '|' + a) in self.results

    def next_fixture(self):
        if self.done:
            return None
        if self.stage == 'group':
            for ri in range(self.ground, len(self.gfixtures)):
                for a, b in self.gfixtures[ri]:
                    if self.my_id in (a, b) and not self._played(a, b):
                        return {'opp': b if a == self.my_id else a, 'round': ri + 1,
                                'home': a == self.my_id, 'stage': 'group',
                                'group': self.group_of(self.my_id)}
            return None
        for ri in range(self.koidx, len(self.ko)):
            for row in self.ko[ri]:
                a, b = row[0], row[1]
                if self.my_id in (a, b) and len(row) == 2:
                    return {'opp': b if a == self.my_id else a, 'round': ri + 4,
                            'home': a == self.my_id, 'stage': 'ko'}
        return None

    def _sim_round(self, pairs):
        for a, b in pairs:
            if self._played(a, b):
                continue
            ga, gb = self.rng.randint(0, 3), self.rng.randint(0, 3)
            self.results[a + '|' + b] = [ga, gb]

    def record(self, my_goals, opp_goals, fixture=None):
        fx = fixture or self.next_fixture()
        if not fx:
            return {'ok': False, 'msg': 'مفيش مباراة جاية.'}
        opp = fx['opp']
        a, b = (self.my_id, opp) if fx['home'] else (opp, self.my_id)
        ga, gb = (my_goals, opp_goals) if fx['home'] else (opp_goals, my_goals)
        self.results[a + '|' + b] = [ga, gb]
        if self.stage == 'group':
            self._sim_round(self.gfixtures[fx['round'] - 1])
            # الجولات اللي فريقي مش بيلعب فيها (مجموعة عددها فردي) بتتحاكى كلها،
            # وإلا المجموعات عمرها ما تخلص والدوري مايعديش لخروج المغلوب.
            # بس لحد ماتشك الجاي بس: قبل كده كانت بتحاكي المجموعة كلها من أول
            # ماتش، فالجدول كان بيوريك خصوم خلصوا المجموعة وانت لعبت ماتش واحد.
            _nxt = self.next_fixture()
            _upto = (_nxt['round'] - 1) if _nxt else len(self.gfixtures)
            for _rd in self.gfixtures[:_upto]:
                for _x, _y in _rd:
                    if self.my_id in (_x, _y) or self._played(_x, _y):
                        continue
                    self.results[_x + '|' + _y] = [self.rng.randint(0, 3), self.rng.randint(0, 3)]
            if all(self._played(x, y) for rd in self.gfixtures for x, y in rd):
                self._build_ko()
                if self.stage == 'ko' and not any(
                        self.my_id in (r[0], r[1]) for r in self.ko[0]):
                    self.done = True
                    row = self.my_group_row()
                    return {'ok': True, 'eliminated': True, 'round': fx['round'],
                            'position': row['pos'] if row else None,
                            'group': self.group_of(self.my_id)}
                row = self.my_group_row()
                return {'ok': True, 'advanced': True, 'round': fx['round'],
                        'position': row['pos'] if row else None,
                        'group': self.group_of(self.my_id)}
            return {'ok': True, 'round': fx['round'], 'stage': 'group'}
        # خروج المغلوب
        cur = self.ko[self.koidx]
        winners = []
        my_pens = None
        for row in cur:
            x, y = row[0], row[1]
            if len(row) > 2:
                gx, gy = row[2], row[3]
            else:
                res = self.results.get(x + '|' + y) or self.results.get(y + '|' + x)
                if res is None:
                    gx, gy = self.rng.randint(0, 3), self.rng.randint(0, 3)
                elif (x + '|' + y) in self.results:
                    gx, gy = res
                else:
                    gy, gx = res
                row.extend([gx, gy])
                if gx == gy:
                    px, py = shootout(self.rng)
                    row.extend([px, py])
                    if x == self.my_id or y == self.my_id:
                        self.last_pens = (px, py) if x == self.my_id else (py, px)
                        my_pens = self.last_pens
            winners.append(x if gx > gy else (y if gy > gx else (x if len(row) > 4 and row[4] > row[5] else y)))
        if self.my_id not in winners:
            self.done = True
            return {'ok': True, 'eliminated': True, 'round': self.koidx + 4,
                    'pens': my_pens}
        if len(winners) == 1:
            self.done = True
            self.champion = winners[0]
            return {'ok': True, 'champion': winners[0] == self.my_id,
                    'finished': True, 'round': self.koidx + 4, 'pens': my_pens}
        self.ko.append([[winners[i], winners[i + 1]] for i in range(0, len(winners), 2)])
        self.koidx += 1
        return {'ok': True, 'advanced': True, 'round': self.koidx + 3, 'pens': my_pens}

    def _build_ko(self):
        tables = {gid: self.table_of(gid) for gid in self.groups}
        firsts, seconds = [], []
        for gid in self.groups:
            rows = tables.get(gid) or []
            if len(rows) > 0:
                firsts.append(rows[0]['id'])
            if len(rows) > 1:
                seconds.append(rows[1]['id'])
        # الأول من كل مجموعة ضد التاني من مجموعة تانية
        pairs = []
        seconds = list(reversed(seconds))
        for i in range(min(len(firsts), len(seconds))):
            pairs.append([firsts[i], seconds[i]])
        self.ko = [pairs]
        self.koidx = 0
        self.stage = 'ko'

    def finished(self):
        return self.done

    def to_dict(self):
        return {'teams': self.teams, 'my_id': self.my_id, 'results': self.results,
                'stage': self.stage, 'ground': self.ground, 'koidx': self.koidx,
                'ngrp': self.ngrp,
                'ko': self.ko, 'done': self.done, 'champion': self.champion,
                'groups': self.groups, 'gfixtures': [[list(p) for p in rd] for rd in self.gfixtures]}

    @classmethod
    def from_dict(cls, d):
        c = cls(d['teams'], d['my_id'])
        c.results = {k: list(v) for k, v in d['results'].items()}
        c.stage = d.get('stage', 'group')
        c.ground = d.get('ground', 0)
        c.koidx = d.get('koidx', 0)
        c.ko = [[list(r) for r in rd] for rd in d.get('ko', [])]
        c.done = d.get('done', False)
        c.champion = d.get('champion')
        if d.get('groups'):
            c.groups = d['groups']
        c.ngrp = d.get('ngrp', len(c.groups) or 4)
        if d.get('gfixtures'):
            c.gfixtures = [[tuple(p) for p in rd] for rd in d['gfixtures']]
        return c
