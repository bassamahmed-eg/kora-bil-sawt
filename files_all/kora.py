# -*- coding: utf-8 -*-
"""كورة بالصوت — نسخة بايثون. شاشة سودا، صوت بس، كيبورد بس.

بايثون المضموم في runtime/ مش بيضيف فولدر اللعبة لوحده (لأن فيه python312._pth)،
فبنجهّزه هنا الأول قبل أي import تاني، وبنسجّل أي مشكلة في start-log.txt.
"""
import os
import sys
import json
import math
import time
import random
import zlib
import io
import threading
import queue
import platform
import traceback

# لو العملية ماتت موتة قوية (كراش من مكتبة صوت أو فيديو) faulthandler بيكتب
# مكان الموت في اللوج، بدل ما اللوج يقف من غير أي سبب.
try:
    import faulthandler
    _CRASH_LOG = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crash-log.txt'), 'a')
    faulthandler.enable(file=_CRASH_LOG, all_threads=True)
except Exception:
    _CRASH_LOG = None

BASE = os.path.dirname(os.path.abspath(__file__))
if BASE not in sys.path:
    sys.path.insert(0, BASE)
LOGFILE = os.path.join(BASE, 'start-log.txt')


LOGFILE2 = os.path.join(BASE, 'start-log-2.txt')
LOG_ERRORS = []


def filelog(msg):
    """بيكتب في start-log.txt، ولو الملف مقفول أو مش راضي يتكتب بيلجأ لملف تاني.

    الفشل في الكتابة بيتسجّل في الذاكرة، عشان مايبقاش عندنا لوج بيقف من غير سبب.
    """
    line = '%s [%d] %s\n' % (time.strftime('%H:%M:%S'), os.getpid(), msg.rstrip())
    for path in (LOGFILE, LOGFILE2):
        for _ in range(2):
            try:
                with open(path, 'a', encoding='utf-8', errors='replace') as fh:
                    fh.write(line)
                if LOG_ERRORS:
                    try:
                        with open(path, 'a', encoding='utf-8', errors='replace') as fh:
                            fh.write('note: earlier log write errors: %s\n' % '; '.join(LOG_ERRORS[-3:]))
                    except Exception:
                        pass
                return
            except Exception as exc:
                LOG_ERRORS.append('%s: %r' % (os.path.basename(path), exc))
    # مفيش أي ملف راضي يتكتب: مفيش حاجة تانية نعملها، بس منسيبش استثناء يوقّف اللعبة
    LOG_ERRORS.append('all log files unwritable')


def fatal(title, detail):
    """مشكلة كبيرة: بنكتبها في اللوج، وبنطلع رسالة على الشاشة عشان قارئ الشاشة يقراها."""
    filelog('FATAL ' + title)
    filelog(detail)
    if os.name == 'nt':
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, detail[:900], title, 0x10)
            return
        except Exception:
            pass
    try:
        print(title + '\n' + detail)
    except Exception:
        pass


os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
filelog('--- launch %s python %s ---' % (time.strftime('%Y-%m-%d %H:%M:%S'), sys.version.split()[0]))
filelog('folder ' + BASE)

try:
    import pygame
except Exception as exc:
    filelog('import pygame failed: %r' % (exc,))
    fatal('كورة بالصوت: مكتبة الصوت مش راضية تشتغل',
          'pygame failed inside the bundled runtime: %r\nLog: %s' % (exc, LOGFILE))
    raise
try:
    import kora_sim as sim
    import kora_comm
    import speech as speechmod
    import league as lg
    import lang as L
    import updater as up
    import extra as EX
except Exception as exc:
    filelog('import game modules failed: %r' % (exc,))
    fatal('كورة بالصوت: ملفات اللعبة مش موجودة',
          'game modules failed to import: %r\nFolder: %s\nLog: %s' % (exc, BASE, LOGFILE))
    raise

BASE = os.path.dirname(os.path.abspath(__file__))
speechmod.LOG_HOOK = filelog
FORCE_VOICE = None      # --voice auto|sr|game من سطر الأوامر، للتشخيص


def unblock_files():
    """ملفات جاية من نت على ويندوز بيبقى عليها علامة بتمنع تحميل الـ DLL.

    بنشيل العلامة دي من ملفات اللعبة المهمة عشان صوت NVDA يشتغل.
    """
    if os.name != 'nt':
        return []
    done = []
    try:
        import ctypes
        delete = ctypes.windll.kernel32.DeleteFileW
        for name in ('nvdaControllerClient64.dll', 'nvdaControllerClient32.dll',
                     'KoraBilSawt.bat', 'KoraBilSawt-console.bat'):
            path = os.path.join(BASE, name)
            if not os.path.exists(path):
                continue
            try:
                if delete(path + ':Zone.Identifier'):
                    done.append(name)
            except Exception:
                pass
    except Exception as exc:
        filelog('unblock failed: %r' % (exc,))
    return done
SOUNDS = os.path.join(BASE, 'sounds')
DATA = os.path.join(BASE, 'data')
SR = 48000          # كل حاجة ٤٨ كيلوهرتز
CHANNELS = 2        # ستيريو حقيقي، مش مونو

LOG = []


def step(msg):
    """علامة في اللوج قبل كل خطوة من خطوات التشغيل، عشان نعرف وقفنا فين."""
    filelog('step: ' + msg)


def log(msg):
    LOG.append(msg)
    if len(LOG) > 200:
        del LOG[0]
    filelog(msg)


# ---------- الكلام ----------

# ---------- الصوت ----------

def equal_power(pan):
    """pan من -١ (شمال) لـ +١ (يمين) بقوة ثابتة."""
    pan = max(-1.0, min(1.0, pan))
    ang = (pan + 1.0) * math.pi / 4.0
    return math.cos(ang), math.sin(ang)


def _widen_mixer(channels=32):
    """الماتش بيطلع أصوات كتير في اللحظة: بنوسّع المكسر ونحجز قناة للمعلق."""
    try:
        pygame.mixer.set_num_channels(channels)
        # ٠ و١ للمعلق والمعلق التاني، ٢ و٣ لأرضية الملعب: أرضية الملعب كانت
        # بتتشال لما الأصوات تزحم المكسر، فالملعب يفضل ساكت بقية الماتش.
        pygame.mixer.set_reserved(4)
        return True
    except Exception:
        return False


# أصوات اللاعبين: مجموعة لكل دور، وكل مجموعة تسجيل حقيقي مختلف.
# ١ = هجوم (call_1 / breath_1)، ٢ = وسط (call_2 / breath_2)،
# ٣ = دفاع (call_3 / breathv3)، ٤ = حارس (callv4 / breathv4).
VOICE_CALL = {1: 'call_1', 2: 'call_2', 3: 'call_3', 4: 'callv4',
              5: 'callv5', 6: 'callv6'}
VOICE_BREATH = {1: 'breath_1', 2: 'breath_2', 3: 'breathv3', 4: 'breathv4',
                5: 'breathv5', 6: 'breathv6'}
VOICE_EFFORT = {1: 'effortv1', 2: 'effortv2', 3: 'effortv3', 4: 'effortv4',
                5: 'effortv5', 6: 'effortv6'}


class Sfx:
    """أصوات اللعبة.

    أي صوت ليه أكتر من نسخة بيتسجل باسمه الأساسي، واللعبة بتختار نسخة
    عشوائية كل مرة ومن غير ما تكرر نفس النسخة مرتين ورا بعض. يعني
    `kick.wav` و`kick_1.wav` .. `kick_6.wav` كلهم تحت اسم `kick`.
    """

    def __init__(self):
        self.sounds = {}
        self.map = {}          # kick -> اسم صوت تاني اللاعب عيّنه
        self.families = {}     # kick -> [kick_1, kick_2, ...]
        self.last_pick = {}
        self.custom = set()    # أصوات اللاعب من sounds\custom
        self.vol = 0.8
        self.group_vol = {}    # مستوى لكل صوت لوحده، جاي من الإعدادات

    TARGET_RMS_DB = -20.0
    MAX_PEAK = 0.89

    def _normalise(self, snd):
        """توحيد الجهارة: كل ملف بيتظبط على نفس المستوى، من غير ما يعلى فوق الحد."""
        try:
            import pygame.sndarray as sndarray
            arr = sndarray.array(snd)
            if arr is None or arr.size == 0:
                return snd
            a = arr.astype('float32')
            peak = float(abs(a).max()) or 1.0
            rms = float(((a.astype('float64')) ** 2).mean() ** 0.5) or 1.0
            full = 32768.0 if arr.dtype.kind == 'i' else 1.0
            target = (10 ** (self.TARGET_RMS_DB / 20.0)) * full
            gain = target / rms
            gain = min(gain, (self.MAX_PEAK * full) / peak)
            if abs(gain - 1.0) < 0.03:
                return snd
            if arr.dtype.kind == 'i':
                out = (a * gain).clip(-full, full - 1).astype(arr.dtype)
            else:
                out = (a * gain).clip(-1.0, 1.0).astype(arr.dtype)
            return pygame.mixer.Sound(buffer=out.tobytes())
        except Exception as exc:
            log('normalise fail: %s' % exc)
            return snd

    def load(self):
        if not os.path.isdir(SOUNDS):
            return
        for name in sorted(os.listdir(SOUNDS)):
            if not name.lower().endswith('.wav'):
                continue
            key = os.path.splitext(name)[0]
            try:
                self.sounds[key] = self._normalise(
                    pygame.mixer.Sound(os.path.join(SOUNDS, name)))
            except Exception as exc:
                log('sound fail %s: %s' % (key, exc))
        # مكتبة اللاعب: أي ملف WAV يحطه في sounds\custom بيبقى متاح في
        # شاشة «أصوات اللعب» زي أي صوت تاني، من غير ما نلمس الأصوات الأصلية.
        custom = os.path.join(SOUNDS, 'custom')
        if os.path.isdir(custom):
            for name in sorted(os.listdir(custom)):
                if not name.lower().endswith('.wav'):
                    continue
                key = os.path.splitext(name)[0]
                try:
                    self.sounds[key] = self._normalise(
                        pygame.mixer.Sound(os.path.join(custom, name)))
                    self.custom.add(key)
                except Exception as exc:
                    log('custom sound fail %s: %s' % (key, exc))
        # عائلة كل صوت: كل النسخ اللي ليها نفس الاسم الأساسي. النسخ ممكن
        # يكون اسمها crowd_1..crowd_3 من غير ملف أساسي اسمه crowd، فبنجمعها
        # من الأسماء نفسها بدل ما نفترض وجود الأساس.
        fams = {}
        for name in sorted(self.sounds):
            base = self.base_of(name)
            if base != name:
                fams.setdefault(base, []).append(name)
        # الصوت الأساسي نفسه جزء من عائلته: من غيره النسخة الأساسية كانت
        # بتختفي من قايمة المرشحين أول ما تتحط أول نسخة زيادة.
        for base in list(fams):
            if base in self.sounds:
                fams[base] = [base] + fams[base]
        self.families = {k: v for k, v in fams.items() if len(v) > 1}
        if self.families:
            log('sfx families: %s' % ', '.join('%s(%d)' % (k, len(v))
                                               for k, v in sorted(self.families.items())))

    def base_of(self, key):
        """kick_3 -> kick. بيرجّع الاسم الأساسي لأي نسخة صوت."""
        if key in self.families:
            return key
        parts = key.rsplit('_', 1)
        if len(parts) == 2 and parts[1].isdigit():
            base = parts[0]
            if base in self.sounds or (base + '_1') in self.sounds:
                return base
        return key

    def set_config(self, volumes, mapping):
        """مستوى كل صوت وتعيينه، جايين من الإعدادات المحفوظة."""
        self.group_vol = {}
        for k, v in (volumes or {}).items():
            try:
                self.group_vol[k] = max(0.0, min(1.0, float(v)))
            except Exception:
                pass
        self.map = dict(mapping or {})

    def resolve(self, key):
        """الصوت اللي المفروض يتشغل فعلاً بعد تعيين اللاعب."""
        base = self.base_of(key)
        return self.map.get(base, base)

    def pick(self, key):
        """بيختار نسخة من الصوت، ومايكررش نفس النسخة مرتين ورا بعض."""
        fam = self.families.get(key)
        if not fam:
            return key
        # بسام عايز صوت واحد مختار لكل نوع، مش تبديل تلقائي: الاختيار
        # بتاعه هو اللي يتشغل كل مرة، والنسخ بتظهرله كمرشحين يختار منهم.
        chosen = self.map.get(key)
        if chosen and (chosen in self.sounds or chosen in self.families):
            return chosen if chosen in self.sounds else fam[0]
        return fam[0]

    def volume_of(self, key):
        """مستوى الصوت: إعداد خاص بالصوت ده، أو المستوى العام."""
        base = key
        if base not in self.group_vol:
            for fam in self.families:
                if key in self.families[fam]:
                    base = fam
                    break
        return max(0.0, min(1.0, float(self.group_vol.get(base, 1.0))))

    def loop(self, key, vol=0.5, pan=0.0):
        """صوت في الخلفية بيلف على نفسه (أرضية الملعب والجمهور)، بمكان في الستيريو."""
        snd = self.sounds.get(key)
        if not snd:
            return None
        v = max(0.0, min(1.0, vol * self.vol))
        left = v * max(0.0, min(1.0, 1.0 - pan))
        right = v * max(0.0, min(1.0, 1.0 + pan))
        try:
            ch = snd.play(loops=-1)
            if ch is not None:
                ch.set_volume(left, right)
            return ch
        except Exception:
            return None

    def loop_on(self, index, key, vol=0.5, pan=0.0):
        """صوت خلفية بيلف على نفسه على قناة محجوزة بعينها، مايتشالش."""
        snd = self.sounds.get(key)
        if not snd:
            return None
        v = max(0.0, min(1.0, vol * self.vol))
        left = v * max(0.0, min(1.0, 1.0 - pan))
        right = v * max(0.0, min(1.0, 1.0 + pan))
        try:
            ch = pygame.mixer.Channel(index)
            ch.play(snd, loops=-1)
            ch.set_volume(left, right)
            return ch
        except Exception as exc:
            log('loop_on fail %s: %r' % (key, exc))
            return None

    def play(self, key, pan=0.0, vol=1.0):
        key = self.resolve(key)
        snd = self.sounds.get(self.pick(key))
        if not snd:
            return None
        left, right = equal_power(pan)
        # النجيلة المبلولة بتمتص صوت الكورة: نفس الضربة على أرض مبلولة أهدى.
        # ده بيتحسب هنا مرة واحدة لكل أصوات الكورة (kick/ball) بدل ما يتكرر
        # في كل مكان بتنضرب فيه كورة.
        if key.startswith(('kick', 'ball')):
            vol = vol * (1.0 - 0.25 * max(0.0, min(1.0, getattr(self, 'wet', 0.0))))
        v = max(0.0, min(1.0, vol * self.vol * self.volume_of(key)))
        ch = snd.play()
        if ch is None:
            return None
        try:
            ch.set_volume(left * v, right * v)
        except Exception:
            pass
        return ch


class Tones:
    """نغمات مولّدة بـ numpy: نغمة الكورة، وتنبيه الاستقبال."""

    BANDS = [(4, 880), (8, 740), (14, 620), (22, 520), (32, 440), (45, 370), (10 ** 9, 300)]

    def __init__(self):
        self.sounds = {}
        self.channel = None
        self.band = None
        self.ok = False
        try:
            import numpy as np
        except Exception:
            log('tones off: no numpy')
            return
        if not pygame.mixer.get_init():
            return
        try:
            self.sounds['ping'] = self._make(1180, 0.11, 0.5)
            self.sounds['behind'] = self._make(155, 0.10, 0.42)
            # خطوط الملعب: نص الملعب نغمة، وحدود المنطقة نغمة أعلى شوية
            self.sounds['line_half'] = self._make(660, 0.09, 0.34)
            self.sounds['line_box'] = self._make(990, 0.09, 0.34)
            for _, hz in self.BANDS:
                self.sounds[hz] = self._make(hz, 0.34, 0.30)
            self.ok = True
        except Exception as exc:
            log('tones fail: %s' % exc)

    def _make(self, hz, dur, amp):
        import numpy as np
        n = int(SR * dur)
        t = np.arange(n) / SR
        wav = np.sin(2 * np.pi * hz * t) * amp
        fade = max(1, int(SR * 0.02))
        env = np.ones(n)
        env[:fade] = np.linspace(0, 1, fade)
        env[-fade:] = np.linspace(1, 0, fade)
        pcm = (wav * env * 32767).astype(np.int16)
        stereo = np.ascontiguousarray(np.stack([pcm, pcm], axis=1))
        return pygame.sndarray.make_sound(stereo)

    def line_cue(self, which, pan=0.0, vol=1.0):
        """تكة قصيرة لما الكورة تعدي خط: نص الملعب أو حدود المنطقة."""
        if not self.ok:
            return False
        snd = self.sounds.get(which)
        if snd is None:
            return False
        gl, gr = equal_power(pan)
        try:
            ch = snd.play()
            if ch is None:
                return False
            ch.set_volume(gl * vol, gr * vol)
            return True
        except Exception as exc:
            log('line cue failed: %r' % (exc,))
            return False

    def band_for(self, dist):
        for limit, hz in self.BANDS:
            if dist < limit:
                return hz
        return self.BANDS[-1][1]

    def set_ball(self, dist, pan, vol=1.0):
        """نغمة مستمرة: بتعلى وترفع ترددها كل ما الكورة تقرب."""
        if not self.ok:
            return
        hz = self.band_for(dist)
        gl, gr = equal_power(pan)
        if hz != self.band:
            if self.channel is not None:
                self.channel.stop()
            self.channel = self.sounds[hz].play(loops=-1)
            self.band = hz
        if self.channel is not None:
            near = max(0.0, min(1.0, 1.0 - dist / 45.0))
            v = max(0.02, min(1.0, (0.25 + 0.75 * near) * vol))
            self.channel.set_volume(gl * v, gr * v)

    def stop_ball(self):
        if self.channel is not None:
            self.channel.stop()
        self.channel = None
        self.band = None

    def thud(self, pan=0.0, vol=1.0):
        """نقرة واطية معناها الحاجة وراك، مش قدامك."""
        if not self.ok or 'behind' not in self.sounds:
            return
        gl, gr = equal_power(pan)
        ch = self.sounds['behind'].play()
        if ch is not None:
            ch.set_volume(gl * vol, gr * vol)

    def ping(self, pan=0.0, vol=1.0):
        if not self.ok:
            return
        gl, gr = equal_power(pan)
        ch = self.sounds['ping'].play()
        if ch is not None:
            ch.set_volume(gl * vol, gr * vol)

    def tick(self, power, pan=0.0, vol=0.5):
        """تكة بتعلى مع قوة الضغط: انت بتشحن التسديدة قد إيه."""
        if not self.ok:
            return
        power = max(0.0, min(1.0, power))
        hz = min(880, max(300, int(300 + power * 580)))
        best = min(self.BANDS, key=lambda b: abs(b[1] - hz))[1]
        gl, gr = equal_power(pan)
        ch = self.sounds[best].play()
        if ch is not None:
            ch.set_volume(gl * vol, gr * vol)


class CommRenderer:
    """تسجيل جمل التعليق في خيط لوحده: اللعب مايقفش مستني صوت المعلق."""

    def __init__(self, comm):
        self.comm = comm
        self.q = queue.Queue()
        self.ready = {}
        self.pending = set()
        self.lock = threading.Lock()
        self.errors = 0
        self.renders = 0
        self.seconds = 0.0
        self.t = threading.Thread(target=self._run, daemon=True)
        self.t.start()

    def request(self, line):
        with self.lock:
            if line in self.ready or line in self.pending:
                return
            self.pending.add(line)
        self.q.put(line)

    def take(self, line):
        with self.lock:
            return self.ready.pop(line, None)

    def _run(self):
        while True:
            line = self.q.get()
            path = None
            t0 = time.perf_counter()
            try:
                path = self.comm.render_to_wav(line)
            except Exception:
                self.errors += 1
            self.seconds += max(0.0, time.perf_counter() - t0)
            self.renders += 1
            with self.lock:
                self.pending.discard(line)
                if path:
                    self.ready[line] = path
                    if len(self.ready) > 400:
                        try:
                            self.ready.pop(next(iter(self.ready)))
                        except Exception:
                            pass


# ---------- البيانات ----------

def ar_num(n):
    """الأرقام باللغة الحالية: كلام عربي، أو أرقام عادية."""
    return L.num(n)


def _ar_num_words(n):
    n = int(n)
    if n == 0:
        return 'صفر'
    ones = ['', 'واحد', 'اتنين', 'تلاتة', 'أربعة', 'خمسة', 'ستة', 'سبعة', 'تمانية', 'تسعة']
    if n < 10:
        return ones[n]
    teens = {10: 'عشرة', 11: 'حداشر', 12: 'اتناشر', 13: 'تلتاشر', 14: 'أربعتاشر',
             15: 'خمستاشر', 16: 'ستاشر', 17: 'سبعتاشر', 18: 'تمانتاشر', 19: 'تسعتاشر'}
    if n < 20:
        return teens[n]
    tens = ['', '', 'عشرين', 'تلاتين', 'أربعين', 'خمسين', 'ستين', 'سبعين', 'تمنين', 'تسعين']
    if n < 100:
        t, o = divmod(n, 10)
        return tens[t] + (' و' + ones[o] if o else '')
    h, rest = divmod(n, 100)
    head = {1: 'مية', 2: 'ميتين'}.get(h, ones[h] + ' مية')
    return head + (' و' + ar_num(rest) if rest else '')


def added_line(sec):
    """وقت بدل الضايع بالكلام: دقايق لو دقيقة أو أكتر، ثواني لو أقل.

    الماتشات القصيرة (١٠ دقايق) الوقت البدل فيها ١٥-٣٠ ثانية، وكانت اللعبة
    تقول «صفر دقايق».
    """
    sec = float(sec or 0.0)
    if sec < 60.0:
        return 'وقت بدل ضايع: %s ثانية.' % ar_num(int(round(sec)))
    return 'وقت بدل ضايع: %s دقايق.' % ar_num(int(round(sec / 60.0)))


def load_squads():
    path = os.path.join(DATA, 'squads.json')
    if not os.path.exists(path):
        return {}
    try:
        with open(path, encoding='utf-8') as fh:
            data = json.load(fh)
    except Exception as exc:
        log('squads fail: %s' % exc)
        return {}
    # أسماء الأندية المنشورة بأربع لغات: بتتسجل عشان الكلام يطلع بلغة الواجهة
    try:
        for league in (data.get('leagues') or {}).values():
            for team in (league.get('teams') or []):
                L.register_names(team.get('name'), team.get('names'))
    except Exception as exc:
        log('names fail: %s' % exc)
    return data


# ---------- اللعبة ----------

FORMS = ['442', '433', '352', '532']
FORM_LABEL = {'442': 'أربعة أربعة اتنين', '433': 'أربعة تلاتة تلاتة',
              '352': 'تلاتة خمسة اتنين', '532': 'خمسة تلاتة اتنين'}


def form_name(form):
    """اسم أي تشكيل: جاهز بمفتاحه، أو اللي بناه اللاعب باسمه."""
    if isinstance(form, dict):
        return form.get('name') or 'تشكيلتي'
    return FORM_LABEL.get(form, str(form))
PLANS = ['def', 'bal', 'att']
PLAN_LABEL = {'def': 'دفاعي', 'bal': 'متوازن', 'att': 'هجومي'}
LEVELS = ['سهل', 'متوسط', 'صعب']
LENGTHS = [('عشر دقايق', 10), ('عشرين دقيقة', 20), ('تلاتين دقيقة', 30),
           ('تسعين دقيقة', 90)]
TEMPOS = [('هادي', 0.55), ('عادي', 0.7), ('سريع', 0.85)]
PRESSURE_RANGE = 12.0   # مسافة الضغط بالمتر: أقرب من كده النداء بيعلى


# (الاسم، علو الجمهور، علو الأجواء، صدى/اتساع الصوت)
# أرض الملعب: جاف، مبلول، مطر. بيفرق في سرعة الكورة والارتداد فعلاً
WEATHER_LABEL = ('ناشفة', 'مبلولة', 'مطر')
WEATHER_NOTE = ('الكورة بتقف أسرع على النجيلة الناشفة.',
                'الكورة بتزحلق أطول شوية على النجيلة المبلولة.',
                'المطر بيخلي الكورة تجري أسرع بكتير وبتزحلق من رجل اللاعيبة.')
WEATHER_WET = (0.0, 0.5, 1.0)

STADIUMS = [('ملعب كبير', 1.0, 1.0, 1.0), ('ملعب صغير', 0.78, 0.9, 0.55),
            ('ملعب مفتوح', 1.15, 1.1, 1.45)]
TRAIN_ROWS = ['من غير مدافعين', 'مدافع واحد', 'مدافعين', 'تلات مدافعين',
              'أربع مدافعين', 'خمس مدافعين']


class Game:
    def __init__(self):
        self.settings = self.load_settings()
        self.archive = EX.load(os.path.join(BASE, 'matches.json'), [])
        self.ach = EX.load(os.path.join(BASE, 'achievements.json'), {'got': {}})
        self.key_wait = False
        self.charge = {}            # الأزرار اللي بتتشحن: الزرار -> وقت ما اتدوس
        self.held_mods = set()      # أزرار التعديل المضغوطة: كيو وإف
        self.combo_used = False     # كيو استخدمت في تركيبة، مش تغيير لاعب
        self.charge_cool = 0.0
        self.build_keycodes()
        self.apply_rules()
        self.career = self.load_career()
        self.kits = self.load_kits()
        self.spk = speechmod.Speech(mode=self.settings.get('voice', 'auto'))
        self.comm = speechmod.Commentator(volume=self.settings.get('vol_comm', 0.8),
                                          language=self.settings.get('lang', 'ar'))
        # مفتاح التعليق الأونلاين بتاع المستخدم نفسه، لو حطه. مفيش مفتاح = مفيش نت.
        try:
            self.comm.set_online_key(self.settings.get('online_key', ''))
        except Exception as exc:
            filelog('online key at startup failed: %r' % (exc,))
        self.comm_probe = None
        try:
            self.comm.set_rate(int(self.settings.get('comm_rate', 0)))
        except Exception as exc:
            filelog('comm rate at startup failed: %r' % (exc,))
        self.pad = None
        self.pad_was = {}
        self.setup_pad()
        self.bed = None
        self.spk.set_rate(self.settings.get('speech_rate', 1))
        self.spk.set_language(self.settings.get('lang', 'ar'))
        self.sfx = Sfx()
        try:
            self.mixer_info = self.ensure_stereo()
            filelog('mixer: %r' % (self.mixer_info,))
        except Exception as exc:
            self.mixer_info = {'ok': False, 'error': repr(exc)}
            filelog('mixer check failed: %r' % (exc,))
        self.sfx.set_config(self.settings.get('sfx_vol'), self.settings.get('sfx_map'))
        self.tones = Tones()
        self.reader_gap = 0.0
        self.reader_last = ''
        self.ping_cool = 0.0
        self.squads = load_squads()
        self.screen = 'menu'
        self.idx = 0
        self.running = True
        self.league = 0
        self._league_saved = None
        self.team = 0
        self.opp = 0
        self.form = '442'
        self.plan = 'bal'
        self.match = None
        self.pause_idx = 0
        self.sub_stage = 0
        self.sub_bench_idx = 0
        self.progress = lg.Progress(os.path.join(BASE, 'progress.json'))
        # الدوري المختار محفوظ: اللعبة تفتح على نفس الدوري اللي اختاره
        try:
            lid = self.settings.get('league')
            for i, (key, _name) in enumerate(self.leagues()):
                if key == lid:
                    self.league = i
                    break
            filelog('league restored: %s idx %s' % (lid, self.league))
        except Exception as exc:
            filelog('league restore failed: %r' % (exc,))
        self.season = None
        self.cup = None
        self.champ = None
        self.match_mode = None
        self.list_items = []
        self.list_back = 'season'      # القايمة اللي بترجع لها شاشة الجدول أو النتايج
        self.subs_back = 'pause'       # شاشة التبديلات بترجع لمين
        self.settings_back = 'menu'    # الإعدادات بترجع لمين
        self.pen = None
        self.load_progress()
        self.last_tick = 0.0

    # -- الموسم والكأس --

    def league_team_list(self):
        return [{'id': t['id'], 'name': t['name']} for t in self.league_teams()]

    def load_progress(self):
        d = self.progress.load()
        if d.get('season'):
            try:
                self.season = lg.Season.from_dict(d['season'])
            except Exception as exc:
                log('season load fail: %s' % exc)
        if d.get('cup'):
            try:
                self.cup = lg.Cup.from_dict(d['cup'])
            except Exception as exc:
                log('cup load fail: %s' % exc)
        if d.get('champ'):
            try:
                self.champ = lg.ChampionsCup.from_dict(d['champ'])
            except Exception as exc:
                log('champ load fail: %s' % exc)

    def save_progress(self):
        d = {}
        if self.season:
            d['season'] = self.season.to_dict()
        if self.cup:
            d['cup'] = self.cup.to_dict()
        if self.champ:
            d['champ'] = self.champ.to_dict()
        self.progress.save(d)

    def name_of(self, tid):
        for t in self.league_teams():
            if t['id'] == tid:
                return t['name']
        x = self.find_team(tid)
        if x is not None:
            return x['team'].get('name', tid)
        return tid

    def open_captain(self):
        """اختيار الكابتن في مكانه الطبيعي: بعد ما تختار فريقك، قبل الخصم."""
        self.screen = 'captain'
        self.idx = 0
        team = self.team_obj()
        cur = self.settings.get('captain', 9)
        players = team.get('players') or []
        name = players[cur]['name'] if 0 <= cur < len(players) else ''
        self.say('الكابتن دلوقتي ' + (name or 'مش متحدد') + '. اختار كابتن فريقك، أو إنتر على «كمّل زي ما هو».')
        self.announce_row()

    def captain_items(self):
        team = self.team_obj()
        players = (team.get('players') or [])[:11]
        rows = ['كابتن: %s، رقم %s' % (L.player_name(p), ar_num(p.get('num', 0)))
                for p in players]
        rows.append('كمّل زي ما هو')
        return rows

    def captain_activate(self):
        rows = self.captain_items()
        label = rows[self.idx] if self.idx < len(rows) else ''
        if label == 'كمّل زي ما هو':
            self.go('opp')
            return
        players = (self.team_obj().get('players') or [])[:11]
        if self.idx < len(players):
            self.settings['captain'] = self.idx
            self.save_settings()
            p = players[self.idx]
            self.say('الكابتن بقى ' + p.get('name', '') + '، رقم ' + ar_num(p.get('num', 0)) + '.')
        self.go('opp')

    def pick_league(self, idx):
        """اختيار الدوري: بيغيّر فرق اللعبة كلها، وبيصفّر اختيار الفريق والخصم."""
        leagues = self.leagues()
        if not leagues:
            return
        idx = max(0, min(int(idx), len(leagues) - 1))
        self.league = idx
        self.team = 0
        self.opp = 0
        self.settings['team_id'] = None
        self.settings['opp_id'] = None
        self.season = None
        self.cup = None
        self.champ = None
        lid, name = leagues[idx]
        self.settings['league'] = lid
        self.save_settings()
        self.save_progress()
        if self.apply_comp_settings():
            self.say('إعدادات المسابقة: ' + self.comp_settings_line() + '.')
        self.say('الدوري بقى ' + name + '، فيه ' + ar_num(len(self.league_teams())) + ' فريق.')

    def open_season(self):
        if not self.season:
            self.season = lg.Season(self.league_team_list(), self.team_obj()['id'])
            self.save_progress()
            self.say('بدأنا موسم جديد في ' + self.leagues()[self.league][1] + '.')
        self.screen = 'season'
        self.idx = 0
        self.announce_row()

    def open_cup(self):
        if not self.cup:
            self.cup = lg.Cup(self.league_team_list(), self.team_obj()['id'])
            self.save_progress()
            self.say('بدأنا كأس جديد.')
        self.screen = 'cup'
        self.idx = 0
        self.announce_row()

    def champ_team_list(self, limit=16):
        """فرق كأس الأبطال: فريقي + أقوى الفرق الأوروبية من البطولات المتاحة."""
        me = self.team_obj()
        pool = []
        seen = {me['id']}
        for lid in ('ucl', 'en', 'es', 'it', 'de'):
            for t in self.league_teams(lid):
                if t['id'] in seen:
                    continue
                seen.add(t['id'])
                pool.append({'id': t['id'], 'name': t['name']})
        out = [{'id': me['id'], 'name': me['name']}] + pool
        return out[:limit]

    def open_champ(self):
        if not self.champ:
            self.champ = lg.ChampionsCup(self.champ_team_list(), self.team_obj()['id'])
            self.save_progress()
            self.say('بدأنا كأس الأبطال: ١٦ فريق، أربع مجموعات، وبعدين ربع ونص نهائي ونهائي.')
        self.screen = 'champ'
        self.idx = 0
        self.announce_row()

    def pan_sign(self):
        """اتجاه الاستريو: بيتعكس لما الفرقتين يبدلوا المرامي في نص الماتش."""
        m = getattr(self, 'match', None)
        return getattr(m, 'pan_sign', 1.0) if m is not None else 1.0

    def cast_tense(self, m, dt):
        """قرب المرمى: تنبيه وضغط في الكلام زي المعلق الحقيقي، من غير تكرار."""
        self.cast_tense_at = max(0.0, getattr(self, 'cast_tense_at', 0.0) - dt)
        self.cast_chance_at = max(0.0, getattr(self, 'cast_chance_at', 0.0) - dt)
        self.cast_time_at = max(0.0, getattr(self, 'cast_time_at', 0.0) - dt)
        if self.cast_tense_at > 0:
            return
        b = m.ball
        owner = b.get('owner')
        # قربك انت من المرمى، حتى لو الكورة مع حد تاني
        me = m.controlled_player() if hasattr(m, 'controlled_player') else None
        # فرصة حقيقية: انت شايل الكورة ومفيش خصم قريب منك وقريب من المرمى
        if me is not None and owner is not None and owner is me and getattr(self, 'cast_chance_at', 0.0) <= 0:
            try:
                opp = min((math.hypot(q.x - me.x, q.y - me.y) for q in m.players[1]), default=99.0)
            except Exception:
                opp = 99.0
            if opp > 7.0 and (m.opp_goal_x - me.x) * m.dir < 30.0:
                self.cast.feed({'kind': 'chance', 'who': me.name}, m.clock)
                self.cast_chance_at = 14.0
                self.cast_tense_at = 5.0
                return
        if me is not None:
            my_near = (m.opp_goal_x - me.x) * m.dir
            if my_near < 22.0 and (owner is None or owner.side == 0):
                self.cast.feed({'kind': 'tension', 'who': me.name}, m.clock)
                self.cast_tense_at = 6.0
                return
        if owner is None:
            return
        # آخر الدقايق: المعلق بيقول الوقت والنتيجة زي أي معلق
        if getattr(self, 'cast_time_at', 0.0) <= 0 and m.clock > m.minutes * 60 * 0.8:
            state = 'level'
            if m.score[0] < m.score[1]:
                state = 'behind'
            elif m.score[0] > m.score[1]:
                state = 'ahead'
            self.cast.feed({'kind': 'time', 'state': state}, m.clock)
            self.cast_time_at = 90.0
        # سكوت طويل: بيوصف الحالة العامة زي معلق راديو، من غير ما يزحم
        idle = m.clock - getattr(self.cast, 'last_at', -99.0)
        if idle > 9.0 and self.cast.density >= 2:
            self.cast.feed({'kind': 'flow', 'team': m.names[owner.side],
                            'zone': m._zone_key()}, m.clock)
            self.cast_tense_at = 4.0
            return
        if owner.side == 0:
            near = (m.opp_goal_x - b['x']) * m.dir
            if near < 28.0:
                self.cast.feed({'kind': 'tension', 'who': owner.name}, m.clock)
                self.cast_tense_at = 6.0
        else:
            near = (b['x'] - m.my_goal_x) * m.dir
            if near < 30.0:
                self.cast.feed({'kind': 'warn', 'who': owner.name}, m.clock)
                self.cast_tense_at = 7.0

    def say_next_fixture(self, which):
        """بعد ما تعدّي: يقول الدور الجاي والخصم، عشان تعرف تستعد."""
        try:
            if which == 'champ' and self.champ:
                fx = self.champ.next_fixture()
                if fx:
                    self.say('اللي جاي: ' + self.champ_stage_label(fx['round'], fx['stage']) +
                             ' ضد ' + self.champ.name_of(fx['opp']) + '.')
            elif which == 'cup' and self.cup:
                fx = self.cup.next_fixture()
                if fx:
                    self.say('اللي جاي: الدور ' + ar_num(fx['round']) + ' ضد ' +
                             self.cup.name_of(fx['opp']) + '.')
        except Exception as exc:
            log('say_next_fixture fail: %s' % exc)

    def champ_stage_label(self, rnd, stage):
        if stage == 'group':
            return 'الجولة ' + ar_num(rnd) + ' من المجموعات'
        return {4: 'ربع النهائي', 5: 'نص النهائي', 6: 'النهائي'}.get(rnd, 'دور ' + ar_num(rnd))

    def champ_items(self):
        c = self.champ
        if not c:
            return ['ابدأ كأس الأبطال', 'رجوع']
        rows = []
        if c.finished():
            if c.champion == c.my_id:
                rows.append('كسبت كأس الأبطال!')
            else:
                rows.append('خرجت من كأس الأبطال')
        else:
            fx = c.next_fixture()
            if fx:
                rows.append('العب ' + self.champ_stage_label(fx['round'], fx['stage']) +
                            ' ضد ' + c.name_of(fx['opp']))
            else:
                rows.append('استنى نتيجة الدور')
        rows.append('ترتيب مجموعتي')
        rows.append('نتايجي')
        rows.append('كأس أبطال جديد')
        rows.append('رجوع')
        return rows

    def champ_activate(self):
        c = self.champ
        if not c:
            self.open_champ()
            return
        label = self.champ_items()[self.idx]
        if label == 'رجوع':
            self.go('menu')
        elif label == 'ترتيب مجموعتي':
            gid = c.group_of(c.my_id)
            lines = ['مجموعة ' + gid]
            for r in c.table_of(gid):
                lines.append('%s. %s، %s نقطة، %s ماتش، %s-%s' % (
                    ar_num(r['pos']), c.name_of(r['id']), ar_num(r['points']),
                    ar_num(r['played']), ar_num(r['gf']), ar_num(r['ga'])))
            self.list_items = lines
            self.list_back = 'champ'
            self.screen = 'table'
            self.idx = 0
            self.announce_row()
        elif label == 'نتايجي':
            lines = []
            for key, sc in sorted(c.results.items()):
                a, b = key.split('|')
                if c.my_id in (a, b):
                    lines.append('%s %s %s' % (c.name_of(a), '%s-%s' % (ar_num(sc[0]), ar_num(sc[1])),
                                               c.name_of(b)))
            self.list_items = lines or ['لسه مفيش']
            self.list_back = 'champ'
            self.screen = 'fixtures'
            self.idx = 0
            self.announce_row()
        elif label == 'كأس أبطال جديد':
            self.champ = lg.ChampionsCup(self.champ_team_list(), self.team_obj()['id'])
            self.save_progress()
            self.say('كأس أبطال جديد من الأول.')
            self.announce_row()
        elif label.startswith('العب'):
            fx = c.next_fixture()
            if not fx:
                return
            self.match_mode = 'champ'
            self.start_match(opp_id=fx['opp'])

    def season_items(self):
        s = self.season
        if not s:
            return ['ابدأ موسم', 'رجوع']
        rows = []
        if s.finished():
            pos = s.my_position()
            rows.append('الموسم خلص. مركزك ' + ar_num(pos['pos'] if pos else 0) +
                        ' بـ' + ar_num(pos['points'] if pos else 0) + ' نقطة')
        else:
            fx = s.next_fixture()
            rows.append('العب الجولة ' + ar_num(fx['round']) + ' ضد ' + self.name_of(fx['opp']))
        rows.append('الترتيب')
        rows.append('مبارياتي')
        rows.append('موسم جديد')
        rows.append('رجوع')
        return rows

    def cup_items(self):
        c = self.cup
        if not c:
            return ['ابدأ كأس', 'رجوع']
        rows = []
        if c.finished():
            rows.append('الكأس خلص. ' + ('كسبت الكأس!' if c.champion == c.my_id else 'خرجت من الكأس'))
        else:
            fx = c.next_fixture()
            rows.append('العب دور ' + ar_num(fx['round']) + ' ضد ' + self.name_of(fx['opp'])
                        if fx else 'استنى نتيجة الدور')
        rows.append('نتايجي')
        rows.append('كأس جديد')
        rows.append('رجوع')
        return rows

    def table_lines(self):
        rows = self.season.table() if self.season else []
        return ['%s. %s، %s نقطة، لعب %s' % (ar_num(r['pos']), r['name'],
                                            ar_num(r['points']), ar_num(r['played']))
                for r in rows]

    def my_fixtures_lines(self):
        s = self.season
        if not s:
            return []
        out = []
        for ri, rnd in enumerate(s.rounds):
            for a, b in rnd:
                if s.my_id in (a, b):
                    opp = b if a == s.my_id else a
                    res = s.results.get(a + '|' + b)
                    line = 'جولة ' + ar_num(ri + 1) + ' ضد ' + self.name_of(opp)
                    if res:
                        mine = res[0] if a == s.my_id else res[1]
                        theirs = res[1] if a == s.my_id else res[0]
                        line += '، خلصت ' + ar_num(mine) + ' مقابل ' + ar_num(theirs)
                    out.append(line)
        return out

    # -- الإعدادات المحفوظة --

    def load_settings(self):
        base = {'level': 1, 'length': 3, 'tempo': 1, 'crowd': 0.7,
                'commentary': True, 'music': True, 'pan_width': 1.0, 'voice': 'auto',
                'ball_tone': True, 'reader': True, 'reader_silence': 1, 'speech_rate': 1, 'sentence': 1,
                'vol_my': 0.7, 'vol_opp': 0.7, 'vol_comm': 0.8, 'lang': 'ar',
                'sfx_vol': {}, 'sfx_map': {}, 'keys': {}, 'verbosity': 1,
                'comm_style': 0, 'comm_density': 2, 'adaptive': True, 'pen_count': 5, 'ref_strict': 1,
                'offside': True, 'keeper_level': 1, 'first_run': False, 'radar': False, 'pressure': True,
                'weak_device': False, 'fav_lineup': {}, 'comm_via_reader': True,
                'stadium': len(STADIUMS), 'night': False, 'weather': 0,
                'score_alert': True, 'pass_assist': True,
                'gamepad': True, 'captain': 9, 'training_def': 2,
                'frontback': True, 'comm_rate': 0, 'comm_heat': 1, 'audio_device': '', 'per_comp': {},
                'comm2': 0, 'comm2_voice': '', 'comm_voice': 'auto',
                'league': 'eg'}
        path = os.path.join(BASE, 'settings.json')
        saved = {}
        try:
            with open(path, encoding='utf-8') as fh:
                saved = json.load(fh)
            if isinstance(saved, dict):
                base.update({k: v for k, v in saved.items() if k in base})
        except Exception:
            saved = {}
        # 2.8.0 نشرت ملف إعدادات فيه voice=game، وكان ملف تجربتي أنا مش
        # إعداد بسام. النتيجة إن كل الكلام راح على مسار واحد ميت (باورشل)
        # وNVDA عمره ما اتطلب منه ينطق، فاللعبة سكتت من أول لحظة. بنصلّح
        # المفتاح ده مرة واحدة، وأي إعدادات تانية بتاعته بتفضل زي ما هي.
        try:
            old_ver = int(saved.get('settings_version', 0) or 0)
        except Exception:
            old_ver = 0
        if base.get('voice') not in (None, 'auto') and old_ver < 287:
            filelog('settings repair: saved voice mode was %r (my test file shipped by mistake '
                    'in 2.8.0), resetting it to auto' % (base.get('voice'),))
            base['voice'] = 'auto'
        if old_ver < 288:
            # بسام طلب إن الملاعب تتغير من ماتش لماتش زي الكورة الحقيقية
            if int(base.get('stadium', 0) or 0) < len(STADIUMS):
                base['stadium'] = len(STADIUMS)
            filelog('settings: stadium -> auto per match')
        base['settings_version'] = 288
        L.set_lang(base.get('lang', 'ar'))
        if FORCE_VOICE in ('auto', 'sr', 'game'):
            base['voice'] = FORCE_VOICE
            filelog('voice forced from command line: %s' % FORCE_VOICE)
        # وضع الصوت المحفوظ هو أول حاجة لازم تبان في اللوج: لو الإعداد ده
        # اتغير قبل كده، كل الكلام بيروح لمسار واحد وممكن اللعبة تسكت.
        filelog('settings: voice=%s lang=%s commentary=%s vol_comm=%.2f' % (
            base.get('voice'), base.get('lang'), base.get('commentary'), base.get('vol_comm', 0)))
        if base.get('voice') not in ('auto', None):
            filelog('WARNING: saved voice mode is %r, not auto - all speech goes to that path first'
                    % (base.get('voice'),))
        return base

    def save_settings(self):
        # الفحص الذاتي (--selftest) بيلف على الشاشات وبيغيّر إعدادات: مش مسموح
        # إنه يكتب على إعدادات اللاعب الحقيقية.
        if '--selftest' in sys.argv:
            return
        try:
            self.settings['settings_version'] = 288
            with open(os.path.join(BASE, 'settings.json'), 'w', encoding='utf-8') as fh:
                json.dump(self.settings, fh, ensure_ascii=False, indent=1)
        except Exception as exc:
            log('settings save fail: %s' % exc)

    # -- الكلام والصوت --

    def say(self, text):
        self.spk.say(L.tr(text))

    def commentator_probe(self, force=False):
        """قياس مرة واحدة: هل صوت المعلق بيطلّع كلام فعلاً على الجهاز ده؟"""
        if self.comm_probe is not None and not force:
            return self.comm_probe
        try:
            res = self.comm.render_check()
        except Exception as exc:
            res = {'ok': False, 'error': repr(exc), 'seconds': 0.0, 'peak': 0, 'rms': 0.0,
                   'backend': '؟', 'voice': '', 'path': ''}
        self.comm_probe = res
        self.settings['comm_probe'] = res
        try:
            filelog('commentator probe: ' + json.dumps(res, ensure_ascii=False))
        except Exception:
            pass
        return res

    def comm_voice_usable(self):
        """صوت المعلق المضموم بيتستخدم بس لو المحرك جاهز فعلاً.

        مفيش أي انتظار هنا: المحرك مش جاهز = بنتكلم بقارئ الشاشة على طول.
        """
        try:
            if not self.comm.piper_ready():
                return False
        except Exception:
            return False
        return bool(self.commentator_probe().get('ok'))

    COMM_WAIT = 1.6          # أقصى وقت نستنى فيه صوت الجملة قبل ما نعديها

    def comm_flush(self, why=''):
        """لحظة كبيرة (جون/نص الماتش/النهاية): بنفرّغ الطابور عشان مايتقالش كلام قديم بعدها."""
        try:
            if getattr(self, 'cast', None):
                self.cast.queue = []
            self.comm_pending = None
            if why:
                filelog('comm queue flushed: %s' % why)
        except Exception as exc:
            filelog('comm flush failed: %r' % (exc,))

    # مدة الجملة المقاسة: ٤٥ جملة حقيقية من ماتش، اتسجلت بنفس الصوت والمكنة
    # اللي في اللعبة (ar_JO-kareem-low): المدة بالثواني = 0.68 + 0.089 × حرف،
    # متوسط الخطأ ٠٫٣ ثانية. أطول جملة ٥٫٨ ثانية، وأقصرها ١٫٢.
    COMM_SEC_BASE = 0.68
    COMM_SEC_PER_CHAR = 0.089

    def comm_line_seconds(self, line):
        """الجملة دي هتاخد قد إيه في السماع، من القياس مش من التخمين."""
        try:
            est = self.COMM_SEC_BASE + self.COMM_SEC_PER_CHAR * len(line or '')
        except Exception:
            return 2.5
        return max(1.2, min(7.0, est))

    def comm_queue_line(self, line):
        """جملة جديدة من المعلق: لو الصوت جاهز يتشغل، وإلا يتحضّر في الخلفية."""
        if not self.settings.get('commentary'):
            return
        # القارئ بيسكت لحد ما الجملة دي تخلص: المدة من القياس، مش رقم ثابت
        if self.match is not None:
            self.comm_until = self.match.clock + self.comm_line_seconds(line)
        if self.comm_play_ready(line):
            return
        if self.comm_request(line):
            self.comm_play_ready(line)
            return
        self.comm_pending = (line, time.time())

    def comm_tick(self):
        """كل فريم: لو فيه جملة مستنية صوتها، نشغّلها أول ما يبقى جاهز."""
        pend = getattr(self, 'comm_pending', None)
        if not pend:
            return
        line, t0 = pend
        if self.comm_play_ready(line):
            self.comm_pending = None
            return
        if line in getattr(self, 'comm_failed', set()):
            # التسجيل فشل على الجهاز ده: نتكلم على طول بدل ما نسكت
            self.comm_pending = None
            self.say_comm(line)
            return
        if time.time() - t0 > self.COMM_WAIT:
            # الصوت اتأخر: جملة قد كده مبقاش ليها معنى، فبنسيبها بدل ما نوقف اللعب
            self.comm_pending = None
            filelog('comm line dropped after %.1fs: %s' % (time.time() - t0, line[:40]))

    def comm_worker_start(self):
        """خيط واحد بيحضّر صوت المعلق في الخلفية: التسجيل بياخد وقت، ومش عايزينه يوقف اللعب."""
        import threading
        import queue as _queue
        if getattr(self, 'comm_thread', None):
            return
        self.comm_render_q = _queue.Queue()
        self.comm_ready = {}
        self.comm_failed = set()
        self.comm_inflight = set()
        self.comm_lock = threading.Lock()

        def work():
            while True:
                line = self.comm_render_q.get()
                if line is None:
                    return
                try:
                    path = self.comm.render_to_wav(line)
                except Exception as exc:
                    filelog('comm render thread failed: %r' % (exc,))
                    path = None
                with self.comm_lock:
                    if path:
                        self.comm_ready[line] = path
                    else:
                        self.comm_failed.add(line)
                    self.comm_inflight.discard(line)

        self.comm_thread = threading.Thread(target=work, daemon=True)
        self.comm_thread.start()

    def comm_request(self, line):
        """بيطلب تحضير جملة في الخلفية. بيرجع True لو جاهزة دلوقتي."""
        if not line:
            return False
        self.comm_worker_start()
        with self.comm_lock:
            if line in self.comm_ready:
                return True
            if line in self.comm_failed or line in self.comm_inflight:
                return False
            self.comm_inflight.add(line)
        self.comm_render_q.put(line)
        return False

    def comm_play_ready(self, line):
        """بيشغّل جملة اتحضّرت خلاص. بيرجع True لو اتشغلت."""
        self.comm_worker_start()
        with self.comm_lock:
            path = self.comm_ready.pop(line, None)
        if not path:
            return False
        try:
            snd = pygame.mixer.Sound(path)
            ch = snd.play()
            if ch is not None:
                v = max(0.0, min(1.0, self.settings.get('vol_comm', 0.8) * self.sfx.vol))
                ch.set_volume(v, v)
            self.comm_lines_played = getattr(self, 'comm_lines_played', 0) + 1
            return True
        except Exception as exc:
            filelog('comm play ready failed: %r' % (exc,))
            return False

    def say_comm(self, text):
        mode = self.settings.get('comm_voice', 'auto')
        style = int(self.settings.get('comm_style', 0) or 0)
        if style:
            text = text.replace('، ', '! ').replace('.', '!')
        if self.comm_speak(text, mode):
            return
        self.spk.say(L.tr(text))

    def espeak_usable(self):
        """الصوت المضموم جاهز؟ الفحص بيحصل مرة واحدة وبيسجّل النتيجة في اللوج."""
        try:
            if getattr(self, 'espeak', None) is None:
                self.espeak = speechmod.EspeakBackend()
                self.espeak_self = self.espeak.self_check()
                filelog('espeak bundled: ' + json.dumps(self.espeak_self, ensure_ascii=False))
            return bool((getattr(self, 'espeak_self', None) or {}).get('ok'))
        except Exception as exc:
            filelog('espeak check failed: %r' % (exc,))
            return False

    def comm_espeak_sound(self, line):
        """صوت المعلق المضموم: espeak-ng جوّه اللعبة، WAV في الذاكرة، قناة ٠."""
        try:
            if getattr(self, 'espeak', None) is None:
                self.espeak = speechmod.EspeakBackend()
                rep = self.espeak.self_check()
                filelog('espeak bundled: ' + json.dumps(rep, ensure_ascii=False))
                self.say_comm_bundled_state = rep
                if not rep.get('ok'):
                    return None
            wav = self.espeak.render(L.tr(line))
            import io as _io
            return pygame.mixer.Sound(file=_io.BytesIO(wav))
        except Exception as exc:
            filelog('espeak line failed: %r' % (exc,))
            self.espeak_fail = str(exc)[:120]
            return None

    def comm_speak(self, text, mode=None):
        """التعليق عن طريق مكسر اللعبة: نسجّل الجملة بصوت المعلق ونشغّلها كصوت.

        المكسر هو نفس المسار اللي بيوصّل صوت الجمهور والكورة، فاللي بيتقال
        بيتسمع فعلاً، وبصوت المعلق المختار ومستواه.
        """
        mode = mode or self.settings.get('comm_voice', 'auto')
        if mode == 'reader':
            return False
        if not (self.settings.get('commentary') and self.settings.get('vol_comm', 0.8) > 0.02):
            return False
        if mode == 'auto' and not (self.espeak_usable() or self.comm_voice_usable()):
            return False
        line = L.tr(text)
        if mode in ('game', 'auto'):
            snd_e = self.comm_espeak_sound(line)
            if snd_e is not None:
                try:
                    ch = pygame.mixer.Channel(0).play(snd_e)
                    if ch is not None:
                        v = max(0.0, min(1.0, self.settings.get('vol_comm', 0.8) * self.sfx.vol))
                        ch.set_volume(v, v)
                        self.comm_lines_played = getattr(self, 'comm_lines_played', 0) + 1
                        return True
                except Exception as exc:
                    filelog('espeak play failed: %r' % (exc,))
        snd = self.comm_mix_sound(line)
        if snd is not None:
            try:
                # القناة صفر محجوزة للمعلق: أصوات الملعب ماتقطعوش
                ch = pygame.mixer.Channel(0).play(snd)
                if ch is not None:
                    v = max(0.0, min(1.0, self.settings.get('vol_comm', 0.8) * self.sfx.vol))
                    ch.set_volume(v, v)
                    self.comm_lines_played = getattr(self, 'comm_lines_played', 0) + 1
                    return True
            except Exception as exc:
                filelog('comm mix play failed: %r' % (exc,))
        # لو التسجيل فشل، بنتكلم مباشرة بدل ما نسكت
        try:
            return bool(self.comm.say(line))
        except Exception as exc:
            filelog('commentator say failed: %r' % (exc,))
            return False

    def comm_stats_line(self):
        """سطر واحد في اللوج بيقول التعليق اشتغل قد إيه في الماتش ده."""
        st = getattr(self, 'comm_stat', None) or {}
        r = getattr(self, 'comm_renderer', None)
        mix = self.mixer_report()
        return ('comm stats: requested %d, played %d, skipped %d, renders %d, '
                'render seconds %.1f, errors %d, mixer %s' % (
                    st.get('req', 0), st.get('play', 0),
                    st.get('skip', 0), getattr(r, 'renders', 0),
                    getattr(r, 'seconds', 0.0), getattr(r, 'errors', 0),
                    '%dHz/%dch' % (mix.get('freq', 0), mix.get('channels', 0))
                    if mix.get('ok') else 'mono or missing'))

    def comm_mix_sound(self, line):
        """نسجّل الجملة مرة واحدة ونحفظها كصوت في المكسر."""
        st = getattr(self, 'comm_stat', None)
        if st is None:
            st = self.comm_stat = {'req': 0, 'skip': 0, 'play': 0}
        st['req'] = st.get('req', 0) + 1
        cache = getattr(self, 'comm_cache', None)
        if cache is None:
            cache = self.comm_cache = {}
        if line in cache:
            # آخر استخدام: الجملة اللي بتتقال كتير تفضل في الكاش
            cache[line] = cache.pop(line)
            st['play'] = st.get('play', 0) + 1
            return cache[line]
        rend = getattr(self, 'comm_renderer', None)
        if rend is None:
            rend = self.comm_renderer = CommRenderer(self.comm)
        path = rend.take(line)
        if not path:
            # مش متسجلة لسه: بنطلبها في الخيط ونكمّل اللعب من غير ما نستنى
            rend.request(line)
            st['skip'] = st.get('skip', 0) + 1
            return None
        try:
            snd = pygame.mixer.Sound(path)
        except Exception as exc:
            filelog('comm sound load failed: %r' % (exc,))
            return None
        if len(cache) >= 600:
            # مش بنفضّي الكاش في نص الماتش: بنشيل أقدم جملة واحدة بس
            try:
                cache.pop(next(iter(cache)))
            except Exception:
                cache.clear()
        cache[line] = snd
        st['play'] = st.get('play', 0) + 1
        info = getattr(self.comm, 'last_render', {}) or {}
        filelog('comm mix ready: %.2fs peak %s rms %s' % (
            float(info.get('seconds') or 0), info.get('peak'), info.get('rms')))
        return snd

    def say_ref(self, text):
        """الحكم: بيتقال دايماً، بصوت المعلق لو شغال، وإلا بقارئ الشاشة."""
        if self.comm_speak(text):
            return
        self.spk.say(L.tr(text))

    def stop_pitch_sounds(self):
        """وقفة الجون: بنسكّت أصوات الملعب الشغالة عشان الزئير يبان لوحده."""
        try:
            n = pygame.mixer.get_num_channels()
        except Exception:
            return 0
        stopped = 0
        for i in range(2, n):          # صفر للمعلق، وواحد للمعلق التاني
            try:
                ch = pygame.mixer.Channel(i)
                if ch.get_busy():
                    ch.stop()
                    stopped += 1
            except Exception:
                continue
        return stopped

    def mixer_report(self):
        """المكسر فتح ستيريو ولا مونو؟ الرقم ده هو اللي بيحدد لو الصوت ستيريو أصلاً."""
        try:
            init = pygame.mixer.get_init()
        except Exception as exc:
            return {'ok': False, 'error': repr(exc)}
        if not init:
            return {'ok': False, 'error': 'mixer not init'}
        freq, size, channels = init
        return {'ok': channels >= 2, 'freq': freq, 'size': size, 'channels': channels}

    def ensure_stereo(self):
        """لو المكسر فتح مونو، بنحاول نعيد فتحه ستيريو، وبنقول النتيجة."""
        rep = self.mixer_report()
        if rep.get('ok'):
            return rep
        filelog('mixer opened mono %r, trying to reopen stereo' % (rep,))
        try:
            pygame.mixer.quit()
            pygame.mixer.init(SR, -16, 2, 512)
            _widen_mixer()
        except Exception as exc:
            filelog('stereo reopen failed %r' % (exc,))
        after = self.mixer_report()
        after['was'] = rep
        return after

    KITS_FILE = os.path.join(BASE, 'data', 'kits.json')

    def load_kits(self):
        """ألوان الفرق المؤكدة بس. أي فريق مش هنا، ألوانه مش مؤكدة."""
        try:
            with open(self.KITS_FILE, encoding='utf-8') as fh:
                return (json.load(fh) or {}).get('clubs') or {}
        except Exception as exc:
            log('kits load fail: %s' % exc)
            return {}

    def kit_of(self, team_id):
        k = (getattr(self, 'kits', None) or {}).get(team_id)
        if not k or not k.get('verified'):
            return None
        return k

    def kit_line(self, team):
        """جملة ألوان الفريق، أو اعتراف صريح إنها مش مؤكدة."""
        k = self.kit_of((team or {}).get('id'))
        if not k:
            return '%s: ألوانه مش مؤكدة في البيانات.' % (team or {}).get('name', 'الفريق')
        return '%s: %s، والمصدر صفحة النادي.' % (k.get('name') or (team or {}).get('name', ''),
                                                 ' و'.join(k.get('home') or []))

    def say_kits(self):
        team = self.team_obj()
        self.say(self.kit_line(team) + ' ' + self.kit_line(self.opp_obj()))

    def weather_label(self):
        return WEATHER_LABEL[int(self.settings.get('weather', 0) or 0) % 3]

    def stadium_label(self):
        i = self.settings.get('stadium', len(STADIUMS))
        if i >= len(STADIUMS):
            return 'يتغير كل ماتش'
        return STADIUMS[i][0]

    def stadium_of_match(self):
        """ملعب الماتش: ثابت لو اللاعب اختار واحد، ومتغير كل ماتش زي الحقيقي."""
        i = self.settings.get('stadium', len(STADIUMS))
        if i < len(STADIUMS):
            return i
        return getattr(self, 'match_stadium', 0)

    # صافرة لكل موقف: بداية الماتش، نص الماتش، نهاية الماتش، خطأ، تسلل، جون عليك.
    # كل واحدة تسجيل مختلف، عشان الودن تعرف الموقف من غير كلام.
    WHISTLE = {'kickoff': 'whistle_1', 'half': 'whistle_3', 'full': 'whistle_8',
               'foul': 'whistle_2', 'offside': 'whistle_7', 'goal_against': 'whistle_4'}

    def goal_importance(self, m):
        """قد إيه الجون مهم من 0 لـ1: التعديل والفوز المتأخر أعلى من جون وانت كسبان بفارق كبير."""
        diff_now = m.score[0] - m.score[1]
        before = diff_now - 1                      # الفارق قبل الجون
        left = max(0.0, m.minutes * 60 - m.clock)
        imp = 0.35
        if before < 0:
            imp = 0.90                             # قلّص الفارق
        elif before == 0:
            imp = 0.80                             # تقدم أو تعادل
        elif before > 0:
            imp = 0.30
        if left <= 300:
            imp = min(1.0, imp + 0.25)             # آخر خمس دقايق: أي جون بيفرق
        elif left <= 900:
            imp = min(1.0, imp + 0.10)
        if before >= 2:
            imp = min(imp, 0.22)                   # كسبان بفارق كبير: عادي
        return round(max(0.0, min(1.0, imp)), 2)

    def whistle(self, kind, pan=0.0, vol=0.7):
        key = self.WHISTLE.get(kind, 'whistle')
        if key not in self.sfx.sounds:
            key = 'whistle'
        self.sfx.play(key, pan, vol)

    def set_bed(self):
        """أرضية الملعب: صوت ستيريو حقيقي بيلف في الخلفية على قد إعداد الجمهور."""
        if self.bed is not None:
            try:
                self.bed.stop()
            except Exception:
                pass
            self.bed = None
        if self.settings['crowd'] <= 0.02 or self.settings.get('weak_device'):
            return
        st = STADIUMS[self.stadium_of_match() % len(STADIUMS)]
        vol = 0.42 * self.settings['crowd'] * st[2]
        if self.settings.get('night'):
            vol *= 0.8
        # تسجيلين مختلفين على الجنبين: كل ودن بتسمع جمهور مختلف شوية،
        # وده اللي بيدي إحساس الملعب الواسع بدل صوت واحد في النص.
        second = next((k for k in ('crowd_3', 'crowd_4', 'crowd_2', 'crowd_5', 'crowd_1')
                       if k in self.sfx.sounds and k != 'crowd_wide'), None)
        # صدى الملعب: الملعب الكبير بيفرش الصوت على الجنبين، والصغير بيلمّه في النص
        spread = 0.30 + 0.30 * st[3] if len(st) > 3 else 0.55
        spread = max(0.0, min(0.95, spread))
        pairs = (('crowd_wide', -spread), (second, spread)) if second else (('crowd_wide', 0.0),)
        self.bed_layers = []
        self.bed_vols = []
        for i, (key, pan) in enumerate(pairs):
            layer_vol = vol * (0.75 if len(pairs) > 1 else 1.0)
            ch = self.sfx.loop_on(2 + i, key, layer_vol, pan)
            if ch is not None:
                self.bed_vols.append(layer_vol)
            if ch is not None:
                self.bed_layers.append(ch)
        self.bed = self.bed_layers[0] if self.bed_layers else None

    def stop_bed(self):
        for ch in list(getattr(self, 'bed_layers', []) or []):
            try:
                ch.stop()
            except Exception:
                pass
        self.bed_layers = []
        if self.bed is not None:
            try:
                self.bed.stop()
            except Exception:
                pass
            self.bed = None

    def stereo_test(self):
        """تشغيل نغمة شمال وبعدين يمين، عشان يتأكد إن الاستريو واصل فعلاً."""
        self.sfx.play('whistle_2', -0.9, 0.9)
        self.say('دلوقتي الشمال.')
        self.pending_test = 1
        self.test_at = time.time() + 0.9

    def check_install_place(self):
        """لو اللعبة شغالة من جوه مجلد تحديث، بنقولها صريح بدل ما الإعدادات تتفرّق."""
        parts = BASE.replace('\\', '/').split('/')
        nested = any('KoraBilSawt-update' in p for p in parts[:-1])
        self.install_nested = nested
        if nested:
            filelog('install is nested inside an update folder: %s' % BASE)
            self.say('ملاحظة: اللعبة شغالة من جوه مجلد التحديث، مش من فولدرها الأصلي.')
            self.say('الإعدادات والتقدم هنا منفصلين عن النسخة التانية. انقل فولدر KoraBilSawt لمكانه الصح مرة واحدة، وبعد كده التحديثات هتنزل مكانها.')
        return nested

    def startup_voice(self):
        """بنتأكد إن فيه صوت فعلاً قبل أي حاجة. لو مفيش، بنحاول تاني بصوت اللعبة وبنكتب السبب."""
        rep = self.spk.report()
        log('voice report: ' + json.dumps(rep, ensure_ascii=False))
        if self.spk.path is None:
            log('startup: no speech path worked, forcing the game voice')
            self.spk.mode = 'game'
            try:
                self.spk.sapi.close()
                self.spk.sapi.ok = False
                self.spk.sapi.start()
            except Exception as exc:
                log('startup: sapi restart failed %r' % (exc,))
            self.spk.say('صوت اللعبة شغال دلوقتي.')
        if self.spk.path is None:
            _pb = getattr(self.spk, 'piper', None)
            if _pb is not None and _pb.binary and _pb.proc is None:
                # الصوت المضموم لسه بيتنزّل: مفيش رسالة خالص، واللعبة هتتكلم
                # أول ما يخلص. مش بنقول للاعب إن جهازه ناقص حاجة.
                log('startup: الصوت المضموم بيتنزّل، اللعبة هتتكلم أول ما يخلص')
            else:
                log('startup: still no voice, showing a message box')
                fatal('كورة بالصوت: الصوت مش جاهز',
                      'The game could not start any voice yet. It will use the bundled voice; '
                      'see speech-log.txt, sapi-voice.log and piper-voice.log in the game folder. '
                      'Voice report: ' + json.dumps(rep, ensure_ascii=False))
        return rep

    # -- التحديث من جيت هب --

    def start_update_check(self):
        """بيسأل جيت هب في الخلفية لو فيه نسخة أحدث، ويقولها مرة واحدة بس."""
        if getattr(self, 'check_started', False):
            return
        self.check_started = True
        self.new_version = None
        self.new_announced = False

        def work():
            try:
                info = up.fetch_feed()
                new = str(info.get('version', '')).strip()
                if up.parse_version(new) > up.parse_version(up.local_version(BASE)):
                    self.new_version = new
                    filelog('update check: newer version %s available' % new)
                else:
                    filelog('update check: %s is the latest' % up.local_version(BASE))
            except Exception as exc:
                filelog('update check failed: %r' % (exc,))

        threading.Thread(target=work, daemon=True).start()

    def tick_update_check(self):
        if getattr(self, 'new_version', None) and not getattr(self, 'new_announced', False):
            self.new_announced = True
            self.say('فيه نسخة جديدة ' + ar_num(int(self.new_version.split('.')[0])) + '. دوس إف تسعة عشان تحدّث.')

    def open_update(self):
        self.screen = 'update'
        self.idx = 0
        self.upd_announced = None
        try:
            self.job = up.UpdateJob(BASE)
            self.job.start()
        except Exception as exc:
            self.job = None
            self.say('التنزيل فشل. اللعبة زي ما هي وشغالة.')
            log('updater start fail: %s' % exc)
            return
        self.say('بتدوّر على تحديثات...')
        try:
            self.upd_music = self.sfx.loop('music', 0.18)
        except Exception as exc:
            filelog('update music failed: %r' % (exc,))
        self.upd_milestone = 0

    def update_items(self):
        job = getattr(self, 'job', None)
        if not job:
            return ['رجوع']
        rows = [job.progress_text(L.tr, L.num)]
        pct = job.percent()
        rows.append('[' + '#' * (pct // 5) + '-' * (20 - pct // 5) + '] ' + str(pct) + '%')
        if job.state == 'ready':
            rows.append('التحديث جاهز. إنتر يقفل اللعبة ويحدّثها.')
        elif job.state in ('latest', 'error'):
            rows.append('رجوع')
        else:
            rows.append('دوس سبيس تسمع النسبة.')
        return rows

    def say_update_progress(self):
        job = getattr(self, 'job', None)
        if not job:
            self.say('مفيش نسخة جديدة.')
            return
        self.say(job.progress_text(L.tr, L.num))

    def tick_update(self):
        job = getattr(self, 'job', None)
        if not job or self.screen != 'update':
            return
        if getattr(self, 'apply_at', None) and time.time() >= self.apply_at:
            self.apply_at = None
            self.apply_update()
            return
        if job.state == 'downloading':
            pct = job.percent()
            if pct >= getattr(self, 'upd_milestone', 0) + 25:
                self.upd_milestone = pct
                self.say(job.progress_text(L.tr, L.num))
        # البحث مابيسكتش: لو عدّى ٦ ثواني وهو لسه بيدوّر، بيقول إنه لسه، وكل
        # ١٠ ثواني بعدها. قبل كده كان ممكن يقعد دقايق ساكت تماماً.
        if job.state == 'checking':
            _el = time.time() - getattr(job, 'started', time.time())
            _last = getattr(self, 'upd_check_said', 0.0)
            if _el >= 6.0 and _el - _last >= 10.0:
                self.upd_check_said = _el
                self.say('لسه بدوّر على تحديثات. لو النت بطيء ده ممكن ياخد شوية، وإسكيب بيرجعك.')
        if job.state == getattr(self, 'upd_announced', None):
            return
        self.upd_announced = job.state
        if job.state == 'downloading':
            self.say(job.progress_text(L.tr, L.num))
        elif job.state == 'ready':
            self.say('نزلت النسخة الجديدة. اللعبة هتقفل وتفتح لوحدها.')
            self.say('التحديث جاهز. إنتر يقفل اللعبة ويحدّثها.')
            self.apply_at = time.time() + 4.0      # بيثبّت لوحده، من غير ما يدوس حاجة
        elif job.state == 'error':
            self.apply_at = None
        if job.state in ('ready', 'latest', 'error'):
            try:
                if getattr(self, 'upd_music', None) is not None:
                    self.upd_music.stop()
                    self.upd_music = None
            except Exception:
                pass
        elif job.state == 'latest':
            self.say('انت على آخر نسخة.')
        elif job.state == 'error':
            log('update error: %s' % job.error)
            self.say('التنزيل فشل. اللعبة زي ما هي وشغالة.')

    def apply_update(self):
        job = getattr(self, 'job', None)
        if not job or job.state != 'ready':
            return
        self.say('اللعبة هتقفل دلوقتي وتفتح على النسخة الجديدة.')
        if up.apply_now(BASE):
            self.running = False
        else:
            self.say('التنزيل فشل. اللعبة زي ما هي وشغالة.')

    def stereo_test_step(self):
        if getattr(self, 'pending_test', 0) == 1:
            self.pending_test = 0
            self.sfx.play('whistle_2', 0.9, 0.9)
            self.say('دلوقتي اليمين.')

    def tick(self):
        now = time.time()
        if now - self.last_tick > 0.02:
            self.sfx.play('cue_my_1', 0.0, 0.5)
            self.last_tick = now

    # -- البيانات --

    def leagues(self):
        out = []
        for lid, league in self.squads.get('leagues', {}).items():
            out.append((lid, league.get('name', lid)))
        if not out:
            out = [('eg', 'الدوري المصري')]
        return out

    def league_teams(self, lid=None):
        if lid is None:
            lid = self.leagues()[self.league][0]
        league = self.squads.get('leagues', {}).get(lid, {})
        teams = list(league.get('teams', []))
        custom = self.settings.get('custom') or {}
        if custom.get('name') and custom.get('league') == lid:
            base = None
            for t in teams:
                if t.get('id') == custom.get('base'):
                    base = t
                    break
            if base is not None:
                mine = dict(base)
                mine['id'] = 'custom'
                mine['name'] = custom['name']
                teams.append(mine)
        return teams

    @staticmethod
    def squad_is_verified(team):
        """الفريق عنده تشكيلة بأسماء حقيقية؟ الفرق اللي لسه مش متأكدة بتتقال صريحة."""
        return len((team or {}).get('players') or []) >= 11

    def team_label(self, team):
        name = L.club((team or {}).get('name', ''))
        if self.squad_is_verified(team):
            return name
        return name + L.sep() + 'التشكيلة مش متأكدة'

    def xi_players(self):
        """لاعيبة فريقك بترتيبك انت: اللي حطيته مكان اللي بيجي الأول."""
        team = self.team_obj()
        players = list(team.get('players') or [])
        order = self.settings.get('xi_order') or []
        if order:
            rank = {n: i for i, n in enumerate(order)}
            players = sorted(players, key=lambda p: rank.get(p.get('name', ''), 999))
        return players

    def swap_xi(self, i, j):
        """تبديل لاعب بلاعب في التشكيلة: الأسماء بتتبدل في ترتيب الحداشر."""
        players = self.xi_players()
        if not players or i == j or i >= len(players) or j >= len(players):
            return None
        xi = players[:11]
        if i >= len(xi) or j >= len(xi):
            return None
        xi[i], xi[j] = xi[j], xi[i]
        self.settings['xi_order'] = [p.get('name', '') for p in xi]
        self.save_settings()
        return (xi[i].get('name', ''), xi[j].get('name', ''))

    def team_obj(self):
        tid = self.settings.get('team_id')
        if tid:
            x = self.find_team(tid)
            if x is not None:
                return x['team']
        teams = self.league_teams()
        if not teams:
            return {'name': 'فريق', 'players': []}
        return teams[min(self.team, len(teams) - 1)]

    def opp_obj(self):
        """الخصم اللي انت اخترته بنفسك، من أي دوري، ومفيش خصم مفروض."""
        mine = (self.team_obj() or {}).get('id')
        oid = self.settings.get('opp_id')
        if oid and oid != mine:
            x = self.find_team(oid)
            if x is not None:
                return x['team']
        teams = [t for t in self.league_teams() if t.get('id') != mine]
        return teams[min(self.opp, len(teams) - 1)] if teams else {}

    def all_teams(self):
        """كل فرق كل الدوريات، وكل فريق معاه دوره. مفيش دوري إجباري ولا فرق محجوزة."""
        out = []
        try:
            for lid, lname in self.leagues():
                for t in self.league_teams(lid):
                    out.append({'league': lid, 'league_name': lname, 'team': t})
        except Exception as exc:
            log('all teams fail: %s' % exc)
        return out

    def pool_label(self, item):
        return '%s%s%s' % (self.team_label(item['team']), L.sep(),
                           L.club(item['league_name']))

    def find_team(self, tid):
        for x in self.all_teams():
            if x['team'].get('id') == tid:
                return x
        return None

    def choose_team(self, idx):
        """اختيار فريقك من أي دوري: بيتحفظ بالاسم، وبيتفتكر بعد ما تقفل اللعبة."""
        pool = self.all_teams()
        if not pool:
            self.say('مفيش فرق محمّلة.')
            return
        x = pool[min(idx, len(pool) - 1)]
        tid = x['team'].get('id')
        if self.settings.get('opp_id') == tid:
            self.settings['opp_id'] = None
        self.settings['team_id'] = tid
        self.settings['xi_order'] = []
        for i, (lid, _n) in enumerate(self.leagues()):
            if lid == x['league']:
                self.league = i
                self.settings['league'] = lid
                break
        teams = self.league_teams()
        self.team = next((i for i, t in enumerate(teams) if t.get('id') == tid), 0)
        self.save_settings()
        self.say('فريقك بقى ' + self.team_label(x['team']) + '، من ' + x['league_name'] + '.')
        self.open_captain()

    def choose_opp(self, idx):
        """اختيار الخصم بنفسك، من أي دوري، من غير ما يكون مفروض عليك."""
        mine = (self.team_obj() or {}).get('id')
        pool = [x for x in self.all_teams() if x['team'].get('id') != mine]
        if not pool:
            self.say('مفيش فريق تاني تختاره.')
            return
        x = pool[min(idx, len(pool) - 1)]
        self.settings['opp_id'] = x['team'].get('id')
        self.save_settings()
        self.say('الخصم بقى ' + self.team_label(x['team']) + '، من ' + x['league_name'] + '.')
        self.go('lineup')

    # -- المينيو --

    def menu_items(self):
        return ['ماتش ودية', 'الدوري', 'الكأس', 'تدريب ركلات الترجيح',
                'الإعدادات', 'البحث عن تحديثات', 'إحصائياتك', 'سجل الماتشات',
                'الإنجازات', 'بلّغ عن مشكلة', 'المساعدة',
                'تدريب', 'اختبار التمرير', 'طاقتي وإحصائيات لاعيبتي',
                'كمّل الماتش' if self.has_live() else 'كمّل الماتش، مفيش ماتش محفوظ',
                'بحث بالاسم عن لاعب أو نادي', 'فريقي المخصص', 'كأس الأبطال']

    # -- بلّغ عن مشكلة: بيكتب ملف فيه كل حاجة محتاجينها للتشخيص --

    def report_problem(self):
        """بيكتب ملف تشخيص في فولدر اللعبة ويقول اسمه."""
        stamp = time.strftime('%Y-%m-%d-%H%M%S')
        path = os.path.join(BASE, 'مشكلة-%s.txt' % stamp)
        lines = []
        add = lines.append
        add('كورة بالصوت - تقرير مشكلة')
        add('وقت: ' + time.strftime('%Y-%m-%d %H:%M:%S'))
        try:
            add('النسخة: ' + open(os.path.join(BASE, 'version.txt'), encoding='utf-8').read().strip())
        except Exception:
            add('النسخة: مش معروف')
        add('بايثون: ' + sys.version.replace(chr(10), ' '))
        add('نظام: %s %s' % (sys.platform, platform.version() if 'platform' in globals() else ''))
        add('فولدر اللعبة: ' + BASE)
        add('')
        add('الإعدادات: ' + json.dumps(self.settings, ensure_ascii=False))
        add('')
        add('الصوت:')
        try:
            add('  mixer: %r' % (pygame.mixer.get_init(),))
            add('  devices: %r' % (pygame.mixer.get_num_channels(),))
            add('  stereo: %r' % (getattr(self, 'mixer_info', None),))
        except Exception as exc:
            add('  mixer error: %r' % (exc,))
        try:
            rep = self.spk.report()
            for k in sorted(rep):
                add('  %-22s %r' % (k, rep[k]))
        except Exception as exc:
            add('  voice report failed: %r' % (exc,))
        try:
            add('  commentator: ' + str(self.comm.describe()))
            probe = self.commentator_probe()
            add('  commentator measured: ok=%s seconds=%s peak=%s rms=%s voice=%s backend=%s error=%s' % (
                probe.get('ok'), probe.get('seconds'), probe.get('peak'), probe.get('rms'),
                probe.get('voice'), probe.get('backend'), probe.get('error')))
            add('  commentator setting: ' + str(self.settings.get('comm_voice', 'auto')))
        except Exception as exc:
            add('  commentator failed: %r' % (exc,))
        add('')
        add('آخر سطور start-log.txt:')
        try:
            with open(LOGFILE, encoding='utf-8', errors='replace') as fh:
                tail = fh.readlines()[-120:]
            for ln in tail:
                add('  ' + ln.rstrip())
        except Exception as exc:
            add('  log read failed: %r' % (exc,))
        for extra in ('speech-log.txt', 'sapi-voice.log', 'crash-log.txt'):
            fp = os.path.join(BASE, extra)
            if os.path.exists(fp):
                add('')
                add('آخر سطور %s:' % extra)
                try:
                    with open(fp, encoding='utf-8', errors='replace') as fh:
                        for ln in fh.readlines()[-60:]:
                            add('  ' + ln.rstrip())
                except Exception as exc:
                    add('  read failed: %r' % (exc,))
        try:
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write('\n'.join(lines))
            filelog('problem report written: ' + path)
            return path
        except Exception as exc:
            filelog('problem report failed: %r' % (exc,))
            return None

    def open_report(self):
        self.screen = 'report'
        self.idx = 0
        path = self.report_problem()
        if path:
            self.say('كتبت التقرير. اسمه: ' + os.path.basename(path))
            self.say('هتلاقيه في فولدر اللعبة. ابعته للدعم وهما هيعرفوا المشكلة منين.')
        else:
            self.say('مش قادر أكتب التقرير. الفولدر يمكن ممنوع الكتابة فيه.')
        self.announce_row()

    # -- إحصائيات طويلة المدى: بتتحفظ بين الجلسات --

    CAREER_FILE = 'career.json'

    def load_career(self):
        path = os.path.join(BASE, self.CAREER_FILE)
        base = {'matches': 0, 'wins': 0, 'draws': 0, 'losses': 0,
                'goals_for': 0, 'goals_against': 0, 'clean_sheets': 0,
                'last': []}
        try:
            with open(path, encoding='utf-8') as fh:
                saved = json.load(fh)
            if isinstance(saved, dict):
                for k in base:
                    if k in saved and isinstance(saved[k], type(base[k])):
                        base[k] = saved[k]
        except Exception:
            pass
        return base

    def save_career(self):
        try:
            with open(os.path.join(BASE, self.CAREER_FILE), 'w', encoding='utf-8') as fh:
                json.dump(self.career, fh, ensure_ascii=False, indent=1)
        except Exception as exc:
            log('career save fail: %s' % exc)

    def record_career(self, my, opp, opponent_name='', comp=''):
        """بيتسجل بعد كل ماتش، وبيتكلم في آخر الماتش."""
        c = self.career
        c['matches'] += 1
        c['goals_for'] += my
        c['goals_against'] += opp
        if my > opp:
            c['wins'] += 1
            res = 'فوز'
        elif my == opp:
            c['draws'] += 1
            res = 'تعادل'
        else:
            c['losses'] += 1
            res = 'خسارة'
        if opp == 0:
            c['clean_sheets'] += 1
        c['last'] = (c['last'] + ['%s %s-%s %s' % (res, ar_num(my), ar_num(opp),
                                                  opponent_name or 'الخصم')])[-10:]
        self.save_career()
        return res

    def record_season(self, season):
        """موسم خلص: النتيجة والمركز بيتسجلوا في تاريخ مسيرتك مرة واحدة بس."""
        row = season.my_position() or {}
        name = getattr(season, 'name', 'الدوري')
        tag = '%s|%s' % (name, row.get('played'))
        hist = self.career.setdefault('seasons', [])
        if any(h.get('tag') == tag for h in hist):
            return None
        rec = {'tag': tag, 'league': name,
               'position': row.get('pos'), 'points': row.get('points'),
               'played': row.get('played'), 'won': row.get('won'),
               'drawn': row.get('drawn'), 'lost': row.get('lost'),
               'gf': row.get('gf'), 'ga': row.get('ga')}
        hist.append(rec)
        self.career['seasons'] = hist[-20:]
        self.save_career()
        return rec

    def career_items(self):
        c = self.career
        rows = ['ماتشات: ' + ar_num(c['matches']),
                'فوز: ' + ar_num(c['wins']) + '، تعادل: ' + ar_num(c['draws']) +
                '، خسارة: ' + ar_num(c['losses']),
                'أهدافك: ' + ar_num(c['goals_for']) + '، أهداف عليك: ' + ar_num(c['goals_against']),
                'ماتشات بشبكة نظيفة: ' + ar_num(c['clean_sheets'])]
        if c['matches']:
            rows.append('متوسط أهدافك في الماتش: ' +
                        L.num(round(c['goals_for'] / float(c['matches']), 1)))
        for line in reversed(c['last'][-5:]):
            rows.append('آخر ماتش: ' + line)
        # تاريخ المواسم: مركزك ونقاطك كل موسم
        for h in (c.get('seasons') or [])[-5:]:
            rows.append('موسم %s: المركز %s بـ%s نقطة في %s ماتشات' % (
                h.get('league') or 'الدوري', ar_num(h.get('position') or 0),
                ar_num(h.get('points') or 0), ar_num(h.get('played') or 0)))
        if not c['last']:
            rows.append('لسه مفيش ماتشات مسجلة. العب ماتش وبعدها هتلاقي حكايتك هنا.')
        rows.append('رجوع')
        return rows

    def open_career(self):
        self.screen = 'career'
        self.idx = 0
        self.announce_row()

    def open_archive(self):
        self.screen = 'archive'
        self.idx = 0
        self.say('سجل الماتشات، الأحدث الأول.')
        self.announce_row()

    def open_ach(self):
        self.screen = 'ach'
        self.idx = 0
        got = len(self.ach.get('got', {}))
        self.say('الإنجازات: فتحت %s من %s.' % (ar_num(got), ar_num(len(EX.ACHIEVEMENTS))))
        self.announce_row()

    # سقف سكوت قارئ مكان الكورة: بعد قد إيه يقطع المعلق ويقول مكان الكورة.
    # القيم بالثواني، والافتراضي ٩ (اختيار باسام ١٠:٤٦ مساءً).
    READER_SILENCE = [(6, 'ست ثواني'), (9, 'تسع ثواني'), (12, 'اتناشر ثانية'),
                      (15, 'خمستاشر ثانية'), (20, 'عشرين ثانية')]
    VERBOSITY = ['ساكت', 'عادي', 'مفصّل']
    STRICT = ['هادي', 'عادي', 'متشدد']
    PEN_CHOICES = [3, 5, 7]

    def apply_rules(self):
        """قواعد الماتش من الإعدادات: صرامة الحكم، التسلل، مستوى الحارس."""
        try:
            self.match.penalty_ui = True
            sim.RULES['strict'] = int(self.settings.get('ref_strict', 1))
            sim.RULES['offside'] = bool(self.settings.get('offside', True))
            sim.RULES['keeper'] = (0.75, 1.0, 1.3)[int(self.settings.get('keeper_level', 1))]
        except Exception as exc:
            log('apply_rules fail: %s' % exc)

    def build_keycodes(self):
        """أزرار اللاعب: اللي غيّره من الإعدادات، وإلا الافتراضي."""
        codes = {}
        for code_name, action in FIXED_KEYS:
            code = getattr(pygame, code_name, None)
            if code is not None:
                codes[code] = action
        saved = self.settings.get('keys') or {}
        for action, default in DEFAULT_KEYS:
            code = self._resolve_key(saved.get(action, default))
            if code is None:
                code = self._resolve_key(default)
            if code is not None:
                codes[code] = action
        self.keycodes = codes
        return codes

    @staticmethod
    def _resolve_key(val):
        """الزرار بيتخزن كود رقم، وبنقبل الاسم القديم كمان."""
        if isinstance(val, bool):
            return None
        if isinstance(val, int):
            return val
        if isinstance(val, str):
            code = getattr(pygame, val, None)
            if code is None:
                try:
                    code = int(val)
                except Exception:
                    code = None
            return code
        return None

    def action_for(self, code):
        return self.keycodes.get(code)

    def key_rows(self):
        rows = []
        saved = self.settings.get('keys') or {}
        for action, default in DEFAULT_KEYS:
            code = self._resolve_key(saved.get(action, default))
            if code is None:
                code = self._resolve_key(default)
            rows.append((action, KEY_LABELS.get(action, action), key_name(code)))
        rows.append(('reset_keys', 'رجّع كل الأزرار للافتراضي', 'إنتر'))
        rows.append(('back', 'رجوع', 'إنتر أو إسكيب'))
        return rows

    def key_items(self):
        return [label + ': ' + value for _, label, value in self.key_rows()]

    def open_keys(self):
        self.screen = 'keys'
        self.idx = 0
        self.key_wait = False
        self.announce_row()

    def start_key_wait(self):
        action = self.key_rows()[self.idx][0]
        if action == 'back':
            self.go('settings')
            return
        if action == 'reset_keys':
            self.settings['keys'] = {}
            self.build_keycodes()
            self.save_settings()
            self.say('كل الأزرار رجعت للافتراضي.')
            self.announce_row()
            return
        self.key_wait_action = action
        self.key_wait = True
        self.say('دوس الزرار الجديد لـ' + KEY_LABELS.get(action, action) + '. إسكيب للإلغاء.')

    def bind_key(self, code):
        """اللاعب دوس زرار في وضع التعيين."""
        action = getattr(self, 'key_wait_action', None)
        self.key_wait = False
        if action is None:
            return
        if code == pygame.K_ESCAPE:
            self.say('اتلغى. الزرار زي ما هو.')
            self.announce_row()
            return
        if code in FIXED_CODES:
            self.say('الزرار ده أساسي للقوايم ومش بيتغير، اختار زرار تاني.')
            self.announce_row()
            return
        saved = dict(self.settings.get('keys') or {})
        defaults = dict(DEFAULT_KEYS)
        # الزرار القديم بيتحوّل للحاجة اللي كانت واخدة الزرار الجديد (تبديل)
        prev = self._resolve_key(saved.get(action, defaults.get(action)))
        if prev is None:
            prev = self._resolve_key(defaults.get(action))
        saved[action] = int(code)
        for other, default in DEFAULT_KEYS:
            if other == action:
                continue
            if self._resolve_key(saved.get(other, default)) == code:
                if prev is not None and prev != code:
                    saved[other] = int(prev)
                    self.say('الزرار ده كان لـ' + KEY_LABELS.get(other, other) +
                             '، وخد الزرار القديم ' + key_name(prev) + '.')
                else:
                    saved.pop(other, None)
                    self.say('الزرار ده كان لـ' + KEY_LABELS.get(other, other) + '، رجّعته للافتراضي.')
        self.settings['keys'] = saved
        self.build_keycodes()
        self.save_settings()
        self.say(KEY_LABELS.get(action, action) + ' بقى على زرار ' + key_name(code) + '.')
        self.announce_row()

    SENTENCES = ['قصيرة', 'متوسطة', 'طويلة']
    RATES = ['بطيء', 'عادي', 'سريع']
    COMM_RATES = ['بطيء جداً', 'بطيء', 'عادي', 'سريع', 'سريع جداً']

    COMM_DENSITY = ['هادي', 'عادي', 'غزير']

    def comm_density_label(self):
        i = self.settings.get('comm_density', 2)
        return self.COMM_DENSITY[i] if 0 <= i < len(self.COMM_DENSITY) else 'غزير'

    def comm_density_detail(self):
        """كام جملة في الدقيقة فعلاً على كل درجة — مقاس على ماتش بوت ٣٠ دقيقة."""
        i = self.settings.get('comm_density', 2)
        per = {0: 8, 1: 12, 2: 21}.get(i, 21)
        tail = {0: ' الأحداث المهمة بس', 1: ' بين المهم وكل حاجة',
                2: ' بيوصف كل حاجة على الملعب'}.get(i, '')
        return 'حوالي ' + ar_num(per) + ' جملة في الدقيقة.' + tail

    HEAT_LABELS = ('هادي', 'عادي', 'متحمس')

    def comm_heat_label(self, v):
        try:
            i = max(0, min(2, int(v)))
        except Exception:
            i = 1
        return self.HEAT_LABELS[i]

    def comm_rate_label(self, v):
        """اسم سرعة المعلق: القيمة من -٢ لـ ٢، ومفيش خروج عن الجدول."""
        try:
            i = 2 + int(v)
        except Exception:
            i = 2
        return self.COMM_RATES[max(0, min(len(self.COMM_RATES) - 1, i))]

    # الأصوات اللي اللاعب بيسيبها بنفسه: الاسم الداخلي، والاسم اللي بيسمعه
    SFX_NAMES = [('kick', 'ضربة الكورة'), ('whistle', 'صافرة الحكم'),
                 ('horn_up', 'الهورن، هدف لينا'), ('horn_low', 'الهورن، هدف علينا'),
                 ('flourish', 'نغمة نهاية الماتش'), ('crowd_roar', 'زئير الجمهور'),
                 ('crowd_groan', 'تنهيدة الجمهور'), ('crowd_boo', 'استهجان الجمهور'),
                 ('cue_my', 'تنبيه لاعيبتي'), ('cue_opp', 'تنبيه لاعيبة الخصم'),
                 ('offside', 'صوت التسلل'), ('corner', 'صوت الكورنر'),
                 ('throwin', 'صوت الرمية الجانبية'), ('goalkick', 'صوت ضربة المرمى'),
                 ('step', 'صوت الخطوات والحركة'), ('ball', 'صوت حركة الكورة'),
                 ('breath', 'صوت النفس لما تتعب')]

    def sfx_families(self):
        """الأصوات الموجودة فعلاً في الفولدر، بترتيب ثابت."""
        out = []
        for key, label in self.SFX_NAMES:
            if key in ('ball', 'offside', 'corner', 'throwin', 'goalkick'):
                out.append((key, label))
            elif key in self.sfx.sounds or key in self.sfx.families:
                out.append((key, label))
        return out

    def sfx_rows(self):
        rows = []
        for key, label in self.sfx_families():
            vol = self.sfx.group_vol.get(key, 1.0)
            now = self.sfx.map.get(key, key)
            extra = ''
            if now != key:
                extra = '، معمول بصوت تاني'
            rows.append((key, label, ar_num(int(round(vol * 100))) + ' في المية' + extra))
        rows.append(('back', 'رجوع', 'إنتر أو إسكيب'))
        return rows

    def sfx_items(self):
        return [label + ': ' + value for _, label, value in self.sfx_rows()]

    def open_sfx(self):
        self.screen = 'sfx'
        self.idx = 0
        self.announce_row()

    def sfx_change(self, step):
        key = self.sfx_rows()[self.idx][0]
        if key == 'back':
            return
        cur = self.sfx.group_vol.get(key, 1.0)
        new = max(0.0, min(1.0, round(cur + 0.1 * step, 2)))
        self.sfx.group_vol[key] = new
        self.settings.setdefault('sfx_vol', {})[key] = new
        self.save_settings()
        self.tick()
        self.say(self.sfx_rows()[self.idx][1] + ': ' + ar_num(int(round(new * 100))) + ' في المية')
        self.sfx.play(key, 0.0, 0.9)

    def sfx_candidates(self, key):
        """المرشحين لنفس النوع بس: النسخ اللي موجودة ليه."""
        base = self.sfx.base_of(key)
        if base == 'ball':
            base = 'kick'          # الكورة بتاخد نفس مرشحين ضربة الكورة
        if base in ('offside', 'corner', 'throwin', 'goalkick'):
            # أحداث الملعب: أي تسجيل حقيقي في المكتبة ينفع يتعيّن لها،
            # والافتراضي أول مرشحين الصافرة عشان يبقى فيه حاجة تتسمع فوراً.
            pool = []
            for k in ('offside', 'corner', 'throwin', 'goalkick'):
                if k in self.sfx.sounds:
                    pool.append(k)
            pool += list(self.sfx.families.get('whistle') or [])
            pool += [c for c in sorted(getattr(self.sfx, 'custom', ())) if c not in pool]
            if pool:
                return pool
        fam = list(self.sfx.families.get(base) or [])
        if not fam:
            fam = [base] if base in self.sfx.sounds else []
        # تسجيلات اللاعب من sounds\custom بتظهر في كل الأنواع، عشان يقدر
        # يحط صوته هو مكان أي صوت في اللعبة.
        for c in sorted(getattr(self.sfx, 'custom', ())):
            if c not in fam:
                fam.append(c)
        return fam

    def open_sfx_pick(self):
        key = self.sfx_rows()[self.idx][0]
        if key == 'back':
            return
        self.sfx_row_idx = self.idx
        self.sfx_pick_key = key
        self.screen = 'sfx_pick'
        self.idx = 0
        self.announce_row()

    def sfx_pick_items(self):
        key = self.sfx_pick_key
        label = dict(self.SFX_NAMES).get(key, key)
        out = ['الأصلي: ' + label]
        for i, name in enumerate(self.sfx_candidates(key), 1):
            out.append('مرشح ' + ar_num(i) + '، إنتر تسمعه وتختاره')
        return out

    def sfx_pick_activate(self):
        key = self.sfx_pick_key
        if self.idx == 0:
            self.settings.setdefault('sfx_map', {}).pop(key, None)
            self.sfx.map.pop(key, None)
            self.sfx.play(key, 0.0, 0.9)
        else:
            name = self.sfx_candidates(key)[self.idx - 1]
            self.settings.setdefault('sfx_map', {})[key] = name
            self.sfx.map[key] = name
            self.sfx.play(key, 0.0, 0.95)
        self.save_settings()
        self.screen = 'sfx'
        self.idx = min(getattr(self, 'sfx_row_idx', 0), len(self.sfx_rows()) - 1)
        self.announce_row()

    def online_key_label(self):
        key = (self.settings.get('online_key') or '').strip()
        if not key:
            return 'مقفول، مفيش مفتاح'
        return 'مفتاح متسجل، آخره ' + key[-4:]

    def open_online_key(self):
        """خانة مفتاح التعليق الأونلاين: المستخدم هو اللي بيجيبه، ومفيش مفتاح من عندنا."""
        self.screen = 'apikey'
        self.key_buf = ''
        self.say('خانة مفتاح التعليق الأونلاين. الصق مفتاحك بكنترول ڤي، أو اكتبه حرف حرف.')
        self.say('إنتر يحفظ ويجرب المفتاح. إسكيب يلغي. لو مسحت الكل وحفظت، المفتاح بيتشال واللعبة ترجع للصوت المضموم.')

    def apikey_type(self, ev):
        """كتابة/لصق مفتاح التعليق الأونلاين."""
        try:
            if ev.key == pygame.K_ESCAPE:
                self.screen = 'settings'
                self.announce_row()
                return True
            if ev.key == pygame.K_BACKSPACE:
                self.key_buf = self.key_buf[:-1]
                self.say('مسحت. فاضل ' + ar_num(len(self.key_buf)) + ' حرف.')
                return True
            if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                key = self.key_buf.strip()
                self.screen = 'settings'
                if key:
                    self.settings['online_key'] = key
                else:
                    self.settings.pop('online_key', None)
                self.save_settings()
                try:
                    self.comm.set_online_key(key)
                except Exception as exc:
                    filelog('online key wire failed: %r' % (exc,))
                if not key:
                    self.say('مفيش مفتاح، التعليق رجع للصوت المضموم.')
                    self.announce_row()
                    return True
                self.say('حفظت المفتاح، بجربه دلوقتي.')
                threading.Thread(target=self._test_online_key, args=(key,), daemon=True).start()
                self.announce_row()
                return True
            if ev.key == pygame.K_v and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                text = ''
                try:
                    pygame.scrap.init()
                    raw = pygame.scrap.get(pygame.SCRAP_TEXT)
                    if raw:
                        text = raw.decode('utf-8', 'ignore').replace('\x00', '')
                except Exception as exc:
                    filelog('paste failed: %r' % (exc,))
                text = ''.join(ch for ch in text if 33 <= ord(ch) <= 126)
                if text:
                    self.key_buf += text.strip()
                    self.say('لزقت ' + ar_num(len(text.strip())) + ' حرف.')
                else:
                    self.say('اللصق مش شغال هنا. اكتب المفتاح حرف حرف، أو الصقه في ملف.')
                return True
            ch = getattr(ev, 'unicode', '') or ''
            if ch and 33 <= ord(ch) <= 126:
                self.key_buf += ch
                self.say(ch)
                return True
        except Exception as exc:
            filelog('apikey typing failed: %r' % (exc,))
        return False

    def _test_online_key(self, key):
        """بيجرب المفتاح بجملة قصيرة، ويقول النتيجة بصراحة."""
        ok, err = (False, 'not tried')
        try:
            ok, err = self.comm.online.test()
        except Exception as exc:
            err = repr(exc)
        if ok:
            self.say('المفتاح شغال. التعليق الأونلاين جاهز، ولو النت قطع بيرجع للصوت المضموم لوحده.')
        else:
            self.say('المفتاح مش شغال. التعليق بيفضل على الصوت المضموم. السبب: ' + str(err)[:120])

    def settings_rows(self):
        return [
            ('lang', 'اللغة', L.LANG_NAMES.get(self.settings.get('lang', 'ar'), 'العربية')),
            ('level', 'المستوى', LEVELS[self.settings['level']]),
            ('length', 'طول الماتش', LENGTHS[self.settings['length']][0]),
            ('tempo', 'سرعة اللعب', TEMPOS[self.settings['tempo']][0]),
            ('crowd', 'صوت الجمهور', ar_num(int(self.settings['crowd'] * 100)) + ' في المية'),
            ('vol_my', 'صوت لاعيبتك', ar_num(int(self.settings['vol_my'] * 100)) + ' في المية'),
            ('vol_opp', 'صوت لاعيبة الخصم', ar_num(int(self.settings['vol_opp'] * 100)) + ' في المية'),
            ('commentary', 'التعليق', 'شغال' if self.settings['commentary'] else 'مقفول'),
            ('vol_comm', 'صوت المعلق', ar_num(int(self.settings['vol_comm'] * 100)) + ' في المية'),
            ('music', 'المزيكا', 'شغالة' if self.settings['music'] else 'مقفولة'),
            ('pan_width', 'عرض الاستريو', ar_num(int(self.settings['pan_width'] * 100)) + ' في المية'),
            ('voice', 'الصوت اللي بيتكلم', self.voice_label()),
            ('ball_tone', 'نغمة الكورة', 'شغالة' if self.settings['ball_tone'] else 'مقفولة'),
            ('reader', 'قارئ اللعب', 'شغال' if self.settings['reader'] else 'مقفول'),
            ('reader_silence', 'سقف سكوت القارئ',
             self.READER_SILENCE[self.settings.get('reader_silence', 1)][1]),
            ('speech_rate', 'سرعة الكلام', self.RATES[self.settings['speech_rate']]),
            ('sentence', 'طول الجملة', self.SENTENCES[self.settings['sentence']]),
            ('sfx', 'أصوات اللعب', 'إنتر: مستوى وتعيين كل صوت'),
            ('keys', 'الأزرار', 'إنتر: تغيير أزرار اللعب'),
            ('verbosity', 'مقدار الكلام', self.VERBOSITY[self.settings.get('verbosity', 1)]),
            ('pen_count', 'عدد ركلات الترجيح', ar_num(self.settings.get('pen_count', 5))),
            ('ref_strict', 'صرامة الحكم', self.STRICT[self.settings.get('ref_strict', 1)]),
            ('offside', 'التسلل', 'شغال' if self.settings.get('offside', True) else 'مقفول'),
            ('keeper_level', 'مستوى حارس الخصم', self.STRICT[self.settings.get('keeper_level', 1)]),
            ('radar', 'نغمة الرادار', 'شغالة' if self.settings.get('radar') else 'مقفولة'),
            ('line_cues', 'نغمة خطوط الملعب', 'شغالة' if self.settings.get('line_cues', True) else 'مقفولة'),
            ('pressure', 'نداء الضغط', 'شغال' if self.settings.get('pressure', True) else 'مقفول'),
            ('weak_device', 'جهاز ضعيف', 'شغال' if self.settings.get('weak_device') else 'مقفول'),
            ('comm_voice', 'المعلق يتكلم بصوت مين', self.comm_voice_label()),
            ('comm_test', 'اختبار صوت المعلق', 'إنتر: تسمع جملة بصوت المعلق'),
            ('online_comm', 'التعليق الأونلاين بمفتاحك', self.online_key_label()),
            ('changelog', 'آخر التحديثات', 'إنتر: اللي اتغير في كل نسخة'),
            ('comm_style', 'طريقة المعلق', 'متحمس' if self.settings.get('comm_style') else 'هادي'),
            ('comm_density', 'كثافة التعليق', self.comm_density_label()),
            ('adaptive', 'الصعوبة بتتغير لوحدها', 'شغالة' if self.settings.get('adaptive', True) else 'مقفولة'),
            ('stadium', 'الملعب', self.stadium_label()),
            ('night', 'وقت الماتش', 'ليل' if self.settings.get('night') else 'نهار'),
            ('weather', 'أرض الملعب', self.weather_label()),
            ('score_alert', 'تنبيه النتيجة', 'شغال' if self.settings.get('score_alert', True) else 'مقفول'),
            ('pass_assist', 'مساعدة التمرير', 'شغالة' if self.settings.get('pass_assist', True) else 'مقفولة'),
            # الكابتن اتنقل لشاشة اختيار الفريق (بعد اختيار فريقك)

            ('gamepad', 'يد التحكم', 'شغالة' if self.settings.get('gamepad', True) else 'مقفولة'),
            ('frontback', 'أمام وخلف', 'شغال' if self.settings.get('frontback', True) else 'مقفول'),
            ('comm_rate', 'سرعة المعلق', self.comm_rate_label(self.settings.get('comm_rate', 0))),
            ('comm_heat', 'حماس المعلق', self.comm_heat_label(self.settings.get('comm_heat', 1))),
            ('comm2', 'المعلق التاني', self.comm2_label()),
            ('comm2_voice', 'صوت المعلق التاني', self.comm2_voice_label()),
            ('per_comp', 'إعدادات المسابقة الحالية', self.comp_settings_line()),
            ('audio_device', 'جهاز الصوت', self.audio_device_label()),
            ('stereo', 'اختبار الاستريو', 'إنتر: شمال وبعدين يمين'),
            ('export', 'تصدير الإعدادات', 'إنتر: ملف تنقله لأي جهاز'),
            ('import', 'استيراد الإعدادات', 'إنتر: من الملف اللي جانبك'),
            ('stop', 'إيقاف الكلام', 'دوس إم في أي وقت'),
            ('back', 'رجوع', 'إنتر أو إسكيب'),
        ]

    def settings_items(self):
        return [label + ': ' + value for _, label, value in self.settings_rows()]

    def voice_label(self):
        mode = self.settings.get('voice', 'auto')
        if mode == 'sr':
            return 'قارئ الشاشة'
        if mode == 'game':
            return 'صوت اللعبة'
        return 'تلقائي، دلوقتي ' + self.spk.describe()

    def form_label(self, form=None):
        """اسم التشكيل اللي بيتقال: الجاهز باسمه، واللي بنيته انت باسمه انت."""
        form = self.form if form is None else form
        return form_name(form)

    def lineup_rows(self):
        return [('form', 'التشكيل: ' + self.form_label()),
                ('plan', 'الخطة: ' + PLAN_LABEL[self.plan]),
                ('build', 'ابني تشكيلتي'),
                ('saved', 'التشكيلات المحفوظة'),
                ('show', 'شوف التشكيلة'),
                ('swap', 'حط لاعب مكان لاعب'),
                ('kits', 'ألوان الفريقين'),
                ('opp', 'معلومات الخصم'),
                ('save', 'احفظ التشكيلة'),
                ('load', 'رجّع التشكيلة المحفوظة'),
                ('play', 'لعب'),
                ('back', 'رجوع')]

    def lineup_items(self):
        return [label for _, label in self.lineup_rows()]

    # ---- بناء تشكيلة بنفسه ----
    BUILD_LO = {'def': 3, 'mid': 3, 'att': 1}
    BUILD_HI = {'def': 5, 'mid': 5, 'att': 3}

    def build_counts(self):
        f = self.settings.get('my_form')
        if isinstance(f, dict) and isinstance(f.get('counts'), list) and len(f['counts']) == 3:
            return [int(x) for x in f['counts']]
        return [4, 4, 2]

    def make_positions(self, defs, mids, atts):
        """مراكز اللاعيبة من أعداد الخطوط: حارس، دفاع، وسط، هجوم."""
        def spread(n, x, lo, hi):
            if n <= 1:
                return [(x, 0.0)]
            return [(x, lo + (hi - lo) * i / (n - 1.0)) for i in range(n)]
        pos = [(-0.92, 0.0)]
        pos += spread(int(defs), -0.72, -0.62, 0.62)
        pos += spread(int(mids), -0.34, -0.60, 0.60)
        pos += spread(int(atts), 0.28, -0.24, 0.24)
        while len(pos) < 11:
            pos.append((0.0, 0.0))
        return pos[:11]

    def build_rows(self):
        c = self.build_counts()
        return [('def', 'المدافعين: ' + ar_num(c[0])),
                ('mid', 'خط الوسط: ' + ar_num(c[1])),
                ('att', 'المهاجمين: ' + ar_num(c[2])),
                ('save', 'احفظ التشكيلة دي واستخدمها'),
                ('back', 'رجوع')]

    def build_items(self):
        return [label for _, label in self.build_rows()]

    def change_build(self, which, step):
        """تغيير عدد خط: المجموع بيفضل عشرة لاعبين، والفرق بيتوزّع على الخطين التانيين."""
        c = self.build_counts()
        idx = {'def': 0, 'mid': 1, 'att': 2}[which]
        keys = ['def', 'mid', 'att']
        new = c[idx] + step
        if new < self.BUILD_LO[which] or new > self.BUILD_HI[which]:
            self.say('مينفعش. من ' + ar_num(self.BUILD_LO[which]) + ' لـ ' +
                     ar_num(self.BUILD_HI[which]) + '.')
            return False
        delta = new - c[idx]
        c[idx] = new
        remaining = -delta
        others = [i for i in (0, 1, 2) if i != idx]
        guard = 0
        while remaining != 0 and guard < 20:
            guard += 1
            moved = False
            for i in others:
                if remaining == 0:
                    break
                d = 1 if remaining > 0 else -1
                cand = c[i] + d
                if self.BUILD_LO[keys[i]] <= cand <= self.BUILD_HI[keys[i]]:
                    c[i] = cand
                    remaining -= d
                    moved = True
            if not moved:
                break
        if remaining != 0:
            c[idx] += remaining
            self.say('مينفعش، مفيش مكان للفرق في الخطوط التانية.')
            return False
        self.settings['my_form'] = {'name': 'تشكيلتي ' + '-'.join(ar_num(x) for x in c),
                                    'counts': c, 'pos': self.make_positions(*c)}
        self.save_settings()
        return True

    def save_my_form(self):
        c = self.build_counts()
        f = {'name': 'تشكيلتي ' + '-'.join(ar_num(x) for x in c),
             'counts': list(c), 'pos': self.make_positions(*c)}
        self.settings['my_form'] = f
        saved = [x for x in (self.settings.get('saved_forms') or []) if x.get('name') != f['name']]
        saved.insert(0, f)
        self.settings['saved_forms'] = saved[:8]
        self.save_settings()
        self.say('حفظت ' + f['name'] + '. هتلاقيها في التشكيلات المحفوظة.')

    def saved_form_rows(self):
        saved = self.settings.get('saved_forms') or []
        rows = []
        for i, f in enumerate(saved):
            counts = f.get('counts') or []
            extra = ('، ' + '-'.join(ar_num(x) for x in counts)) if counts else ''
            rows.append(('use%d' % i, str(f.get('name') or 'تشكيلة') + extra))
        if not rows:
            rows.append(('none', 'مفيش تشكيلات محفوظة لسه. ابني واحدة الأول.'))
        rows.append(('back', 'رجوع'))
        return rows

    def saved_form_items(self):
        return [label for _, label in self.saved_form_rows()]

    # ---- حط لاعب مكان لاعب: بالاسم، لاعب بلاعب ----
    def open_swap(self):
        players = self.xi_players()
        if len(players) < 2:
            self.say('مفيش لاعيبة كفاية في التشكيلة.')
            return
        self.swap_pick = None
        self.swap_stage = 0
        self.screen = 'swap'
        self.idx = 0
        self.say('مين اللاعب اللي عايز تحطه في مكان تاني؟')
        self.announce_row()

    def swap_items(self):
        players = self.xi_players()[:11]
        rows = []
        for i, p in enumerate(players):
            if self.swap_stage == 1 and i == self.swap_pick:
                continue
            rows.append('%s، رقم %s' % (p.get('name', ''), ar_num(p.get('num', 0))))
        rows.append('رجوع')
        return rows

    def swap_confirm(self):
        players = self.xi_players()[:11]
        rows = [i for i in range(len(players)) if not (self.swap_stage == 1 and i == self.swap_pick)]
        if self.idx >= len(rows):
            # رجوع
            self.screen = 'lineup'
            self.idx = 0
            self.announce_row()
            return
        pick = rows[self.idx]
        if self.swap_stage == 0:
            self.swap_pick = pick
            self.swap_stage = 1
            self.idx = 0
            first = players[pick].get('name', '')
            self.say('%s. دلوقتي اختار مين ياخد مكانه.' % first)
            self.announce_row()
            return
        res = self.swap_xi(self.swap_pick, pick)
        self.swap_stage = 0
        self.swap_pick = None
        self.screen = 'lineup'
        self.idx = 0
        if res:
            self.say('%s بقى مكان %s.' % (res[0], res[1]))
        else:
            self.say('التبديل ما حصلش.')
        self.announce_row()

    def open_build(self):
        self.screen = 'build'
        self.idx = 0
        self.announce_row()

    def open_saved_forms(self):
        self.screen = 'saved_forms'
        self.idx = 0
        self.announce_row()

    # أصوات جمهور حقيقية مسجّلة، وكل فريق بياخد واحدة ثابتة من اسمه
    FAN_CHANTS = ('crowd_cheer_1', 'crowd_roar_2', 'crowd_roar_3', 'crowd_3',
                  'crowd_roar_5', 'crowd_cheer', 'crowd_5', 'crowd_roar_6',
                  'fan_1', 'fan_2', 'fan_3', 'fan_4', 'fan_5', 'fan_6', 'fan_7', 'fan_8')
    FAN_OOOH = ('crowd_groan_2', 'crowd_groan_4', 'crowd_groan_6', 'crowd_4')
    # صوت الفرحة بتاع كل فريق (لحظة الجون) من تسجيلات حقيقية تانية
    FAN_GOALS = ('crowd_roar', 'crowd_roar_2', 'crowd_roar_3', 'crowd_roar_4',
                 'crowd_roar_5', 'crowd_roar_6', 'crowd_cheer_1', 'crowd_2',
                 'crowd_3', 'crowd_5', 'fan_1', 'fan_2', 'fan_3', 'fan_4',
                 'fan_5', 'fan_6', 'fan_7', 'fan_8')

    def fans_pair(self, m, side):
        """لكل نادي زوج تسجيلات ثابت: صوت تشجيع + صوت فرحة، وكل نادي ليه زوج مختلف."""
        name = (m.names[side] if side < len(getattr(m, 'names', [])) else '') or ''
        have = getattr(self.sfx, 'sounds', {})
        ch = [x for x in self.FAN_CHANTS if x in have] or ['crowd_2']
        go = [x for x in self.FAN_GOALS if x in have] or ['crowd_2']
        # ترتيب ثابت لكل الأندية المعروفة: كل نادي بياخد زوج مختلف عن التاني
        idx = getattr(self, '_fan_index', None)
        if idx is None:
            names = set()
            try:
                with io.open(os.path.join(DATA, 'squads.json'), encoding='utf-8') as f:
                    sq = json.load(f)
                for lg in sq.get('leagues', {}).values():
                    for t in lg.get('teams', []):
                        names.add(t.get('name', ''))
            except Exception:
                pass
            idx = self._fan_index = {nm: i for i, nm in enumerate(sorted(n for n in names if n))}
        if name in idx:
            n = idx[name] % (len(ch) * len(go))
        else:
            n = zlib.crc32(name.encode('utf-8')) % (len(ch) * len(go))
        return ch[n % len(ch)], go[(n // len(ch)) % len(go)]

    def fans_sound(self, m, side, kind='chant'):
        name = (m.names[side] if side < len(getattr(m, 'names', [])) else '') or ''
        if kind in ('chant', 'goal'):
            chant, goal = self.fans_pair(m, side)
            return chant if kind == 'chant' else goal
        fam = self.FAN_OOOH
        have = [x for x in fam if x in getattr(self.sfx, 'sounds', {})]
        if not have:
            have = ['crowd_2'] if 'crowd_2' in getattr(self.sfx, 'sounds', {}) else ['crowd_1']
        return have[zlib.crc32((name + '#oooh').encode('utf-8')) % len(have)]

    def _fans_side_pan(self, side):
        # جمهور فريقك ناحية المرمى اللي بتهجم عليه
        return 0.5 * self.pan_sign() * (1.0 if side == 0 else -1.0)

    def _team_fans(self, dt, m):
        st = getattr(self, 'fans_state', None)
        if st is None or st.get('match') is not m:
            st = self.fans_state = {'match': m, 'scores': list(m.score),
                                    'third': {0: False, 1: False}, 'kick': False,
                                    'cool': 0.0, 'events': []}
        crowd = self.settings.get('crowd', 0.6)
        st['cool'] = max(0.0, st['cool'] - dt)
        # بداية الماتش: كل جمهور بيعمل صوته
        if not st['kick'] and m.clock > 0.2:
            st['kick'] = True
            for side in (0, 1):
                snd = self.fans_sound(m, side)
                self.sfx.play(snd, self._fans_side_pan(side), 0.40 * crowd)
                st['events'].append(('kickoff', side, snd))
        # جون: جمهور اللي سجل بيعمل صوته
        if list(m.score) != st['scores']:
            for side in (0, 1):
                if m.score[side] > st['scores'][side]:
                    snd = self.fans_sound(m, side, 'goal')
                    if snd == 'crowd_roar':
                        # نفس الزئير اللي بيتشغل في نص الملعب: بنستخدم صوت تاني
                        # عشان مايتشغّلوش الاتنين في نفس اللحظة ويبقى صوت مكرر
                        snd = self.fans_sound(m, side, 'chant')
                    self.sfx.play(snd, self._fans_side_pan(side), 0.55 * crowd)
                    st['events'].append(('goal', side, snd))
            st['scores'] = list(m.score)
        # دخول التلث الأخير: جمهور صاحب الكورة بيعلى بصوته هو
        gx = getattr(m, 'my_goal_x', -sim.HALF_X)
        att = {0: (1.0 if gx < 0 else -1.0), 1: (-1.0 if gx < 0 else 1.0)}
        owner = m.ball.get('owner')
        side = getattr(owner, 'side', None)
        if side in (0, 1) and st['cool'] <= 0.0:
            x = m.ball['x']
            in_third = (x * att[side]) > sim.HALF_X * 0.62
            if in_third and not st['third'][side]:
                st['third'][side] = True
                st['cool'] = 3.0
                snd = self.fans_sound(m, side)
                self.sfx.play(snd, self._fans_side_pan(side), 0.34 * crowd)
                st['events'].append(('third', side, snd))
            elif not in_third:
                st['third'][side] = False
        else:
            for k in (0, 1):
                if st['third'][k]:
                    x = m.ball['x']
                    if (x * att[k]) <= sim.HALF_X * 0.62:
                        st['third'][k] = False

    def open_halftime(self):
        """قايمة نص الماتش: زي أي ماتش حقيقي، بتوقف اللعب وتسألك قبل الشوط التاني."""
        self.screen = 'halftime'
        self.idx = 0
        self.tones.stop_ball()
        self.say('نص الماتش. اختار من القايمة: ابدأ الشوط التاني، أو بدّل، أو غيّر التشكيل.')
        self.announce_row()

    def halftime_items(self):
        m = self.match
        subs = ('تبديل، فاضل ' + ar_num(m.subs_left[0])) if m else 'تبديل'
        return ['ابدأ الشوط التاني', subs, 'تغيير التشكيل', 'الإعدادات',
                'رجوع لقايمة نص الماتش']

    def run_halftime(self):
        pick = self.idx
        its = self.halftime_items()
        if pick == 0:
            self.start_second_half()
        elif pick == 1:
            self.subs_back = 'halftime'
            self.open_subs()
        elif pick == 2:
            cur = self.form if self.form in FORMS else None
            self.form = FORMS[0] if cur is None else FORMS[(FORMS.index(cur) + 1) % len(FORMS)]
            if self.match:
                try:
                    self.match.apply_form(0, self.form)
                except Exception as exc:
                    log('apply_form fail: %s' % exc)
            self.say('التشكيل بقى ' + self.form_label() + '، وهيتطبق على الشوط التاني.')
            self.announce_row()
        elif pick == 3:
            self.settings_back = 'halftime'
            self.go('settings')
        else:
            self.say('لسه في نص الماتش. اختار «ابدأ الشوط التاني» لما تكون جاهز.')
            self.announce_row()

    def start_second_half(self):
        if not self.match:
            self.go('menu')
            return
        try:
            self.match.swap_ends()
            self.say('الفرقتين بدّلوا المرامي. المرمى اللي كان على يمينك بقى على شمالك.')
        except Exception as exc:
            log('swap_ends fail: %s' % exc)
        self.screen = 'match'
        self.whistle('kickoff', 0.0, 0.7)
        self.say('الشوط التاني بدأ.')
        self.half_started = True

    def pause_items(self):
        subs = 'التبديلات: فاضل ' + ar_num(self.match.subs_left[0]) if self.match else 'التبديلات'
        return ['كمّل اللعب', subs,
                'الإحصائيات', 'طاقتي', 'سجل الماتش بالكلام', 'احفظ الماتش', 'إنهاء الماتش',
                'ارجع للقايمة الرئيسية']

    def sub_items(self):
        m = self.match
        if not m:
            return ['رجوع']
        if self.sub_stage == 0:
            rows = []
            for i, b in m.available_bench(0):
                rows.append('%s، رقم %s، تقييم %s' % (L.player_name(b), ar_num(b['num']), ar_num(b['str'])))
            return rows or ['مفيش بدلاء']
        rows = []
        for p in m.players[0]:
            rows.append('%s، رقم %s' % (p.name, ar_num(p.num)))
        return rows

    def items(self):
        if self.screen == 'menu':
            return self.menu_items()
        if self.screen == 'league':
            return [n for _, n in self.leagues()]
        if self.screen == 'team':
            return [self.pool_label(x) for x in self.all_teams()]
        if self.screen == 'opp':
            mine = (self.team_obj() or {}).get('id')
            return [self.pool_label(x) for x in self.all_teams()
                    if x['team'].get('id') != mine]
        if self.screen == 'settings':
            return self.settings_items()
        if self.screen == 'sfx':
            return self.sfx_items()
        if self.screen == 'keys':
            return self.key_items()
        if self.screen == 'first_run':
            return self.first_run_items()
        if self.screen == 'help':
            return self.help_rows()
        if self.screen == 'help_topic':
            return self.help_topic_items()
        if self.screen == 'changelog':
            return self.changelog_rows() + ['رجوع']
        if self.screen == 'custom':
            return self.custom_rows()
        if self.screen == 'search':
            return self.search_rows()
        if self.screen == 'training':
            return self.training_items()
        if self.screen == 'energy':
            return self.energy_items()
        if self.screen == 'sfx_pick':
            return self.sfx_pick_items()
        if self.screen == 'lineup':
            return self.lineup_items()
        if self.screen == 'swap':
            return self.swap_items()
        if self.screen == 'setpiece':
            return ['اضرب بالمسافة، وسيبها لما تبقى عايز القوة دي']
        if self.screen == 'extratime':
            return self.extratime_items()
        if self.screen == 'build':
            return self.build_items()
        if self.screen == 'saved_forms':
            return self.saved_form_items()
        if self.screen == 'halftime':
            return self.halftime_items()
        if self.screen == 'pause':
            return self.pause_items()
        if self.screen == 'subs':
            return self.sub_items()
        if self.screen == 'season':
            return self.season_items()
        if self.screen == 'cup':
            return self.cup_items()
        if self.screen == 'champ':
            return self.champ_items()
        if self.screen == 'captain':
            return self.captain_items()
        if self.screen in ('table', 'fixtures'):
            return self.list_items or ['رجوع']
        if self.screen == 'career':
            return self.career_items()
        if self.screen == 'archive':
            rows = EX.archive_rows(self.archive, 20)
            return rows + ['رجوع']
        if self.screen == 'ach':
            return EX.achievement_rows(self.ach) + ['رجوع']
        if self.screen == 'report':
            return ['رجوع']
        if self.screen == 'setpiece':
            sp = getattr(self, 'sp', None)
            if sp and sp.get('phase') == 'aim':
                if k == 'left':
                    self.sp_aim(dx=-0.12)
                    self.tick()
                    self.sfx.play('step', -0.4, 0.25)
                elif k == 'right':
                    self.sp_aim(dx=0.12)
                    self.tick()
                    self.sfx.play('step', 0.4, 0.25)
                elif k == 'up':
                    self.sp_aim(dh=0.10)
                    self.sfx.play('step', 0.0, 0.22)
                elif k == 'down':
                    self.sp_aim(dh=-0.10)
                    self.sfx.play('step', 0.0, 0.18)
                elif k in ('space', 'enter', 'shoot'):
                    self.sp_t = time.time()
                    self.say('قوة.')
            return
        if self.screen == 'pens':
            return self.pen_items()
        if self.screen == 'update':
            return self.update_items()
        return []

    def announce_row(self):
        its = self.items()
        if not its:
            return
        self.idx = max(0, min(self.idx, len(its) - 1))
        self.say(its[self.idx])

    def go(self, screen):
        if screen in ('team', 'opp'):
            try:
                total = len(self.all_teams())
                if screen == 'team':
                    self.say('اختار فريقك من أي دوري: ' + ar_num(total) + ' فريق.')
                else:
                    self.say('اختار الخصم بنفسك من أي دوري: ' + ar_num(max(0, total - 1)) + ' فريق.')
            except Exception:
                pass
        self.screen = screen
        self.idx = 0
        self.announce_row()

    # -- الحركة --

    def move(self, step):
        its = self.items()
        if not its:
            return
        self.idx = (self.idx + step) % len(its)
        self.tick()
        self.say(its[self.idx])

    def change(self, step):
        """شمال ويمين: بيغيّروا القيمة وبيقولوها."""
        if self.screen == 'first_run':
            key = self.first_run_rows()[self.idx][0]
            if key in ('test', 'done'):
                return
            rows = [r[0] for r in self.settings_rows()]
            if key in rows:
                self.screen = 'settings'
                self.idx = rows.index(key)
                self.change(step)
                self.screen = 'first_run'
                self.idx = [r[0] for r in self.first_run_rows()].index(key)
                self.say(self.first_run_items()[self.idx])
            return
        if self.screen == 'sfx':
            self.sfx_change(step)
            return
        if self.screen == 'settings':
            key = self.settings_rows()[self.idx][0]
            if key in ('stop', 'back'):
                return
            if key == 'lang':
                cur = L.LANGS.index(self.settings.get('lang', 'ar'))
                new_lang = L.LANGS[(cur + step) % len(L.LANGS)]
                self.settings['lang'] = new_lang
                L.set_lang(new_lang)
                self.spk.set_language(new_lang)
                self.comm.set_language(new_lang)
            elif key == 'level':
                self.settings['level'] = (self.settings['level'] + step) % len(LEVELS)
            elif key == 'length':
                self.settings['length'] = (self.settings['length'] + step) % len(LENGTHS)
            elif key == 'tempo':
                self.settings['tempo'] = (self.settings['tempo'] + step) % len(TEMPOS)
            elif key == 'crowd':
                self.settings['crowd'] = max(0.0, min(1.0, self.settings['crowd'] + 0.1 * step))
                self.set_bed()
            elif key in ('vol_my', 'vol_opp'):
                self.settings[key] = max(0.0, min(1.0, self.settings[key] + 0.1 * step))
            elif key == 'vol_comm':
                self.settings['vol_comm'] = max(0.0, min(1.0, self.settings['vol_comm'] + 0.1 * step))
                self.comm.set_volume(self.settings['vol_comm'])
            elif key in ('commentary', 'music', 'ball_tone', 'reader'):
                self.settings[key] = not self.settings[key]
                if key == 'ball_tone' and not self.settings[key]:
                    self.tones.stop_ball()
            elif key == 'pan_width':
                self.settings['pan_width'] = max(0.2, min(1.0, self.settings['pan_width'] + 0.1 * step))
            elif key == 'voice':
                modes = speechmod.Speech.MODES
                cur = modes.index(self.settings.get('voice', 'auto'))
                self.settings['voice'] = modes[(cur + step) % len(modes)]
                self.spk.mode = self.settings['voice']
                self.spk._check(force=True)
            elif key == 'pen_count':
                cur = self.PEN_CHOICES.index(self.settings.get('pen_count', 5)) if self.settings.get('pen_count', 5) in self.PEN_CHOICES else 1
                self.settings['pen_count'] = self.PEN_CHOICES[(cur + step) % len(self.PEN_CHOICES)]
                self.say(ar_num(self.settings['pen_count']) + ' ركلات')
            elif key == 'ref_strict':
                self.settings['ref_strict'] = (self.settings.get('ref_strict', 1) + step) % 3
                self.apply_rules()
                self.say(self.STRICT[self.settings['ref_strict']])
            elif key == 'keeper_level':
                self.settings['keeper_level'] = (self.settings.get('keeper_level', 1) + step) % 3
                self.apply_rules()
                self.say(self.STRICT[self.settings['keeper_level']])
            elif key == 'offside':
                self.settings['offside'] = not self.settings.get('offside', True)
                self.apply_rules()
                self.say('التسلل ' + ('شغال' if self.settings['offside'] else 'مقفول'))
            elif key == 'weak_device':
                self.settings['weak_device'] = not self.settings.get('weak_device', False)
                self.say('وضع الجهاز الضعيف: ' + ('شغال، الأصوات الثانوية اتشالت' if self.settings['weak_device'] else 'مقفول'))
            elif key == 'radar':
                self.settings['radar'] = not self.settings.get('radar', False)
                self.say('الرادار ' + ('شغال' if self.settings['radar'] else 'مقفول'))
            elif key == 'pressure':
                self.settings['pressure'] = not self.settings.get('pressure', True)
                self.say('نداء الضغط ' + ('شغال' if self.settings['pressure'] else 'مقفول'))
            elif key == 'comm_voice':
                self.set_comm_voice(step)
            elif key == 'comm_density':
                n = len(self.COMM_DENSITY)
                self.settings['comm_density'] = (self.settings.get('comm_density', 2) + step) % n
                if getattr(self, 'cast', None):
                    self.cast.density = self.settings['comm_density']
                self.say('كثافة التعليق: ' + self.comm_density_label() + '. '
                         + self.comm_density_detail())
            elif key == 'comm_style':
                self.settings['comm_style'] = 1 - int(self.settings.get('comm_style', 0))
                self.say('المعلق بقى ' + ('متحمس' if self.settings['comm_style'] else 'هادي'))
                self.say_comm('الكورة في النص، واللعب حلو النهاردة.')
            elif key == 'line_cues':
                self.settings['line_cues'] = not self.settings.get('line_cues', True)
                self.say('نغمة خطوط الملعب ' + ('شغالة: تكة عند نص الملعب وتكة أعلى عند حدود المنطقة'
                                               if self.settings['line_cues'] else 'مقفولة'))
            elif key == 'adaptive':
                self.settings['adaptive'] = not self.settings.get('adaptive', True)
                self.say('الصعوبة بتتغير لوحدها: ' + ('شغالة' if self.settings['adaptive'] else 'مقفولة'))
            elif key == 'reader_silence':
                cur = self.settings.get('reader_silence', 1)
                self.settings['reader_silence'] = (cur + step) % len(self.READER_SILENCE)
            elif key == 'verbosity':
                v = (self.settings.get('verbosity', 1) + step) % 3
                self.settings['verbosity'] = v
                self.reader_last = ''
                self.say(self.VERBOSITY[v])
            elif key == 'speech_rate':
                self.settings['speech_rate'] = (self.settings['speech_rate'] + step) % len(self.RATES)
                self.spk.set_rate(self.settings['speech_rate'])
            elif key == 'sentence':
                self.settings['sentence'] = (self.settings['sentence'] + step) % len(self.SENTENCES)
            elif key == 'frontback':
                self.settings['frontback'] = not self.settings.get('frontback', True)
                self.say('أمام وخلف ' + ('شغال: الحاجة اللي وراك ليها نقرة واطية' if self.settings['frontback'] else 'مقفول'))
            elif key == 'comm_rate':
                self.settings['comm_rate'] = max(-2, min(2, int(self.settings.get('comm_rate', 0)) + step))
                try:
                    self.comm.set_rate(self.settings['comm_rate'])
                except Exception as exc:
                    filelog('comm rate failed: %r' % (exc,))
                self.say('سرعة المعلق: ' + self.comm_rate_label(self.settings['comm_rate']))
                self.say_comm('الكورة في النص.')
            elif key == 'comm_heat':
                self.settings['comm_heat'] = max(0, min(2, int(self.settings.get('comm_heat', 1)) + step))
                if getattr(self, 'cast', None) is not None:
                    self.cast.heat = self.settings['comm_heat']
                self.say('حماس المعلق: ' + self.comm_heat_label(self.settings['comm_heat']))
                self.say_comm('الكورة في النص، والخصم بيرجع لورا.')
            elif key == 'comm2':
                self.set_comm2(step)
            elif key == 'comm2_voice':
                self.cycle_comm2_voice(step)
            elif key == 'audio_device':
                self.cycle_audio_device(step)
            elif key == 'stadium':
                n = len(STADIUMS)
                self.settings['stadium'] = (self.settings.get('stadium', n) + step) % (n + 1)
                self.say(self.stadium_label())
                self.set_bed()
            elif key == 'night':
                self.settings['night'] = not self.settings.get('night', False)
                # الجمهور بيتغير فورًا، مش من الماتش الجاي. والكلام بيقول اللي
                # بيحصل فعلاً: أرضية الجمهور بتوطى 35%، مفيش صدى مضاف.
                self.set_bed()
                self.say('الماتش ' + ('بالليل، أرضية الجمهور أوطى' if self.settings['night']
                                      else 'بالنهار'))
            elif key == 'weather':
                w = (int(self.settings.get('weather', 0) or 0) + 1) % 3
                self.settings['weather'] = w
                self.save_settings()
                self.say('أرض الملعب بقت ' + WEATHER_LABEL[w] + '. ' + WEATHER_NOTE[w])
                self.set_bed()
            elif key == 'score_alert':
                self.settings['score_alert'] = not self.settings.get('score_alert', True)
                self.say('تنبيه النتيجة ' + ('شغال' if self.settings['score_alert'] else 'مقفول'))
            elif key == 'pass_assist':
                self.settings['pass_assist'] = not self.settings.get('pass_assist', True)
                if self.match:
                    self.match.assist = self.settings['pass_assist']
                self.say('مساعدة التمرير ' + ('شغالة' if self.settings['pass_assist'] else 'مقفولة'))
            elif key == 'captain':
                squad = self.team_obj().get('players') or []
                if squad:
                    cur = int(self.settings.get('captain', 9) or 0)
                    self.settings['captain'] = (cur + step) % len(squad)
                    self.say('الكابتن: ' + self.captain_label())
            elif key == 'gamepad':
                self.settings['gamepad'] = not self.settings.get('gamepad', True)
                self.setup_pad()
                self.say('يد التحكم ' + ('شغالة' if self.settings['gamepad'] else 'مقفولة'))
            self.save_settings()
            self.tick()
            self.say(self.settings_items()[self.idx])
            return
        if self.screen == 'build':
            rows = self.build_rows()
            key = rows[min(self.idx, len(rows) - 1)][0]
            if key in ('def', 'mid', 'att'):
                if self.change_build(key, step):
                    self.tick()
                    self.say(self.build_items()[self.idx])
            return
        if self.screen == 'swap':
            return
        if self.screen == 'lineup':
            rows = self.lineup_rows()
            key = rows[min(self.idx, len(rows) - 1)][0]
            if key == 'form':
                cur = self.form if self.form in FORMS else None
                if cur is None:
                    self.form = FORMS[0]
                else:
                    self.form = FORMS[(FORMS.index(cur) + step) % len(FORMS)]
                self.tick()
                self.say('التشكيل بقى ' + self.form_label())
            elif key == 'plan':
                self.plan = PLANS[(PLANS.index(self.plan) + step) % len(PLANS)]
                self.tick()
                self.say('الخطة بقت ' + PLAN_LABEL[self.plan])

    def activate(self):
        scr = self.screen
        if scr == 'menu':
            pick = self.idx
            if pick == 0:
                self.go('league')
            elif pick == 1:
                self.open_season()
            elif pick == 2:
                self.open_cup()
            elif pick == 3:
                self.open_pens()
            elif pick == 4:
                self.go('settings')
            elif pick == 5:
                self.open_update()
            elif pick == 6:
                self.open_career()
            elif pick == 7:
                self.open_archive()
            elif pick == 8:
                self.open_ach()
            elif pick == 9:
                self.open_report()
            elif pick == 10:
                self.open_help()
            elif pick == 11:
                self.open_training()
            elif pick == 12:
                self.start_skill_test()
            elif pick == 13:
                self.open_energy()
            elif pick == 14:
                self.resume_live()
            elif pick == 15:
                self.open_search()
            elif pick == 16:
                self.open_custom()
            elif pick == 17:
                self.open_champ()
            else:
                self.say('ده لسه مش متوصل في نسخة بايثون. جرّب ماتش ودية أو الإعدادات.')
            return
        if scr == 'league':
            self.pick_league(self.idx)
            self.go('team')
            return
        if scr == 'team':
            self.choose_team(self.idx)
            return
        if scr == 'opp':
            self.choose_opp(self.idx)
            return
        if scr in ('career', 'report', 'archive', 'ach'):
            self.go('menu')
            return
        if scr == 'custom':
            self.custom_activate()
            return
        if scr == 'search':
            if self.idx >= len(self.search_hits):
                self.go('menu')
                return
            self.speak_search_hit()
            return
        if scr == 'training':
            if self.idx >= len(TRAIN_ROWS):
                self.go('menu')
                return
            self.start_training(self.idx)
            return
        if scr == 'energy':
            if self.idx >= len(self.energy_items()) - 1:
                self.go('menu')
                return
            self.say(self.energy_items()[self.idx])
            return
        if scr == 'help':
            self.open_help_topic()
            return
        if scr == 'help_topic':
            if self.idx >= len(HELP_TOPICS[self.help_topic][1]):
                self.go('help')
                return
            self.say(HELP_TOPICS[self.help_topic][1][self.idx])
            return
        if scr == 'changelog':
            if self.idx >= len(self.changelog_data()):
                self.go('settings')
                return
            self.speak_changelog_entry()
            return
        if scr == 'first_run':
            key = self.first_run_rows()[self.idx][0]
            if key == 'test':
                self.say('الصوت شغال. لو سمعت الجملة دي يبقى كله تمام.')
            elif key == 'done':
                self.settings['first_run'] = True
                self.save_settings()
                self.go('menu')
            else:
                self.change(1)
            return
        if scr == 'keys':
            self.start_key_wait()
            return
        if scr == 'sfx':
            key = self.sfx_rows()[self.idx][0]
            if key == 'back':
                self.go('settings')
            else:
                self.open_sfx_pick()
            return
        if scr == 'sfx_pick':
            self.sfx_pick_activate()
            return
        if scr == 'settings':
            key = self.settings_rows()[self.idx][0]
            if key == 'back':
                back = self.settings_back
                self.settings_back = 'menu'
                self.go(back)
            elif key == 'comm_test':
                self.test_commentator_voice()
            elif key == 'online_comm':
                self.open_online_key()
            elif key == 'changelog':
                self.open_changelog()
            elif key == 'export':
                self.export_settings()
            elif key == 'import':
                self.import_settings()
            elif key == 'sfx':
                self.open_sfx()
            elif key == 'keys':
                self.open_keys()
            elif key == 'per_comp':
                self.save_comp_settings()
                self.say('حفظت إعدادات المسابقة دي: ' + self.comp_settings_line() + '.')
            elif key == 'stereo':
                self.stereo_test()
            elif key == 'stop':
                self.spk.stop()
                self.say('الوقوف ده مش محتاج تأكيد. أي كلام بيتكلم بيتقفل بإم.')
            else:
                self.change(1)
            return
        if scr == 'extratime':
            if self.idx == 0:
                self.play_extra_time()
            else:
                # ترجيح على طول: بنكمل تسجيل النتيجة، والكأس بيحسمها بركلات الترجيح
                self.screen = 'match'
                self.extra_done = True
                self.end_match()
            return
        if scr == 'swap':
            self.swap_confirm()
            return
        if scr == 'lineup':
            rows = self.lineup_rows()
            key = rows[min(self.idx, len(rows) - 1)][0]
            if key == 'build':
                self.open_build()
            elif key == 'saved':
                self.open_saved_forms()
            elif key == 'show':
                self.speak_lineup()
            elif key == 'swap':
                self.open_swap()
            elif key == 'kits':
                self.say_kits()
            elif key == 'opp':
                self.say_opponent_info()
            elif key == 'save':
                self.save_fav_lineup()
            elif key == 'load':
                self.load_fav_lineup()
            elif key == 'play':
                self.start_match()
            elif key == 'back':
                self.go('opp')
            else:
                self.change(1)
            return
        if scr == 'build':
            rows = self.build_rows()
            key = rows[min(self.idx, len(rows) - 1)][0]
            if key == 'save':
                self.save_my_form()
                self.form = dict(self.settings['my_form'])
                self.say('التشكيل بقى ' + self.form_label())
                self.go('lineup')
            elif key == 'back':
                self.go('lineup')
            else:
                self.change(1)
            return
        if scr == 'saved_forms':
            rows = self.saved_form_rows()
            key = rows[min(self.idx, len(rows) - 1)][0]
            if key == 'back' or key == 'none':
                self.go('lineup')
            else:
                saved = self.settings.get('saved_forms') or []
                i = int(key[3:])
                if 0 <= i < len(saved):
                    self.form = dict(saved[i])
                    self.say('التشكيل بقى ' + self.form_label())
                self.go('lineup')
            return
        if scr == 'halftime':
            self.run_halftime()
            return
        if scr == 'pause':
            self.run_pause()
            return
        if scr == 'subs':
            self.confirm_sub()
            return
        if scr == 'season':
            self.season_activate()
            return
        if scr == 'cup':
            self.cup_activate()
            return
        if scr == 'champ':
            self.champ_activate()
            return
        if scr == 'captain':
            self.captain_activate()
            return
        if scr in ('table', 'fixtures'):
            self.go(getattr(self, 'list_back', 'season') or 'season')
            return

    def speak_lineup(self):
        team = self.team_obj()
        players = self.xi_players()
        parts = ['تشكيلة ' + team.get('name', '') + '، تشكيل ' + self.form_label() + '.']
        for p in players[:11]:
            parts.append('%s، رقم %s' % (p.get('name', ''), ar_num(p.get('num', 0))))
        self.say('. '.join(parts))

    # -- الماتش --

    def start_match(self, opp_id=None, training=0, skill=False):
        self.subbed_in = set()
        team = self.team_obj()
        opp = self.opp_obj() if not opp_id else (self.find_team(opp_id) or {}).get('team')
        if not opp:
            opp = {'name': 'الخصم', 'players': []}
        if opp.get('id') and opp.get('id') == team.get('id'):
            opp = {'name': 'الخصم', 'players': []}
        minutes = LENGTHS[self.settings['length']][1]
        level = ['easy', 'normal', 'hard'][self.settings['level']]
        self.save_comp_settings()
        if training:
            opp = {'name': 'الدفاع', 'players': list(team.get('players') or [])}
        # أرض الملعب بتتحكم في سرعة الكورة والارتداد جوه المحاكاة
        sim.RULES['wet'] = WEATHER_WET[int(self.settings.get('weather', 0) or 0) % 3]
        self.extra_done = False
        # ترتيب اللاعيبة اللي المستخدم حطّه بنفسه: لاعب مكان لاعب
        team = dict(team)
        team['players'] = self.xi_players()
        # كل ماتش بعشوائية جديدة، وإلا كل ماتش بيتلعب بنفس الأحداث بالظبط
        self.match = sim.Match(team, opp, minutes=minutes, rng=random.Random(), form=self.form,
                               plan=self.plan, level=level, training=training,
                               assist=self.settings.get('pass_assist', True),
                               captain=self.settings.get('captain', 9), skill=skill)
        self.match_stadium = self.match.rng.randrange(len(STADIUMS))
        self.skill_said = False
        self.cue_timer = 0.0
        self.cue_mute = 0.0
        self.ev_seen = 0
        self.reader_gap = 1.5
        self.reader_last = ''
        self.ping_cool = 0.0
        self.held = (0, 0)
        self.screen = 'prematch'
        self.idx = 0
        # نهائي؟ الماتش بيبقى ليه جو مختلف: جمهور أعلى، وأبواق، وكلام عن الكأس
        self.final_match = False
        try:
            if self.cup:
                _fx = self.cup.next_fixture()
                if _fx and int(_fx.get('round') or 0) >= 6:
                    self.final_match = True
        except Exception:
            self.final_match = False
        if self.settings['crowd'] > 0.02:
            _cv = self.settings['crowd']
            if self.final_match:
                # ملعب النهائي مليان: نفس التسجيلات الحقيقية بس أعلى ومعاها أبواق
                self.sfx.play('crowd_wide', 0.0, 0.65 * _cv)
                self.sfx.play('crowd_roar', 0.0, 0.55 * _cv)
                self.sfx.play('horn_up', -0.4, 0.45 * _cv)
                self.sfx.play('horn_up', 0.4, 0.45 * _cv)
            else:
                self.sfx.play('crowd_wide', 0.0, 0.35 * _cv)
        if self.final_match:
            self.say('نهائي! الملعب مليان. %s قصاد %s، والكأس مستنية اللي يكسب.' % (
                self.match.names[0], self.match.names[1]))
        else:
            self.say(L.tr('اللاعبين بيدخلوا الملعب. %s قصاد %s. الملعب النهاردة %s.') % (
                L.club(self.match.names[0]), L.club(self.match.names[1]),
                L.tr(STADIUMS[self.stadium_of_match()][0])))
        missing = []
        if not self.squad_is_verified(team):
            missing.append(self.match.names[0])
        if not self.squad_is_verified(opp):
            missing.append(self.match.names[1])
        if missing:
            self.say('تشكيلة %s لسه مش متأكدة في النسخة دي، أسماء اللاعيبة تقديرية مش حقيقية.' %
                     ' و'.join(missing))
        self.half_said = False
        self.comm_gap = 12.0
        self.cast = kora_comm.Commentator(self.settings.get('comm_density', 2),
                                          heat=int(self.settings.get('comm_heat', 1) or 0))
        self.comm2_setup()
        self.cast_tense_at = 0.0
        self.cast_chance_at = 0.0
        self.cast_time_at = 0.0
        self.comm_stat = {'req': 0, 'skip': 0, 'play': 0}
        self.comm_lines_played = 0
        self.set_bed()

    def update(self, dt):
        if self.screen == 'pens':
            self.pen_update(dt)
            return
        if self.screen == 'setpiece':
            self.sp_update(dt)
            return
        if self.screen != 'match' or not self.match:
            return
        m = self.match
        if self.charge:
            self.charge_cool = getattr(self, 'charge_cool', 0.0) - dt
            if self.charge_cool <= 0.0:
                self.charge_cool = 0.10
                now = time.time()
                power = max(0.0, min(1.0, (now - min(c.get('t', now) for c in self.charge.values()))
                                 / self.CHARGE_FULL))
                self.tones.tick(power, 0.0, 0.5)
        self.hold_delay = max(0.0, getattr(self, 'hold_delay', 0.0) - dt)
        # الحركة بتتنادى كل فريم، حتى لو مفيش زرار مضغوط: من غير كده اللاعب
        # بيتجمد في مكانه أول ما تسيب الأسهم (التباطؤ اللي في move مكانش بيتنفذ
        # أصلاً)، فالزخم والوقوف المفاجئ مكانوش موجودين.
        if self.hold_delay <= 0.0:
            _slide_before = getattr(m, 'slide_at', None)
            m.move(self.held[0], self.held[1], dt, sprint=bool(getattr(m, 'sprint', False)))
            # زحلقة على أرض مبلولة: صوت نعل حقيقي (تسجيل خطوة موجود، مش نسخة
            # معدّلة) بيتقال مرة واحدة مع بداية الزحلقة
            if getattr(m, 'slide_at', None) != _slide_before and \
                    getattr(m, 'slide_at', None) is not None:
                _sp = m.controlled_player()
                _pan = max(-1.0, min(1.0, _sp.y * self.pan_sign() / 34.0))
                self.sfx.play('step', _pan, 0.42)
            self.step_cool = getattr(self, 'step_cool', 0.0) - dt
            if self.held != (0, 0) and self.step_cool <= 0.0 and \
                    ('step' in self.sfx.sounds or 'step' in self.sfx.families):
                # خطوة كل قد إيه: أسرع لما يجري، وأهدى لما يبقى تعبان
                p = m.controlled_player()
                rate = 0.26 + (1.0 - max(0.0, p.energy)) * 0.18
                self.step_cool = max(0.16, min(0.6, rate))
                dx, dy = self.held
                pan = 0.75 * dx if dx else 0.0
                vol = 0.30 + 0.25 * max(0.0, min(1.0, p.energy))
                self.sfx.play('step', pan, vol)
                if dy < 0:
                    # لورا: نقرة واطية مع الخطوة، عشان اتجاه الحركة يبان
                    self.tones.thud(pan, 0.35)
                elif dy > 0 and ('step' in self.sfx.sounds or 'step' in self.sfx.families):
                    # لقدام: خطوة أخف شوية وباينة
                    self.sfx.play('step', pan, vol * 0.8)
        if self.pad:
            self.pad_input(dt)
        if m.skill and not getattr(self, 'skill_said', False) and m.stats['passes'][0] >= 10:
            self.skill_said = True
            done = m.stats['passes'][0]
            ok = m.pass_ok_events
            pct = int(round(ok * 100.0 / max(1, done)))
            self.say('خلصت اختبار التمرير: %s تمريرة، وصل منهم %s، دقة %s في المية.' % (
                ar_num(done), ar_num(ok), ar_num(pct)))
            self.end_match()
            return
        ev = m.step(dt * TEMPOS[self.settings['tempo']][1])
        self.drain_events()
        # آخر الدقايق: إعلان واحد بس، بقارئ الشاشة، عشان تعرف الوقت والنتيجة
        # حتى لو التعليق مقفول. مش كلام في اللعب المفتوح: مرة واحدة عند اللحظة دي.
        if not getattr(self, 'late_said', False) and self.screen == 'match':
            _left = m.minutes * 60.0 - m.clock
            _mark = max(120.0, min(600.0, m.minutes * 60.0 * 0.25))
            if 0.0 < _left <= _mark:
                self.late_said = True
                _diff = m.score[0] - m.score[1]
                if _diff > 0:
                    _state = 'انت متقدم'
                elif _diff < 0:
                    _state = 'انت متأخر'
                else:
                    _state = 'متعادلين'
                self.say('فاضل %s. النتيجة %s مقابل %s، و%s.' % (
                    'عشر دقايق' if _mark >= 570 else 'شوية صغيرين',
                    ar_num(m.score[0]), ar_num(m.score[1]), _state))
        if ev in ('goal0', 'goal1'):
            self.comm_flush('goal')
            mine = (ev == 'goal0')
            crowd_g = max(0.15, self.settings['crowd'])
            if mine:
                # جونك: زئير جمهور حقيقي، وقوته على قد أهمية الجون.
                # جون التعديل أو الفوز في آخر الماتش بيفرّق عن جون وانت كسبان بثلاثة.
                imp = self.goal_importance(m)
                # نداءات المكان بتكتم ٢٫٥ ثانية، واللي شغال منها بيتوقف،
                # عشان الزئير يبقى هو الصوت المسموع في لحظة الجون
                # كتم نداءات المكان بس: وقف كل الأصوات كان بيسيب الملعب ساكت
                # لما أرضية الجمهور ماترجعش، فاتشال
                self.cue_mute = 2.5
                self.sfx.play('crowd_roar', 0.0, (0.55 + 0.45 * imp) * crowd_g)
                self.sfx.play('crowd_2', 0.0, (0.15 + 0.35 * imp) * crowd_g)
                # احتفال اللاعب بعد الزئير، مش في نفس اللحظة
                self.celebrate_at = m.clock + 1.4
                if imp >= 0.75:
                    # جون مهم: الملعب كله بيقوم، والأبواق بتضرب معاه
                    self.sfx.play('horn_up', 0.0, 0.7 * crowd_g)
                    self.sfx.play('crowd_1', -0.5, 0.45 * crowd_g)
                    self.sfx.play('crowd_3', 0.5, 0.45 * crowd_g)
                    self.crowd_boost = 8.0
                elif imp >= 0.45:
                    self.sfx.play('crowd_1', -0.4, 0.3 * crowd_g)
                    self.crowd_boost = 6.0
                else:
                    self.crowd_boost = 4.0
            else:
                # جون عليك: استهجان وصوافر، زي ما الملعب بيعمل
                self.cue_mute = 2.5
                self.sfx.play('crowd_boo', 0.0, 0.9 * crowd_g)
                self.whistle('goal_against', 0.0, 0.55)
                self.sfx.play('crowd_groan', 0.0, 0.45 * crowd_g)
            if self.settings['commentary']:
                scorer = getattr(m, 'last_goal_scorer', '') or ''
                if mine:
                    line = 'جووووول! ' + (scorer + ' ' if scorer else '') + 'بيسجل في مرمى ' + \
                           m.names[1] + '! النتيجة ' + ar_num(m.score[0]) + ' مقابل ' + \
                           ar_num(m.score[1]) + '.'
                else:
                    line = 'جون عليك. ' + (scorer + ' ' if scorer else '') + 'سجل في مرماك. النتيجة ' + \
                           ar_num(m.score[0]) + ' مقابل ' + ar_num(m.score[1]) + '.'
                self.say_comm(line)
            elif self.settings.get('score_alert', True):
                self.say(('جون لك! ' if mine else 'جون عليك. ') + 'النتيجة ' +
                         ar_num(m.score[0]) + ' مقابل ' + ar_num(m.score[1]) + '.')
        elif ev == 'end':
            self.end_match()
            return
        # نداءات المكان: أقرب اللاعيبة والكورة، كل واحد باتجاهه
        weak = bool(self.settings.get('weak_device'))
        self.cue_timer -= dt
        self.cue_mute = max(0.0, getattr(self, 'cue_mute', 0.0) - dt)
        _cel = getattr(self, 'celebrate_at', None)
        if _cel is not None and m.clock >= _cel:
            self.celebrate_at = None
            # احتفال اللاعب: تسجيل حقيقي، بعد ما الزئير يهدى شوية
            self.sfx.play('celebrate', 0.15,
                          0.45 * max(0.3, self.settings.get('crowd', 0.6)))
        if self.cue_timer <= 0 and not weak and self.cue_mute <= 0.0:
            self.cue_timer = 0.24
            vol_my = self.settings.get('vol_my', 0.7)
            vol_opp = self.settings.get('vol_opp', 0.7)
            for item in m.audible(radius=26.0):
                pan = item['pan'] * self.settings['pan_width']
                if self.settings.get('frontback', True) and item.get('depth', 0.0) < -2.0:
                    # الحاجة اللي وراك: نقرة واطية مع الصوت، عشان الاتجاه يبان في العمق مش الشمال واليمين بس
                    if item['dist'] < 18.0:
                        self.tones.thud(pan, 0.5 if item['kind'] != 'ball' else 0.7)
                if item['kind'] == 'ball':
                    # صوت دحرجة الكورة الحقيقي، مش صوت رفسة في كل مرة
                    if 'ball_1' in self.sfx.sounds:
                        name_b = 'ball_1' if (item.get('i', 0) % 2 == 0) else 'ball_2'
                        # الكورة هي أهم صوت مكاني في اللعبة: تفضل أعلى من نداءات اللاعيبة
                        self.sfx.play(name_b, pan, 0.36)
                    else:
                        self.sfx.play('ball' if 'ball' in self.sfx.sounds or 'ball' in self.sfx.map else 'kick', pan, 0.40)
                elif item['side'] == 0:
                    if vol_my > 0.02:
                        self.sfx.play('cue_my_%d' % (1 + (item.get('i', 0) % 5)), pan, 0.34 * vol_my)
                else:
                    if vol_opp > 0.02:
                        self.sfx.play('cue_opp_%d' % (1 + (item.get('i', 0) % 5)), pan, 0.34 * vol_opp)
        # الكورة بعدت عن مرماك: بترجع لاعب من الملعب تلقائياً
        if getattr(m, 'user_keeper', False) and abs(m.ball['x'] - m.my_goal_x) > 46.0:
            m.user_keeper = False
            m.switch_player()
            self.say('الكورة بعدت عن مرماك، رجعتلك لاعب من الملعب.')
        self.crowd_cool = max(0.0, getattr(self, 'crowd_cool', 0.0) - dt)
        self.crowd_boost = max(0.0, getattr(self, 'crowd_boost', 0.0) - dt)
        if self.settings['crowd'] > 0.02 and self.crowd_cool <= 0.0 and not weak:
            self.crowd_cool = 1.6
            # الجمهور بيعلى كل ما الكورة تقرب من أي مرمى، وبيفضل عالي شوية بعد الركنية
            prox = min(1.0, abs(m.ball['x']) / (sim.HALF_X or 52.5))
            boost = 1.0 + 0.7 * min(1.0, self.crowd_boost / 5.0)
            # آخر عشر دقايق والنتيجة قريبة: الجمهور بيتوتر
            left = m.minutes * 60 - m.clock
            if left <= 600 and abs(m.score[0] - m.score[1]) <= 1:
                boost *= 1.25
            # فارق كبير في النتيجة: جمهورك بيهدى لو خسران، وبيسخن لو كسبان
            diff = m.score[0] - m.score[1]
            if diff <= -2:
                boost *= 0.78
            elif diff >= 2:
                boost *= 1.12
            # النتيجة اتحسمت والناس بتبدأ تسيب الملعب: الجمهور بيخف ومش بيرد بنفس القوة
            if abs(diff) >= 3 and left <= 900:
                boost *= 0.55
            # الجمهور بيتنفس مع صاحب الكورة: بيحبس نفسه لما فريقي يهجم
            # (وترقب)، ويزعق لما الخصم يهجم على مرماك. قبل كده كان مستواه
            # بيتحسب من مكان الكورة بس، فماكانش بيفرّق مين بيهجم.
            _own = m.ball['owner']
            _prog = (m.ball['x'] - m.my_goal_x) * m.dir
            if _own is not None:
                if _own.side == 0 and _prog > sim.PITCH_X * 0.55:
                    boost *= 0.72
                elif _own.side == 1 and _prog < sim.PITCH_X * 0.45:
                    boost *= 1.25
            self.crowd_level_last = 0.05 * self.settings['crowd'] * (1.0 + 1.4 * prox) * boost
            self.sfx.play('crowd_2_wide', m.ball['y'] * self.pan_sign() / 34.0 * 0.35,
                          self.crowd_level_last)
        # النتيجة اتحسمت: أرضية الجمهور نفسها بتخف، زي ملعب بيفضى في آخر الماتش
        _left = m.minutes * 60 - m.clock
        thin = bool(abs(m.score[0] - m.score[1]) >= 3 and _left <= 900)
        if thin != getattr(self, 'bed_thin', None):
            self.bed_thin = thin
            _vols = getattr(self, 'bed_vols', None) or []
            for i, ch in enumerate(getattr(self, 'bed_layers', None) or []):
                try:
                    base = _vols[i] if i < len(_vols) else None
                    if base:
                        ch.set_volume(base * (0.45 if thin else 1.0))
                except Exception as exc:
                    log('bed thin fail: %s' % exc)
        # سلسلة تمريرات: الجمهور بيعلى لما فريقه بيفضل ماسك الكورة
        if not weak:
            self._pass_chain(dt, m)
        # هجمة مرتدة: الكورة بتتقطع في نصهم وبتوصل نص الملعب في ثواني
        if not weak:
            self._counter_check(dt, m)
        # هوية صوت لكل فريق: جمهور فريقك ليه صوته هو، وجمهور الخصم ليه صوته
        if self.settings['crowd'] > 0.02 and not weak:
            self._team_fans(dt, m)
        # بلل النجيلة للأصوات: صوت الكورة بيتحسب منه
        try:
            self.sfx.wet = float(getattr(m, 'wet', 0.0) or 0.0)
        except Exception:
            self.sfx.wet = 0.0
        # وقت بدل ضايع: الحكم بيقول كام دقيقة قبل نهاية كل شوط
        st = getattr(self, 'added_said', None)
        if st is None:
            st = self.added_said = set()
        if 'h1' not in st and m.clock >= m.minutes * 30 - 1.0:
            st.add('h1')
            self.say_ref(added_line(m.added[0]))
        if 'h2' not in st and m.clock >= m.minutes * 60 - 1.0:
            st.add('h2')
            self.say_ref(added_line(m.added[1]))
        # وصف تلقائي من غير زرار: اللعبة بتحكي اللي شايفه في لحظات محددة
        if self.settings.get('commentary') and not getattr(self, 'narr_marks_done', None):
            self.narr_marks_done = set()
        if self.settings.get('commentary'):
            total = float(max(1, m.minutes * 60))
            for frac in (0.25, 0.75):
                key = int(frac * 100)
                if key not in self.narr_marks_done and m.clock >= total * frac:
                    self.narr_marks_done.add(key)
                    try:
                        self.say_comm(self.narrate_short())
                    except Exception:
                        pass
        # نص الماتش: صافرة وجمهور لكل حد، والكلام على قد إعداداته
        if not getattr(self, 'half_said', False) and m.clock >= m.half_at:
            self.half_said = True
            self.comm_flush('half time')
            self.whistle('half', 0.0, 0.75)
            crowd_h = max(0.15, self.settings.get('crowd', 0.6))
            self.sfx.play('crowd_2', 0.0, 0.3 * crowd_h)
            if self.settings.get('commentary'):
                try:
                    rec = EX.match_record(m, L.club(m.names[0]), L.club(m.names[1]),
                                          self.match_mode, self.settings.get('level', 1))
                    for line in EX.half_time(rec):
                        self.say_comm(line)
                except Exception:
                    self.say_comm('نص الماتش. النتيجة ' + ar_num(m.score[0]) + ' مقابل ' +
                                  ar_num(m.score[1]) + '.')
            elif self.settings.get('score_alert', True):
                self.say('نص الماتش. النتيجة ' + ar_num(m.score[0]) + ' مقابل ' +
                         ar_num(m.score[1]) + '.')
            self.open_halftime()
        # المعلق: كل حدث في الملعب بيتحوّل جملة، والجُمل بتتبدل ببعض
        if self.settings.get('commentary'):
            feed = getattr(m, 'comm_feed', None)
            if feed:
                for ev in feed[:20]:
                    if ev.get('side') is not None and not ev.get('team'):
                        ev['team'] = m.names[ev['side']]
                    self.cast.feed(ev, m.clock)
                    if getattr(self, 'analyst', None) is not None:
                        self.analyst.feed(ev, m.clock)
                del feed[:20]
            self.cast_tense(m, dt)
            # القارئ بيتكلم؟ المعلق بيستنى لما يخلص
            if m.clock >= getattr(self, 'reader_until', -99.0):
                line = self.cast.next_line(m.clock)
                if line:
                    self.comm_queue_line(line)
            self.comm_tick()
            self.comm2_tick(m)
        # خطوط الملعب: تكة قصيرة لما الكورة تعدي نص الملعب أو حدود المنطقة،
        # عشان اللي بيسمع يعرف إن اللعب دخل التلت الأخير أو المنطقة.
        if self.settings.get('line_cues', True):
            _prog = (m.ball['x'] - m.my_goal_x) * m.dir
            _prev = getattr(self, 'line_prev', None)
            if _prev is not None and abs(_prog - _prev) < 12.0:
                _half = sim.PITCH_X / 2.0
                _box = sim.PITCH_X - sim.BOX_DEPTH
                _pan = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0))
                _vol = 0.9 * max(0.15, self.settings.get('crowd', 0.6))
                if (_prev < _half <= _prog) or (_prog < _half <= _prev):
                    self.tones.line_cue('line_half', _pan, _vol)
                if (_prev < _box <= _prog) or (_prog < _box <= _prev):
                    self.tones.line_cue('line_box', _pan, _vol)
            self.line_prev = _prog
        # المعلق: جملة كل شوية عن مكان اللعب (اتقفلت لصالح التعليق المستمر)
        if self.settings.get('commentary') and not getattr(self, 'cast', None):
            self.comm_gap = getattr(self, 'comm_gap', 12.0) - dt
            if self.comm_gap <= 0:
                self.comm_gap = 14.0
                z = m.zone()
                who = z['who']
                if who == 'عندك':
                    line = 'الكورة عندك ' + z['side'] + '.'
                elif who == 'مع زميلك':
                    line = 'الكورة مع زميلك ' + z['third'] + '.'
                elif who == 'مع الخصم':
                    line = 'الخصم معاه الكورة ' + z['third'] + '.'
                else:
                    line = 'الكورة سايبة ' + z['third'] + '.'
                self.say_comm(line)
        pan = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))
        if self.settings['ball_tone']:
            # كورة في الهوا بتبقى أهدى وأبعد، والارتفاع داخل في المسافة
            height = m.ball_height()
            self.tones.set_ball(m.ball_distance(), pan, 0.85 / (1.0 + 0.30 * height))
        else:
            self.tones.stop_ball()
        if self.settings.get('pressure', True):
            # قد إيه أقرب مدافع: بيتسمع في مستوى النداء ومكانه، مش بالكلام
            self.press_cool = getattr(self, 'press_cool', 0.0) - dt
            if self.press_cool <= 0.0:
                me = m.controlled_player()
                near, nd = None, 1e9
                for q in m.players[1]:
                    d = math.hypot(q.x - me.x, q.y - me.y)
                    if d < nd:
                        nd, near = d, q
                if near is not None and nd < PRESSURE_RANGE:
                    self.press_cool = 0.45
                    close = 1.0 - nd / PRESSURE_RANGE
                    pan = max(-1.0, min(1.0, (near.y - me.y) / 12.0)) * self.settings['pan_width']
                    self.sfx.play('cue_opp', pan, 0.10 + 0.35 * close)
                    self.press_level = round(0.10 + 0.35 * close, 2)
                else:
                    self.press_cool = 0.2
        if self.settings.get('radar'):
            self.radar_cool = getattr(self, 'radar_cool', 0.0) - dt
            if self.radar_cool <= 0.0:
                self.radar_cool = 0.9
                best = None
                bd = 1e9
                for p in m.players[1]:
                    d = math.hypot(p.x - m.controlled_player().x, p.y - m.controlled_player().y)
                    if d < bd:
                        bd, best = d, p
                if best is not None:
                    self.tones.ping(max(-1.0, min(1.0, best.y * self.pan_sign() / 34.0)), 0.7)
        self.ping_cool = max(0.0, self.ping_cool - dt)
        eta = m.ball_eta()
        if eta is not None and 0.3 < eta < 0.75 and self.ping_cool <= 0:
            self.tones.ping(pan, 0.85)
            self.ping_cool = 0.9
        self.far_cool = max(0.0, getattr(self, 'far_cool', 0.0) - dt)
        if self.settings.get('verbosity', 1) > 0 and self.far_cool <= 0.0:
            dist = m.ball_distance()
            last = getattr(self, 'far_last', dist)
            if dist > 30.0 and dist > last + 0.5:
                self.far_cool = 7.0
                pan = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))
                # صوت مختلف عن تنبيه الضغط: الاتنين كانوا بيستخدموا نفس النغمة
                self.tones.thud(pan, 0.6)
                self.say('الكورة بعدت عنك.')
            self.far_last = dist
        # النفس لما طاقة لاعبك تقل: بيتسرّع ويعلى كل ما تتعب
        me_now = m.controlled_player()
        if me_now is not None and not weak and self.settings.get('sfx', 1.0) > 0:
            energy_now = max(0.0, min(1.0, me_now.energy))
            # النفس مش مربوط بالخزان بس: اللي بيجري سريع بيتنفس تقيل حتى لو
            # لسه فيه طاقة، زي أي حد في الملعب. الصوت هادي عشان مايزعجش.
            if getattr(m, 'sprint', False) and self.held != (0, 0):
                self.breath_cool = getattr(self, 'breath_cool', 0.0) - dt
                if self.breath_cool <= 0.0:
                    self.breath_cool = 1.4
                    self.sfx.play(VOICE_BREATH.get(getattr(me_now, 'voice', 2), 'breath'), 0.0, 0.12)
            elif energy_now < 0.45:
                self.breath_cool = getattr(self, 'breath_cool', 0.0) - dt
                if self.breath_cool <= 0.0:
                    self.breath_cool = 1.1 + energy_now * 2.2
                    self.sfx.play(VOICE_BREATH.get(getattr(me_now, 'voice', 2), 'breath'), 0.0,
                                  0.10 + (0.45 - energy_now) * 0.55)
            else:
                self.breath_cool = 0.4
        self.reader_tick(dt)

    REF_WORDS = {'corner': 'ركنية', 'goalkick': 'ضربة مرمى', 'throwin': 'تماس'}
    # صوت مختلف لكل حدث، مش صافرة واحدة لكل حاجة
    EVENT_SFX = {'corner': ('crowd_2_wide', 0.45), 'throwin': ('crowd_2', 0.22),
                 'goalkick': ('whistle_1', 0.6), 'offside': ('whistle_7', 0.85)}

    def drain_events(self):
        m = self.match
        if m is None:
            return
        while self.ev_seen < len(m.events):
            e = m.events[self.ev_seen]
            self.ev_seen += 1
            kind = e[0]
            self.recent = (getattr(self, 'recent', []) + [e])[-8:]
            if kind in self.REF_WORDS:
                key, vol = self.EVENT_SFX.get(kind, ('whistle_1', 0.75))
                # كل صوت في مكانه: الصافرة بتتسمع من ناحية ما الحدث حصل
                pan_e = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))
                self.sfx.play(kind if (kind in self.sfx.map or kind in self.sfx.sounds) else key,
                              pan_e, vol)
                # الجمهور بيرد على الحدث بقوة على قد خطورته
                crowd = self.settings.get('crowd', 0.6)
                if crowd > 0.02:
                    pan = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))
                    near = abs(abs(m.ball['x']) - sim.HALF_X)
                    if kind == 'corner':
                        self.sfx.play('crowd_groan', pan, (0.25 + 0.25 * max(0.0, 1.0 - near / 40.0)) * crowd)
                        self.crowd_boost = 5.0
                        # الكورنر بتاعك: بتاخده بنفسك بدل ما الملعب يكمل لوحده
                        if (len(e) > 1 and e[1] == 0 and self.settings.get('setpieces', True)
                                and self.screen == 'match' and not getattr(self, 'sp', None)):
                            self.open_setpiece('corner')
                    elif kind == 'goalkick':
                        self.sfx.play('crowd_2', pan, 0.18 * crowd)
                    # كورة واقفة لفريقك: لازم تعرف إنها بتاعتك وإيه اللي تقدر تعمله
                    if self.screen == 'match' and not getattr(m, 'training', False):
                        if kind == 'throwin' and len(e) > 1 and e[1] == 0:
                            own = m.ball.get('owner')
                            if own is not None and own is m.controlled_player():
                                self.say('تماس لينا، والكورة عندك. مرّر أو اشوط زي العادي.')
                            else:
                                self.say('تماس لينا.')
                        elif kind == 'goalkick' and len(e) > 1 and e[1] == 1:
                            self.say('ضربة مرمى لينا، والحارس بيطلّعها.')
                if self.settings['commentary']:
                    self.say_comm(self.REF_WORDS[kind])
            elif kind == 'penalty':
                # الصافرة بتاعت الخطأ صفّرت خلاص: هنا صوت الجمهور والحكم بس
                crowd_p = self.settings.get('crowd', 0.6)
                pan_p = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 *
                                      self.settings['pan_width']))
                if crowd_p > 0.02:
                    self.sfx.play('crowd_cheer' if (len(e) > 1 and e[1] == 0) else 'crowd_groan',
                                  pan_p, 0.55 * crowd_p)
                if len(e) > 1 and e[1] == 0:
                    self.say_ref('بلنتي!')
                else:
                    self.say_ref('بلنتي على مرماك.')
                # الحكم بيقول البلنتي فوق؛ مفيش داعي قارئ الشاشة يعيدها
                if (self.screen == 'match' and not getattr(m, 'training', False)
                        and len(e) > 1 and e[1] == 0):
                    if self.settings.get('setpieces', True) and not getattr(self, 'sp', None):
                        self.open_setpiece('penalty')
            elif kind == 'offside':
                key, vol = self.EVENT_SFX['offside']
                pan_o = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 *
                                      self.settings['pan_width']))
                self.sfx.play('offside' if ('offside' in self.sfx.map or 'offside' in self.sfx.sounds) else key, pan_o, vol)
                crowd_o = self.settings.get('crowd', 0.6)
                if crowd_o > 0.02:
                    self.sfx.play('crowd_groan', pan_o, 0.30 * crowd_o)
                self.say_ref('تسلل!')
            elif kind == 'touch_heavy':
                # لمسة تقيلة: صوت دوسة مش نظيفة على الكورة
                pan = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))
                self.sfx.play('step', pan, 0.55)
                self.tones.thud(pan, 0.35)
            elif kind == 'bounce':
                # ارتداد الكورة: بيتسمع في مكانه وبقوة الارتداد
                pan = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))
                vol = max(0.08, min(0.45, 0.10 + abs(e[3] if len(e) > 3 else 1.0) * 0.035))
                self.sfx.play('kick', pan, vol)
            elif kind == 'save':
                # تصدي الحارس: جمهور بيتنفس الصعداء
                crowd = self.settings.get('crowd', 0.6)
                pan = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))
                # غطسة الحارس: جسمه بيخبط الأرض. التسجيل الحقيقي الوحيد اللي عندنا
                # لصوت جسم بيقع هو tackle_2 (Body fall_04)، بيتشغل بمستوى ومكان بس
                # من غير أي تعديل على التسجيل. بيشتغل لما الحارس يقطع مسافة جانبية
                # كبيرة، مش لما يلمّ كورة جاية على صدره.
                _gap = float(e[3]) if len(e) > 3 else 0.0
                if _gap >= 0.9:
                    _gv = 0.26 + 0.10 * min(3.0, _gap)
                    self.sfx.play('tackle_2', pan, _gv)
                    self.tones.thud(pan, 0.22)
                if crowd > 0.02:
                    self.sfx.play('crowd_groan' if e[1] == 1 else 'crowd_cheer', pan, 0.30 * crowd)
                if self.settings['commentary']:
                    self.say_comm('تصدي!')
            elif kind == 'keeper_throw':
                # الحارس بيطلّعها: صوت كورة حقيقي بيتلمس، أخف من الضربة
                _y = m.players[0][0].y if m.players[0] else m.ball['y']
                _pan = max(-1.0, min(1.0, _y * self.pan_sign() / 34.0 * self.settings['pan_width']))
                _d = float(e[3]) if len(e) > 3 else 15.0
                self.sfx.play('ball_1', _pan, max(0.25, min(0.6, 0.30 + _d / 120.0)))
                if self.settings['commentary']:
                    self.say_comm('الحارس بيطلّعها بسرعة!')
            elif kind == 'contact':
                # الاحتكاك: جسمين خبطوا في بعض. tackle_1 هو "body_hit" الحقيقي
                _pw = float(e[3]) if len(e) > 3 else 4.0
                _y = float(e[4]) if len(e) > 4 else m.ball['y']
                _pan = max(-1.0, min(1.0, _y * self.pan_sign() / 34.0 * self.settings['pan_width']))
                _vol = max(0.18, min(0.62, 0.10 + 0.045 * _pw))
                self.sfx.play('tackle_1', _pan, _vol)
                self.tones.thud(_pan, 0.28)
            elif kind == 'near_miss':
                # عدت جنب المرمى: تنهيدة جمهور قوية في مكان الكورة
                crowd = self.settings.get('crowd', 0.6)
                pan = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))
                if crowd > 0.02:
                    self.sfx.play('crowd_groan', pan, 0.55 * crowd)
                if self.settings['commentary']:
                    self.say_comm('قريبة! عدت جنب القايم.')
            elif kind == 'call':
                # نداء لاعب حقيقي: زميل بينادي على الكورة (مش كل تمريرة)
                if m.clock - getattr(self, 'last_call', -9.0) < 3.0:
                    return
                self.last_call = m.clock
                y = e[3] if len(e) > 3 else m.ball['y']
                pan_c = max(-1.0, min(1.0, y / 34.0 * self.settings['pan_width']))
                # صوت اللاعب اللي بينادي على حسب خطه، مش حسب مكانه في الملعب
                _v = int(e[4]) if len(e) > 4 else 1
                self.sfx.play(VOICE_CALL.get(_v, 'call_1'), pan_c, 0.34)
            elif kind == 'header':
                # رأسية: صوت ضربة الراس في مكانها
                y = m.ball['y']
                pan_h = max(-1.0, min(1.0, y / 34.0 * self.settings['pan_width']))
                self.sfx.play('kick_2' if 'kick_2' in self.sfx.sounds else 'kick', pan_h, 0.85)
                if self.settings.get('commentary'):
                    self.say_comm('رأسية! ' + (e[3] if len(e) > 3 else ''))
            elif kind == 'sub_request':
                # اللاعب المصاب طلب الخروج: لازم يتسمع، ويبقى فيه تبديل
                _who = e[3] if len(e) > 3 else ''
                _y = m.ball['y']
                _pan = max(-1.0, min(1.0, _y * self.pan_sign() / 34.0 * self.settings['pan_width']))
                self.sfx.play('crowd_2', _pan, 0.22)
                if _who:
                    self.say_ref('%s بيطلب الخروج، الإصابة مش سايبة.' % _who)
                else:
                    self.say_ref('فيه لاعب بيطلب الخروج بسبب الإصابة.')
                if self.settings.get('commentary'):
                    self.say_comm('طلب تبديل بسبب الإصابة.')
            elif kind == 'woodwork':
                # الكورة في القايم أو العارضة: تسجيل معدنه الحقيقي، دايماً نفسه
                # عشان يتعرف عليه فورًا. العارضة ليها تسجيل تاني عشان تفرقها.
                _y = float(e[3]) if len(e) > 3 else m.ball['y']
                _sp = float(e[4]) if len(e) > 4 else 12.0
                _what = e[5] if len(e) > 5 else 'post'
                _pan = max(-1.0, min(1.0, _y * self.pan_sign() / 34.0 * self.settings['pan_width']))
                _vol = max(0.45, min(1.0, 0.40 + _sp / 45.0))
                self.sfx.play('post_1' if _what == 'post' else 'post_2', _pan, _vol)
                _crowd = max(0.15, self.settings.get('crowd', 0.6))
                self.sfx.play('crowd_groan_2', 0.0, 0.6 * _crowd)
                if self.settings.get('commentary'):
                    self.say_comm('في القايم!' if _what == 'post' else 'في العارضة!')
                self.say_ref('في القايم! الكورة رجعت في الملعب.'
                             if _what == 'post' else 'في العارضة! الكورة رجعت في الملعب.')
            elif kind == 'injury_resume':
                # الدكتور خلص واللعب رجع: يتقال عشان اللي بيسمع يعرف إن اللعب مكمل
                _who = e[3] if len(e) > 3 else ''
                _str = bool(e[4]) if len(e) > 4 else False
                self.whistle('foul', 0.0, 0.5)
                if _str:
                    self.sfx.play('crowd_2', 0.0, 0.20)
                if _who and _str:
                    self.say_ref('%s رجع من برة الملعب بعد العلاج، واللعب مكمل.' % _who)
                elif _who:
                    self.say_ref('%s رجع الملعب، واللعب مكمل.' % _who)
                else:
                    self.say_ref('اللعب مكمل تاني.')
            elif kind == 'injury_stop':
                # الإصابة: صافرة، اللعب واقف، والدكتور بيدخل الملعب
                self.whistle('foul', 0.0, 0.8)
                who = e[3] if len(e) > 3 else ''
                _str = bool(getattr(m, 'injury_stretcher', False))
                if who and _str:
                    self.say_ref('الحكم وقف اللعب. %s واقع على الأرض، والنقالة داخلة.' % who)
                elif who:
                    self.say_ref('الحكم وقف اللعب. %s واقع على الأرض، والدكتور داخل.' % who)
                else:
                    self.say_ref('الحكم وقف اللعب. الدكتور داخل الملعب.')
                if self.settings.get('commentary'):
                    self.say_comm('اللعب واقف، فيه إصابة.')
            elif kind == 'tussle':
                # خناقة على الكورة: جسمين لمسوا بعض والكورة فلتت، الصوت حقيقي وفي مكانه
                pan = max(-1.0, min(1.0, m.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))
                self.sfx.play('tackle_1', pan, 0.45)
                self.tones.thud(pan, 0.30)
                if self.settings.get('commentary'):
                    self.say_comm('خناقة على الكورة، والكورة سايبة!')
            elif kind == 'shot':
                # مجهود اللاعب اللي بيشوط: صوت حقيقي بصوت خطه (هجوم/وسط/دفاع/حارس)
                _sv = int(e.get('voice', 1)) if isinstance(e, dict) else 1
                _sp = max(-1.0, min(1.0, m.ball['y'] / 34.0 * self.settings['pan_width']))
                self.sfx.play(VOICE_EFFORT.get(_sv, 'effortv1'), _sp, 0.30)
            elif kind == 'tackle':
                # عرقلة حقيقية: صوت جسم حقيقي في مكانها، وجمهور بيفاعل معاها
                x = e[3] if len(e) > 3 else m.ball['x']
                y = e[4] if len(e) > 4 else m.ball['y']
                pan_t = max(-1.0, min(1.0, y / 34.0 * self.settings['pan_width']))
                self.sfx.play('tackle_1' if (int(x) % 2 == 0) else 'tackle_2', pan_t, 0.7)
                # مجهود اللي دخل في الالتحام بصوت خطه
                _tv = int(e.get('voice', 1)) if isinstance(e, dict) else 1
                self.sfx.play(VOICE_EFFORT.get(_tv, 'effortv1'), pan_t, 0.26)
                crowd_t = self.settings.get('crowd', 0.6)
                if crowd_t > 0.02:
                    if e[1] == 0:
                        self.sfx.play('crowd_cheer_1', pan_t, 0.22 * crowd_t)
                    else:
                        self.sfx.play('crowd_groan_2', pan_t, 0.20 * crowd_t)
            elif kind == 'foul':
                card = e[3]
                pan_f = max(-1.0, min(1.0, (e[5] if len(e) > 5 else m.ball['y']) / 34.0 *
                                      self.settings['pan_width']))
                self.sfx.play('whistle', pan_f, 0.8)
                crowd_f = self.settings.get('crowd', 0.6)
                if crowd_f > 0.02:
                    # الطرد بيولّع الجمهور أكتر من أي خطأ عادي
                    vol_boo = (0.70 if card == 'red' else 0.35) * crowd_f
                    self.sfx.play('crowd_boo', pan_f, vol_boo)
                    if card == 'red':
                        self.crowd_boost = max(getattr(self, 'crowd_boost', 0.0), 6.0)
                if card == 'red':
                    self.say_ref('طرد! ' + ('لاعب منك' if e[1] == 0 else 'لاعب من الخصم') + ' خرج من الملعب.')
                elif card == 'yellow':
                    self.say_ref('إنذار، بطاقة صفراء.')
                elif self.settings['commentary']:
                    self.say_comm('خطأ.')
                # خطأ من الخصم قريب من مرماه: كورة حرة بتاخدها بنفسك
                if (len(e) >= 6 and e[1] == 1 and self.settings.get('setpieces', True)
                        and self.screen == 'match' and not getattr(self, 'sp', None)):
                    try:
                        near = abs(e[4] - m.opp_goal_x)
                        in_box = (near <= 16.5 and abs(e[5]) <= 20.16)
                    except Exception:
                        near, in_box = 99.0, False
                    # خطأ جوّه المنطقة بلنتي، مش كورة حرة: البلنتي ليه شاشته لوحده
                    if near < 26.0 and not in_box:
                        self.open_setpiece('free_kick', spot=(e[4], e[5]))

    # ---------- التدريب واختبار التمرير والطاقة ----------

    def captain_label(self):
        squad = self.team_obj().get('players') or []
        idx = int(self.settings.get('captain', 9) or 0)
        if not squad:
            return 'مفيش لاعيبة'
        idx = max(0, min(idx, len(squad) - 1))
        p = squad[idx]
        return '%s، رقم %s' % (p.get('name', ''), ar_num(p.get('num', 0)))

    def open_training(self):
        self.screen = 'training'
        self.idx = 0
        self.say('تدريب حر. اختار عدد المدافعين اللي قصادك، أو من غير مدافعين خالص.')
        self.announce_row()

    def training_items(self):
        return TRAIN_ROWS + ['رجوع']

    def start_training(self, defenders):
        self.settings['training_def'] = defenders
        self.save_settings()
        self.start_match(training=defenders, skill=False)
        self.say('تدريب من غير وقت ولا خصم بيهجم. %s قصادك.' %
                 ('مفيش مدافعين' if not defenders else ar_num(defenders) + ' مدافعين واقفين'))

    def start_skill_test(self):
        self.start_match(training=2, skill=True)
        self.say('اختبار التمرير: عشر تمريرات. بحسب كل تمريرة توصل لزميل. ابدأ.')

    def open_energy(self):
        self.screen = 'energy'
        self.idx = 0
        if self.match:
            self.say('طاقة لاعيبتك، الأقل طاقة الأول.')
        else:
            self.say('تقييمات لاعيبتك: كل لاعب ومهاراته. الطاقة بتبان في نص الماتش.')
        self.announce_row()

    def energy_items(self):
        rows = []
        m = self.match
        if m:
            for r in m.energy_report(0):
                line = '%s، رقم %s، طاقة %s في المية' % (r['name'], ar_num(r['num']), ar_num(r['energy']))
                if r['injury']:
                    line += '، مصاب'
                line += '، أهداف %s، تمريرات %s من %s' % (
                    ar_num(r['goals']), ar_num(r['passes_ok']), ar_num(r['passes']))
                rows.append(line)
            return rows + ['رجوع']
        for p in (self.team_obj().get('players') or []):
            attrs = sim.attributes_for(p.get('str', 70),
                                       'GK' if p.get('num') == 1 else 'MID')
            rows.append('%s، رقم %s، تقييم %s، سرعة %s، تسديد %s، تمرير %s، قطع %s، تحمل %s' % (
                L.player_name(p), ar_num(p.get('num', 0)), ar_num(p.get('str', 70)),
                ar_num(attrs['pace']), ar_num(attrs['shoot']), ar_num(attrs['pass']),
                ar_num(attrs['tackle']), ar_num(attrs['stam'])))
        return rows + ['رجوع']

    # ---------- حفظ الماتش والرجوع له ----------

    def live_path(self):
        return os.path.join(BASE, 'live-match.json')

    def save_live(self):
        m = self.match
        if not m:
            self.say('مفيش ماتش شغال أحفظه.')
            return
        data = {'saved_at': time.strftime('%Y-%m-%d %H:%M:%S'), 'match': m.to_dict()}
        try:
            with open(self.live_path(), 'w', encoding='utf-8') as fh:
                json.dump(data, fh, ensure_ascii=False)
            self.say('حفظت الماتش. تقدر تقفل اللعبة وترجع له من القايمة.')
            filelog('live match saved at %.0f min, score %s' % (m.clock / 60.0, m.score))
        except Exception as exc:
            self.say('مقدرتش أحفظ الماتش.')
            filelog('live save failed: %r' % (exc,))

    def has_live(self):
        try:
            with open(self.live_path(), encoding='utf-8') as fh:
                d = json.load(fh)
            return bool(d.get('match'))
        except Exception:
            return False

    def resume_live(self):
        if not self.has_live():
            self.say('مفيش ماتش محفوظ. العب ماتش واحفظه من قايمة الإيقاف.')
            return
        try:
            with open(self.live_path(), encoding='utf-8') as fh:
                d = json.load(fh)
            self.match = sim.Match.from_dict(d['match'])
        except Exception as exc:
            self.say('الملف المحفوظ فيه مشكلة، مش هقدر أرجع الماتش.')
            filelog('live resume failed: %r' % (exc,))
            return
        self.ev_seen = len(self.match.events)
        self.recent = []
        self.cue_timer = 0.0
        self.reader_gap = 1.0
        self.held = (0, 0)
        self.screen = 'match'
        self.idx = 0
        self.set_bed()
        m = self.match
        self.say('رجعنا الماتش. الدقيقة ' + ar_num(int(m.clock / 60.0) + 1) + '، النتيجة ' +
                 ar_num(m.score[0]) + ' مقابل ' + ar_num(m.score[1]) + '.')

    def clear_live(self):
        try:
            if os.path.exists(self.live_path()):
                os.remove(self.live_path())
        except Exception:
            pass

    # ---------- يد التحكم ----------

    def setup_pad(self):
        self.pad = None
        if not self.settings.get('gamepad', True):
            return
        try:
            pygame.joystick.init()
            if pygame.joystick.get_count():
                self.pad = pygame.joystick.Joystick(0)
                self.pad.init()
                filelog('gamepad: %s' % self.pad.get_name())
        except Exception as exc:
            self.pad = None
            filelog('gamepad init failed: %r' % (exc,))

    def pad_input(self, dt):
        """اليد بتحرك زي الأسهم، وأول تلات أزرار هي التمرير والتسديد والقطع."""
        if not self.pad:
            return
        try:
            pygame.event.pump()
            ax = self.pad.get_axis(0) if self.pad.get_numaxes() > 0 else 0.0
            ay = self.pad.get_axis(1) if self.pad.get_numaxes() > 1 else 0.0
            dx = 1 if ax > 0.4 else (-1 if ax < -0.4 else 0)
            dy = 1 if ay > 0.4 else (-1 if ay < -0.4 else 0)
            if dx or dy:
                self.match.move(dx, dy, dt)
            # زر ٤ = جري (مضغوط طول ما هو ماسك)، زر ٥ = الحارس يطلع
            if self.pad.get_numbuttons() > 4 and self.match:
                self.match.sprint = bool(self.pad.get_button(4))
            for btn, action in ((0, 'pass'), (1, 'shoot'), (2, 'cross'), (3, 'switch'),
                                (5, 'keeper')):
                if self.pad.get_numbuttons() > btn and self.pad.get_button(btn):
                    if not getattr(self, 'pad_was', {}).get(btn):
                        self.key(action)
                    self.pad_was = getattr(self, 'pad_was', {})
                    self.pad_was[btn] = True
                else:
                    self.pad_was = getattr(self, 'pad_was', {})
                    self.pad_was[btn] = False
        except Exception as exc:
            filelog('gamepad read failed: %r' % (exc,))
            self.pad = None





    # ---------- فريق مخصص ----------

    def custom_rows(self):
        custom = self.settings.get('custom') or {}
        name = custom.get('name') or 'لسه مفيش اسم'
        base = custom.get('base') or 'لسه مفيش فريق أساسي'
        for t in self.squads.get('leagues', {}).get(self.comp_id(), {}).get('teams', []):
            if t.get('id') == custom.get('base'):
                base = t.get('name', base)
                break
        return ['اسم الفريق: ' + name, 'الفريق الأساسي: ' + base,
                'اكتب الاسم', 'اختار الفريق الأساسي', 'امسح الفريق المخصص', 'رجوع']

    def open_custom(self):
        self.screen = 'custom'
        self.idx = 0
        self.naming = False
        self.name_buf = ''
        self.say('فريقك المخصص. اختار فريق أساسي من الدوري الحالي، واكتب الاسم اللي انت عايزه.')
        self.announce_row()

    def custom_type(self, ev):
        """كتابة اسم الفريق حرف حرف."""
        if not getattr(self, 'naming', False):
            return False
        try:
            if ev.key == pygame.K_BACKSPACE:
                self.name_buf = self.name_buf[:-1]
                self.say(self.name_buf or 'الاسم فاضي')
                return True
            if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                name = self.name_buf.strip()
                self.naming = False
                if name:
                    custom = dict(self.settings.get('custom') or {})
                    custom['name'] = name
                    custom.setdefault('league', self.comp_id())
                    self.settings['custom'] = custom
                    self.save_settings()
                    self._pool = None
                    self.say('اسم الفريق بقى ' + name + '.')
                else:
                    self.say('مفيش اسم، سيبت الاسم زي ما هو.')
                self.announce_row()
                return True
            ch = getattr(ev, 'unicode', '') or ''
            if ch and (ch.isalnum() or ch in ' -'):
                self.name_buf += ch
                self.say(self.name_buf)
                return True
        except Exception as exc:
            filelog('custom name typing failed: %r' % (exc,))
        return False

    def custom_activate(self):
        pick = self.idx
        rows = self.custom_rows()
        if pick == 2:
            self.naming = True
            self.name_buf = (self.settings.get('custom') or {}).get('name', '')
            self.say('اكتب اسم الفريق، وبعدين إنتر. بتبدأ من الأول لو مسحت.')
            return
        if pick == 3:
            teams = self.squads.get('leagues', {}).get(self.comp_id(), {}).get('teams', [])
            if not teams:
                self.say('مفيش فرق في الدوري ده.')
                return
            cur = (self.settings.get('custom') or {}).get('base')
            idx = 0
            for i, t in enumerate(teams):
                if t.get('id') == cur:
                    idx = i
                    break
            t = teams[idx]
            custom = dict(self.settings.get('custom') or {})
            custom['base'] = t.get('id')
            custom['league'] = self.comp_id()
            self.settings['custom'] = custom
            self.save_settings()
            self._pool = None
            self.say('الفريق الأساسي بقى ' + t.get('name', '') + '. دوس تاني عشان تختار فريق تاني.')
            self.announce_row()
            return
        if pick == 4:
            self.settings.pop('custom', None)
            self.save_settings()
            self._pool = None
            self.say('مسحت الفريق المخصص.')
            self.announce_row()
            return
        if pick >= 5:
            self.go('menu')
            return

    # ---------- إعدادات لكل مسابقة ----------

    def comp_id(self):
        try:
            return self.leagues()[self.league][0]
        except Exception:
            return ''

    def save_comp_settings(self):
        """كل مسابقة بتفتكر تشكيلتها وخطتها وطول ماتشها لوحدها."""
        lid = self.comp_id()
        if not lid:
            return
        self.settings.setdefault('per_comp', {})[lid] = {
            'form': self.form, 'plan': self.plan, 'length': self.settings.get('length', 1)}
        self.save_settings()

    def apply_comp_settings(self):
        lid = self.comp_id()
        saved = (self.settings.get('per_comp') or {}).get(lid) or {}
        if not saved:
            return False
        self.form = saved.get('form', self.form)
        self.plan = saved.get('plan', self.plan)
        if 'length' in saved:
            self.settings['length'] = saved['length']
        return True

    def comp_settings_line(self):
        lid = self.comp_id()
        saved = (self.settings.get('per_comp') or {}).get(lid) or {}
        if not saved:
            return 'مفيش إعدادات محفوظة للمسابقة دي لسه'
        return 'تشكيل %s، خطة %s، طول %s' % (
            form_name(saved.get('form', '')),
            PLAN_LABEL.get(saved.get('plan', ''), saved.get('plan', '')),
            LENGTHS[saved.get('length', 1)][0] if saved.get('length', 1) < len(LENGTHS) else '')

    # ---------- جهاز الصوت ----------

    def audio_devices(self):
        names = []
        try:
            from pygame import _sdl2 as sdl2
            names = list(sdl2.audio.get_audio_device_names(False))
        except Exception as exc:
            filelog('audio device list failed: %r' % (exc,))
        return names

    def audio_device_label(self):
        name = self.settings.get('audio_device', '')
        return name or 'تلقائي، جهاز ويندوز الافتراضي'

    def cycle_audio_device(self, step):
        names = [''] + self.audio_devices()
        cur = names.index(self.settings.get('audio_device', '')) if self.settings.get('audio_device', '') in names else 0
        self.settings['audio_device'] = names[(cur + step) % len(names)]
        self.save_settings()
        self.say('جهاز الصوت: ' + self.audio_device_label())
        if self.settings['audio_device']:
            self.say('الاختيار ده بيتطبق لما تفتح اللعبة تاني، عشان الصوت ميتقطعش في نص الماتش.')
        else:
            self.say('رجعت للجهاز الافتراضي، وده بيتطبق مع إعادة التشغيل كمان.')

    # ---------- البحث بالاسم ----------

    def open_search(self):
        self.screen = 'search'
        self.query = ''
        self.search_hits = []
        self.idx = 0
        self.say('بحث بالاسم. اكتب حروف من اسم اللاعب أو النادي، وبعدين إنتر تسمع بياناته.')
        self.announce_row()

    def search_type(self, ev):
        """بنجمع الحروف اللي بيتكتبها، والمسح بالباك سبيس."""
        try:
            if ev.key == pygame.K_BACKSPACE:
                self.query = self.query[:-1]
                self.refresh_search()
                return True
            ch = getattr(ev, 'unicode', '') or ''
            if ch and (ch.isalnum() or ch in ' -'):
                if len(self.query) < 24:
                    self.query += ch
                self.refresh_search()
                return True
        except Exception:
            return False
        return False

    def search_pool(self):
        """كل اللاعيبة في كل الدوريات، وكل نادي، من التشكيلات المحمّلة."""
        if getattr(self, '_pool', None) is not None:
            return self._pool
        pool = []
        for lid, league in (self.squads.get('leagues') or {}).items():
            lname = (self.leagues() and dict((a, b) for a, b in self.leagues()).get(lid)) or lid
            for t in league.get('teams') or []:
                team_name = t.get('name', '')
                verified = len(t.get('players') or []) >= 11
                pool.append({'kind': 'club', 'name': team_name, 'team': team_name,
                             'league': lname, 'team_id': t.get('id'), 'verified': verified,
                             'str': t.get('str', 70), 'squad': len(t.get('players') or [])})
                for p in (t.get('players') or []) + (t.get('bench') or []):
                    pool.append({'kind': 'player', 'name': p.get('name', ''), 'team': team_name,
                                 'league': lname, 'team_id': t.get('id'), 'verified': verified,
                                 'num': p.get('num', 0), 'str': p.get('str', 70),
                                 'pos': p.get('pos', '')})
        self._pool = pool
        return pool

    def refresh_search(self):
        q = self.query.strip().lower()
        pool = self.search_pool()
        if not q:
            self.search_hits = []
        else:
            hits = [x for x in pool if q in (x['name'] or '').lower()]
            hits.sort(key=lambda x: (not (x['name'] or '').lower().startswith(q), -int(x.get('str') or 0)))
            self.search_hits = hits[:8]
        self.idx = 0
        if not self.query:
            self.say('البحث فاضي. اكتب حروف.')
        elif not self.search_hits:
            self.say('مفيش نتيجة لـ ' + self.query)
        else:
            self.say(ar_num(len(self.search_hits)) + ' نتيجة، أولها ' + self.search_hits[0]['name'])
            self.announce_row()

    def search_rows(self):
        if not self.search_hits:
            return ['اكتب حروف من الاسم'] if not self.query else ['مفيش نتيجة', 'رجوع']
        rows = []
        for h in self.search_hits:
            if h['kind'] == 'club':
                rows.append('نادي %s، %s' % (h['name'], h['league']))
            else:
                rows.append('%s، رقم %s، %s' % (h['name'], ar_num(h['num']), h['team']))
        return rows + ['رجوع']

    def speak_search_hit(self):
        if not self.search_hits:
            self.say('اكتب حروف من الاسم الأول.')
            return
        h = self.search_hits[min(self.idx, len(self.search_hits) - 1)]
        if h['kind'] == 'club':
            self.say('نادي %s، في %s، تقييم الفريق %s.' % (h['name'], h['league'], ar_num(h['str'])))
            if not h['verified']:
                self.say('تشكيلة الفريق ده لسه مش متأكدة.')
                return
            team = None
            for league in (self.squads.get('leagues') or {}).values():
                for t in league.get('teams') or []:
                    if t.get('id') == h['team_id'] and len(t.get('players') or []) >= 11:
                        team = t
                        break
                if team:
                    break
            squad = (team or {}).get('players') or []
            best = sorted(squad, key=lambda p: -int(p.get('str') or 0))[:3]
            self.say('أقوى تلاتة: ' + '، '.join(
                '%s %s' % (p.get('name', ''), ar_num(p.get('str', 0))) for p in best) + '.')
            self.say('عدد لاعيبة التشكيلة ' + ar_num(len(squad)) + '.')
        else:
            role = 'GK' if h.get('num') == 1 else 'MID'
            attrs = sim.attributes_for(h.get('str', 70), role)
            self.say('%s، رقم %s، %s، في %s، تقييمه %s.' % (
                h['name'], ar_num(h['num']), h['team'], h['league'], ar_num(h['str'])))
            self.say('سرعة %s، تسديد %s، تمرير %s، قطع %s، تحمل %s.' % (
                ar_num(attrs['pace']), ar_num(attrs['shoot']), ar_num(attrs['pass']),
                ar_num(attrs['tackle']), ar_num(attrs['stam'])))
            if not h['verified']:
                self.say('تشكيلة الفريق ده لسه مش متأكدة.')

    # ---------- المساعدة وآخر التحديثات ----------

    def open_help(self):
        self.screen = 'help'
        self.idx = 0
        self.say('المساعدة. اختار موضوع وإنتر يقراه، أو نزّل بالأسهم.')
        self.announce_row()

    KEYS_TOPIC = 'كل الأزرار والاختصارات'

    def help_lines(self, idx):
        """أسطر موضوع المساعدة. موضوع الأزرار بيتولّد من التعيين الحالي."""
        idx = max(0, min(idx, len(HELP_TOPICS) - 1))
        title, lines = HELP_TOPICS[idx]
        if title == self.KEYS_TOPIC:
            return self.all_keys_lines()
        return list(lines)

    def all_keys_lines(self):
        rows = ['الأسهم: الحركة في أربع اتجاهات.',
                'إنتر: تأكيد. إسكيب: رجوع. الأسهم لفوق وتحت: تتنقل في القايمة.']
        for action, label, value in self.key_rows():
            if action in ('back', 'reset_keys'):
                continue
            rows.append(label + ': ' + value)
        rows.append('كل الأزرار دي تتغير من «الأزرار» في الإعدادات، وتغيير أي زرار بيظهر هنا على طول.')
        return rows

    def help_rows(self):
        return [t for t, _ in HELP_TOPICS] + ['رجوع']

    def open_help_topic(self):
        if self.idx >= len(HELP_TOPICS):
            self.go('menu')
            return
        self.help_topic = self.idx
        self.screen = 'help_topic'
        self.idx = 0
        title = HELP_TOPICS[self.help_topic][0]
        lines = self.help_lines(self.help_topic)
        self.say(title + '. ' + lines[0])
        self.say('فيه ' + ar_num(len(lines)) + ' سطر. نزّل بالأسهم.')

    def help_topic_items(self):
        idx = min(getattr(self, 'help_topic', 0), len(HELP_TOPICS) - 1)
        return self.help_lines(idx) + ['رجوع']

    def open_changelog(self):
        self.screen = 'changelog'
        self.idx = 0
        rows = self.changelog_rows()
        if rows:
            self.say('آخر التحديثات: ' + ar_num(len(rows)) + ' نسخة.')
        self.announce_row()

    def changelog_data(self):
        """اللي اتغير في كل نسخة، من ملف changelog.json اللي بيتحدث مع كل نشر."""
        path = os.path.join(BASE, 'changelog.json')
        data = EX.load(path, {})
        vers = (data or {}).get('versions') or []
        if not isinstance(vers, list):
            return []
        return vers

    def changelog_rows(self):
        rows = []
        for v in self.changelog_data():
            rows.append('نسخة ' + str(v.get('version', '?')) + '، ' + str(v.get('date', '')))
        return rows or ['مفيش قائمة تحديثات في النسخة دي.']

    def speak_changelog_entry(self):
        vers = self.changelog_data()
        if not vers or self.idx >= len(vers):
            return
        v = vers[self.idx]
        self.say('نسخة ' + str(v.get('version', '?')) + '.')
        # سجل التحديثات بلغة الواجهة: الترجمة لو موجودة، وبعدها الإنجليزي، وبعدها العربي
        lang = L.get_lang()
        notes = v.get('notes_' + lang) if lang != 'ar' else None
        if not notes and lang not in ('ar', 'en'):
            notes = v.get('notes_en')
        if not notes:
            notes = v.get('notes') or []
        if isinstance(notes, str):
            notes = [notes]
        for line in notes[:8]:
            self.say(str(line))
        self.say('انت على نسخة ' + self.version_text() + '.')

    def version_text(self):
        try:
            return open(os.path.join(BASE, 'version.txt'), encoding='utf-8').read().strip()
        except Exception:
            return '؟'

    def test_commentator_voice(self):
        """بيسجّل صوت المعلق ويقيسه، وبعدين بيتكلم، ويقول الأرقام."""
        res = self.commentator_probe(force=True)
        ok = bool(res.get('ok'))
        line = 'ده صوت المعلق جوه اللعبة، منفصل عن قارئ الشاشة.'
        if ok:
            self.say('صوت المعلق طلع كلام حقيقي، طوله ' + ar_num(res.get('seconds', 0)) + ' ثانية.')
            snd = self.comm_mix_sound(line)
            if snd is not None:
                ch = snd.play()
                if ch is not None:
                    v = max(0.0, min(1.0, self.settings.get('vol_comm', 0.8)))
                    ch.set_volume(v, v)
                self.say('دلوقتي الجملة دي بتتسمع من مكسر اللعبة نفسه، نفس مسار صوت الجمهور.')
            else:
                self.comm.say(line)
                self.say('التسجيل فشل، فبجرب الكلام المباشر.')
        else:
            err = str(res.get('error') or '')[:80]
            self.say('صوت المعلق مش بيطلّع صوت على الجهاز ده.')
            if err:
                self.say('السبب: ' + err + '.')
            self.say('بنجرب تسجيل صوت ويندوز عن طريق PowerShell كبديل.')
            self.say('لو ده كمان فشل، التعليق هيشتغل بصوت قارئ الشاشة، والتفاصيل في start-log.txt.')
        self.say('و ده صوت قارئ الشاشة، منفصل عن المعلق.')

    def set_comm_voice(self, step):
        modes = ['auto', 'game', 'reader']
        cur = modes.index(self.settings.get('comm_voice', 'auto')) if self.settings.get('comm_voice', 'auto') in modes else 0
        self.settings['comm_voice'] = modes[(cur + step) % len(modes)]
        self.say(self.comm_voice_label())
        # الصوت المضموم بيتطلب بنفسه: لو الموديل مش موجود، بننزّله في الخلفية
        # دلوقتي (مش وقت تشغيل اللعبة)، وبنقول إنه بيتنزّل.
        if self.settings['comm_voice'] in ('game', 'auto'):
            try:
                if not self.comm.piper_ready():
                    self.comm.fetch_voice()
                    self.say('صوت المعلق المضموم بيتنزّل في الخلفية. اللعبة شغالة عادي بقارئ الشاشة لحد ما يخلص.')
            except Exception as exc:
                filelog('voice fetch trigger failed: %r' % (exc,))
        self.say_comm('الكورة في النص، واللعب مفتوح.')

    def comm_voice_label(self):
        mode = self.settings.get('comm_voice', 'auto')
        if mode == 'game':
            return 'صوت المعلق لوحده'
        if mode == 'reader':
            return 'قارئ الشاشة'
        return 'تلقائي، صوت المعلق ولو مش شغال قارئ الشاشة'

    # ---------- المعلق التاني: صوت تاني من أصوات ويندوز الموجودة ----------

    def comm_voices(self, refresh=False):
        """أصوات ويندوز المتاحة على الجهاز ده. بتتقري مرة وتتقفل."""
        if refresh or getattr(self, '_comm_voices', None) is None:
            try:
                self._comm_voices = speechmod.list_sapi_voices()
            except Exception as exc:
                filelog('voice list failed: %r' % (exc,))
                self._comm_voices = []
        return self._comm_voices

    def comm_main_voice(self):
        """اسم الصوت اللي المعلق الأساسي بيتكلم بيه فعلاً."""
        try:
            return (self.comm.voice_name() or '').strip()
        except Exception:
            return ''

    def comm2_options(self):
        """الأصوات اللي تصلح معلق تاني: عربية، وغير صوت المعلق الأساسي."""
        main = self.comm_main_voice().lower()
        out = []
        for v in self.comm_voices():
            if not v.get('arabic'):
                continue
            desc = (v.get('desc') or '').strip()
            if not desc or desc.lower() == main:
                continue
            out.append(desc)
        return out

    def comm2_voice(self):
        """الصوت المختار للمعلق التاني، ولو مش موجود نختار أول صوت متاح."""
        opts = self.comm2_options()
        want = (self.settings.get('comm2_voice') or '').strip()
        if want and want in opts:
            return want
        return opts[0] if opts else ''

    def comm2_voice_label(self):
        opts = self.comm2_options()
        if not opts:
            return 'مفيش صوت تاني'
        return self.comm2_voice() or 'مش متحدد'

    def comm2_label(self):
        if not self.settings.get('comm2'):
            return 'مقفول'
        if not self.comm2_options():
            return 'مش شغال، مفيش صوت تاني'
        return 'شغال: ' + self.comm2_voice()

    def set_comm2(self, step=1):
        """فتح/قفل المعلق التاني. لو مفيش صوت تاني بنقول السبب والطريق المجاني."""
        if not self.settings.get('comm2'):
            if not self.comm2_options():
                self.say('المعلق التاني محتاج صوت تاني، واللعبة معاها صوت مضموم واحد بس.')
                self.say('لو عايز معلق تاني، تقدر تضيف صوت عربي مجاني من إعدادات ويندوز: ' +
                         'الوقت واللغة، الكلام، إضافة أصوات، وبعدين عربي. وبعدها الصوت التاني هيظهر هنا.')
                return
            self.settings['comm2'] = 1
            self.settings['comm2_voice'] = self.comm2_voice()
            self.say('المعلق التاني شغال بصوت ' + (self.comm2_voice() or '') + '.')
            self.say('هيتكلم بعد اللحظات الكبيرة بس، والتحليل بيقول اللي حصل.')
            self.comm2_preview('التحليل جاهز، والكورة في النص.')
            return
        self.settings['comm2'] = 0
        self.say('المعلق التاني مقفول.')

    def cycle_comm2_voice(self, step=1):
        opts = self.comm2_options()
        if not opts:
            self.say('المعلق التاني محتاج صوت تاني متاح، ومفيش دلوقتي.')
            self.say('تقدر تضيف أصوات عربية مجانية من إعدادات ويندوز: الوقت واللغة، الكلام، ' +
                     'إضافة أصوات، وبعدين عربي.')
            return
        cur = self.comm2_voice()
        i = opts.index(cur) if cur in opts else -1
        pick = opts[(i + step) % len(opts)]
        self.settings['comm2_voice'] = pick
        self.say('صوت المعلق التاني: ' + pick)
        # نسمّعه الصوت نفسه: نفس الجملة بصوت المعلق التاني
        if not self.comm2_preview('الكورة في النص، واللعب مفتوح.'):
            self.say('الصوت مش راضي يطلع على الجهاز ده.')

    def comm2_preview(self, line):
        """سماع الصوت المختار من شاشة الإعدادات: بنسجّل الجملة ونشغّلها على طول.

        من غير كده الإعداد بيقول اسم الصوت من غير ما تسمعه، واللاعب مش عارف
        إذا كان فيه صوت تاني ولا لأ.
        """
        voice = self.comm2_voice()
        if not voice:
            return False
        if getattr(self, 'comm2', None) is None or \
                (getattr(self.comm2, 'voice_desc', '') or '') != voice:
            try:
                self.comm2 = speechmod.Commentator(volume=self.settings.get('vol_comm', 0.8),
                                                   language=self.settings.get('lang', 'ar'),
                                                   voice_desc=voice)
                self.comm2_renderer = CommRenderer(self.comm2)
                self.comm2_cache = {}
            except Exception as exc:
                filelog('comm2 preview setup failed: %r' % (exc,))
                return False
        path = None
        try:
            path = self.comm2.render_to_wav(L.tr(line))
        except Exception as exc:
            filelog('comm2 preview render failed: %r' % (exc,))
        if not path:
            return False
        try:
            snd = pygame.mixer.Sound(path)
            ch = pygame.mixer.Channel(1).play(snd)
            if ch is not None:
                v = max(0.0, min(1.0, self.settings.get('vol_comm', 0.8) * self.sfx.vol))
                ch.set_volume(v, v)
                return True
        except Exception as exc:
            filelog('comm2 preview play failed: %r' % (exc,))
        return False

    def comm2_ready(self):
        """هل المعلق التاني موجود وشغال في الماتش ده؟"""
        return bool(getattr(self, 'analyst', None) and getattr(self, 'comm2', None))

    def comm2_setup(self):
        """تجهيز المعلق التاني مع بداية الماتش: صوت تاني ومحلل لوحده."""
        self.analyst = None
        self.comm2 = None
        self.comm2_renderer = None
        self.comm2_cache = {}
        if not self.settings.get('comm2'):
            return False
        voice = self.comm2_voice()
        if not voice:
            return False
        try:
            self.comm2 = speechmod.Commentator(volume=self.settings.get('vol_comm', 0.8),
                                               language=self.settings.get('lang', 'ar'),
                                               voice_desc=voice)
            # المحلل أهدى من المعلق الأساسي: سرعته أقل درجة واحدة
            try:
                self.comm2.set_rate(int(self.settings.get('comm_rate', 0)) - 1)
            except Exception:
                pass
            self.comm2_renderer = CommRenderer(self.comm2)
            self.analyst = kora_comm.Analyst()
            filelog('comm2: on, voice=%s' % (voice,))
            return True
        except Exception as exc:
            filelog('comm2 setup failed: %r' % (exc,))
            self.analyst = None
            self.comm2 = None
            return False

    def comm2_say(self, line):
        """جملة بصوت المعلق التاني، على قناة لوحدها عشان ماتقطعش المعلق الأساسي."""
        if not line:
            return False
        if not getattr(self, 'comm2', None):
            return False
        if not (self.settings.get('commentary') and self.settings.get('vol_comm', 0.8) > 0.02):
            return False
        rend = getattr(self, 'comm2_renderer', None)
        if rend is None:
            return False
        line = L.tr(line)
        cache = getattr(self, 'comm2_cache', None)
        if cache is None:
            cache = self.comm2_cache = {}
        snd = cache.get(line)
        if snd is None:
            path = rend.take(line)
            if not path:
                rend.request(line)
                return False
            try:
                snd = pygame.mixer.Sound(path)
            except Exception as exc:
                filelog('comm2 sound load failed: %r' % (exc,))
                return False
            if len(cache) >= 200:
                try:
                    cache.pop(next(iter(cache)))
                except Exception:
                    cache.clear()
            cache[line] = snd
        try:
            ch = pygame.mixer.Channel(1).play(snd)
            if ch is not None:
                v = max(0.0, min(1.0, self.settings.get('vol_comm', 0.8) * self.sfx.vol))
                ch.set_volume(v, v)
                self.comm2_lines = getattr(self, 'comm2_lines', 0) + 1
                return True
        except Exception as exc:
            filelog('comm2 play failed: %r' % (exc,))
        return False

    def comm2_tick(self, m):
        """كل فريم: المحلل بياخد الحدث الكبير ويقول جملته لو الدور جه."""
        an = getattr(self, 'analyst', None)
        if an is None:
            return
        line = an.next_line(m.clock)
        if line:
            self.comm2_say(line)

    def replay_last(self):
        """إعادة آخر هجمة بالكلام: آخر الأحداث اللي حصلت في الملعب."""
        evs = getattr(self, 'recent', [])[-5:]
        if not evs:
            m = self.match
            if m:
                z = m.zone()
                self.say('مفيش أحداث لسه. النتيجة ' + ar_num(m.score[0]) + ' مقابل ' +
                         ar_num(m.score[1]) + '، والكورة ' + z['third'] + ' ' + z['side'] + '.')
            else:
                self.say('مفيش ماتش شغال.')
            return
        self.say('آخر اللي حصل:')
        for e in evs:
            kind = e[0]
            minute = ar_num(int(e[2] // 60) + 1) if len(e) > 2 else ar_num(1)
            if kind in self.REF_WORDS:
                self.say(self.REF_WORDS[kind] + '، الدقيقة ' + minute + '.')
            elif kind == 'foul':
                self.say('خطأ، الدقيقة ' + minute + '.')
            elif kind in ('goal0', 'goal1'):
                self.say('جون، الدقيقة ' + minute + '.')
            elif kind == 'save':
                self.say('تصدي من الحارس، الدقيقة ' + minute + '.')
            elif kind == 'offside':
                self.say('تسلل، الدقيقة ' + minute + '.')
            elif kind == 'sub' and len(e) > 3:
                self.say('تبديل: دخل ' + str(e[3]) + '.')

    def save_fav_lineup(self):
        self.settings['fav_lineup'] = {'form': self.form, 'plan': self.plan}
        self.save_settings()
        self.say('حفظت التشكيلة والخطة. زرار واحد يرجعهم في أي وقت.')

    def load_fav_lineup(self):
        fav = self.settings.get('fav_lineup') or {}
        if not fav:
            self.say('مفيش تشكيلة محفوظة لسه. اختار تشكيلتك واحفظها.')
            return
        self.form = fav.get('form', self.form)
        self.plan = fav.get('plan', self.plan)
        self.say('رجعت التشكيلة المحفوظة: ' + self.form_label() + '، ' + PLAN_LABEL[self.plan] + '.')

    def say_position(self):
        """مكاني أنا: فين، وبعدي عن مرمى الخصم، والمفروض أروح فين."""
        m = self.match
        if not m:
            self.say('مفيش ماتش شغال.')
            return
        me = m.controlled_player()
        hx = getattr(sim, 'HALF_X', 52.5)
        to_goal = max(0.0, hx - me.x)
        self.say('انت ' + self.where_am_i(me) + '.')
        self.say('بعدك عن مرمى الخصم ' + ar_num(int(to_goal)) + ' متر.')
        # خط آخر مدافع: انت فين منه، عشان تعرف لو اتقدمت هتبقى متسلل
        try:
            _own = m.my_goal_x
            _d = m.dir
            _defs = [(q.x - _own) * _d for q in m.players[1]
                     if q.role != 'GK' and not getattr(q, 'sent_off', False)]
            if _defs:
                _mine = (me.x - _own) * _d
                _gap = max(_defs) - _mine
                if _gap >= 0.0:
                    self.say('آخر مدافع لسه قدامك بـ' + ar_num(int(round(_gap))) + ' متر، فانت مش متسلل.')
                else:
                    self.say('انت متقدم عن آخر مدافع بـ' + ar_num(int(round(-_gap))) +
                             ' متر، فلو استلمت الكورة دلوقتي تبقى متسلل.')
        except Exception as exc:
            filelog('offside line say failed: %r' % (exc,))
        if me.x < 0:
            self.say('لسه في نصك، المفروض تطلع لقدام.')
        elif to_goal < 20:
            self.say('قريب من مرماهم، جرب تسدد أو تمرر لزميل.')

    def read_keys(self):
        """بيقول كل الاختصارات زي ما هي مضبوطة دلوقتي."""
        parts = []
        for action, default in DEFAULT_KEYS:
            code = self.code_for(action)
            if code is None:
                continue
            parts.append(KEY_LABELS.get(action, action) + ': ' + key_name(code))
        self.say('الاختصارات: ' + '، '.join(parts) + '.')
        self.say('الأسهم للحركة، إنتر للاختيار، إسكيب للرجوع.')

    def export_settings(self):
        path = os.path.join(BASE, 'settings-export.json')
        if EX.save(path, self.settings):
            self.say('صدّرت الإعدادات في ملف ' + os.path.basename(path) + ' جنب اللعبة.')
            self.say('تقدر تنقله لأي جهاز وتستوردها هناك.')
        else:
            self.say('مش قادر أكتب الملف.')

    def import_settings(self):
        path = os.path.join(BASE, 'settings-export.json')
        if not os.path.exists(path):
            self.say('مفيش ملف إعدادات مستورد. صدّر الأول.')
            return
        data = EX.load(path, {})
        if not isinstance(data, dict) or not data:
            self.say('الملف مش مقروء.')
            return
        keep_ver = self.settings.get('settings_version')
        self.settings.update({k: v for k, v in data.items() if k in self.settings})
        self.settings['settings_version'] = keep_ver
        self.save_settings()
        self.apply_rules()
        self.build_keycodes()
        self.say('استوردت الإعدادات من الملف.')

    def open_first_run(self):
        self.screen = 'first_run'
        self.idx = 0
        self.say('أهلاً بيك في كورة بالصوت. خمس أسئلة صغيرة ونبدأ.')
        self.announce_row()

    def first_run_rows(self):
        return [
            ('level', 'المستوى', LEVELS[self.settings['level']]),
            ('tempo', 'سرعة اللعب', TEMPOS[self.settings['tempo']][0]),
            ('crowd', 'صوت الجمهور', ar_num(int(self.settings['crowd'] * 100)) + ' في المية'),
            ('voice', 'الصوت اللي بيتكلم', self.voice_label()),
            ('test', 'جرّب الصوت', 'إنتر: هسمعك جملة'),
            ('done', 'خلصت', 'إنتر: نبدأ اللعب'),
        ]

    def first_run_items(self):
        return [label + ': ' + value for _, label, value in self.first_run_rows()]

    def opp_squad(self):
        """تشكيلة الخصم الحقيقية: أسماء وأرقام، من بيانات الفرق."""
        try:
            opp = self.opp_obj()
            if not opp:
                return []
            squad = opp.get('players') or []
            return [('%s، رقم %s' % (p.get('name', ''), p.get('num', ''))) for p in squad]
        except Exception as exc:
            log('opp squad fail: %s' % exc)
            return []

    def say_opponent_lineup(self):
        """أسماء لاعيبة الخصم الأساسيين قبل الماتش، واحد واحد بالأسامي والأرقام."""
        squad = self.opp_squad()
        if not squad:
            self.say('مش لاقي تشكيلة الخصم.')
            return
        self.say('تشكيلة الخصم، %s لاعب: %s.' % (ar_num(len(squad)), '، '.join(squad)))

    def say_opponent_info(self):
        """آخر نتايج الخصم في الدوري، وتشكيلته، قبل ما تبدأ."""
        squad = self.opp_squad()
        if squad:
            self.say('تشكيلة الخصم، %s لاعب: %s.' % (ar_num(len(squad)), '، '.join(squad)))
        if not self.season:
            if not squad:
                self.say('معلومات الخصم بتظهر في الدوري. في الودية مفيش جدول.')
            return
        try:
            opp = self.opp_obj()
            for line in EX.opponent_preview(self.season, opp['id'], self.name_of):
                self.say(line)
        except Exception as exc:
            log('opponent preview fail: %s' % exc)
            self.say('مش لاقي بيانات عن الخصم.')

    def say_ballpos(self):
        """مكان الكورة بس، من غير أي كلام زيادة."""
        m = self.match
        if not m:
            return
        z = m.zone()
        self.say('الكورة ' + z['third'] + ' ' + z['side'] + '، ' + z['who'] + '.')

    def cycle_verbosity(self):
        v = (self.settings.get('verbosity', 1) + 1) % 3
        self.settings['verbosity'] = v
        self.save_settings()
        self.reader_last = ''
        self.reader_gap = 0.0
        self.say('الكلام بقى ' + self.VERBOSITY[v] + '.')
        if v == 0:
            self.say('مش هتكلم غير لما تطلب.')
        else:
            self.say_ballpos()

    def quick_sub(self):
        """تبديل سريع: أضعف لاعب عندك يخرج، وأول بديل يخش."""
        m = self.match
        if not m:
            return
        avail = [(i, b) for i, b in m.available_bench(0) if b.get('pos') != 'GK']
        if not avail:
            self.say('مفيش بدلاء فاضلين في الملعب.')
            return
        subbed = getattr(self, 'subbed_in', set())
        worst = None
        worst_st = None
        for i, p in enumerate(m.players[0]):
            if i == 0 or i in subbed:
                continue          # الحارس، واللي دخل بدل حد، مابيخرجوش تاني
            st = getattr(p, 'stamina', None)
            if st is None:
                st = getattr(p, 'str', None)
            if st is None:
                continue
            if worst_st is None or st < worst_st:
                worst_st, worst = st, i
        if worst is None:
            self.say('مش لاقي حد يخرج.')
            return
        res = m.substitute(0, worst, avail[0][0])
        if not res.get('ok'):
            self.say(res.get('msg', 'مش عارف أبدّل.'))
            return
        self.subbed_in.add(worst)
        left = res['left']
        if left == 0:
            tail = 'مفيش تبديلات فاضلة.'
        elif left == 1:
            tail = 'فاضل لك تبديل واحد.'
        elif left == 2:
            tail = 'فاضل لك تبديلين.'
        else:
            tail = 'فاضل لك %s تبديلات.' % ar_num(left)
        self.say('تبديل سريع: دخل %s مكان %s. %s' % (res['in'], res['out'], tail))
        if self.settings.get('commentary') and self.match:
            self.cast.feed({'kind': 'sub', 'in': res['in'], 'out': res['out'],
                            'team': self.match.names[0]}, self.match.clock)

    def say_help(self):
        """زرار «ساعدني»: يقول هو فين، وإيه اللي المفروض يعمله دلوقتي."""
        m = self.match
        if not m:
            self.say('مفيش ماتش شغال. من القايمة اختار ماتش ودية.')
            return
        z = m.zone()
        me = m.controlled_player()
        parts = ['انت ' + self.where_am_i(me), 'الكورة ' + z['third'] + ' ' + z['side']]
        who = z['who']
        if who == 'عندك':
            if z['opp_goal_dist'] < 30:
                hint = 'قربت من مرماهم. جرب التسديد بزرار ' + key_name(self.code_for('shoot'))
            else:
                hint = 'الكورة عندك. زوّد لقدام بالتمرير، أو اجري ناحية مرماهم'
        elif who == 'مع زميلك':
            hint = 'زميلك معاه الكورة. اتحرك لعمل مساحة، أو استنى التمرير'
        elif who == 'مع الخصم':
            hint = 'الخصم معاه الكورة. اضغط ناحيته بزرار ' + key_name(self.code_for('cross')) + ' للعرقلة'
        else:
            hint = 'الكورة سايبة. اجري عليها'
        self.say('، '.join(parts) + '.')
        self.say(hint + '.')
        self.say('لمكان الكورة بس: ' + key_name(self.code_for('ballpos')) + '.')

    def code_for(self, action):
        for code, act in self.keycodes.items():
            if act == action:
                return code
        return None

    def where_am_i(self, me):
        if me is None:
            return 'في الملعب'
        hx = getattr(sim, 'HALF_X', 52.5)
        hy = getattr(sim, 'HALF_Y', 34.0)
        x = me.x
        if x < -hx / 3:
            third = 'في دفاعك'
        elif x < hx / 3:
            third = 'في وسط الملعب'
        else:
            third = 'في دفاع الخصم'
        side = 'على الشمال' if me.y < -hy / 3 else ('على اليمين' if me.y > hy / 3 else 'في النص')
        return third + ' ' + side

    def say_where_all(self):
        """زرار واحد بيقول أقرب اللاعيبة حواليك بسرعة، من غير ما يوقف اللعب."""
        m = self.match
        if not m:
            self.say('مفيش ماتش شغال.')
            return
        me = m.controlled_player()
        if me is None:
            self.say('مفيش لاعب تحت إيدك.')
            return

        def describe(p):
            dx, dy = p.x - me.x, p.y - me.y
            dist = int(round((dx * dx + dy * dy) ** 0.5))
            if abs(dx) > abs(dy):
                way = 'قدامك' if dx > 0 else 'وراك'
            else:
                way = 'على يمينك' if dy > 0 else 'على شمالك'
            return p.name + ' ' + ar_num(dist) + ' متر ' + way

        mates = sorted((q for q in m.players[0] if q is not me),
                       key=lambda q: (q.x - me.x) ** 2 + (q.y - me.y) ** 2)[:2]
        opps = sorted(m.players[1],
                      key=lambda q: (q.x - me.x) ** 2 + (q.y - me.y) ** 2)[:2]
        parts = []
        if mates:
            parts.append('معاك ' + '، و'.join(describe(q) for q in mates))
        if opps:
            parts.append('أقرب خصم ' + '، و'.join(describe(q) for q in opps))
        self.say('، '.join(parts) + '.')
    def narrate_scene(self):
        """وصف الملعب زي ما واحد شايفه بيشوفه: الكورة فين، مين قدامها، والحارس فين."""
        m = self.match
        if not m:
            return 'مفيش ماتش شغال.'
        gx = getattr(m, 'my_goal_x', -sim.HALF_X)
        att = 1.0 if gx < 0 else -1.0
        bx, by = m.ball['x'], m.ball['y']
        rel = bx * att
        half = sim.HALF_X
        if rel <= -half / 3.0:
            third = 'في دفاعك'
        elif rel >= half / 3.0:
            third = 'في تلث الخصم الأخير'
        else:
            third = 'في نص الملعب'
        if abs(by) < 8.0:
            flank = 'في النص'
        elif by > 0:
            flank = 'على اليمين'
        else:
            flank = 'على الشمال'
        owner = m.ball.get('owner')
        if owner is None:
            who = 'الكورة سايبة بتجري'
        elif getattr(owner, 'side', 0) == 0:
            who = 'الكورة مع ' + owner.name
        else:
            who = 'الكورة مع الخصم، ' + owner.name
        ogx = -gx
        dist_goal = int(round(abs(ogx - bx)))
        # كام خصم بين الكورة والمرمى
        blockers = 0
        for o in m.players[1]:
            if o.role == 'GK':
                continue
            between = (o.x - bx) * att > -2.0 and (ogx - o.x) * att > -2.0
            if between and abs(o.y - by) < 14.0:
                blockers += 1
        ahead = 0
        for q in m.players[0]:
            if q.role != 'GK' and (q.x - bx) * att > 0:
                ahead += 1
        keeper = [q for q in m.players[1] if q.role == 'GK']
        if keeper:
            k = keeper[0]
            keeper_line = 'حارسهم على بعد %s متر من خط مرماهم' % ar_num(int(round(abs(ogx - k.x))))
        else:
            keeper_line = 'مفيش حارس للخصم'
        left = int(round((m.minutes * 60 - m.clock) / 60.0))
        where = third if flank == 'في النص' else (third + ' ' + flank)
        parts = ['الدقيقة %s' % ar_num(int(m.clock / 60.0) + 1),
                 'النتيجة %s مقابل %s' % (ar_num(m.score[0]), ar_num(m.score[1])),
                 who + ' ' + where,
                 'بينه وبين المرمى %s متر' % ar_num(dist_goal),
                 'قدامه %s من لاعيبة الخصم' % ar_num(blockers),
                 'فريقك طالع بـ%s لاعب قدام الكورة' % ar_num(ahead),
                 keeper_line,
                 'فاضل %s دقيقة' % ar_num(max(0, left))]
        return '، و'.join(parts) + '.'

    def _pass_chain(self, dt, m):
        """أربع تمريرات متتالية لنفس الفريق: جمهوره بيعلى، والمعلق بيلاحظ السيطرة."""
        st = getattr(self, 'chain_state', None)
        if st is None or st.get('match') is not m:
            st = self.chain_state = {'match': m, 'ok': getattr(m, 'pass_ok_events', 0),
                                     'chain': {0: 0, 1: 0}, 'cool': 0.0, 'count': 0}
        st['cool'] = max(0.0, st['cool'] - dt)
        ok = getattr(m, 'pass_ok_events', 0)
        if ok > st['ok']:
            side = getattr(m.ball.get('owner'), 'side', None)
            if side in (0, 1):
                st['chain'][side] += ok - st['ok']
                st['chain'][1 - side] = 0
                if st['chain'][side] >= 3 and st['cool'] <= 0.0:
                    st['cool'] = 12.0
                    st['chain'][side] = 0
                    st['count'] = st.get('count', 0) + 1
                    crowd = self.settings.get('crowd', 0.6)
                    if crowd > 0.02:
                        self.sfx.play(self.fans_sound(m, side), self._fans_side_pan(side) * 0.7,
                                      0.26 * crowd)
                    if self.settings.get('commentary'):
                        # الجملة دي بتتقال كل ما سلسلة التمريرات تكمل: بنبدّل الصيغة
                        # عشان ما تتكررش بنفس الكلمات عشرات المرات في الماتش
                        if side == 0:
                            self.say_comm(random.choice([
                                'فريقك ماسك الكورة، بيتبادلوها وبيوصلوا لقدام.',
                                'استحواذ لفريقك، تمريرات قصيرة وبيتقدموا.',
                                'الكورة مع فريقك، وبيدوّروا على فتحة.',
                                'فريقك ماسك اللعب دلوقتي، والكورة بتلف بينهم.',
                                'فريقك بيلعب هادي، الكورة معاه وبيتحرك بيها.']))
                        else:
                            self.say_comm(random.choice([
                                'الخصم ماسك الكورة وبيتبادلها.',
                                'الكورة مع الخصم، بيمرروا وبيحاولوا يفتحوا.',
                                'الخصم بيسيطر على الكورة دلوقتي.',
                                'استحواذ للخصم، والكورة بتلف في نص الملعب.',
                                'الخصم شايل الكورة وبيدوّر على مساحة.']))
            st['ok'] = ok
        elif ok < st['ok']:
            st['ok'] = ok

    def _counter_check(self, dt, m):
        """هجمة مرتدة حقيقية: قطع في نصهم، وبعدها الكورة عدّت نص الملعب بسرعة."""
        st = getattr(self, 'counter_state', None)
        if st is None or st.get('match') is not m:
            st = self.counter_state = {'match': m, 'owner': None, 't': 0.0,
                                       'armed': None, 'cool': 0.0}
        st['cool'] = max(0.0, st['cool'] - dt)
        b = m.ball
        owner = b.get('owner')
        side = getattr(owner, 'side', None)
        gx = getattr(m, 'my_goal_x', -sim.HALF_X)
        att = 1.0 if gx < 0 else -1.0
        rel = b['x'] * att
        if side is not None and side != st['owner']:
            # كسب الكورة في نص ملعبه: بداية هجمة مرتدة
            if side == 1 and rel > 0.0:
                st['armed'] = m.clock
            st['owner'] = side
        if st['armed'] is not None and st['cool'] <= 0.0:
            if rel < -10.0 and m.clock - st['armed'] < 5.0 and side == 1:
                st['armed'] = None
                st['cool'] = 12.0
                pan = max(-1.0, min(1.0, b['y'] / 34.0 * self.settings['pan_width']))
                crowd = self.settings.get('crowd', 0.6)
                if crowd > 0.02:
                    self.sfx.play(self.fans_sound(m, 1), pan * 0.8, 0.30 * crowd)
                self.crowd_boost = max(getattr(self, 'crowd_boost', 0.0), 3.0)
                if self.settings.get('commentary'):
                    self.say_comm('هجمة مرتدة! الخصم طالع بسرعة ناحية مرماك.')
                st['count'] = st.get('count', 0) + 1
            elif m.clock - st['armed'] > 8.0:
                st['armed'] = None

    def narrate_short(self):
        """جملة وصف قصيرة للمعلق: اللي واحد شايفه بيشوفه في لحظتها."""
        m = self.match
        if not m:
            return ''
        gx = getattr(m, 'my_goal_x', -sim.HALF_X)
        att = 1.0 if gx < 0 else -1.0
        bx, by = m.ball['x'], m.ball['y']
        rel = bx * att
        half = sim.HALF_X
        if rel <= -half / 3.0:
            third = 'في دفاعك'
        elif rel >= half / 3.0:
            third = 'قدام مرماهم'
        else:
            third = 'في نص الملعب'
        if abs(by) < 8.0:
            flank = 'في النص'
        elif by > 0:
            flank = 'على اليمين'
        else:
            flank = 'على الشمال'
        owner = m.ball.get('owner')
        if owner is None:
            who = 'والكورة سايبة'
        elif getattr(owner, 'side', 0) == 0:
            who = 'ومعاك ' + owner.name
        else:
            who = 'ومعاهم ' + owner.name
        mine = len([q for q in m.players[0] if q.role != 'GK' and (q.x - bx) * att > 0])
        theirs = len([q for q in m.players[1] if q.role != 'GK' and (bx - q.x) * att > 0])
        where = third if flank == 'في النص' else (third + ' ' + flank)
        return ('اللي شايف الملعب بيشوف الكورة %s، %s. انت طالع بـ%s لاعب قدام الكورة، '
                'وهم راجعين بـ%s.' % (where, who, ar_num(mine), ar_num(theirs)))

    def say_narrate(self):
        self.say(self.narrate_scene())

    def reader_line(self, z):
        who, third, side, eta = z['who'], z['third'], z['side'], z['eta']
        if who == 'عندك':
            core = 'الكورة عندك'
        elif eta is not None and eta < 1.6:
            core = 'الكورة جاية عليك'
        elif who == 'مع الخصم' and third == 'دفاعك':
            core = 'الخصم في دفاعك ' + side
        elif who == 'مع زميلك' and third == 'دفاع الخصم':
            core = 'هجمة ' + side
        else:
            core = 'الكورة ' + third + ' ' + side
        mode = self.settings['sentence']
        if mode == 0:
            return ' '.join(core.split(' ')[:3])
        extra = 'قرب من مرمى الخصم' if z['opp_goal_dist'] < 25 else 'لسه بعيدة عن المرمى'
        if who == 'عندك':
            # الكورة في رجلك: مش محتاج نقول تاني إنها قريبة أو بعيدة عنك
            return core if mode == 0 else (core + '، ' + extra)
        near = 'قريبة منك' if z['dist'] < 18 else 'بعيدة عنك'
        if mode == 1:
            return core + '، ' + near
        return core + '، ' + near + '، ' + extra

    def comm_busy(self, window=0.0):
        """المعلق بيتكلم دلوقتي، أو لسه بيقول جمله، أو فيه جملة مستنية صوتها؟"""
        try:
            m = getattr(self, 'match', None)
            if m is not None and m.clock < getattr(self, 'comm_until', -99.0):
                return True
            cast = getattr(self, 'cast', None)
            if cast is not None and m is not None and window > 0:
                if m.clock - getattr(cast, 'last_at', -99.0) < window:
                    return True
            if getattr(self, 'comm_pending', None):
                return True
            try:
                ch = pygame.mixer.Channel(0)
                if ch is not None and ch.get_busy():
                    return True
            except Exception:
                pass
        except Exception:
            return False
        return False

    def reader_silence_max(self):
        """سقف سكوت القارئ بالثواني، من الإعدادات."""
        try:
            idx = int(self.settings.get('reader_silence', 1))
            return float(self.READER_SILENCE[max(0, min(len(self.READER_SILENCE) - 1, idx))][0])
        except Exception:
            return 9.0

    def reader_tick(self, dt):
        verb = self.settings.get('verbosity', 1)
        if verb == 0:
            return
        if not self.settings['reader'] or self.screen != 'match' or not self.match:
            return
        # المعلق بيتكلم؟ القارئ بيسكت لحد ما يخلص: صوتين مع بعض = كلام مش مفهوم.
        # بس مش بيسكت للأبد: لو عدّى ٩ ثواني من غير ما يقول حاجة، بيقول مكان الكورة
        # على طول، لأن ده مش رفاهية — من غيره اللاعب الأعمى مش عارف الكورة فين.
        self.reader_quiet = getattr(self, 'reader_quiet', 0.0) + dt
        # سقف واحد: ٩ ثواني من غير مكان كورة، وبعدها القارئ بيقول مكانها حتى لو
        # المعلق لسه بيتكلم. ده قرار باسام (١٠:٤٦ مساءً): مكان الكورة بسرعة أهم
        # من إن جملة المعلق تخلص.
        if (self.settings.get('commentary') and self.comm_busy()
                and self.reader_quiet < self.reader_silence_max()):
            return
        self.reader_gap -= dt
        if self.reader_gap > 0:
            return
        line = self.reader_line(self.match.zone())
        if not line or line == self.reader_last:
            return
        self.reader_last = line
        self.reader_gap = 4.5 if verb == 1 else 2.6
        self.reader_quiet = 0.0
        # لحد امتى القارئ بيتكلم، من نفس القياس بتاع طول الجملة. المعلق بيستنى
        # القارئ يخلص جمله: قياس الصوت قال إن ٤٥٪ من كلام المعلق كان فوق كلام
        # القارئ، وباسام قال إنه مش عايز التداخل ده أصلاً.
        self.reader_until = self.match.clock + self.comm_line_seconds(line)
        self.say(line)

    def ball_pan(self):
        if not self.match:
            return 0.0
        return max(-1.0, min(1.0, self.match.ball['y'] * self.pan_sign() / 34.0 * self.settings['pan_width']))

    def say_match_report(self, m):
        """تقرير الماتش بالصوت: التسديدات والاستحواذ وأحسن لاعب."""
        try:
            st = m.stats
            shots = st.get('shots') or [0, 0]
            poss = st.get('possession') or [0, 0]
            total = max(1, poss[0] + poss[1])
            mine = int(round(poss[0] * 100.0 / total))
            self.say('تسديداتك ' + ar_num(shots[0]) + '، وتسديداتهم ' + ar_num(shots[1]) +
                     '. الاستحواذ ' + ar_num(mine) + ' في المية.')
            best, score = None, -1.0
            for side in (0, 1):
                for p in m.players[side]:
                    ps = p.stat
                    val = (ps.get('goals', 0) * 3.0 + ps.get('passes_ok', 0) * 0.4 +
                           ps.get('tackles', 0) * 0.5 + ps.get('saves', 0) * 2.0)
                    if val > score:
                        best, score = (p, side), val
            if best is not None:
                p, side = best
                self.say('أحسن لاعب في الماتش: ' + p.name + '، من ' + m.names[side] + '.')
        except Exception as exc:
            log('match report fail: %s' % exc)

    def end_match(self):
        try:
            filelog(self.comm_stats_line())
        except Exception as exc:
            filelog('comm stats fail: %r' % (exc,))
        self.clear_live()
        self.tones.stop_ball()
        self.stop_bed()
        m = self.match
        if not m:
            self.go('menu')
            return
        # خروج المغلوب والنتيجة متعادلة: وقت إضافي الأول، وبعدين ترجيح لو فضلت متعادلة
        if self.needs_extra_time(m):
            self.open_extra_time()
            return
        # صافرة النهاية والجمهور، قبل الكلام
        self.whistle('full', 0.0, 0.9)
        crowd_e = max(0.15, self.settings.get('crowd', 0.6))
        if m.score[0] > m.score[1]:
            self.sfx.play('horn_up', 0.0, 0.8)
            self.sfx.play('crowd_roar', 0.0, 0.7 * crowd_e)
        elif m.score[0] < m.score[1]:
            self.sfx.play('crowd_groan', 0.0, 0.6 * crowd_e)
        else:
            self.sfx.play('crowd_2', 0.0, 0.35 * crowd_e)
        self.say('الماتش خلص. %s %s، %s %s.' % (m.names[0], ar_num(m.score[0]),
                                                m.names[1], ar_num(m.score[1])))
        try:
            res = self.record_career(m.score[0], m.score[1], L.club(m.names[1]))
            c = self.career
            self.say('إحصائياتك: %s، عندك %s فوز و%s تعادل و%s خسارة في %s ماتش.' % (
                res, ar_num(c['wins']), ar_num(c['draws']), ar_num(c['losses']),
                ar_num(c['matches'])))
        except Exception as exc:
            log('career record fail: %s' % exc)
        self.say_comm('نهاية الماتش. %s %s، %s %s.' % (m.names[0], ar_num(m.score[0]),
                                                       m.names[1], ar_num(m.score[1])))
        # نهائي: النهاية ليها كلامها وجمهورها، كسبت أو خسرت
        if getattr(self, 'final_match', False):
            _cv = self.settings.get('crowd', 0.6)
            if m.score[0] > m.score[1]:
                if _cv > 0.02:
                    self.sfx.play('crowd_roar', 0.0, 0.85 * _cv)
                    self.sfx.play('horn_up', 0.0, 0.6 * _cv)
                self.say('الكأس ليك! نهائي، وانت اللي كسبته.')
            elif m.score[0] < m.score[1]:
                if _cv > 0.02:
                    self.sfx.play('crowd_groan', 0.0, 0.5 * _cv)
                self.say('النهائي ضاع. الخصم خد الكأس.')
            else:
                self.say('النهائي خلص بالتعادل. محتاجين نعرف القاعدة بتاعة الكأس هنا.')
        self.say_match_report(m)
        # السجل والتحليل والإنجازات
        try:
            rec = EX.match_record(m, L.club(m.names[0]), L.club(m.names[1]),
                                  self.match_mode, self.settings.get('level', 1))
            self.archive.append(rec)
            if len(self.archive) > 100:
                self.archive = self.archive[-100:]
            EX.save(os.path.join(BASE, 'matches.json'), self.archive)
            streak = EX._streak(self.archive)
            for line in EX.analyse(rec, streak):
                self.say(line)
            new = EX.check_achievements(self.ach, self.archive, rec)
            if new:
                EX.save(os.path.join(BASE, 'achievements.json'), self.ach)
                self.sfx.play('flourish', 0.0, 0.8)
                self.say('إنجاز جديد: ' + '، '.join(new) + '.')
        except Exception as exc:
            log('archive/analyse fail: %s' % exc)
        mode = self.match_mode
        self.match_mode = None
        if mode == 'season' and self.season:
            out = self.season.record(m.score[0], m.score[1])
            self.save_progress()
            if out.get('ok'):
                self.say('بقيت في المركز ' + ar_num(out['position']) + ' بـ' +
                         ar_num(out['points']) + ' نقطة بعد ' + ar_num(out['played']) + ' ماتشات.')
            # الموسم خلص: بيتسجل في مسيرتك
            try:
                if self.season.finished():
                    self.record_season(self.season)
            except Exception as exc:
                log('season history fail: %s' % exc)
        elif mode == 'champ' and self.champ:
            out = self.champ.record(m.score[0], m.score[1])
            self.save_progress()
            if out.get('pens'):
                self.say('ركلات الترجيح: ' + ar_num(out['pens'][0]) + '-' + ar_num(out['pens'][1]))
            if out.get('eliminated'):
                self.say('خرجت من كأس الأبطال.')
            elif out.get('champion'):
                self.say('كسبت كأس الأبطال!')
                lab = EX.grant(self.ach, 'champ_win', 'كسبت كأس الأبطال')
                if lab:
                    EX.save(os.path.join(BASE, 'achievements.json'), self.ach)
                    self.sfx.play('flourish', 0.0, 0.9)
                    self.say('إنجاز جديد: ' + lab + '.')
            elif out.get('advanced'):
                if out.get('stage') == 'group' or 'position' in out:
                    self.say('عدّيت من المجموعات في المركز ' + ar_num(out.get('position') or 0) + '.')
                else:
                    self.say('عدّيت للدور اللي بعده في كأس الأبطال.')
                    self.say_next_fixture('champ')
            elif out.get('stage') == 'group':
                row = self.champ.my_group_row()
                if row:
                    self.say('بقيت في المركز ' + ar_num(row['pos']) + ' في مجموعتك بـ' +
                             ar_num(row['points']) + ' نقطة.')
        elif mode == 'cup' and self.cup:
            out = self.cup.record(m.score[0], m.score[1])
            self.save_progress()
            if out.get('pens'):
                self.say('ركلات الترجيح: ' + ar_num(out['pens'][0]) + '-' + ar_num(out['pens'][1]))
            if out.get('eliminated'):
                self.say('خرجت من الكأس.')
            elif out.get('champion'):
                self.say('كسبت الكأس!')
                lab = EX.grant(self.ach, 'cup_win', 'كسبت الكأس')
                if lab:
                    EX.save(os.path.join(BASE, 'achievements.json'), self.ach)
                    self.sfx.play('flourish', 0.0, 0.9)
                    self.say('إنجاز جديد: ' + lab + '.')
            elif out.get('advanced'):
                self.say('عدّيت للدور اللي بعده.')
                self.say_next_fixture('cup')
        # نتايج باقي الجولة في الدوري
        if mode == 'season' and self.season:
            try:
                rnd = self.season.round_idx
                lines = EX.other_results(self.season, rnd, self.name_of)
                for line in lines[:2]:
                    self.say_comm(line)
            except Exception as exc:
                log('other results fail: %s' % exc)
        # الصعوبة المتغيرة
        try:
            if self.settings.get('adaptive', True):
                step, ask = EX.adaptive_suggestion(self.archive, self.settings.get('level', 1),
                                                   len(LEVELS))
                if step:
                    self.settings['level'] = max(0, min(len(LEVELS) - 1,
                                                        self.settings.get('level', 1) + step))
                    self.save_settings()
                    self.say(ask + ' المستوى بقى ' + LEVELS[self.settings['level']] + '.')
        except Exception as exc:
            log('adaptive fail: %s' % exc)
        self.screen = 'end'

    def open_subs(self):
        if not self.match or self.match.subs_left[0] <= 0:
            self.say('مفيش تبديلات فاضلة.')
            return
        if not self.match.available_bench(0):
            self.say('مفيش بدلاء فاضلين على الدكة.')
            return
        self.tones.stop_ball()
        self.sub_stage = 0
        self.screen = 'subs'
        self.idx = 0
        self.say('التبديلات. فاضل لك ' + ar_num(self.match.subs_left[0]) + ' تبديلات. اختار مين يدخل.')
        self.announce_row()

    def confirm_sub(self):
        m = self.match
        if not m:
            self.go(self.subs_back)
            return
        if self.sub_stage == 0:
            avail = m.available_bench(0)
            if not avail:
                self.go('pause')
                return
            self.sub_bench_idx = avail[min(self.idx, len(avail) - 1)][0]
            self.sub_stage = 1
            self.idx = 0
            self.say('مين يخرج؟ دي لاعيبة فريقك اللي في الملعب.')
            self.announce_row()
            return
        res = m.substitute(0, self.idx, self.sub_bench_idx)
        if not res.get('ok'):
            self.say(res.get('msg', 'مش عارف أبدّل.'))
            return
        self.say('دخل %s مكان %s. فاضل لك %s تبديلات.' % (res['in'], res['out'], ar_num(res['left'])))
        if self.settings.get('commentary') and self.match:
            self.cast.feed({'kind': 'sub', 'in': res['in'], 'out': res['out'],
                            'team': self.match.names[0]}, self.match.clock)
        self.sub_stage = 0
        self.screen = 'pause'
        self.idx = 1
        self.announce_row()

    def season_activate(self):
        s = self.season
        if not s:
            self.season = lg.Season(self.league_team_list(), self.team_obj()['id'])
            self.save_progress()
            self.announce_row()
            return
        label = self.season_items()[self.idx]
        if label == 'رجوع':
            self.go('menu')
        elif label == 'الترتيب':
            self.list_items = self.table_lines() or ['الجدول فاضي']
            self.list_back = 'season'
            self.screen = 'table'
            self.idx = 0
            self.announce_row()
        elif label == 'مبارياتي':
            self.list_items = self.my_fixtures_lines() or ['مفيش مباريات']
            self.list_back = 'season'
            self.screen = 'fixtures'
            self.idx = 0
            self.announce_row()
        elif label == 'موسم جديد':
            self.season = lg.Season(self.league_team_list(), self.team_obj()['id'])
            self.save_progress()
            self.say('موسم جديد من الأول.')
            self.announce_row()
        elif label.startswith('العب'):
            fx = s.next_fixture()
            if not fx:
                self.say('الموسم خلص.')
                return
            self.match_mode = 'season'
            self.start_match(opp_id=fx['opp'])

    def cup_activate(self):
        c = self.cup
        if not c:
            self.cup = lg.Cup(self.league_team_list(), self.team_obj()['id'])
            self.save_progress()
            self.announce_row()
            return
        label = self.cup_items()[self.idx]
        if label == 'رجوع':
            self.go('menu')
        elif label == 'نتايجي':
            lines = []
            for ri, rnd in enumerate(c.rounds):
                parts = []
                for r in rnd:
                    if len(r) > 2:
                        parts.append('%s %s' % (self.name_of(r[0]), '%s-%s' % (ar_num(r[2]), ar_num(r[3]))))
                    else:
                        parts.append('%s ضد %s' % (self.name_of(r[0]), self.name_of(r[1])))
                lines.append('الدور ' + ar_num(ri + 1) + ': ' + '، '.join(parts))
            self.list_items = lines or ['لسه مفيش']
            self.list_back = 'cup'
            self.screen = 'fixtures'
            self.idx = 0
            self.announce_row()
        elif label == 'كأس جديد':
            self.cup = lg.Cup(self.league_team_list(), self.team_obj()['id'])
            self.save_progress()
            self.say('كأس جديد من الأول.')
            self.announce_row()
        elif label.startswith('العب'):
            fx = c.next_fixture()
            if not fx:
                return
            self.match_mode = 'cup'
            self.start_match(opp_id=fx['opp'])

    def run_pause(self):
        pick = self.idx
        if pick == 0:
            self.screen = 'match'
            self.say('كمّلنا.')
        elif pick == 1:
            self.open_subs()
        elif pick == 2:
            self.say_stats()
        elif pick == 3:
            self.say_energy()
        elif pick == 4:
            self.say_match_log()
        elif pick == 5:
            self.save_live()
        elif pick == 6:
            self.end_match()
        else:
            self.match = None
            self.go('menu')

    # -- الإحصائيات --

    def stats_lines(self):
        m = self.match
        if not m:
            return ['مفيش ماتش شغال']
        s = m.stats
        rows = ['الدقيقة ' + ar_num(int(m.clock / 60.0) + 1),
                'النتيجة ' + ar_num(m.score[0]) + ' مقابل ' + ar_num(m.score[1]),
                'تسديداتك ' + ar_num(s['shots'][0]) + '، تسديداتهم ' + ar_num(s['shots'][1]),
                'تصديات حارسك ' + ar_num(s['saves'][0]) + '، تصديات حارسهم ' + ar_num(s['saves'][1]),
                'تدخلاتك ' + ar_num(s['tackles'][0]) + '، تدخلاتهم ' + ar_num(s['tackles'][1]),
                'تمريراتك ' + ar_num(s['passes'][0]) + '، تمريراتهم ' + ar_num(s['passes'][1]),
                'أخطاء الماتش ' + ar_num(m.foul_count),
                'إنذاراتك ' + ar_num(m.cards[0]['yellow']) + '، طرد ' + ar_num(m.cards[0]['red'])]
        return rows

    def say_match_log(self):
        """سجل الماتش حدث حدث، بالترتيب، من غير أي كلام زيادة."""
        m = self.match
        if not m or not m.events:
            self.say('لسه مفيش أحداث في الماتش.')
            return
        self.say('سجل الماتش:')
        shown = 0
        for e in m.events:
            if shown >= 14:
                self.say('و فيه أحداث تانية كتير.')
                break
            kind = e[0]
            minute = ar_num(int(e[2] // 60) + 1) if len(e) > 2 else ar_num(1)
            line = ''
            if kind in ('goal0', 'goal1'):
                side = 0 if kind == 'goal0' else 1
                line = 'جون ' + m.names[side] + '، الدقيقة ' + minute
            elif kind == 'foul':
                line = 'خطأ، الدقيقة ' + minute
                if len(e) > 3 and e[3] == 'yellow':
                    line += '، إنذار'
                elif len(e) > 3 and e[3] == 'red':
                    line += '، طرد'
            elif kind == 'save':
                line = 'تصدي، الدقيقة ' + minute
            elif kind in self.REF_WORDS:
                line = self.REF_WORDS[kind] + '، الدقيقة ' + minute
            elif kind == 'offside':
                line = 'تسلل، الدقيقة ' + minute
            elif kind == 'injury' and len(e) > 3:
                line = 'إصابة لـ ' + str(e[3]) + '، الدقيقة ' + minute
            elif kind == 'sub' and len(e) > 3:
                line = 'تبديل، دخل ' + str(e[3]) + '، الدقيقة ' + minute
            elif kind == 'end':
                line = 'نهاية الماتش'
            if line:
                self.say(line + '.')
                shown += 1
        self.say('النتيجة النهائية ' + ar_num(m.score[0]) + ' مقابل ' + ar_num(m.score[1]) + '.')

    def say_energy(self):
        m = self.match
        if not m:
            self.say('مفيش ماتش شغال.')
            return
        rep = m.energy_report(0)
        me = m.controlled_player()
        mine = [r for r in rep if r['name'] == me.name]
        line = 'طاقتك ' + ar_num(mine[0]['energy'] if mine else 0) + ' في المية.'
        if me.injury > 0:
            line += ' وفيه إصابة.'
        low = [r for r in rep if r['energy'] < 45][:3]
        if low:
            line += ' الأقل طاقة: ' + '، '.join(
                '%s %s' % (r['name'], ar_num(r['energy'])) for r in low) + '.'
        self.say(line)

    def say_stats(self):
        for line in self.stats_lines():
            self.say(line)

    # -- تدريب ركلات الترجيح --

    PEN_DIRS = {-1: 'شمال', 0: 'النص', 1: 'يمين'}

    PEN_GOAL_W = 3.66     # نص عرض المرمى بالمتر (٧٫٣٢ متر)
    PEN_GOAL_H = 2.44     # ارتفاع العارضة

    def open_pens(self):
        self.pen = {'kick': 1, 'goals': 0, 'saves': 0, 'misses': 0,
                    'dir': 0, 'high': False, 'done': False, 'rng': random.Random(),
                    'aim_x': 0.0, 'aim_h': 0.6, 'phase': 'aim',
                    'keeper_x': 0.0, 'keeper_target': 0.0, 'keeper_timer': 0.9,
                    'step_cool': 0.0, 'flight_t': 0.0, 'last': None}
        self.screen = 'pens'
        self.idx = 0
        n = int(self.settings.get('pen_count', 5))
        self.pen_prep()
        self.say('تدريب ركلات الترجيح. %s ركلات. انت اللي بتلعبها بنفسك: الأسهم شمال ويمين بتحرك مكانك، '
                 'فوق وتحت بيعلّوا الكورة أو يوطّوها، وإكس بتصوّب. اسمع خطوات الحارس على الخط قبل ما تصوّب.' % ar_num(n))

    def pen_prep(self):
        """قبل كل ركلة: الحارس بيتحرك على الخط، وصوته هو اللي بيقولك فين."""
        p = self.pen
        p['phase'] = 'aim'
        p['flight_t'] = 0.0
        p['aim_x'] = 0.0
        p['aim_h'] = 0.6
        p['dir'] = 0
        p['high'] = False
        p['keeper_x'] = p['rng'].uniform(-2.4, 2.4)
        p['keeper_target'] = p['keeper_x']
        p['keeper_timer'] = p['rng'].uniform(0.15, 0.6)
        p['step_cool'] = 0.0
        p['last'] = None
        # صافرة الحكم قبل الركلة، وجمهور الملعب واطي ورا الحارس
        self.sfx.play('whistle_1' if 'whistle_1' in self.sfx.sounds else 'whistle', 0.0, 0.6)
        p['crowd_cool'] = 0.0
        self.say('ركلة %s من %s. الحارس على الخط. حرّك نفسك بالأسهم، وإكس للتصويب.' %
                 (ar_num(p['kick']), ar_num(int(self.settings.get('pen_count', 5)))))

    def pen_items(self):
        p = self.pen
        if not p:
            return ['رجوع']
        if p['done']:
            return ['خلصت. جبت %s من %s. إنتر ترجع للقايمة.' %
                    (ar_num(p['goals']), ar_num(int(self.settings.get('pen_count', 5))))]
        return ['ركلة %s من %s. انت على بعد %s متر من النص، والكورة على ارتفاع %s متر. إكس للتصويب.' %
                (ar_num(p['kick']), ar_num(int(self.settings.get('pen_count', 5))),
                 ar_num(round(abs(p['aim_x']), 1)), ar_num(round(p['aim_h'], 1)))]

    def pen_aim(self, dx=0.0, dh=0.0):
        """تحريك مكان التصويب: صوت خطوة في اتجاه الحركة، والكورة مش بتتكلم لوحدها."""
        p = self.pen
        if not p or p['done'] or p.get('phase') != 'aim':
            return None
        p['aim_x'] = max(-4.4, min(4.4, p['aim_x'] + dx))
        p['aim_h'] = max(0.15, min(3.0, p['aim_h'] + dh))
        p['dir'] = -1 if p['aim_x'] < -0.6 else (1 if p['aim_x'] > 0.6 else 0)
        p['high'] = p['aim_h'] > 1.4
        cool = getattr(self, 'pen_snd_cool', 0.0)
        if dx and cool <= 0.0:
            self.pen_snd_cool = 0.26
            pan = max(-1.0, min(1.0, p['aim_x'] / 4.4))
            self.sfx.play('step', pan * 0.8, 0.55)
        if dh:
            self.say('عالية' if p['high'] else 'واطية')
        return p['aim_x'], p['aim_h']

    # ---- الكورنر والكورة الحرة: انت اللي بتاخدها بنفسك ----
    SP_GOAL_W = 3.2          # عرض المرمى بالوحدات اللي بنصوّب بيها
    SP_GOAL_H = 2.1

    def open_setpiece(self, kind='corner', spot=None):
        """كورنر أو كورة حرة لفريقك: الملعب بيستنى وانت اللي بتضرب."""
        self.sp = {'kind': kind, 'aim': 0.0, 'height': 0.5, 'phase': 'aim',
                   'flight_t': 0.0, 'last': None, 'rng': random.Random(),
                   'crowd_cool': 0.0, 'spot': spot}
        self.screen = 'setpiece'
        self.idx = 0
        if kind == 'corner':
            self.say('ركلة ركنية لفريقك. انت اللي بتاخدها: شمال ويمين بيحددوا اتجاه الكورة، '
                     'وفوق وتحت بيرفعوا الكورة أو يوطّوها، ومسافة بتشحن القوة وبتضرب لما تسيبها.')
        elif kind == 'penalty':
            self.say('بلنتي! انت اللي بتضربها. شمال ويمين بيحددوا ناحية الكورة، '
                     'ومسافة بتشحن القوة وبتضرب لما تسيبها. القوة الزيادة بتبوّظ التصويب.')
        else:
            self.say('كورة حرة لفريقك قريبة من المرمى، والحيطة واقفة. شمال ويمين للاتجاه، '
                     'وفوق وتحت للارتفاع، ومسافة بتشحن القوة وبتضرب لما تسيبها.')

    def sp_aim(self, dx=0.0, dh=0.0):
        sp = getattr(self, 'sp', None)
        if not sp or sp.get('phase') != 'aim':
            return
        sp['aim'] = max(-1.0, min(1.0, sp['aim'] + dx))
        sp['height'] = max(0.0, min(1.0, sp['height'] + dh))

    def sp_shoot(self, power=0.6):
        """الضربة: اتجاهك وارتفاعك وقوتك بيحددوا النتيجة."""
        sp = getattr(self, 'sp', None)
        if not sp or sp.get('phase') != 'aim':
            return None
        m = self.match
        if not m:
            self.screen = 'match'
            return None
        rng = sp['rng']
        aim, height, power = sp['aim'], sp['height'], max(0.0, min(1.0, power))
        if sp.get('kind') == 'penalty':
            # صوت الضربة نفسها، زي أي كورة بتتضرب في اللعبة
            self.sfx.play('kick', aim * 0.6, 0.55 + 0.4 * power)
            # البلنتي بيتحسم في المحرك على مهارة الراكل والحارس
            res = m.resolve_penalty(aim, power)
            self.sp = None
            self.screen = 'match'
            crowd = max(0.15, self.settings.get('crowd', 0.6))
            if res == 'goal':
                self.sfx.play('crowd_roar', 0.0, 0.9 * crowd)
                self.sfx.play('horn_up', 0.0, 0.6 * crowd)
                self.say_comm('جووول من البلنتي!')
                self.say('جون! البلنتي في الشبكة.')
                self.crowd_boost = 8.0
            elif res == 'save':
                self.sfx.play('save', 0.0, 0.8)
                self.sfx.play('tackle_2', 0.0, 0.5)
                self.tones.thud(0.0, 0.22)
                self.sfx.play('crowd_groan', 0.0, 0.4 * crowd)
                self.say_comm('الحارس صد البلنتي!')
                self.say('الحارس صدها!')
            elif res == 'miss':
                self.sfx.play('crowd_groan', 0.0, 0.5 * crowd)
                self.say_comm('برة! البلنتي ضاع.')
                self.say('برة! البلنتي ضاع.')
            return res
        # أحسن ضربة: نص المرمى تقريباً، وارتفاع متوسط، وقوة معقولة مش أقصى حاجة
        aim_err = abs(aim - 0.1)
        pow_err = abs(power - 0.65)
        quality = 1.0 - (aim_err * 1.1 + pow_err * 0.9 + abs(height - 0.55) * 0.5)
        quality = max(0.0, min(1.0, quality))
        # دفاع الخصم بيحاول يبعدها: كل ما جودتك أعلى، فرصته أقل
        block = rng.random() < (0.55 - 0.45 * quality)
        # فرصة الجون من الركنية: حتى أحسن ضربة بتفضل صعبة، زي الكورة الحقيقية
        if sp.get('kind') == 'free_kick':
            # كورة حرة قريبة من المرمى: فرصة أقل من الركنية المظبوطة، وعليها حيطة
            conv = 0.02 + 0.14 * max(0.0, quality - 0.45)
        else:
            conv = 0.03 + 0.22 * max(0.0, quality - 0.40)
        pan = aim * 0.8
        self.sfx.play('kick', pan, 0.5 + 0.45 * power)
        if not block and rng.random() < conv:
            outcome = 'goal'
        elif block and rng.random() < 0.5:
            outcome = 'cleared'
        elif rng.random() < 0.5:
            outcome = 'header_wide'
        else:
            outcome = 'keeper'
        sp['last'] = outcome
        sp['phase'] = 'flight'
        sp['flight_t'] = 0.0
        sp['quality'] = round(quality, 2)
        return outcome

    def sp_resolve(self):
        """نتيجة الكورنر بترجع للملعب: جون، أو كورة سايبة، أو الخصم بيبدأ."""
        sp = getattr(self, 'sp', None)
        m = self.match
        if not sp or not m:
            self.screen = 'match'
            return None
        out = sp.get('last')
        crowd = max(0.15, self.settings.get('crowd', 0.6))
        b = m.ball
        if out == 'goal':
            m.score[0] += 1
            self.sfx.play('crowd_roar', 0.0, 0.9 * crowd)
            self.sfx.play('horn_up', 0.0, 0.6 * crowd)
            self.say_comm('جووول من الركنية!')
            self.say('جون! الكورة في الشبكة من الركنية.')
            b['x'], b['y'], b['z'] = 0.0, 0.0, 0.0
            b['vx'] = b['vy'] = b['vz'] = 0.0
            b['owner'] = m.nearest_to_ball(1)[0]
            self.crowd_boost = 8.0
        elif out == 'cleared':
            self.sfx.play('kick', 0.0, 0.7)
            self.sfx.play('crowd_groan', 0.0, 0.3 * crowd)
            self.say_comm('الدفاع بيبعدها.')
            b['x'] = m.opp_goal_x - m.dir * 30.0
            b['y'] = sp.get('aim', 0.0) * 12.0
            b['z'] = 0.0
            b['vx'] = b['vy'] = b['vz'] = 0.0
            b['owner'] = m.nearest_to_ball(1)[0]
        elif out == 'keeper':
            self.sfx.play('save', 0.0, 0.7)
            self.say_comm('الحارس بيطلع ويلمّها.')
            b['x'] = m.opp_goal_x - m.dir * 6.0
            b['y'] = 0.0
            b['z'] = 0.0
            b['vx'] = b['vy'] = b['vz'] = 0.0
            b['owner'] = m.nearest_to_ball(1)[0]
        else:
            self.sfx.play('crowd_groan', 0.0, 0.35 * crowd)
            if sp.get('kind') == 'free_kick':
                self.say_comm('الكورة عدّت فوق الحيطة وجنب القايم.')
            else:
                self.say_comm('الرأسية عدّت جنب القايم.')
            b['x'] = m.opp_goal_x - m.dir * 2.0
            b['y'] = sp.get('aim', 0.0) * 10.0
            b['z'] = 0.0
            b['vx'] = b['vy'] = b['vz'] = 0.0
            b['owner'] = None
        m.kick_cool = 0.4
        self.sp = None
        self.screen = 'match'
        self.ev_seen = len(m.events)
        return out

    # ---- وقت إضافي في خروج المغلوب ----
    def is_knockout(self):
        if self.match_mode == 'cup' and self.cup:
            return True
        if self.match_mode == 'champ' and self.champ:
            return getattr(self.champ, 'stage', 'group') == 'ko'
        return False

    def needs_extra_time(self, m):
        if not m or not self.is_knockout():
            return False
        if getattr(self, 'extra_done', False):
            return False
        return m.score[0] == m.score[1]

    def open_extra_time(self):
        self.screen = 'extratime'
        self.idx = 0
        self.say('النتيجة متعادلة، والماتش خروج مغلوب. وقت إضافي شوطين، ولو فضلت متعادلة '
                 'نروح لركلات الترجيح.')
        self.announce_row()

    def extratime_items(self):
        return ['العب وقت إضافي', 'روح على ركلات الترجيح']

    def play_extra_time(self):
        """شوطين إضافيين من نفس النتيجة، والطاقة بتكمل زي ما هي."""
        old = self.match
        if not old:
            self.go('menu')
            return
        score = list(old.score)
        e0 = {p.name: p.energy for p in old.players[0]}
        e1 = {p.name: p.energy for p in old.players[1]}
        opp = getattr(old, 'opp', None) or {}
        self.start_match(opp_id=opp.get('id'))
        m2 = self.match
        if not m2:
            return
        # بعد ما الماتش الجديد اتعمل، عشان مايتصفرش: ده امتداد للماتش اللي فات
        self.extra_done = True
        m2.score = list(score)
        m2.minutes = 30          # شوطين، كل واحد ربع ساعة
        for p in m2.players[0]:
            p.energy = e0.get(p.name, p.energy)
        for p in m2.players[1]:
            p.energy = e1.get(p.name, p.energy)
        self.screen = 'match'
        self.say('وقت إضافي. شوطين ربع ساعة، والنتيجة ' + ar_num(score[0]) + ' مقابل ' +
                 ar_num(score[1]) + '.')

    def can_take_keeper(self):
        """الكورة في تلتك الدفاعي والخصم معاه الكورة: تقدر تمسك الحارس."""
        m = self.match
        if not m or m.phase != 'play':
            return False
        if getattr(m, 'user_keeper', False):
            return False
        b = m.ball
        own = b.get('owner')
        if own is not None and own.side == 0:
            return False
        # قرب مرماك: تلت الملعب الأخير، ولازم يبقى فيه خطر حقيقي
        if abs(b['x'] - m.my_goal_x) >= 35.0:
            return False
        if own is not None:
            return own.side == 1
        # كورة سايبة: بنمسك الحارس لو الكورة جاية على مرماك بسرعة
        speed_toward = -b['vx'] * m.dir
        return speed_toward > 12.0

    def take_keeper(self):
        m = self.match
        if not m:
            return
        m.user_keeper = True
        m.controlled = 0
        self.tick()
        self.say('انت ماسك الحارس دلوقتي. الأسهم بتحركه، وسويتش بيرجعك لاعب من الملعب.')

    def release_keeper(self):
        m = self.match
        if not m:
            return
        m.user_keeper = False
        m.switch_player()
        self.say('رجعت للاعيبة الملعب.')

    def sp_update(self, dt):
        sp = getattr(self, 'sp', None)
        if not sp:
            return
        crowd = self.settings.get('crowd', 0.6)
        sp['crowd_cool'] = max(0.0, sp.get('crowd_cool', 0.0) - dt)
        if crowd > 0.02 and sp['crowd_cool'] <= 0.0:
            sp['crowd_cool'] = 1.8
            self.sfx.play('crowd_2_wide', 0.0, 0.18 * crowd)
        if sp.get('phase') == 'aim':
            # لو سابها، الملعب بياخدها لوحده: الماتش عمره ما بيعلق
            sp['wait'] = sp.get('wait', 0.0) + dt
            if sp['wait'] >= 8.0 and not sp.get('warned'):
                sp['warned'] = True
                self.say('لو مش عايز تاخدها، الملعب هياخدها بعد شوية.')
            if sp['wait'] >= 12.0:
                self.sp_shoot(0.6)
            return
        if sp.get('phase') == 'flight':
            sp['flight_t'] += dt
            if sp['flight_t'] >= 0.5:
                self.sp_resolve()

    def pen_update(self, dt):
        """الحارس بيتحرك على الخط بصوت خطوات، والكورة بتمشي بعد التصويب."""
        p = self.pen
        if not p or p['done']:
            return
        if p.get('phase') == 'flight':
            p['flight_t'] += dt
            if p['flight_t'] >= 0.45:
                self.pen_resolve()
            return
        self.pen_snd_cool = max(0.0, getattr(self, 'pen_snd_cool', 0.0) - dt)
        # جمهور الملعب بيتنفس ورا الركلة، عشان تحس إنك في ستاد مش في غرفة
        crowd = self.settings.get('crowd', 0.6)
        p['crowd_cool'] = max(0.0, p.get('crowd_cool', 0.0) - dt)
        if crowd > 0.02 and p['crowd_cool'] <= 0.0:
            p['crowd_cool'] = 2.4
            self.sfx.play('crowd_2_wide', 0.0, 0.16 * crowd)
        # لو فضل ضاغط على السهم: حركة متصلة. تكة واحدة = خطوة واحدة
        hold = getattr(self, 'pen_hold', (0, 0))
        if hold != (0, 0):
            self.pen_hold_delay = getattr(self, 'pen_hold_delay', 0.22) - dt
            if self.pen_hold_delay <= 0.0:
                self.pen_aim(dx=hold[0] * 1.6 * dt, dh=hold[1] * 0.9 * dt)
        else:
            self.pen_hold_delay = 0.22
        p['keeper_timer'] -= dt
        if p['keeper_timer'] <= 0.0:
            p['keeper_timer'] = p['rng'].uniform(0.6, 1.4)
            p['keeper_target'] = p['rng'].uniform(-2.7, 2.7)
        gap = p['keeper_target'] - p['keeper_x']
        if abs(gap) > 0.03:
            s = 1.0 if gap > 0 else -1.0
            p['keeper_x'] += s * min(2.1 * dt, abs(gap))
            p['step_cool'] = p.get('step_cool', 0.0) - dt
            if p['step_cool'] <= 0.0:
                p['step_cool'] = 0.30
                self.sfx.play('step', max(-1.0, min(1.0, p['keeper_x'] / 3.6)) * 0.8, 0.42)

    def pen_shoot(self):
        """تصويبة حقيقية: مكانك وارتفاعك بيحددوا النتيجة، والحارس بيغطي مساحة."""
        p = self.pen
        if not p or p['done'] or p.get('phase') != 'aim':
            return None
        rng = p['rng']
        aim_x, aim_h = p['aim_x'], p['aim_h']
        # الحارس بيرتمي لحظة التصويب: بيقرا اتجاهك باحتمال، والباقي تخمين
        read = aim_x if rng.random() < 0.45 else rng.uniform(-3.4, 3.4)
        dive = read + rng.uniform(-0.9, 0.9)
        pan = max(-1.0, min(1.0, aim_x / 4.4)) * 0.7
        self.sfx.play('kick', pan, 0.95)
        if abs(aim_x) > self.PEN_GOAL_W + 0.35:
            outcome = 'wide'
        elif aim_h > self.PEN_GOAL_H + 0.25:
            outcome = 'over'
        elif abs(aim_x) > self.PEN_GOAL_W or aim_h > self.PEN_GOAL_H:
            outcome = 'woodwork'
        elif abs(dive - aim_x) <= 1.25 and aim_h <= 1.95:
            outcome = 'save'
        else:
            outcome = 'goal'
        p['last'] = outcome
        p['phase'] = 'flight'
        p['flight_t'] = 0.0
        p['dive'] = dive
        if outcome == 'goal':
            p['goals'] += 1
        elif outcome in ('save', 'woodwork'):
            p['saves'] += 1
        else:
            p['misses'] += 1
        return outcome

    def pen_resolve(self):
        """بعد ما الكورة توصل: صوت الجمهور والكلام."""
        p = self.pen
        if not p:
            return
        crowd = max(0.15, self.settings.get('crowd', 0.6))
        out = p.get('last')
        pan = max(-1.0, min(1.0, p.get('aim_x', 0.0) / 4.4)) * 0.7
        if out == 'goal':
            self.sfx.play('crowd_roar', 0.0, 0.85 * crowd)
            self.say('جووول! الكورة في الشبكة.')
        elif out == 'save':
            # قفاز الحارس بيلمس الكورة: تسجيل حقيقي، وبعده تنهيدة الجمهور
            self.sfx.play('save_1' if p['rng'].random() < 0.5 else 'save_2', pan, 0.9)
            self.sfx.play('crowd_groan', 0.0, 0.7 * crowd)
            self.say('الحارس صدّها!')
        elif out == 'woodwork':
            # الكورة في القايم: صوت معدن حقيقي، دايماً نفسه عشان يتعرف عليه فورًا
            self.sfx.play('post_1', pan, 1.0)
            self.sfx.play('crowd_groan_2', 0.0, 0.8 * crowd)
            self.say('في القايم! الكورة رجعت في الملعب.')
        elif out == 'over':
            self.sfx.play('crowd_groan_3', 0.0, 0.75 * crowd)
            self.say('عالية! عدّت من فوق العارضة.')
        else:
            self.sfx.play('crowd_boo', 0.0, 0.6 * crowd)
            self.say('برة! راحت جنب القايم.')
        p['kick'] += 1
        if p['kick'] > int(self.settings.get('pen_count', 5)):
            p['done'] = True
            self.say('خلصت. جبت %s من %s. إنتر ترجع للقايمة.' %
                     (ar_num(p['goals']), ar_num(int(self.settings.get('pen_count', 5)))))
        else:
            self.pen_prep()

    def open_pause(self):
        self.charge.clear()
        self.held_mods.clear()
        if self.match:
            self.match.sprint = False
        self.tones.stop_ball()
        self.screen = 'pause'
        self.idx = 0
        self.announce_row()

    # -- الكيبورد --

    CHARGE_ACTIONS = ('shoot', 'pass', 'cross', 'keeper')
    CHARGE_FULL = 1.1          # ثانية واحدة = القوة الكاملة

    def mod_combo(self, k):
        """تركيبة مع كيو أو مع إف: بترجع اسم الحركة أو مفيش."""
        mods = getattr(self, 'held_mods', set())
        if 'switch' in mods:
            return {'shoot': 'chip', 'keeper': 'through', 'cross': 'acc_cross',
                    'pass': 'one_two'}.get(k)
        return None

    def key_down(self, k):
        """زرار اتدوس. الأزرار اللي بتتشحن بتستنى لحد ما تسيبه."""
        if self.screen == 'match' and self.match:
            if k == 'sprint':
                self.held_mods.add(k)
                self.match.sprint = True
                return
            if k == 'switch':
                self.held_mods.add(k)
                return
            if k in self.CHARGE_ACTIONS:
                combo = self.mod_combo(k)
                self.charge[k] = {'t': time.time(), 'combo': combo}
                if combo:
                    self.combo_used = True
                return
            if k in ('up', 'down', 'left', 'right'):
                dx = 1 if k == 'right' else (-1 if k == 'left' else 0)
                dy = 1 if k == 'down' else (-1 if k == 'up' else 0)
                self.held = (dx, dy)
                # ضغطة = خطوة واحدة بالظبط، زي الدراع: كل تكة خطوة
                try:
                    moved = self.match.tap_step(dx, dy)
                except Exception as exc:
                    filelog('tap_step failed: %r' % (exc,))
                    moved = 0.0
                if moved:
                    p = self.match.controlled_player()
                    pan = 0.75 * dx if dx else 0.0
                    vol = 0.30 + 0.25 * max(0.0, min(1.0, p.energy if p else 0.7))
                    if 'step' in self.sfx.sounds or 'step' in self.sfx.families:
                        self.sfx.play('step', pan, vol)
                    if dy < 0:
                        self.tones.thud(pan, 0.35)
                # لو فضل ضاغط، الحركة المتصلة تبدأ بعد لحظة عشان الخطوة ماتتكررش
                self.hold_delay = 0.22
                return
        self.key(k)

    def key_up(self, k):
        """زرار اتساب: هنا بتنفّذ الحركة بقوتها."""
        if self.screen == 'setpiece':
            sp = getattr(self, 'sp', None)
            if sp and sp.get('phase') == 'aim' and k in ('space', 'enter', 'shoot'):
                held = max(0.0, time.time() - getattr(self, 'sp_t', time.time()))
                power = max(0.15, min(1.0, held / 1.1))
                self.sp_shoot(power)
            return
        if getattr(self, 'pen_hold', (0, 0)) != (0, 0) and k in ('up', 'down', 'left', 'right'):
            self.pen_hold = (0, 0)
            if self.screen == 'pens':
                return
        if self.screen == 'match' and self.match:
            if k in ('up', 'down', 'left', 'right'):
                if self.held != (0, 0):
                    self.held = (0, 0)
                return
            if k == 'sprint':
                self.held_mods.discard(k)
                self.match.sprint = False
                return
            if k == 'switch':
                self.held_mods.discard(k)
                if not self.combo_used:
                    self.do_switch()
                self.combo_used = False
                return
            if k in self.charge:
                c = self.charge.pop(k)
                self.fire_action(k, c)
                return
        return

    def charge_power(self, c):
        held = max(0.0, time.time() - c.get('t', time.time()))
        return max(0.12, min(1.0, held / self.CHARGE_FULL))

    def fire_action(self, k, c):
        """تنفيذ الحركة بقوة الضغط."""
        m = self.match
        if not m or self.screen != 'match':
            return
        power = self.charge_power(c)
        combo = c.get('combo')
        b = m.ball
        own = b['owner'] is not None and b['owner'].side == 0
        if k == 'keeper':
            # زرار الحارس كان ميت: الحركة كانت بتتحسب كضغطة مشحونة، والتنفيذ
            # مالهوش فرع هنا، فالحارس ماكانش بيطلع خالص لما تدوس الزرار.
            if getattr(m, 'user_keeper', False):
                return
            if m.keeper_rush(power):
                self.sfx.play('kick', 0.0, 0.45)
            return
        if k == 'shoot':
            if not own:
                if m.press(2, power):
                    self.sfx.play('kick', 0.0, 0.5)
                return
            if combo == 'chip':
                if m.do_chip(power):
                    self.sfx.play('kick', 0.0, 0.9)
                return
            if m.do_shoot(power=power):
                self.sfx.play('kick', 0.0, 0.45 + 0.5 * power)
                # الجمهور بيتنفس لما الكورة تتشاط ناحية المرمى، والصوت بيفضل
                # مرفوع مدة أطول في الملعب المفتوح اللي فيه صدى
                _st = STADIUMS[self.stadium_of_match() % len(STADIUMS)]
                self.crowd_boost = max(getattr(self, 'crowd_boost', 0.0),
                                       3.0 * (_st[3] if len(_st) > 3 else 1.0))
            return
        if k == 'pass':
            if not own:
                if m.press(1, power):
                    self.sfx.play('kick', 0.0, 0.5)
                return
            if combo == 'one_two':
                if m.do_one_two(power):
                    self.sfx.play('kick', 0.0, 0.6)
                return
            t = m.do_pass(power)
            if t == 'offside':
                self.say('تسلل.')
                self.sfx.play('offside', 0.0, 0.8)
            elif t:
                self.sfx.play('kick', 0.0, 0.35 + 0.45 * power)
            return
        if k == 'cross':
            if not own:
                if m.do_tackle(power):
                    self.sfx.play('kick', 0.0, 0.55)
                return
            if combo == 'acc_cross':
                if m.do_cross(power, accurate=True):
                    self.sfx.play('kick', 0.0, 0.8)
                return
            if m.do_cross(power):
                self.sfx.play('kick', 0.0, 0.6 + 0.3 * power)
            return
        if k == 'keeper':
            if not own and self.can_take_keeper():
                # الكورة في تلتك: دبليو بيمسّكك الحارس نفسه
                self.take_keeper()
                return
            if own:
                # كيو + دبليو = بينية عالية، مش خروج الحارس
                if combo == 'through':
                    if m.do_through(power):
                        self.sfx.play('kick', 0.0, 0.7)
                return
            if m.keeper_rush(power):
                self.sfx.play('kick', 0.0, 0.45)
            return

    def do_switch(self):
        """كيو لوحدها: بتغيّر اللاعب اللي بتتحكم فيه."""
        m = self.match
        if not m:
            return
        if getattr(m, 'user_keeper', False):
            self.release_keeper()
            return
        p = m.switch_player()
        if p is None:
            return
        self.tones.ping(max(-1.0, min(1.0, p.y * self.pan_sign() / 34.0)), 0.7)
        # الاسم بالكلام لو الكلام مش مقفول: انت دوست بنفسك، فده طلب
        if self.settings.get('verbosity', 1) > 0:
            self.say(p.name + '، رقم ' + ar_num(p.num) + '.')

    def key(self, k):
        if k == 'update':
            # F9 من أي شاشة: البحث عن تحديثات، عشان التحديث يبقى متاح
            # حتى لو القارئ مش شغال واللعبة مش بتتكلم
            if self.screen != 'update':
                self.open_update()
            return
        if k == 'stop':
            self.spk.stop()
            self.tones.stop_ball()
            return
        if k == 'info' and self.match and self.screen in ('match', 'pause'):
            self.say_stats()
            return
        if self.screen == 'pens':
            p = self.pen
            if k == 'escape' or (k in ('enter', 'space') and (not p or p['done'])):
                self.pen = None
                self.go('menu')
                return
            if p and not p['done']:
                if k in ('left', 'right', 'up', 'down'):
                    dx = -0.35 if k == 'left' else (0.35 if k == 'right' else 0.0)
                    dh = 0.25 if k == 'up' else (-0.25 if k == 'down' else 0.0)
                    self.pen_aim(dx=dx, dh=dh)
                    self.pen_hold = (-1 if k == 'left' else (1 if k == 'right' else 0),
                                     -1 if k == 'down' else (1 if k == 'up' else 0))
                    self.pen_hold_delay = 0.22
                elif k == 'info':
                    self.say(self.pen_items()[0])
                elif k in ('shoot', 'space', 'enter'):
                    self.pen_shoot()
            return
        if self.screen == 'prematch':
            if not self.match:
                self.go('menu')
                return
            if k in ('enter', 'escape', 'space'):
                self.screen = 'match'
                self.whistle('kickoff', 0.0, 0.9)
                self.say('الماتش بدأ.')
                if self.settings.get('commentary'):
                    self.cast.feed({'kind': 'kickoff'}, 0.0)
                if self.settings['commentary']:
                    self.say_comm('إحنا في الملعب، %s بيستقبل %s.' % (self.match.names[0], self.match.names[1]))
            return
        if self.screen == 'update':
            if k == 'escape':
                self.go('menu')
            elif k == 'space':
                self.say_update_progress()
            elif k in ('enter', 'up', 'down'):
                job = getattr(self, 'job', None)
                if job and job.state == 'ready' and getattr(job, 'incremental', False):
                    # التحديث الجزئي اتركّب على طول: مفيش سكربت، بس اقفل وافتح
                    self.say('التحديث اتركّب. اقفل اللعبة وافتحها تاني.')
                    self.running = False
                elif job and job.state == 'ready':
                    self.apply_update()
                elif job and job.state in ('latest', 'error'):
                    self.open_update()
                else:
                    self.say_update_progress()
            return
        if self.screen == 'end':
            if k in ('enter', 'escape'):
                self.match = None
                self.go('menu')
            return
        if self.screen == 'match':
            m = self.match
            if k == 'escape':
                self.open_pause()
                self.say('وقفت اللعب. النتيجة ' + ar_num(m.score[0]) + ' مقابل ' + ar_num(m.score[1]) +
                         '، الدقيقة ' + ar_num(int(m.clock / 60.0) + 1) + '.')
                return
            if k in ('up', 'down', 'left', 'right'):
                dx = 1 if k == 'right' else (-1 if k == 'left' else 0)
                dy = 1 if k == 'down' else (-1 if k == 'up' else 0)
                self.held = (dx, dy)
            elif k in ('space', 'pass'):
                m.do_pass()
                self.sfx.play('kick', 0.0, 0.7)
            elif k == 'keeper':
                if getattr(m, 'user_keeper', False):
                    return
                if m.keeper_rush(0.5):
                    self.sfx.play('kick', 0.0, 0.45)
            elif k == 'shoot':
                if m.do_shoot():
                    self.sfx.play('kick', 0.0, 0.85)
            elif k == 'dribble':
                if m.do_dribble():
                    self.sfx.play('kick', 0.0, 0.5)
                    self.say('مراوغة.')
            elif k == 'cross':
                if m.do_cross(0.5):
                    self.sfx.play('kick', 0.0, 0.75)
            elif k == 'switch':
                self.do_switch()
            elif k == 'shoot_high':
                if m.do_shoot(high=True):
                    self.sfx.play('kick', 0.0, 1.0)
            elif k == 'tackle':
                if m.do_tackle(0.5):
                    self.sfx.play('kick', 0.0, 0.6)
            elif k == 'help':
                self.say_help()
            elif k == 'verbosity':
                self.cycle_verbosity()
            elif k == 'ballpos':
                self.say_ballpos()
            elif k == 'sub':
                self.quick_sub()
            elif k == 'pos':
                self.say_position()
            elif k == 'where_all':
                self.say_where_all()
            elif k == 'narrate':
                self.say_narrate()
            elif k == 'readkeys':
                self.read_keys()
            elif k == 'replay':
                self.replay_last()
            return
        if k in ('up', 'down'):
            self.move(-1 if k == 'up' else 1)
        elif k in ('left', 'right'):
            self.change(-1 if k == 'left' else 1)
        elif k in ('enter', 'space'):
            self.activate()
        elif k == 'escape':
            if self.screen in ('league',):
                self.go('menu')
            elif self.screen in ('team',):
                self.go('league')
            elif self.screen in ('opp',):
                self.go('team')
            elif self.screen == 'setpiece':
                # إسكيب: الملعب ياخدها لوحده، عشان الماتش ما يعلقش أبداً
                sp = getattr(self, 'sp', None)
                if sp and sp.get('phase') == 'aim':
                    self.sp_shoot(0.6)
            elif self.screen == 'swap':
                self.swap_stage = 0
                self.swap_pick = None
                self.screen = 'lineup'
                self.idx = 0
                self.announce_row()
            elif self.screen == 'lineup':
                self.go('opp')
            elif self.screen == 'sfx_pick':
                self.screen = 'sfx'
                self.idx = 0
                self.announce_row()
            elif self.screen == 'help_topic':
                self.go('help')
            elif self.screen in ('build', 'saved_forms'):
                self.go('lineup')
            elif self.screen in ('training', 'energy', 'search', 'custom'):
                self.go('menu')
            elif self.screen in ('help', 'changelog'):
                self.go('settings' if self.screen == 'changelog' else 'menu')
            elif self.screen == 'first_run':
                self.settings['first_run'] = True
                self.save_settings()
                self.go('menu')
            elif self.screen == 'keys':
                self.go('settings')
            elif self.screen == 'sfx':
                self.go('settings')
            elif self.screen in ('settings', 'career', 'report', 'help', 'update', 'archive', 'ach'):
                self.go('menu')
            elif self.screen in ('season', 'cup', 'table', 'fixtures'):
                self.go('menu')
            elif self.screen == 'pause':
                self.screen = 'match'
                self.say('كمّلنا.')
            elif self.screen == 'subs':
                if self.sub_stage == 1:
                    self.sub_stage = 0
                    self.idx = 0
                    self.announce_row()
                else:
                    self.screen = 'pause'
                    self.idx = 1
                    self.announce_row()


KEYMAP = {
    pygame.K_UP: 'up', pygame.K_DOWN: 'down', pygame.K_LEFT: 'left', pygame.K_RIGHT: 'right',
    pygame.K_RETURN: 'enter', pygame.K_KP_ENTER: 'enter', pygame.K_SPACE: 'space',
    pygame.K_ESCAPE: 'escape',
    pygame.K_q: 'stop', pygame.K_i: 'info', pygame.K_F9: 'update',
}



# ---------- المساعدة: كل ميزة في اللعبة مشروحة هنا ----------
HELP_TOPICS = [
    ('البداية السريعة', [
        'من القايمة الرئيسية اختار ماتش ودية، وبعدين اختار فريقك والخصم.',
        'بعد الخصم بتوصل لشاشة التشكيل: التشكيل والخطة، وتقدر تحفظهم بزرار واحد.',
        'إنتر في «لعب» يبدأ الماتش. إسكيب في أي شاشة بيرجعك خطوة لورا.',
        'اللعبة ساكتة أثناء اللعب من غير ما تطلب، عشان تسمع الملعب.',
    ]),
    ('الحركة والكورة', [
        'الأسهم بتحرك لاعبك في أربع اتجاهات، والكورة بتتلزق في رجلك.',
        'الأزرار الافتراضية: إكس تمرير، دي عرضية، إيه تسديدة، إي جري أسرع، وكيو بتغيّر اللاعب. وكلها بتتشحن بالضغط. التفاصيل في «التحكم زي بي إي إس».',
        'نغمة الكورة بتعلى لما تقرب وبتتغير مع مكانها يمين وشمال.',
        'نداء الضغط: نغمة خفيفة بتعلى كل ما مدافع الخصم يقرب منك، ومكانها بيقولك هو فين. تتقفل من الإعدادات.',
        'يد التحكم: زر ١ تمرير، ٢ تسديدة، ٣ عرضية، ٤ جري، ٥ الحارس يطلع، والزر اللي بعده تغيير اللاعب.',
        'زرار «مكان الكورة» بيقول مكانها ومين شايلها من غير أي كلام زيادة.',
        'زرار «مكاني أنا» بيقول انت فين وبعدك عن مرمى الخصم.',
        'زرار «كل اللاعيبة فين» بيقول أقرب اتنين من فريقك وأقرب اتنين من الخصم بمسافاتهم واتجاههم، من غير ما يوقف اللعب.',
        'زرار «وصف الملعب كله» بيوصفلك الملعب زي واحد شايفه: الكورة في أنهي تلث وفي أنهي ناحية، مين شايلها، بينها وبين المرمى كام متر، قدامها كام مدافع، فريقك طالع بكام لاعب، وحارسهم واقف فين، وفاضل كام دقيقة.',
        'زرار «ساعدني» بيقول مكانك ومكان الكورة وإيه اللي المفروض تعمله دلوقتي.',
        'اللاعب بقى له وزن وزخم: بياخد وقت لحد ما يجري بأقصى سرعة (نص ثانية تقريباً)، واللفة الحادة بتكلفه نص سرعته.',
        'اللاعب التقيل بيتسارع أبطأ من السريع، ولمن تسيب الأسهم بيقف في أقل من نص ثانية.',
        'الكورة بتطير وبتنط وبتدحرج: التمريرة المشدودة بتدحرج على النجيلة، والمرفوعة بتطير وبتنط مرتين وتقف أبعد.',
        'لمسة الكورة الأولى ممكن تيجي نضيفة أو تقيلة، واللمسة التقيلة صوتها دوسة مش نظيفة.',
        'لما الكورة تبعد عنك بمسافة كبيرة اللعبة بتنبهك بنغمة قصيرة وجملة قصيرة.',
    ]),
    ('التحكم زي بي إي إس', [
        'كل زرار في اللعب فيه قوة: كل ما تمسكه أطول، الحركة تطلع أقوى. الضغطة السريعة خفيفة، والضغطة الطويلة قوية.',
        'وانت شايل الكورة: إكس تمرير، دي عرضية، إيه تسديدة والقوة من طول الضغط، إي جري أسرع.',
        'كيو + إيه: رفعة من فوق الحارس.',
        'كيو + دبليو: بينية عالية في المساحة قدام الزميل.',
        'كيو + دي: عرضية أدق على زميل بعينه.',
        'كيو + إكس: واحد-اتنين، الكورة بترجع لك في المساحة اللي جريت فيها.',
        'من غير كورة: إكس ضغط بلاعب واحد، إيه ضغط بلاعبين، دي عرقلة، إي جري أسرع، ودبليو الحارس بيطلع من مرماه.',
        'يعني إكس وإيه ودي بيعملوا حاجة وانت شايل الكورة، وحاجة تانية وانت مش شايلها.',
        'كيو لوحدها: تغيّر اللاعب اللي بتتحكم فيه لأقرب واحد للكورة.',
        'وانت بتشحن التسديدة بتسمع تكة بتعلى مع القوة، فلما تبقى عالية يبقى الضربة قوية.',
        'إس مراوغة زي ما هي، وكل الأزرار دي تتغير من «الأزرار» في الإعدادات.',
    ]),
    ('التشكيل والخطة', [
        'قبل الماتش، بعد ما تختار فريقك، بتوصل لشاشة التشكيل.',
        'التشكيل: شمال ويمين بتلف على التشكيلات الجاهزة: أربعة أربعة اتنين، أربعة تلاتة تلاتة، تلاتة خمسة اتنين، خمسة تلاتة اتنين.',
        'ابني تشكيلتي: بتحدد عدد المدافعين وخط الوسط والمهاجمين بنفسك، والمجموع بيفضل عشرة لاعبين مع الحارس.',
        'ألوان الفريقين: من التشكيلة، بيقولك لون فريقك ولون الخصم. الألوان المؤكدة بس هي اللي بتتقال، والمصدر صفحة النادي نفسها؛ وأي فريق مش متأكد منه بيقولك إن ألوانه مش مؤكدة بدل ما يخترعها.',
        'مسيرتك: في «إحصائياتك» بتلاقي تاريخ كل موسم خلصته — المركز والنقاط وعدد الماتشات — بيتسجل مرة واحدة ويفضل معاك.',
        'الوقت الإضافي: في الكأس وخروج المغلوب في كأس الأبطال، لو خلص الماتش متعادل بتتسأل: وقت إضافي شوطين ربع ساعة بنفس النتيجة والطاقة زي ما هي، أو ركلات ترجيح على طول. ولو الوقت الإضافي خلص متعادل بتروح للترجيح من غير ما يتسأل تاني.',
        'أرض الملعب: من الإعدادات بتختار ناشفة أو مبلولة أو مطر. الأرض المبلولة الكورة بتزحلق عليها أطول (بعد ثانية واحدة من نفس الضربة الكورة بتعدي 18.59 متر ناشفة، 18.97 مبلولة، 19.35 في المطر)، وده بيفرق في التمرير والتسديد الحقيقي في الماتش.',
        'امسك الحارس بنفسك: لما الكورة تيجي في تلتك والخصم معاه الكورة، دبليو بيمسّكك الحارس. الأسهم بتحركه على خط المرمى، ومكانك هو اللي بيحدد التصدي، وسويتش بيرجعك لاعب من الملعب. لو الكورة بعدت عن مرماك بترجع تلقائي.',
        'الكورة الحرة بتاعتك: خطأ من الخصم قريب من مرماه بيفتح كورة حرة بتاخدها بنفسك، والحيطة واقفة قصادك. نفس التحكم: اتجاه وارتفاع وقوة، والجون منها أصعب من الركنية زي الكورة الحقيقية.',
        'الركنية بتاعتك: لما يبقى ليك كورنر، الملعب بيستنى وانت اللي بتضربها. شمال ويمين بيحددوا اتجاه الكورة، وفوق وتحت بيرفعوها أو يوطّوها، ومسافة بتشحن القوة وبتضرب لما تسيبها. الضربة المظبوطة بتجيب جون بنسبة حقيقية، والملعب بياخدها لوحده لو سبتها 12 ثانية.',
        'حط لاعب مكان لاعب: من التشكيلة، بتختار لاعب بالاسم، وبعدين تختار مين ياخد مكانه، والاتنين بيتبادلوا المراكز. الترتيب بيمشي معاك للماتش وبيتحفظ.',
        'احفظ التشكيلة دي واستخدمها: بتتحفظ باسمها، وترجع لها من «التشكيلات المحفوظة» في أي وقت.',
        'الخطة: دفاعي أو متوازن أو هجومي، وبتزحزح الفريق كله لورا أو لقدام في الملعب.',
        '«احفظ التشكيلة» و«رجّع التشكيلة المحفوظة» بيحفظوا التشكيل والخطة مع بعض بزرار واحد.',
        'مفيش زرار للخطة أثناء اللعب: الخطة بتتظبط قبل الماتش من هنا.',
    ]),
    ('كل الأزرار والاختصارات', []),
    ('الكلام والتعليق', [
        'المعلق بيوصف الماتش زي معلق راديو: مين معاه الكورة، ولمين بيمرر، وفي أي منطقة، والعرضية والتسديدة والتصدي والتدخل.',
        'قرب مرمى الخصم بيقول «ارفع» و«شوت»، ولما الخصم يقرب من مرماك بيحذّرك باسمه.',
        'الجون بس هو الاحتفال الكبير، وبيقول اسم اللي سجل.',
        '«كثافة التعليق» في الإعدادات: هادي حوالي ٨ جمل في الدقيقة للأحداث المهمة بس، '
        'عادي حوالي ١٢، وغزير حوالي ٢١ وبيوصف كل حاجة على الملعب. الأرقام دي مقاسة على ماتش كامل.',
        'القوايم والشاشات بتتكلم لوحدها بصوت قارئ الشاشة.',
        'التعليق أثناء الماتش بيتكلم كل شوية عن مكان اللعب، وبيقول الجون ونص الماتش.',
        '«المعلق يتكلم بصوت مين» في الإعدادات: صوت المعلق لوحده، أو قارئ الشاشة، أو تلقائي.',
        '«اختبار صوت المعلق» بيتكلم بصوت المعلق ويقولك نجح ولا لأ.',
        '«طريقة المعلق»: هادي أو متحمس.',
        '«مقدار الكلام» بثلاث درجات: ساكت، عادي، مفصّل، وبيتغير بزرار أثناء الماتش.',
        'زرار «إيقاف الكلام» بيسكت أي كلام شغال في أي لحظة.',
        '«سرعة الكلام» و«طول الجملة» بيتحكموا في قارئ اللعب.',
    ]),
    ('التدريب واختبار التمرير', [
        '«تدريب» في القايمة: بتختار عدد المدافعين اللي قصادك، ومن غير مدافعين خالص كمان.',
        'في التدريب مفيش وقت ولا خصم بيهجم، بتتمرن على الحركة والتمرير براحتك.',
        '«اختبار التمرير» عشر تمريرات، وفي الآخر بيقولك كام واحدة وصلت والدقة كام في المية.',
    ]),
    ('تشكيلات الفرق', [
        'تشكيلات الفرق كلها بأسماء لاعيبة حقيقية من جداول التشكيلات المنشورة، ومكتوب عند كل فريق مصدره.',
        'الأسماء والأرقام زي ما هي منشورة، والتقييمات متفصلة من تقييم الفريق مش أرقام رسمية.',
        'مانشستر يونايتد وباريس سان جيرمان لسه تشكيلتهم مش متأكدة، واللعبة بتقول كده صريح.',
        'ملف data/squads-sources.json فيه مصدر كل فريق لو حبيت تتأكد بنفسك.',
    ]),
    ('طاقة اللاعيبة وتقييماتهم', [
        'كل لاعب عنده تقييم عام، ومفصّل منه ست مهارات: سرعة، تسديد، تمرير، قطع، تحمل، وحارس.',
        'المهارات مفصّلة من التقييم العام ومركز اللاعب، مش أرقام من عندنا.',
        'أثناء الماتش كل لاعب عنده طاقة بتنزل بالجري وبتزيد شوية لو واقف.',
        'الطاقة بتأثر على سرعته ودقة تسديده وقطعه، زي ألعاب الكورة.',
        '«طاقتي» في قايمة الإيقاف بتقول طاقتك والأقل طاقة في فريقك.',
        '«طاقتي وإحصائيات لاعيبتي» في القايمة بتسرد كل لاعب بأهدافه وتمريراته وطاقته.',
        'الإصابات بتحصل من التدخلات وبتقلل سرعة اللاعب لحد ما ترتاح.',
        '«كابتن الفريق» في الإعدادات، والكابتن بياخد تحمّل زيادة بسيطة.',
    ]),
    ('الملعب وجو الماتش', [
        '«الملعب» تلات اختيارات، وكل واحد بيغيّر صوت الجمهور والصدى حواليك.',
        '«وقت الماتش» ليل أو نهار: بالليل الجمهور أهدى والصدى أطول.',
        '«صوت الجمهور» بيتحكم في علو أرضية الملعب كلها.',
        'الجمهور بيتحرك مع الماتش: بيعلى مع الخطر والتسديدة والركنية، وبيوتر في آخر عشر دقايق لو النتيجة قريبة،',
        'وبيهدى لو خسران بتنين أو أكتر، وبيسخن لو كسبان بتنين. الطرد بيولّع أرضية الملعب ست ثواني.',
    ]),
    ('صوت الأرض والحركة', [
        'لما تتحرك بتسمع خطوات على الأرض، وإنت اللي بتختار صوتها من «أصوات اللعب».',
        'الخطوة بتميل يمين وشمال مع اتجاه حركتك، ولما ترجع لورا بتسمع نقرة واطية معاها.',
        'لما تجري الخطوات بتسرع، ولما طاقتك تقل بتبطأ.',
        'فيه أربع نسخ للخطوة، وتقدر تحط تسجيلات خطواتك في sounds\\custom وتختارها.',
    ]),
    ('أمام وخلف وجهار الصوت', [
        '«أمام وخلف»: أي حاجة وراك بتسمع معاها نقرة واطية، عشان تعرف إنها وراك مش قدامك.',
        'ده غير الاستريو: الاستريو بيقول يمين وشمال، والنقرة بتقول ورا.',
        '«جهاز الصوت» في الإعدادات بيسرد أجهزة الصوت اللي على الجهاز، والاختيار بيتطبق مع إعادة التشغيل.',
        '«سرعة المعلق» بتظبط سرعة صوت المعلق لوحده، من غير ما تغيّر سرعة قارئ الشاشة.',
    ]),
    ('الأصوات', [
        '«أصوات اللعب» فيه نوع لكل صوت: ضربة الكورة، صافرة الحكم، الهورنين، نغمة النهاية،',
        'زئير الجمهور وتنهيدته واستهجانه، تنبيه لاعيبتك وتنبيه الخصم، وصوت حركة الكورة.',
        'لكل نوع مرشحين تختار منهم واحد، وإنتر بيسمعك المرشح قبل ما تختاره.',
        'اللي تختاره هو اللي يتشغل على النوع كله من غير تبديل تلقائي.',
        'لكل نوع مستوى صوت لوحده من نفس الشاشة بالشمال واليمين.',
        '«عرض الاستريو» بيوسّع أو يضيّق الصوت حوالين راسك.',
        '«اختبار الاستريو» بيشغّل صوت شمال وبعدين يمين عشان تتأكد إن الاتجاهين واصلين.',
        '«جهاز ضعيف» بيشيل الأصوات الثانوية وأرضية الجمهور لو الجهاز بيهنج.',
    ]),
    ('الإعدادات', [
        'المستوى، طول الماتش، سرعة اللعب، صوت الجمهور، صوت لاعيبتك وصوت الخصم.',
        'عدد ركلات الترجيح: تلاتة أو خمسة أو سبعة.',
        'صرامة الحكم، والتسلل شغال أو مقفول، ومستوى حارس الخصم لوحده.',
        'نغمة الرادار: نغمة بتلف حواليك وتقول أقرب خصم فين.',
        'الصعوبة بتتغير لوحدها: لو كسبت تلاتة ورا بعض بترفع المستوى، ولو خسرت بتنزّل.',
        '«تصدير الإعدادات» بيكتب ملف تقدر تنقله لجهاز تاني، و«استيراد» بيرجّعه.',
        '«آخر التحديثات» بيسرد اللي اتغير في كل نسخة جوه اللعبة.',
        '«بلّغ عن مشكلة» بيكتب ملف فيه النسخة والإعدادات وحالة الصوت وآخر السجلات.',
    ]),
    ('الأزرار', [
        '«الأزرار» في الإعدادات بتخليك تغيّر كل زرار: إنتر على البند وبعدين دوس الزرار الجديد.',
        'كل زرار ينفع يتغيّر، حتى أزرار الحركة الأربعة: تنقل الحركة على دبليو وإس وإيه ودي مثلاً.',
        'لو الزرار الجديد كان مربوط بحاجة تانية، التانية بتاخد الزرار القديم بتاعك، وبيقولك.',
        'أي زرار في الكيبورد ينفع: الحروف والأرقام وأزرار إف والكيباد.',
        'إنتر للاختيار وإسكيب للرجوع ثابتين في القوايم مهما غيّرت، عشان ماتقفلش على نفسك.',
        'زرار «رجوع» في آخر الشاشة بيرجعك للإعدادات من غير ما تغيّر حاجة.',
        'زرار «قول الاختصارات» بيقرا كل الأزرار زي ما هي مضبوطة دلوقتي.',
        'زرار «إعادة آخر هجمة» بيقرا آخر الأحداث اللي حصلت في الملعب.',
        'زرار «تغيير الخطة» و«تبديل سريع» بيشتغلوا في نص الماتش من غير قوايم.',
    ]),
    ('المسابقات', [
        'الدوري: جدول كامل، كل جولة بتلعبها، وباقي نتايج الجولة بتتحسب.',
        'الكأس: خروج المغلوب، ولو خرجت خلصت.',
        'كأس الأبطال: آخر زرار في القايمة الرئيسية. ١٦ فريق في أربع مجموعات، وبتلعب ٣ ماتشات في مجموعتك.',
        'تدريب ركلات الترجيح: الحارس بيقول ناحيته، وانت بتختار الاتجاه والارتفاع.',
        '«معلومات الخصم» قبل الماتش بتقول آخر نتايج الخصم في الدوري.',
        'بعد كل جولة اللعبة بتعلن نتايج ماتشات تانية من نفس الجولة.',
        'كل ماتش بيتقسم نصين، وفي نص الوقت بتقف وتفتح قايمة، والفرقتين بيبدلوا المرامي.',
    ]),
    ('كأس الأبطال', [
        'آخر زرار في القايمة الرئيسية. ١٦ فريق: فريقك وأقوى الفرق الأوروبية اللي في اللعبة.',
        'أربع مجموعات من أربع فرق، وكل فريق بيلعب ٣ ماتشات جوه مجموعته، ومفيش ماتشات ذهاب وعودة.',
        'أول اتنين من كل مجموعة بيعدّوا لربع النهائي، وبعدين نص نهائي ونهائي، كل دور ماتش واحدة.',
        '«ترتيب مجموعتي» بيقرا المجموعة كلها بالنقط وعدد الماتشات والأهداف، و«نتايجي» بيسرد ماتشاتك.',
        'لو الماتش خلص بتعادل في أي دور خروج، بيتحسم بركلات ترجيح والنتيجة بتتقال لك: ٥ ركلات لكل فريق وبعدين ركلة بركلة.',
        'الماتش نصين، وفي نص الوقت اللعب بيقف وتفتح قايمة: ابدأ الشوط التاني، تبديل، تغيير التشكيل، الإعدادات.',
        'في نص الوقت الفرقتين بيبدلوا المرامي: المرمى اللي كان على يمينك بيبقى على شمالك، وكل الاتجاهات بتتعكس معاه.',
        'المسابقة بتتحفظ لوحدها مع الموسم والكأس، فلو قفلت اللعبة وفتحتها تاني هتلاقيها زي ما هي.',
        'لو خرجت، الزرار بيقول «خرجت من كأس الأبطال»، وتقدر تبدأ واحدة جديدة من «كأس أبطال جديد».',
    ]),
    ('الإحصائيات والسجل', [
        '«إحصائياتك» فيه عدد الماتشات والفوز والتعادل والخسارة والأهداف والشبكة النظيفة.',
        '«سجل الماتشات» فيه آخر الماتشات بالنتيجة والتاريخ.',
        'بعد كل ماتش في تحليل بيقول اللي عملته واللي محتاج تتحسن فيه بالأرقام.',
        '«الإنجازات» فيها أوسمة بتتفتح لما تعمل حاجة صعبة، وبتفضل محفوظة.',
    ]),
    ('التحديثات', [
        '«البحث عن تحديثات» بينزّل بس الملفات اللي اتغيرت، وبيتأكد من كل ملف قبل ما يركّبه.',
        'سبيس في شاشة التحديث بيقول النسبة، وإنتر بيركّب التحديث لما يخلص.',
        'إعداداتك وتقدمك في الدوري والكأس مابيتلمسوش أثناء التحديث.',
        'لو حصل خطأ في التنزيل اللعبة بتفضل زي ما هي وشغالة.',
    ]),
    ('فريقك المخصص', [
        '«فريقي المخصص» في القايمة: تختار فريق أساسي من الدوري الحالي، وتكتب اسم فريقك بنفسك.',
        'بعد كده فريقك بيظهر في آخر قايمة فرق الدوري بنفس التشكيلة واسمك اللي كتبته.',
        '«امسح الفريق المخصص» بيرجّع القايمة زي ما كانت.',
        'الاسم بيتكتب حرف حرف، والمسح بالباك سبيس، وإنتر يثبت.',
    ]),
    ('إعدادات كل مسابقة', [
        'كل مسابقة بتفتكر تشكيلتها وخطتها وطول ماتشها لوحدها.',
        'اختار الدوري، وبعدين التشكيلة والخطة زي ما تحب: بيتحفظوا على المسابقة دي.',
        '«إعدادات المسابقة الحالية» في الإعدادات بتقولك المحفوظ إيه، وإنتر بيحفظ اللي انت فيه دلوقتي.',
    ]),
    ('الحفظ والرجوع', [
        '«احفظ الماتش» في قايمة الإيقاف بيحفظ الماتش زي ما هو: الدقيقة والنتيجة والطاقة.',
        'بعد ما تقفل اللعبة وتفتحها، «كمّل الماتش» في القايمة بيرجعك لنفس اللحظة.',
        'الماتش المحفوظ بيتشال لوحده لما الماتش يخلص.',
    ]),
    ('إعدادات الماتش', [
        '«تنبيه النتيجة» بيقولك النتيجة لما تتغير حتى لو التعليق مقفول.',
        '«مساعدة التمرير» بتخلي التمريرة تروح لزميل في وضع أحسن مش الأقرب بس.',
        '«يد التحكم» بتخلي الدراع يحرك، وأول تلات أزرار تمرير وتسديد وقطع.',
        '«أصوات اللعب» بتقرا كمان أي ملف WAV تحطه في فولدر sounds\\custom جوه اللعبة.',
    ]),
    ('نسخة محمولة', [
        'اللعبة بتشتغل من الفولدر زي ما هو: انسخ فولدر KoraBilSawt على فلاشة وشغّلها من أي جهاز ويندوز.',
        'إعداداتك وتقدمك في الدوري والكأس بيتحفظوا جوه نفس الفولدر، فبيتنقلوا معاك.',
        'لو الفولدر في مكان ممنوع الكتابة فيه، شغّلها من مكان تاني عشان الحفظ يشتغل.',
    ]),
    ('لو حصلت مشكلة', [
        '«بلّغ عن مشكلة» بيكتب ملف في فولدر اللعبة اسمه بيبدأ بـ«مشكلة-».',
        'الملف فيه النسخة والإعدادات وحالة كل مسار صوت وآخر سطور السجلات.',
        'لو اللعبة قفلت فجأة، ملف crash-log.txt في نفس الفولدر بيقول حصل إيه.',
    ]),
]

# الأزرار اللي اللاعب يقدر يغيّرها. الأسهم ثابتة للحركة دايماً.
DEFAULT_KEYS = [
    ('up', 'K_UP'), ('down', 'K_DOWN'), ('left', 'K_LEFT'), ('right', 'K_RIGHT'),
    ('pass', 'K_x'), ('cross', 'K_d'), ('shoot', 'K_a'), ('sprint', 'K_e'),
    ('dribble', 'K_s'), ('keeper', 'K_w'),
    ('switch', 'K_q'),
    ('stop', 'K_m'), ('info', 'K_i'), ('help', 'K_h'),
    ('verbosity', 'K_v'), ('ballpos', 'K_b'),
    ('sub', 'K_u'), ('update', 'K_F9'), ('pos', 'K_n'), ('readkeys', 'K_k'), ('replay', 'K_r'),
    ('where_all', 'K_t'), ('narrate', 'K_g'),
]
KEY_LABELS = {
    'up': 'حركة لقدام', 'down': 'حركة لورا', 'left': 'حركة شمال', 'right': 'حركة يمين',
    'pass': 'تمرير', 'cross': 'عرضية', 'shoot': 'تسديدة', 'sprint': 'جري أسرع',
    'dribble': 'مراوغة', 'loft': 'رفعة',
    'keeper': 'خروج الحارس', 'shoot_high': 'تسديدة عالية', 'tackle': 'عرقلة',
    'switch': 'تغيير اللاعب', 'press': 'ضغط',
    'stop': 'إيقاف الكلام', 'info': 'الإحصائيات', 'help': 'ساعدني',
    'verbosity': 'مقدار الكلام', 'ballpos': 'مكان الكورة',
    'plan': 'تغيير الخطة', 'sub': 'تبديل سريع', 'update': 'البحث عن تحديثات',
    'pos': 'مكاني أنا', 'readkeys': 'قول الاختصارات', 'replay': 'إعادة آخر هجمة',
    'where_all': 'كل اللاعيبة فين', 'narrate': 'وصف الملعب كله',
}
# إسكيب وإنتر بيفضلوا شغالين في القوايم مهما اللاعب غيّر، عشان مايقفلش على نفسه
FIXED_KEYS = [('K_ESCAPE', 'escape'), ('K_RETURN', 'enter'), ('K_KP_ENTER', 'enter')]
FIXED_CODES = set()
for _n, _a in FIXED_KEYS:
    _c = getattr(pygame, _n, None)
    if _c is not None:
        FIXED_CODES.add(_c)


def key_name(code):
    try:
        return pygame.key.name(code)
    except Exception:
        return str(code)


def selftest():
    """تشغيل من غير شاشة ولا صوت حقيقي: بنمشي على القوايم وبنقيس الاستريو."""
    os.environ['SDL_VIDEODRIVER'] = 'dummy'
    os.environ['SDL_AUDIODRIVER'] = 'dummy'
    pygame.mixer.pre_init(SR, -16, CHANNELS, 512)
    pygame.init()
    pygame.mixer.init(SR, -16, CHANNELS, 512)
    _widen_mixer()
    # الفحص بيكتب JSON على المخرج، فلوجّات التحديث بتتسكّت هنا بس
    try:
        up.log = lambda msg: None
    except Exception:
        pass
    filelog('unblocked: %s' % (', '.join(unblock_files()) or 'nothing'))
    g = Game()
    up.write_lock(BASE)
    g.sfx.load()
    out = {}
    out['mixer'] = pygame.mixer.get_init()
    out['sounds'] = len(g.sfx.sounds)
    g.announce_row()
    out['menu'] = g.menu_items()
    # السجل والإنجازات
    # فحص كل الشاشات: أي شاشة بتفشل في بناء قايمتها بتظهر هنا قبل النشر
    screens = ['menu', 'league', 'team', 'opp', 'settings', 'sfx', 'keys', 'first_run',
               'lineup', 'build', 'saved_forms', 'pause', 'subs', 'season', 'cup', 'champ', 'table', 'fixtures', 'career',
               'archive', 'ach', 'report', 'help', 'help_topic', 'changelog', 'training',
               'energy', 'update', 'pens', 'end', 'prematch', 'match']
    broken = {}
    keep_screen, keep_idx = g.screen, g.idx
    for scr in screens:
        g.screen = scr
        g.idx = 0
        try:
            g.items()
        except Exception as exc:
            broken[scr] = repr(exc)
    g.screen, g.idx = keep_screen, keep_idx
    out['screens_broken'] = broken
    out['screens_checked'] = len(screens)
    out['archive_rows'] = g.__class__.open_archive and True
    g.open_archive(); out['archive_screen'] = (g.screen, len(g.items()))
    g.open_ach(); out['ach_screen'] = (g.screen, len(g.items()))
    g.open_help(); out['help_topics'] = len(HELP_TOPICS); out['help_rows'] = len(g.items())
    kids = [i for i, (t, _) in enumerate(HELP_TOPICS) if t == Game.KEYS_TOPIC]
    out['keys_topic_present'] = bool(kids)
    if kids:
        kl = g.all_keys_lines()
        out['keys_topic_lines'] = len(kl)
        out['keys_topic_has_pass'] = any('تمرير' in x for x in kl)
        out['keys_topic_has_keeper'] = any('خروج الحارس' in x for x in kl)
    g.settings['my_form'] = {'name': 'تشكيلتي ٤-٤-٢', 'counts': [4, 4, 2],
                             'pos': g.make_positions(4, 4, 2)}
    g.screen = 'build'; g.idx = 0
    g.change_build('def', -1)
    out['build_counts_after'] = g.build_counts()
    out['build_sum_10'] = sum(g.build_counts()) == 10
    g.screen = 'lineup'; g.idx = 0
    g.change(1)
    out['lineup_form_cycles'] = g.form_label()
    g.form = dict(g.settings['my_form'])
    g.save_my_form()
    out['saved_forms'] = [f.get('name') for f in (g.settings.get('saved_forms') or [])]
    out['saved_form_has_pos'] = bool((g.settings.get('saved_forms') or [{}])[0].get('pos'))
    g.screen = 'saved_forms'; g.idx = 0
    g.activate()
    out['form_after_load'] = g.form_label()
    g.start_match()
    out['custom_form_in_match'] = bool(isinstance(g.match.form[0], (dict, list)))
    out['custom_def_y'] = sorted(round(p.y, 1) for p in g.match.players[0][1:5])
    g.match = None; g.go('menu')
    g.idx = 0; g.open_help_topic(); out['help_topic_rows'] = len(g.items()); out['help_topic_said'] = g.spk.last
    g.key('escape'); out['help_topic_back'] = g.screen
    g.open_changelog(); out['changelog_rows'] = len(g.changelog_rows()); out['changelog_last'] = g.changelog_rows()[0]
    g.idx = 0; g.speak_changelog_entry(); out['changelog_said'] = g.spk.last
    g.key('escape'); out['changelog_back'] = g.screen
    out['help_lines_total'] = sum(len(l) for _, l in HELP_TOPICS)
    # التدريب واختبار التمرير والطاقة وحفظ الماتش
    g.open_training(); out['training_rows'] = g.items()
    g.idx = 0; g.start_training(2); out['training_players'] = [len(x) for x in g.match.players]
    out['training_flag'] = g.match.training
    out['training_captain'] = g.match.captain
    out['training_assist'] = g.match.assist
    g.held = (1, 0)
    for _ in range(240):
        g.update(1 / 60.0)
    out['training_clock_runs'] = round(g.match.clock, 1)
    out['energy_rows'] = len(g.match.energy_report(0))
    out['energy_lowest'] = g.match.energy_report(0)[0]['energy']
    out['energy_attrs'] = g.match.players[0][9].attr
    g.say_energy(); out['say_energy'] = g.spk.last
    live = g.live_path()
    if os.path.exists(live):
        os.remove(live)
    g.save_live(); out['live_written'] = os.path.exists(live)
    clock_before = round(g.match.clock, 1)
    g.match = None
    g.resume_live()
    out['live_resumed_screen'] = g.screen
    out['live_clock_match'] = abs(round(g.match.clock, 1) - clock_before) < 1.5
    out['live_energy_kept'] = g.match.energy_report(0)[0]['energy']
    g.clear_live(); out['live_cleared'] = not os.path.exists(live)
    g.screen = 'menu'; g.match = None
    out['stadiums'] = [x[0] for x in STADIUMS]
    out['captain_label'] = g.captain_label()
    out['pad_present'] = bool(g.pad)
    out['menu_rows'] = len(g.menu_items())
    g.open_update()
    out['update_rows'] = g.update_items()[:2]
    try:
        # التحديث بيستنى الفهرسة لو متأخرة، فبنستنى الوظيفة تخلص (بحد أقصى ٣٠ ثانية)
        job = getattr(g, 'job', None)
        if job:
            for _ in range(60):
                job.join(timeout=0.5)
                if getattr(job, 'state', None) not in ('checking', 'downloading', 'verifying', 'staging'):
                    break
        out['update_state'] = getattr(g.job, 'state', None)
        out['update_incremental'] = getattr(g.job, 'incremental', None)
    except Exception as exc:
        out['update_state'] = 'ERR %r' % (exc,)
    g.screen = 'menu'
    out['default_keys'] = {a: key_name(g.code_for(a)) for a, _ in DEFAULT_KEYS[:6]}
    g.start_match(); g.screen = 'match'
    out['dribble_ok'] = bool(g.match.do_dribble())
    # الضغط المستمر: نفس التسديدة بقوة مختلفة = سرعة كورة مختلفة
    import math as _m
    def _shot_speed(pw):
        m2 = g.match
        for _ in range(200):
            m2.step(1 / 60.0)
        m2.phase = 'play'
        m2.ball['owner'] = m2.players[0][9]
        m2.players[0][9].x, m2.players[0][9].y = 20.0, 0.0
        m2.ball['x'], m2.ball['y'] = 20.0, 0.0
        m2.act_cool['shoot'] = 0.0
        m2.do_shoot(power=pw)
        return round(_m.hypot(m2.ball['vx'], m2.ball['vy']), 2)
    soft = _shot_speed(0.1)
    hard = _shot_speed(1.0)
    out['shoot_soft_speed'] = soft
    out['shoot_hard_speed'] = hard
    out['pressure_changes_shot'] = bool(soft and hard and hard > soft + 5.0)
    # كل حركة جديدة لازم تغيّر حاجة في المحاكاة
    m3 = g.match
    for _ in range(200):
        m3.step(1 / 60.0)
    m3.phase = 'play'
    m3.ball['owner'] = m3.players[0][7]
    m3.ball['x'], m3.ball['y'] = m3.players[0][7].x, m3.players[0][7].y
    m3.act_cool['cross'] = 0.0
    out['cross_ok'] = bool(m3.do_cross(0.6))
    m3.act_cool['shoot'] = 0.0
    m3.ball['owner'] = m3.players[0][7]
    out['chip_ok'] = bool(m3.do_chip(0.5))
    out['chip_sets_flag'] = bool(m3.chip_t > m3.clock)
    m3.act_cool['loft'] = 0.0
    m3.ball['owner'] = m3.players[0][7]
    out['through_ok'] = bool(m3.do_through(0.7))
    m3.act_cool['pass'] = 0.0
    m3.ball['owner'] = m3.players[0][7]
    out['one_two_ok'] = bool(m3.do_one_two(0.4))
    out['one_two_armed'] = bool(m3.one_two)
    before_ctrl = m3.controlled
    m3.ball['owner'] = m3.players[1][8]
    m3.ball['x'], m3.ball['y'] = m3.players[1][8].x, m3.players[1][8].y
    sw = m3.switch_player()
    out['switch_ok'] = bool(sw is not None and m3.controlled != before_ctrl)
    pressed = 0
    for _try in range(12):
        m3.act_cool['press'] = 0.0
        m3.controlled = 9
        m3.players[0][9].x = m3.players[1][8].x + 1.0
        m3.players[0][9].y = m3.players[1][8].y
        m3.ball['owner'] = m3.players[1][8]
        if m3.press(2):
            pressed += 1
    out['press_two_ok'] = bool(pressed > 0)
    out['press_successes_of_12'] = pressed
    # السرعة: الجري بيسرّع اللاعب فعلاً
    pl = m3.players[0][9]
    pl.energy = 1.0
    walk = m3.player_speed(pl)
    run = m3.player_speed(pl, sprint=True)
    out['sprint_speed'] = round(run - walk, 2)
    # نداء الضغط: بيبقى أعلى كل ما المدافع يقرب
    def press_level(dist):
        m5 = g.match
        m5.players[1][3].x = m5.controlled_player().x + dist
        m5.players[1][3].y = m5.controlled_player().y
        for q in m5.players[1]:
            if q is not m5.players[1][3]:
                q.x, q.y = -50.0, 30.0
        g.press_cool = 0.0
        g.press_level = None
        g.update(1 / 60.0)
        return g.press_level
    g.match = None
    g.start_match(); g.screen = 'match'; g.match.phase = 'play'
    g.settings['pressure'] = True
    near_level = press_level(2.0)
    far_level = press_level(10.0)
    out['press_near'] = near_level
    out['press_far'] = far_level
    out['press_rises_when_close'] = bool(near_level and far_level and near_level > far_level + 0.1)
    g.match = None; g.go('menu')
    out['sprint_faster'] = bool(run > walk + 1.0)
    # من غير الزرار: الضغط والتسييب هو اللي بينفّذ، والقوة من طول الضغط
    g.match = None
    g.start_match()
    g.screen = 'match'
    m4 = g.match
    m4.phase = 'play'
    m4.ball['owner'] = m4.players[0][9]
    m4.players[0][9].x, m4.players[0][9].y = 18.0, 0.0
    m4.ball['x'], m4.ball['y'] = 18.0, 0.0
    m4.act_cool['shoot'] = 0.0
    g.key_down('shoot')
    tap = dict(g.charge.get('shoot') or {})
    tap['t'] = tap.get('t', 0.0) - 0.02
    g.charge['shoot'] = tap
    g.key_up('shoot')
    out['charge_tap_fires'] = bool(m4.ball['owner'] is None)
    out['charge_cleared'] = bool(not g.charge)
    # كيو + إيه = رفعة فوق الحارس، وكيو مش بتغيّر اللاعب
    m4.ball['owner'] = m4.players[0][9]
    m4.players[0][9].x, m4.players[0][9].y = 18.0, 0.0
    m4.ball['x'], m4.ball['y'] = 18.0, 0.0
    m4.act_cool['shoot'] = 0.0
    ctrl_before = m4.controlled
    g.key_down('switch')
    g.key_down('shoot')
    g.charge['shoot']['t'] -= 0.8
    g.key_up('shoot')
    out['combo_chip'] = bool(m4.chip_t > m4.clock)
    g.key_up('switch')
    out['combo_keeps_player'] = bool(m4.controlled == ctrl_before)
    # كيو لوحدها بتغيّر اللاعب
    m4.ball['owner'] = m4.players[1][7]
    m4.ball['x'], m4.ball['y'] = m4.players[1][7].x, m4.players[1][7].y
    ctrl_before = m4.controlled
    g.key_down('switch')
    g.key_up('switch')
    out['q_alone_switches'] = bool(m4.controlled != ctrl_before)
    # تغيير اللاعب بيقول اسم اللي مسكته، وبيسكت لو الكلام مقفول
    said_sw = []
    real_say_sw = g.say
    g.say = lambda t, interrupt=False: said_sw.append(t)
    g.settings['verbosity'] = 1
    m4.ball['owner'] = None
    m4.ball['x'], m4.ball['y'] = m4.players[0][6].x, m4.players[0][6].y
    m4.controlled = 4
    g.do_switch()
    g.settings['verbosity'] = 0
    said_sw0 = []
    g.say = lambda t, interrupt=False: said_sw0.append(t)
    m4.controlled = 4
    g.do_switch()
    g.say = real_say_sw
    g.settings['verbosity'] = 1
    out['switch_says_name'] = said_sw[:1]
    out['switch_silent_at_zero'] = (said_sw0 == [])
    # زرار «كل اللاعيبة فين» بيقول أقرب لاعيبة بمسافاتهم
    said_wa = []
    real_say_wa = g.say
    g.say = lambda t, interrupt=False: said_wa.append(t)
    g.key('where_all')
    g.say = real_say_wa
    out['where_all_line'] = said_wa[:1]
    out['where_all_ok'] = bool(said_wa and 'متر' in said_wa[0] and 'خصم' in said_wa[0])
    # دبليو من غير كورة = الحارس بيطلع من مرماه
    m4.ball['owner'] = m4.players[1][7]
    m4.ball['x'], m4.ball['y'] = -40.0, 4.0
    gk = m4.players[0][0]
    gk.x, gk.y = -sim.HALF_X + 1.0, 0.0
    gk_x0 = gk.x
    g.key_down('keeper')
    g.charge['keeper']['t'] -= 0.9
    g.key_up('keeper')
    out['keeper_out_by'] = round(gk.x - gk_x0, 2)
    out['keeper_rush_works'] = bool(gk.x > gk_x0 + 2.0)
    # وبيرجّع نجاح كمان، عشان صوت الركلة يتشغل مع خروج الحارس
    out['keeper_rush_returns_true'] = bool(m4.keeper_rush(0.9))
    # إكس من غير كورة = ضغط بلاعب واحد، ودي من غير كورة = عرقلة
    m4.ball['owner'] = m4.players[1][7]
    m4.ball['x'], m4.ball['y'] = m4.players[1][7].x, m4.players[1][7].y
    m4.controlled = 9
    m4.players[0][9].x = m4.players[1][7].x + 1.0
    m4.players[0][9].y = m4.players[1][7].y
    m4.act_cool['press'] = 0.0
    g.key_down('pass')
    g.charge['pass']['t'] -= 0.9
    g.key_up('pass')
    _own = m4.ball['owner']
    # كورة سايبة بعد احتكاك = الضغط نجح برضه
    out['x_without_ball_presses'] = bool(_own is None or _own.side == 0 or m4.act_cool['press'] > 0)
    m4.ball['owner'] = m4.players[1][7]
    m4.players[0][9].x = m4.players[1][7].x + 1.0
    m4.players[0][9].y = m4.players[1][7].y
    m4.act_cool['tackle'] = 0.0
    g.key_down('cross')
    g.charge['cross']['t'] -= 0.9
    g.key_up('cross')
    _own2 = m4.ball['owner']
    out['d_without_ball_tackles'] = bool(m4.act_cool['tackle'] > 0 or _own2 is None or _own2.side == 0)
    # الجري: الزرار بيسرّع الحركة فعلاً في التحديث
    m4.controlled = 9
    m4.ball['owner'] = m4.players[0][9]
    m4.players[0][9].x, m4.players[0][9].y = 0.0, 0.0
    m4.players[0][9].energy = 1.0
    m4.sprint = False
    x0 = m4.players[0][9].x
    g.held = (1, 0)
    g.update(1 / 60.0)
    walk_d = m4.players[0][9].x - x0
    m4.players[0][9].x = 0.0
    m4.players[0][9].energy = 1.0
    m4.sprint = True
    g.held = (1, 0)
    g.update(1 / 60.0)
    run_d = m4.players[0][9].x - 0.0
    g.held = (0, 0)
    out['walk_step'] = round(walk_d, 3)
    out['run_step'] = round(run_d, 3)
    out['sprint_in_match'] = bool(run_d > walk_d * 1.2)
    m4.sprint = False
    g.match = None
    g.go('menu')
    g.match = None; g.go('menu')
    out['step_in_sounds'] = ('step' in g.sfx.sounds) or ('step' in g.sfx.families)
    plays = []
    real_play = g.sfx.play
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays.append((k, round(pan, 2)))
    g.start_match(); g.screen = 'match'; g.held = (1, 0)
    for _ in range(60):
        g.update(1 / 60.0)
    right_steps = [p for p in plays if p[0] == 'step']
    g.held = (-1, 0); plays.clear()
    for _ in range(60):
        g.update(1 / 60.0)
    left_steps = [p for p in plays if p[0] == 'step']
    g.held = (0, -1); plays.clear()
    for _ in range(60):
        g.update(1 / 60.0)
    back_steps = [p for p in plays if p[0] == 'step']
    g.sfx.play = real_play
    g.held = (0, 0); g.match = None; g.go('menu')
    out['steps_right'] = len(right_steps)
    out['steps_left'] = len(left_steps)
    out['steps_back'] = len(back_steps)
    out['step_pan_right'] = right_steps[0][1] if right_steps else None
    out['step_pan_left'] = left_steps[0][1] if left_steps else None
    out['step_family'] = g.sfx.families.get('step', [])
    out['step_cheat'] = None
    out['close_methods'] = {n: hasattr(o, 'close') for n, o in
                            (('spk', g.spk), ('comm', g.comm), ('tones', g.tones))}
    # Law 12: الإنذار التاني لنفس اللاعب = طرد، وفريقه بيكمّل بعشرة
    try:
        probe_seed_none = None
        g.settings.update({'length': 1, 'comp': 'en', 'team_id': 'arsenal'})
        g.start_match('chelsea'); g.screen = 'match'
        mmc = g.match
        off = mmc.players[1][5]
        mmc.foul_cool = 0.0
        mmc._foul(1, off.x, off.y, off, {'closing': 4.0, 'behind': False, 'denied': False})
        y1 = int(off.stat.get('yellows', 0))
        mmc.foul_cool = 0.0
        mmc._foul(1, off.x, off.y, off, {'closing': 4.0, 'behind': False, 'denied': False})
        out['second_yellow_first'] = y1
        out['second_yellow_sent_off'] = bool(getattr(off, 'sent_off', False))
        out['second_yellow_red_counted'] = bool(mmc.cards[1]['red'] >= 1)
        out['subs_allowed'] = mmc.subs_left[0]
        # Law 5: الكورة مع اللي اتظلم وأبعد من مكان الخطأ = استفادة، اللعب بيكمّل
        mmv = mmc.players[0][7]
        mmv.x, mmv.y = 10.0, 0.0
        mmc.ball['owner'] = mmv
        mmc.ball['x'], mmc.ball['y'] = 10.0, 0.0
        before_adv = len(mmc.events)
        mmc.foul_cool = 0.0
        res = mmc._foul(1, -6.0, 0.0, mmc.players[1][6],
                        {'closing': 0.1, 'behind': False, 'denied': False})
        evs = [e[0] for e in mmc.events[before_adv:]]
        out['advantage_called'] = (res == 'advantage')
        out['advantage_kept_ball'] = mmc.ball['owner'] is mmv
        out['advantage_event'] = 'advantage' in evs
        g.match = None; g.go('menu')
    except Exception as exc:
        out['rules_error'] = repr(exc)[:160]
    # صوت المعلق المضموم (espeak جوّه اللعبة): الملفات موجودة؟ ولو مش قادر يشتغل
    # على الجهاز ده، بيرجع لقارئ الشاشة بدل ما يسكت؟
    try:
        eb = speechmod.EspeakBackend()
        out['espeak_files'] = bool(eb.ok)
        rep_e = eb.self_check()
        out['espeak_self_check_ok'] = bool(rep_e.get('ok'))
        out['espeak_self_check_error'] = (rep_e.get('error') or '')[:90]
        spoke = []
        real_spk_say = g.spk.say
        g.spk.say = lambda t, *a, **k: (spoke.append(str(t)), real_spk_say(t, *a, **k))[1]
        g.say_comm('اختبار صوت المعلق.')
        g.spk.say = real_spk_say
        played = bool(getattr(g, 'espeak_self', {}).get('ok'))
        out['comm_espeak_played'] = bool(played)
        out['comm_fallback_spoke'] = bool(spoke)
    except Exception as exc:
        out['espeak_error'] = repr(exc)
    # أرضية الملعب: لازم تبقى شغالة فعلاً وبلف، وما تتشالش لما الأصوات تزحم.
    # الحاجة دي ماكانتش متفحّصة خالص، واللعبة نزلت والملعب ساكت على جهاز باسام.
    try:
        g.start_match(); g.screen = 'match'
        bed0 = list(getattr(g, 'bed_layers', []) or [])
        out['bed_layers'] = len(bed0)
        out['bed_busy_at_start'] = bool(bed0) and all(ch.get_busy() for ch in bed0)
        for _ in range(90):
            g.sfx.play('step', 0.0, 0.6)
            g.update(1 / 60.0)
        bed1 = list(getattr(g, 'bed_layers', []) or [])
        out['bed_busy_after_load'] = bool(bed1) and all(ch.get_busy() for ch in bed1)
        out['bed_still_there'] = bool(bed1)
        g.match = None; g.go('menu')
    except Exception as exc:
        out['bed_error'] = repr(exc)
    # مراجعة: كل بند في الإعدادات لازم يعمل حاجة — تغيير قيمة أو يفتح شاشة
    audit = {}
    for i, row in enumerate(g.settings_rows()):
        key = row[0]
        if key in ('back', 'stop'):
            continue
        g.screen = 'settings'
        g.idx = i
        before = json.dumps(g.settings, sort_keys=True, ensure_ascii=False)
        try:
            g.change(1)
            after = json.dumps(g.settings, sort_keys=True, ensure_ascii=False)
            if before == after:
                g.change(-1)
                after = json.dumps(g.settings, sort_keys=True, ensure_ascii=False)
            audit[key] = 'value changed' if before != after else 'screen/action: %s' % g.screen
        except Exception as exc:
            audit[key] = 'ERROR %r' % (exc,)
        g.screen = 'settings'
    out['settings_audit'] = audit
    out['settings_dead'] = [k for k, v in audit.items() if v.startswith('ERROR')]
    out['settings_untouched'] = [k for k, v in audit.items() if v == 'screen/action: settings']
    g.go('menu')
    out['event_sfx'] = dict(g.EVENT_SFX)
    out['sfx_family_keys'] = [k for k, _ in g.sfx_families()]
    out['offside_candidates'] = g.sfx_candidates('offside')[:4]
    out['corner_candidates'] = g.sfx_candidates('corner')[:4]
    out['has_whistle7'] = 'whistle_7' in g.sfx.sounds
    out['whistle_family'] = g.sfx.families.get('whistle', [])
    # كل موقف بصافرة مختلفة، وكلهم موجودين فعلاً كتسجيلات
    roles = dict(Game.WHISTLE)
    out['whistle_roles'] = roles
    out['whistle_roles_present'] = sorted(set(roles.values()))
    main_roles = [roles['kickoff'], roles['half'], roles['full'], roles['foul'], roles['offside']]
    out['whistles_distinct'] = len(set(main_roles)) == len(main_roles)
    out['whistles_all_files'] = all(k in g.sfx.sounds for k in roles.values())
    g.open_custom(); out['custom_rows'] = len(g.custom_rows())
    g.idx = 3; g.custom_activate()
    g.naming = True; g.name_buf = ''
    for ch in 'فريقي':
        class E: pass
        e = E(); e.key = 0; e.unicode = ch
        g.custom_type(e)
    class R: pass
    r = R(); r.key = pygame.K_RETURN; r.unicode = ''
    g.custom_type(r)
    out['custom_name'] = (g.settings.get('custom') or {}).get('name')
    teams = g.league_teams()
    out['custom_in_list'] = any(t.get('id') == 'custom' for t in teams)
    out['custom_squad'] = len([t for t in teams if t.get('id') == 'custom'][0].get('players') or []) if out['custom_in_list'] else 0
    g.idx = 4; g.custom_activate()
    out['custom_cleared'] = not any(t.get('id') == 'custom' for t in g.league_teams())
    g.go('menu')
    g.form = '433'; g.plan = 'att'; g.settings['length'] = 2
    g.save_comp_settings()
    out['per_comp_saved'] = bool((g.settings.get('per_comp') or {}).get(g.comp_id()))
    g.form = '442'; g.plan = 'bal'; g.settings['length'] = 1
    out['per_comp_restore'] = g.apply_comp_settings()
    out['per_comp_form'] = g.form
    out['per_comp_line'] = g.comp_settings_line()
    out['audio_devices'] = g.audio_devices()[:3]
    out['audio_label'] = g.audio_device_label()
    out['frontback_default'] = g.settings.get('frontback', True)
    out['comm_rate_default'] = g.settings.get('comm_rate', 0)
    dep = [it for it in g.match.audible(radius=40.0)] if g.match else []
    out['audible_has_depth'] = all('depth' in it for it in dep) if dep else None
    g.screen = 'menu'; g.match = None
    g.start_match(); g.screen = 'match'
    for _ in range(600):
        g.update(1 / 60.0)
    out['pause_rows'] = g.pause_items()
    g.match.events.append(('goal0', 0, 125.0))
    g.match.events.append(('foul', 1, 300.0, 'yellow', 10.0, 4.0))
    g.match.events.append(('corner', 0, 420.0))
    g.match.events.append(('injury', 1, 500.0, 'لاعب الخصم'))
    g.match.events.append(('goal1', 1, 900.0))
    said = []
    real_say = g.say
    g.say = lambda t, interrupt=False: said.append(t)
    g.say_match_log()
    g.say = real_say
    out['log_lines'] = len(said)
    out['log_first'] = said[0] if said else ''
    # كورنر وضربة مرمى وصوت في مكانه: الحدث بيتسمع ناحية ما حصل
    m6 = g.match
    m6.players[1] = []
    m6.ball['owner'] = None
    m6.ball['x'], m6.ball['y'] = 53.0, 8.0
    m6.ball['vx'] = 5.0
    m6.last_touch = m6.players[1][9] if len(m6.players[1]) > 9 else m6.players[0][9]
    if len(m6.players[1]) > 9:
        m6.players[1][9].x, m6.players[1][9].y = -30.0, 0.0
    evs = []
    for _ in range(30):
        m6.step(1 / 60.0)
        evs.extend(m6.events)
        if any(e[0] in ('corner', 'goalkick', 'near_miss') for e in m6.events):
            break
    out['out_events'] = [e[0] for e in m6.events if e[0] in ('corner', 'goalkick', 'near_miss')]
    out['near_miss_flagged'] = any(e[0] == 'near_miss' for e in m6.events)
    # كورة في الهوا: النغمة أهدى، والمسافة بتحسب الارتفاع
    m7 = g.match
    m7.ball['owner'] = None
    m7.ball['x'], m7.ball['y'] = m7.controlled_player().x + 6.0, m7.controlled_player().y
    m7.ball['z'] = 0.0
    d_ground = m7.ball_distance()
    m7.ball['z'] = 3.0
    d_air = m7.ball_distance()
    out['dist_ground'] = round(d_ground, 2)
    out['dist_air'] = round(d_air, 2)
    out['height_counts'] = bool(d_air > d_ground + 0.4)
    out['tone_vol_ground'] = round(0.85 / (1.0 + 0.30 * 0.0), 2)
    out['tone_vol_air'] = round(0.85 / (1.0 + 0.30 * 3.0), 2)
    # التصدي: صوت جمهور
    plays2 = []
    real2 = g.sfx.play
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays2.append(k)
    m7.events.append(('save', 1, 30.0))
    g.drain_events()
    out['save_sounds'] = list(plays2)
    out['save_crowd'] = bool(any('crowd' in str(x) for x in plays2))
    g.sfx.play = real2
    # الكورة قدام اللاعب في اتجاه جريته: مكانها بيتسمع في نغمة الكورة
    m8 = g.match
    m8.ball['owner'] = m8.controlled_player()
    pl8 = m8.controlled_player()
    pl8.x, pl8.y = 0.0, 0.0
    pl8.vx, pl8.vy = 6.0, 0.0
    m8.ball['x'], m8.ball['y'] = 0.0, 0.0
    m8.move(1, 0, 1 / 60.0)
    lead_x = round(m8.ball['x'] - pl8.x, 2)
    pl8.x, pl8.y = 0.0, 0.0
    pl8.vx, pl8.vy = 0.0, 6.0
    m8.move(0, 1, 1 / 60.0)
    lead_y = round(m8.ball['y'] - pl8.y, 2)
    out['ball_lead_x'] = lead_x
    out['ball_lead_y'] = lead_y
    out['ball_leads_run'] = bool(lead_x > 0.05 and lead_y > 0.05)
    # دقة التمرير: لاعب ضعيف التمرير بيتمرر أبعد عن هدفه
    def pass_error(pass_attr, power=0.5):
        m9 = g.match
        mate = m9.players[0][7]
        mate.x, mate.y = 20.0, 0.0
        src = m9.players[0][9]
        src.x, src.y = 0.0, 0.0
        src.attr['pass'] = pass_attr
        m9.ball['owner'] = src
        m9.ball['x'], m9.ball['y'] = 0.0, 0.0
        m9.act_cool['pass'] = 0.0
        m9.do_pass(power)
        return getattr(m9, 'last_pass_error', None)
    m9 = g.match
    errs_good = [pass_error(90) for _ in range(8)]
    errs_bad = [pass_error(45) for _ in range(8)]
    good = round(sum(x for x in errs_good if x is not None) / max(1, len([x for x in errs_good if x is not None])), 2)
    bad = round(sum(x for x in errs_bad if x is not None) / max(1, len([x for x in errs_bad if x is not None])), 2)
    out['pass_error_good'] = good
    out['pass_error_bad'] = bad
    out['pass_error_grows'] = bool(bad > good)
    # الجمهور بيعلى مع قرب الكورة من المرمى
    m10 = g.match
    plays3 = []
    real3 = g.sfx.play
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays3.append((k, round(vol, 3)))
    g.settings['crowd'] = 0.8
    g.settings['weak_device'] = False
    m10.ball['owner'] = None
    m10.ball['x'], m10.ball['y'] = 0.0, 0.0
    m10.ball['vx'] = m10.ball['vy'] = 0.0
    g.crowd_cool = 0.0
    g.crowd_boost = 0.0
    g.update(1 / 60.0)
    mid_vol = [v for k, v in plays3 if k.startswith('crowd')]
    plays3.clear()
    m10.ball['x'] = 48.0
    m10.ball['vx'] = m10.ball['vy'] = 0.0
    g.crowd_cool = 0.0
    g.update(1 / 60.0)
    near_vol = [v for k, v in plays3 if k.startswith('crowd')]
    g.sfx.play = real3
    out['crowd_mid'] = mid_vol[:1]
    out['crowd_near_goal'] = near_vol[:1]
    out['crowd_rises'] = bool(mid_vol and near_vol and near_vol[0] > mid_vol[0])
    # الركنية بترفع أرضية الجمهور شوية
    m12 = g.match
    plays5 = []
    real5 = g.sfx.play
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays5.append((k, round(vol, 3)))
    g.settings['crowd'] = 0.8
    g.settings['weak_device'] = False
    m12.ball['owner'] = None
    m12.ball['x'], m12.ball['y'] = 0.0, 0.0
    g.crowd_cool = 0.0
    g.crowd_boost = 0.0
    g.update(1 / 60.0)
    plain_vol = [v for k, v in plays5 if k.startswith('crowd')]
    plays5.clear()
    g.crowd_cool = 0.0
    g.crowd_boost = 5.0
    g.update(1 / 60.0)
    corner_vol = [v for k, v in plays5 if k.startswith('crowd')]
    g.sfx.play = real5
    out['crowd_plain'] = plain_vol[:1]
    out['crowd_after_corner'] = corner_vol[:1]
    out['corner_raises_crowd'] = bool(plain_vol and corner_vol and corner_vol[0] > plain_vol[0])
    # تسديدة ناحية المرمى كمان بترفع الجمهور
    m13 = g.match
    plays6 = []
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays6.append((k, round(vol, 3)))
    src13 = m13.players[0][5]
    src13.x, src13.y = 20.0, 0.0
    m13.ball['owner'] = src13
    m13.ball['x'], m13.ball['y'] = 20.0, 0.0
    m13.act_cool['shoot'] = 0.0
    g.crowd_boost = 0.0
    g.crowd_cool = 0.0
    g.fire_action('shoot', {'power': 0.6})
    shot_boost = round(getattr(g, 'crowd_boost', 0.0), 2)
    g.crowd_cool = 0.0
    g.update(1 / 60.0)
    shot_vol = [v for k, v in plays6 if k.startswith('crowd')]
    g.sfx.play = real5
    out['shot_crowd_boost'] = shot_boost
    out['crowd_after_shot'] = shot_vol[:1]
    out['shot_raises_crowd'] = bool(shot_vol and plain_vol and shot_vol[0] > plain_vol[0])
    g.crowd_boost = 0.0
    # آخر عشر دقايق والنتيجة قريبة: الجمهور بيتوتر
    m14 = g.match
    plays7 = []
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays7.append((k, round(vol, 3)))
    m14.ball['owner'] = None
    m14.ball['x'], m14.ball['y'] = 0.0, 0.0
    m14.ball['vx'] = m14.ball['vy'] = 0.0
    m14.score = [0, 0]
    m14.clock = 60.0
    g.crowd_cool = 0.0
    g.crowd_boost = 0.0
    g.update(1 / 60.0)
    early_vol = [v for k, v in plays7 if k.startswith('crowd')]
    plays7.clear()
    m14.ball['x'], m14.ball['y'] = 0.0, 0.0
    m14.ball['vx'] = m14.ball['vy'] = 0.0
    m14.clock = m14.minutes * 60 - 120
    g.crowd_cool = 0.0
    g.crowd_boost = 0.0
    g.update(1 / 60.0)
    late_vol = [v for k, v in plays7 if k.startswith('crowd')]
    g.sfx.play = real5
    out['crowd_early'] = early_vol[:1]
    out['crowd_last_minutes'] = late_vol[:1]
    out['crowd_tightens_late'] = bool(early_vol and late_vol and late_vol[0] > early_vol[0])
    # فارق كبير في النتيجة بيغيّر صوت الجمهور
    m17 = g.match
    g.screen = 'match'          # الفحص ده بيقيس الجمهور في ماتش شغال
    g.half_said = True          # مش عايزين قايمة نص الماتش توقف الفحص
    plays10 = []
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays10.append((k, round(vol, 3)))
    g.settings['crowd'] = 0.8
    g.settings['weak_device'] = False
    m17.clock = 30.0
    m17.score = [0, 0]
    m17.ball['owner'] = None
    m17.ball['x'], m17.ball['y'] = 0.0, 0.0
    m17.ball['vx'] = m17.ball['vy'] = 0.0
    g.crowd_cool = 0.0
    g.crowd_boost = 0.0
    g.update(1 / 60.0)
    level_vol = [v for k, v in plays10 if k.startswith('crowd')]
    plays10.clear()
    m17.score = [0, 3]
    m17.ball['x'], m17.ball['y'] = 0.0, 0.0
    m17.ball['vx'] = m17.ball['vy'] = 0.0
    g.crowd_cool = 0.0
    g.crowd_boost = 0.0
    g.update(1 / 60.0)
    losing_vol = [v for k, v in plays10 if k.startswith('crowd')]
    plays10.clear()
    m17.score = [3, 0]
    m17.ball['x'], m17.ball['y'] = 0.0, 0.0
    m17.ball['vx'] = m17.ball['vy'] = 0.0
    g.crowd_cool = 0.0
    g.crowd_boost = 0.0
    g.update(1 / 60.0)
    winning_vol = [v for k, v in plays10 if k.startswith('crowd')]
    g.sfx.play = real5
    out['crowd_level_score'] = level_vol[:1]
    out['crowd_losing_big'] = losing_vol[:1]
    out['crowd_winning_big'] = winning_vol[:1]
    out['crowd_quiet_when_losing'] = bool(level_vol and losing_vol and losing_vol[0] < level_vol[0])
    out['crowd_louder_when_winning'] = bool(level_vol and winning_vol and winning_vol[0] > level_vol[0])
    # الطرد بيولّع الجمهور أكتر من الخطأ العادي
    g.start_match(); g.screen = 'match'
    m15 = g.match
    plays8 = []
    real8 = g.sfx.play
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays8.append((k, round(vol, 3)))
    g.settings['crowd'] = 0.8
    g.settings['weak_device'] = False
    g.crowd_boost = 0.0
    m15.events.append(('foul', 1, 10.0, 'yellow', 0.0, 0.0))
    g.drain_events()
    yellow_boo = [v for k, v in plays8 if k.startswith('crowd_boo')]
    plays8.clear()
    g.crowd_boost = 0.0
    m15.events.append(('foul', 1, 11.0, 'red', 0.0, 0.0))
    g.drain_events()
    red_boo = [v for k, v in plays8 if k.startswith('crowd_boo')]
    red_boost = round(getattr(g, 'crowd_boost', 0.0), 2)
    g.sfx.play = real8
    out['yellow_boo'] = yellow_boo[:1]
    out['red_boo'] = red_boo[:1]
    out['red_crowd_boost'] = red_boost
    out['red_louder_than_yellow'] = bool(yellow_boo and red_boo and red_boo[0] > yellow_boo[0])
    # جون لك وجون عليك مش نفس الصوت
    g.start_match(); g.screen = 'match'
    m16 = g.match
    plays9 = []
    real9 = g.sfx.play
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays9.append((k, round(vol, 3)))
    g.settings['crowd'] = 0.8
    g.settings['weak_command'] = False
    g.settings['weak_device'] = False
    m16.ball['owner'] = None
    m16.ball['x'], m16.ball['y'] = sim.HALF_X - 0.1, 0.0
    m16.ball['vx'], m16.ball['vy'] = 10.0, 0.0
    g.update(1 / 60.0)
    mine_plays = [(k, v) for k, v in plays9 if k.startswith('crowd')]
    plays9.clear()
    m16.ball['owner'] = None
    m16.ball['x'], m16.ball['y'] = -sim.HALF_X + 0.1, 0.0
    m16.ball['vx'], m16.ball['vy'] = -10.0, 0.0
    g.update(1 / 60.0)
    against_plays = [(k, v) for k, v in plays9 if k.startswith('crowd')]
    g.sfx.play = real9
    out['goal_mine_sounds'] = mine_plays[:2]
    out['goal_against_sounds'] = against_plays[:2]
    out['goal_against_has_groan'] = any(k.startswith('crowd_groan') for k, v in against_plays)
    out['goal_mine_has_roar'] = any(k.startswith('crowd_roar') for k, v in mine_plays)
    # كل ماتش بعشوائية جديدة: ماتشين ورا بعض مش بنفس الأحداث
    g.start_match(); g.screen = 'match'
    r1 = g.match.rng.random()
    g.start_match(); g.screen = 'match'
    r2 = g.match.rng.random()
    out['match_rng_1'] = round(r1, 4)
    out['match_rng_2'] = round(r2, 4)
    out['matches_are_not_identical'] = (r1 != r2)
    # نهاية الماتش: صافرة وجمهور على النتيجة
    g.start_match(); g.screen = 'match'
    m18 = g.match
    plays11 = []
    real11 = g.sfx.play
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays11.append((k, round(vol, 3)))
    g.settings['crowd'] = 0.8
    m18.score = [2, 0]
    g.end_match()
    win_sounds = [k for k, v in plays11]
    plays11.clear()
    g.start_match(); g.screen = 'match'
    g.match.score = [0, 2]
    g.end_match()
    loss_sounds = [k for k, v in plays11]
    g.sfx.play = real11
    out['end_win_sounds'] = win_sounds[:4]
    out['end_loss_sounds'] = loss_sounds[:4]
    out['end_has_whistle'] = any('whistle' in k for k in win_sounds)
    out['end_win_roar'] = any(k.startswith('crowd_roar') for k in win_sounds)
    out['end_loss_groan'] = any(k.startswith('crowd_groan') for k in loss_sounds)
    # تقرير الماتش بالصوت: تسديدات واستحواذ وأحسن لاعب
    said_rep = []
    real_say_rep = g.say
    g.say = lambda t, interrupt=False: said_rep.append(t)
    g.start_match(); g.screen = 'match'
    m20 = g.match
    m20.stats['shots'] = [7, 3]
    m20.stats['possession'] = [600, 400]
    m20.players[0][4].stat['goals'] = 2
    g.say_match_report(m20)
    g.say = real_say_rep
    out['match_report_lines'] = said_rep[:2]
    out['match_report_ok'] = (any('الاستحواذ' in x for x in said_rep)
                              and any('أحسن لاعب' in x for x in said_rep))
    # النفس: مفيش نفس وانت مليان طاقة، وفيه نفس أعلى وأسرع لما تتعب
    plays_b = []
    real_play_b = g.sfx.play
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays_b.append((k, round(vol, 3)))
    g.start_match(); g.screen = 'match'
    m21 = g.match
    m21.phase = 'play'
    m21.controlled_player().energy = 1.0
    g.breath_cool = 0.0
    for _ in range(30):
        g.update(1 / 60.0)
    fresh_breath = [v for k, v in plays_b if k.startswith('breath')]
    plays_b.clear()
    m21.controlled_player().energy = 0.2
    g.breath_cool = 0.0
    for _ in range(30):
        m21.controlled_player().energy = 0.2
        g.update(1 / 60.0)
    tired_breath = [v for k, v in plays_b if k.startswith('breath')]
    g.sfx.play = real_play_b
    out['breath_when_fresh'] = fresh_breath[:1]
    out['breath_when_tired'] = tired_breath[:1]
    out['breath_only_when_tired'] = (not fresh_breath and bool(tired_breath))
    # نص الماتش: صافرة وجمهور حتى لو المعلق مقفول
    g.start_match(); g.screen = 'match'
    m19 = g.match
    plays12 = []
    said19 = []
    real12 = g.sfx.play
    real_say19 = g.say
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays12.append((k, round(vol, 3)))
    g.say = lambda t, interrupt=False: said19.append(t)
    g.settings['commentary'] = False
    g.settings['score_alert'] = True
    g.settings['crowd'] = 0.8
    g.half_said = False
    m19.clock = m19.half_at + 1
    m19.score = [1, 0]
    g.update(1 / 60.0)
    half_sounds = [k for k, v in plays12]
    g.sfx.play = real12
    g.say = real_say19
    out['half_sounds'] = half_sounds[:3]
    out['half_said_text'] = said19[:1]
    out['half_has_whistle'] = any('whistle' in k for k in half_sounds)
    out['half_speaks_score'] = bool(said19)
    # النداء على أقرب خصم: بيتسمع أعلى لما يقرب، والرادار بيميل ناحيته
    g.start_match(); g.screen = 'match'
    m11 = g.match
    m11.phase = 'play'
    plays4, pings = [], []
    real4, realping = g.sfx.play, g.tones.ping
    g.sfx.play = lambda k, pan=0.0, vol=1.0: plays4.append((k, round(pan, 3), round(vol, 3)))
    g.tones.ping = lambda pan=0.0, vol=1.0: pings.append((round(pan, 3), round(vol, 3)))
    g.settings['pressure'] = True
    g.settings['radar'] = True
    real_ai = m11._ai
    m11._ai = lambda *a, **k: None   # القياس على مسافة ثابتة، من غير حركة ذكاء
    me11 = m11.controlled_player()
    opp11 = m11.players[1][0]
    m11.ball['owner'] = me11
    for q in m11.players[1][1:]:
        q.x, q.y = me11.x + 40.0, me11.y - 20.0
    opp11.x, opp11.y = me11.x + 3.0, me11.y + 4.0
    g.press_cool = 0.0; g.radar_cool = 0.0
    g.update(1 / 60.0)
    near_cue = [v for k, p_, v in plays4 if k.startswith('cue_opp')]
    near_ping = list(pings)
    plays4.clear(); pings.clear()
    opp11.x, opp11.y = me11.x + 9.0, me11.y - 3.0
    g.press_cool = 0.0; g.radar_cool = 0.0
    g.update(1 / 60.0)
    far_cue = [v for k, p_, v in plays4 if k.startswith('cue_opp')]
    far_ping = list(pings)
    plays4.clear(); pings.clear()
    g.settings['radar'] = False
    g.radar_cool = 0.0
    g.update(1 / 60.0)
    off_ping = list(pings)
    m11._ai = real_ai
    g.sfx.play, g.tones.ping = real4, realping
    out['press_near'] = near_cue[:1]
    out['press_far'] = far_cue[:1]
    out['press_gets_louder'] = bool(near_cue and far_cue and near_cue[0] > far_cue[0])
    out['radar_near_pan'] = near_ping[:1]
    out['radar_far_pan'] = far_ping[:1]
    out['radar_off_silent'] = (off_ping == [])
    out['radar_follows_side'] = bool(near_ping and far_ping and far_ping[0][0] < near_ping[0][0])
    g.match = None; g.go('menu')
    g.open_search(); out['search_screen'] = g.screen
    g.query = 'محمد'
    g.refresh_search()
    out['search_hits'] = len(g.search_hits)
    if g.search_hits:
        g.idx = 0; g.speak_search_hit(); out['search_said'] = g.spk.last
    g.query = 'ريال'; g.refresh_search(); out['search_club_hits'] = len(g.search_hits)
    if g.search_hits:
        g.idx = 0; g.speak_search_hit(); out['search_club_said'] = g.spk.last
    g.query = 'zzzz'; g.refresh_search(); out['search_empty'] = g.search_rows()[0]
    g.go('menu')
    out['verified_eg_teams'] = [g.squad_is_verified(t) for t in g.league_teams('eg')]
    out['team_labels'] = [g.team_label(t) for t in g.league_teams('en')][:2]
    out['comm_voice_default'] = g.settings.get('comm_voice', 'auto')
    # المعلق التاني: الأصوات الموجودة على الجهاز، والافتراضي مقفول
    out['comm2_default'] = int(g.settings.get('comm2', 0) or 0)
    out['comm_voices'] = [v.get('desc') for v in g.comm_voices(refresh=True)]
    out['comm_voice_arabic'] = [v.get('desc') for v in g.comm_voices() if v.get('arabic')]
    out['comm2_options'] = g.comm2_options()
    out['comm2_label_off'] = g.comm2_label()
    # لو مفيش صوت تاني، الإعداد لازم يقول السبب وميشتغلش
    g.settings['comm2'] = 1
    out['comm2_on_without_voice'] = bool(g.comm2_setup())
    g.settings['comm2'] = 0
    out['comm2_screens'] = [r[0] for r in g.settings_rows() if r[0].startswith('comm2')]
    probe = g.commentator_probe(force=True)
    out['comm_probe'] = {k: probe.get(k) for k in ('ok', 'seconds', 'peak', 'backend', 'error')}
    out['comm_voice_usable'] = g.comm_voice_usable()
    g.settings['comm_voice'] = 'reader'; out['say_comm_reader'] = g.comm_speak('test', 'reader')
    g.settings['comm_voice'] = 'auto'
    out['ach_count'] = len(EX.ACHIEVEMENTS)
    g.go('menu')
    # شاشات الإعدادات الجديدة: الأصوات والأزرار
    saved_keys = dict(g.settings.get('keys') or {})
    g.open_sfx(); out['sfx_rows'] = [r[0] for r in g.sfx_rows()]
    g.idx = 0; g.change(-1)
    out['sfx_vol_after_change'] = g.sfx.group_vol.get(g.sfx_rows()[0][0])
    g.key('escape'); out['sfx_back'] = g.screen
    g.open_keys(); out['key_rows'] = [r[0] for r in g.key_rows()]
    # كل زرار ينفع يتغيّر، حتى أزرار الحركة
    g.settings['keys'] = {}
    g.build_keycodes()
    g.key_wait_action = 'pass'
    g.bind_key(pygame.K_F2)
    out['rebind_pass_f2'] = (g.code_for('pass') == pygame.K_F2)
    g.key_wait_action = 'shoot'
    g.bind_key(pygame.K_KP1)
    out['rebind_shoot_kp1'] = (g.code_for('shoot') == pygame.K_KP1)
    g.key_wait_action = 'up'
    g.bind_key(pygame.K_w)
    out['rebind_move_w'] = (g.action_for(pygame.K_w) == 'up')
    out['old_arrow_free'] = (g.action_for(pygame.K_UP) != 'up')
    g.key_wait_action = 'pass'
    g.bind_key(pygame.K_ESCAPE)
    out['fixed_key_refused'] = (g.code_for('pass') == pygame.K_F2)
    out['keys_stored_as_codes'] = all(isinstance(v, int) for v in (g.settings.get('keys') or {}).values())
    g.settings['keys'] = {}
    g.build_keycodes()
    g.idx = 1; g.start_key_wait(); g.bind_key(pygame.K_z)
    out['rebound'] = g.settings['keys'].get('shoot')
    g.settings['keys'] = saved_keys; g.build_keycodes()
    g.settings.setdefault('sfx_vol', {}).clear()
    g.go('menu')
    g.key('enter'); out['after_enter'] = g.screen
    g.key('enter'); out['team_screen'] = g.screen
    g.key('enter'); out['opp_screen'] = g.screen
    g.key('enter'); out['lineup'] = g.lineup_items()
    g.key('right'); out['form'] = g.form
    g.key('down'); g.key('right'); out['plan'] = g.plan
    def _lrow(k):
        return [r[0] for r in g.lineup_rows()].index(k)
    g.screen = 'lineup'; g.idx = _lrow('opp')
    out['lineup_opp_row'] = g.items()[g.idx]
    g.key('enter'); out['opp_info'] = g.spk.last
    g.idx = _lrow('save'); g.key('enter')
    out['fav_saved'] = dict(g.settings.get('fav_lineup') or {})
    # حط لاعب مكان لاعب: بالاسم، والترتيب بيمشي مع الماتش
    g.settings.pop('xi_order', None)
    g.screen = 'lineup'; g.idx = _lrow('swap'); g.key('enter')
    out['swap_screen'] = g.screen
    out['swap_rows'] = g.swap_items()[:3]
    before = [p.get('name', '') for p in g.xi_players()[:11]]
    g.idx = 0; g.activate()
    out['swap_stage_after_pick'] = g.swap_stage
    g.idx = 0; g.activate()
    after = [p.get('name', '') for p in g.xi_players()[:11]]
    out['swap_before'] = before[:3]
    out['swap_after'] = after[:3]
    out['swap_changed'] = before != after and sorted(before) == sorted(after)
    out['swap_screen_back'] = g.screen
    g.idx = _lrow('play')
    out['lineup_play_row'] = g.items()[g.idx]
    g.key('enter')
    out['prematch_screen'] = g.screen
    out['prematch_line'] = g.spk.last
    g.key('enter'); out['match_screen'] = g.screen
    g.held = (1, 1)
    pans = []
    for _ in range(900):
        g.update(1 / 60.0)
        if g.match:
            pans.extend(a['pan'] for a in g.match.audible())
    out['clock'] = round(g.match.clock, 1)
    out['ball'] = [round(g.match.ball['x'], 1), round(g.match.ball['y'], 1)]
    out['controlled'] = g.match.controlled_player().name
    out['pan_min'] = round(min(pans), 3)
    out['pan_max'] = round(max(pans), 3)
    out['audible_kinds'] = sorted({a['kind'] for a in g.match.audible()})
    g.key('space'); g.key('shoot'); g.key('tackle')
    out['stats'] = g.match.stats
    g.key('escape'); out['pause'] = g.screen
    g.key('down'); g.key('down'); g.key('enter'); out['end'] = g.screen
    # panning على الطرفين
    out['left'] = [round(x, 4) for x in equal_power(-1.0)]
    out['right'] = [round(x, 4) for x in equal_power(1.0)]
    out['mid'] = [round(x, 4) for x in equal_power(0.0)]
    # نغمة الكورة: الترددات، والتنبيه قبل الاستقبال
    out['tone_ok'] = g.tones.ok
    out['tone_bands'] = [g.tones.band_for(d) for d in (2, 6, 10, 18, 28, 40, 60)]
    g.screen = 'match'
    m2 = g.match
    p2 = m2.controlled_player(); p2.x, p2.y = 0.0, 0.0
    m2.ball['owner'] = None; m2.ball['x'], m2.ball['y'] = -6.0, 0.0
    m2.ball['vx'], m2.ball['vy'] = 12.0, 0.0
    out['eta'] = round(m2.ball_eta(), 3)
    pings = []
    g.ping_cool = 0.0
    for _ in range(30):
        before = g.ping_cool
        g.update(1 / 60.0)
        if g.ping_cool > before:
            pings.append(round(m2.ball_eta() if m2.ball_eta() else -1, 2))
    out['ping_fired_at_eta'] = pings
    # قارئ اللعب: مش بيغرق
    g.reader_gap = 0.0
    said = []
    g.say = lambda t, interrupt=False: said.append(t)
    for _ in range(600):
        g.update(1 / 60.0)
    out['reader_lines_in_10s'] = said
    # سرعة الكلام والطول
    g.settings['speech_rate'] = 2
    g.spk.set_rate(2)
    out['speech_rate_applied'] = g.spk.rate_index
    g.settings['sentence'] = 0
    out['short_line'] = g.reader_line(m2.zone())
    g.settings['sentence'] = 2
    out['long_line'] = g.reader_line(m2.zone())
    # التبديلات من قايمة الوقفة
    g.screen = 'match'
    g.open_pause()
    out['pause_rows'] = g.pause_items()
    g.idx = 1
    g.activate()
    out['subs_screen'] = g.screen
    out['subs_bench_rows'] = len(g.sub_items())
    g.idx = 1                         # البديل التاني، لأن الأول حارس
    first_bench = g.sub_items()[1]
    g.activate()                      # اختار البديل -> مين يخرج
    out['subs_stage'] = g.sub_stage
    out['subs_xi_rows'] = len(g.sub_items())
    g.idx = 9
    out_xi = g.sub_items()[9]
    g.activate()                      # أكّد التبديل
    out['sub_result'] = {'bench_pick': first_bench, 'xi_pick': out_xi,
                         'subs_left': g.match.subs_left[0], 'screen': g.screen}
    # الحكم: أحداث الماتش بتتقال
    said2 = []
    g.say = lambda t, interrupt=False: said2.append(t)
    g.match.events.append(('corner', 0, 12.0))
    g.match.events.append(('foul', 0, 15.0, 'yellow', -10, 5))
    g.match.events.append(('foul', 1, 20.0, 'red', 10, 5))
    g.drain_events()
    out['ref_lines'] = said2
    # الإحصائيات
    out['stats_lines'] = g.stats_lines()
    # تغيير الخطة أثناء الماتش بيغيّر مكان الفريق
    x_before = g.match.players[0][9].home_x
    dx = g.match.set_plan(0, 'att')
    x_after = g.match.players[0][9].home_x
    g.match.set_plan(0, 'bal')
    out['plan_shift'] = {'dx': round(dx, 3), 'before': round(x_before, 3),
                         'after': round(x_after, 3), 'plan_back': g.match.plan[0]}
    # ركلات الترجيح: انت اللي بتلعبها — الحارس بيتحرك، والكورة بتضرب القايم أو تتحفظ أو تدخل
    g.open_pens()
    pen = g.pen
    kx0 = pen['keeper_x']
    for _ in range(50):
        g.pen_update(1 / 60.0)
    out['pen_keeper_move_5s'] = round(abs(pen['keeper_x'] - kx0), 2)
    pen['keeper_target'] = 2.7
    pen['keeper_timer'] = 9.0
    for _ in range(60):
        g.pen_update(1 / 60.0)
    out['pen_keeper_reached'] = round(pen['keeper_x'], 2)
    a0 = pen['aim_x']
    g.pen_aim(dx=0.35)
    out['pen_tap_shift'] = round(pen['aim_x'] - a0, 2)
    g.pen_hold = (1, 0)
    g.pen_hold_delay = 0.0
    for _ in range(60):
        g.pen_update(1 / 60.0)
    out['pen_hold_shift'] = round(pen['aim_x'] - a0 - 0.35, 2)
    g.pen_hold = (0, 0)
    g.pen_aim(dh=0.25)
    out['pen_height'] = round(pen['aim_h'], 2)

    class _StubRng(object):
        def __init__(self, r):
            self.r = r
        def random(self):
            return self.r
        def uniform(self, a, b):
            return (a + b) / 2.0

    def _one(r, ax, ah):
        pen.update({'phase': 'aim', 'kick': 1, 'done': False, 'goals': 0, 'saves': 0,
                    'misses': 0, 'aim_x': ax, 'aim_h': ah, 'rng': _StubRng(r),
                    'keeper_x': 0.0, 'keeper_target': 0.0, 'keeper_timer': 9.0,
                    'step_cool': 0.0, 'flight_t': 0.0, 'last': None, 'dir': 0, 'high': False})
        res = g.pen_shoot()
        said = ''
        orig = g.say

        def _cap(t, _o=orig):
            nonlocal_holder.append(t)
            return _o(t)

        nonlocal_holder = []
        g.say = _cap
        g.pen_resolve()
        g.say = orig
        said = nonlocal_holder[0] if nonlocal_holder else ''
        return res, said

    # ألوان الفريقين: المؤكد بس بيتقال، والباقي بيتقال إنه مش مؤكد
    try:
        out['kits_loaded'] = sorted((g.kits or {}).keys())
        out['kit_known'] = g.kit_line({'id': 'ittihad', 'name': 'الاتحاد السكندري'})
        out['kit_unknown'] = g.kit_line({'id': 'ahly', 'name': 'الأهلي'})
        out['kit_known_ok'] = 'أخضر' in out['kit_known'] and 'مش مؤكدة' not in out['kit_known']
        out['kit_unknown_ok'] = 'مش مؤكدة' in out['kit_unknown']
        out['kit_row_present'] = 'kits' in [r[0] for r in g.lineup_rows()]
    except Exception as exc:
        out['kits_error'] = repr(exc)
    # مسيرتك: الموسم اللي يخلص بيتسجل مرة واحدة، والمركز والنقاط بيفضلوا في التاريخ
    try:
        g.career.pop('seasons', None)
        g.open_season()
        _s = g.season
        for _i in range(40):
            if _s.finished():
                break
            g.match_mode = 'season'
            g.start_match(); g.screen = 'match'
            g.match.score = [2, 1]
            g.end_match()
        out['career_seasons'] = len(g.career.get('seasons') or [])
        g.record_season(_s)
        out['career_no_dupes'] = len(g.career.get('seasons') or []) == out['career_seasons']
        out['career_row'] = [r for r in g.career_items() if r.startswith('موسم')][:1]
        out['career_row_has_points'] = bool(out['career_row'])
        g.career.pop('seasons', None)
        g.save_career()
    except Exception as exc:
        out['career_error'] = repr(exc)
    # وقت إضافي في خروج المغلوب: تعادل -> وقت إضافي -> ترجيح لو فضلت متعادلة
    try:
        g.open_cup()
        g.match_mode = 'cup'
        g.start_match(); g.screen = 'match'
        g.match.score = [0, 0]
        g.end_match()
        out['et_screen'] = g.screen
        out['et_rows'] = g.items() if g.screen == 'extratime' else []
        g.idx = 0
        g.activate()
        out['et_started'] = (g.screen == 'match' and g.match.minutes == 30)
        out['et_keeps_score'] = list(g.match.score) == [0, 0]
        # بعد الوقت الإضافي ولسه متعادل: بيكمل للترجيح من غير ما يسأل تاني
        g.match.score = [1, 1]
        g.end_match()
        out['et_no_second_ask'] = g.screen != 'extratime'
        g.match_mode = None
        g.screen = 'menu'
    except Exception as exc:
        out['et_error'] = repr(exc)
    # أرض الملعب: الكورة بتمشي مسافة أطول على النجيلة المبلولة
    try:
        def _roll(w):
            g.settings['weather'] = w
            g.start_match(); mm3 = g.match
            for side in (0, 1):
                for i, pp in enumerate(mm3.players[side]):
                    pp.x, pp.y = -48.0 + i * 0.2, (20.0 if side == 0 else -20.0) + i * 0.3
            mm3.ball['owner'] = None
            mm3.ball['x'], mm3.ball['y'], mm3.ball['z'] = 0.0, 0.0, 0.0
            mm3.ball['vx'], mm3.ball['vy'], mm3.ball['vz'] = 20.0, 0.0, 0.0
            for _i in range(60):
                mm3.step(1 / 60.0)
            return round(mm3.ball['x'], 2)
        wet_rolls = [_roll(0), _roll(1), _roll(2)]
        out['weather_rolls'] = wet_rolls
        out['weather_label'] = g.weather_label()
        out['weather_changes_ball'] = wet_rolls[0] < wet_rolls[1] < wet_rolls[2]
        g.settings['weather'] = 0
    except Exception as exc:
        out['weather_error'] = repr(exc)
    # الحارس: تمسكه بنفسك لما الكورة تيجي في تلتك
    try:
        g.start_match(); g.screen = 'match'
        mm = g.match
        mm.ball['x'] = mm.my_goal_x + mm.dir * 18.0
        mm.ball['owner'] = mm.players[1][9]
        out['keeper_can_take'] = g.can_take_keeper()
        g.key_down('keeper'); g.key_up('keeper')
        out['keeper_taken'] = bool(mm.user_keeper) and mm.controlled == 0
        gk = mm.players[0][0]
        y0 = gk.y
        mm._keeper_react(0.2)
        out['keeper_ai_hands_off'] = abs(gk.y - y0) < 0.01
        g.do_switch()
        out['keeper_released'] = not mm.user_keeper
        # مكان الحارس بيفرق: بعيد عن مسار الكورة = تصديات أقل
        def _save(off):
            g.start_match(); mm2 = g.match
            mm2.user_keeper = True
            k2 = mm2.players[0][0]
            mm2.ball['owner'] = None
            mm2.ball['x'] = mm2.my_goal_x + mm2.dir * 12.0
            mm2.ball['y'] = 0.0
            mm2.ball['z'] = 0.3
            mm2.ball['vx'] = -mm2.dir * 28.0
            mm2.ball['vy'] = 0.0
            k2.x = mm2.my_goal_x + mm2.dir * 0.5
            k2.y = off
            s0 = mm2.stats['saves'][0]
            for _i in range(120):
                mm2.step(1 / 60.0)
                if mm2.ball['owner'] is not None:
                    break
            return 1 if mm2.stats['saves'][0] > s0 else 0
        on_line = sum(_save(0.3) for _i in range(40))
        far = sum(_save(6.0) for _i in range(40))
        out['keeper_saves_on_line'] = on_line
        out['keeper_saves_far'] = far
        out['keeper_position_matters'] = on_line > far
        g.start_match(); g.screen = 'match'
    except Exception as exc:
        out['keeper_mode_error'] = repr(exc)
    # الكورنر: انت اللي بتاخدها، والنتيجة بتترجم في الملعب
    try:
        g.start_match(); g.screen = 'match'
        g.open_setpiece('corner')
        out['sp_screen'] = g.screen
        out['sp_said'] = (g.spk.last or '')[:80]
        g.sp_aim(dx=0.4)
        out['sp_aim'] = round(g.sp['aim'], 2)
        g.sp_shoot(0.9)
        out['sp_outcome'] = g.sp.get('last')
        out['sp_quality'] = g.sp.get('quality')
        for _ in range(60):
            g.update(1 / 60.0)
        out['sp_back_to_match'] = g.screen == 'match'
        # ضربة مثالية قصاد ضربة عشوائية: المثالية لازم تكسب أكتر
        good = bad = 0
        for _ in range(200):
            g.sp = {'kind': 'corner', 'aim': 0.1, 'height': 0.55, 'phase': 'aim',
                    'flight_t': 0.0, 'last': None, 'rng': random.Random(_), 'crowd_cool': 0.0}
            if g.sp_shoot(0.65) == 'goal':
                good += 1
            g.sp = {'kind': 'corner', 'aim': 0.95, 'height': 0.05, 'phase': 'aim',
                    'flight_t': 0.0, 'last': None, 'rng': random.Random(_), 'crowd_cool': 0.0}
            if g.sp_shoot(0.05) == 'goal':
                bad += 1
        out['sp_goals_good'] = good
        out['sp_goals_bad'] = bad
        out['sp_aim_matters'] = good > bad * 3
        # الملعب بياخدها لوحده لو سبتها: الماتش ما يعلقش
        g.sp = {'kind': 'corner', 'aim': 0.0, 'height': 0.5, 'phase': 'aim',
                'flight_t': 0.0, 'last': None, 'rng': random.Random(1), 'crowd_cool': 0.0}
        g.screen = 'setpiece'
        for _ in range(int(13 * 60)):
            g.sp_update(1 / 60.0)
        out['sp_auto_taken'] = g.sp is None and g.screen == 'match'
        # كورة حرة من خطأ الخصم قريب من مرماه: بتتفتح لوحدها
        g.start_match(); g.screen = 'match'
        mm = g.match
        fx = mm.opp_goal_x - mm.dir * 18.0
        mm.events.append(('foul', 1, round(mm.clock, 1), 'none', round(fx, 1), 4.0))
        g.ev_seen = len(mm.events) - 1
        g.drain_events()
        out['fk_screen'] = g.screen
        out['fk_kind'] = (g.sp or {}).get('kind')
        fk_good = fk_bad = 0
        for _i in range(200):
            g.sp = {'kind': 'free_kick', 'aim': 0.1, 'height': 0.5, 'phase': 'aim',
                    'flight_t': 0.0, 'last': None, 'rng': random.Random(_i), 'crowd_cool': 0.0}
            if g.sp_shoot(0.6) == 'goal':
                fk_good += 1
            g.sp = {'kind': 'free_kick', 'aim': 0.95, 'height': 0.05, 'phase': 'aim',
                    'flight_t': 0.0, 'last': None, 'rng': random.Random(_i), 'crowd_cool': 0.0}
            if g.sp_shoot(0.1) == 'goal':
                fk_bad += 1
        out['fk_goals_good'] = fk_good
        out['fk_goals_bad'] = fk_bad
        g.sp = None; g.screen = 'match'
    except Exception as exc:
        out['sp_error'] = repr(exc)
    out['pen_outcomes'] = {}
    for label, r, ax, ah in (('goal', 0.9, 2.6, 0.6), ('save', 0.0, 0.0, 0.6),
                             ('wide', 0.9, 5.0, 0.6), ('woodwork', 0.9, 3.8, 0.6),
                             ('over', 0.9, 0.0, 2.9)):
        res, said = _one(r, ax, ah)
        out['pen_outcomes'][label] = [res, (said or '')[:24]]
    # أصوات القايم والصد: تسجيلات حقيقية جديدة
    plays = []
    orig_play = g.sfx.play
    g.sfx.play = lambda n, *a, **k: (plays.append(n), orig_play(n, *a, **k))[1]
    _one(0.9, 3.8, 0.6)
    out['pen_wood_sounds'] = [x for x in plays if x.startswith('post')]
    plays[:] = []
    _one(0.0, 0.0, 0.6)
    out['pen_save_sounds'] = [x for x in plays if x.startswith('save')]
    g.sfx.play = orig_play
    # خمس ركلات كاملة وخلصت
    g.open_pens()
    pen_outs = []
    for _ in range(int(g.settings.get('pen_count', 5))):
        pen_outs.append(g.pen_shoot())
        g.pen_resolve()
    out['pens'] = {'outs': pen_outs, 'goals': g.pen['goals'], 'saves': g.pen['saves'],
                   'misses': g.pen['misses'], 'done': g.pen['done'], 'rows': g.pen_items()}
    g.pen = None
    g.screen = 'match'
    # الأصوات: ستيريو حقيقي في الملفات، ومستويات الفريقين، وأرضية الملعب
    import wave as _wave
    def _stereo_stats(name):
        wp = os.path.join(SOUNDS, name)
        w = _wave.open(wp, 'rb')
        ch, sr_, n_ = w.getnchannels(), w.getframerate(), w.getnframes()
        raw = w.readframes(n_)
        w.close()
        import struct as _st
        a = _st.unpack('<%dh' % (len(raw) // 2), raw)
        l = a[0::2]
        r = a[1::2]
        ml = sum(l) / len(l)
        mr = sum(r) / len(r)
        num = sum((l[i] - ml) * (r[i] - mr) for i in range(0, len(l), 11))
        dl = math.sqrt(sum((x - ml) ** 2 for x in l[::11]))
        dr = math.sqrt(sum((x - mr) ** 2 for x in r[::11]))
        return {'ch': ch, 'sr': sr_, 'corr': round(num / (dl * dr), 3) if dl and dr else 1.0}
    out['crowd_wide'] = _stereo_stats('crowd_wide.wav')
    out['crowd_1_old'] = _stereo_stats('crowd_1.wav')
    # مستويات صوت الفريقين: صفر معناها مفيش صوت، وواحد معناها أعلى صوت
    g.match = None
    g.settings['vol_my'] = 0.0
    g.settings['vol_opp'] = 1.0
    g.settings['crowd'] = 0.3
    g.start_match()
    g.screen = 'match'
    plays = []
    real_play = g.sfx.play
    def _rec(key, pan=0.0, vol=1.0):
        plays.append((key, round(pan, 3), round(vol, 3)))
        return None
    g.sfx.play = _rec
    t = 0.0
    while t < 6.0 and g.screen == 'match':
        g.update(1 / 60.0)
        t += 1 / 60.0
    g.sfx.play = real_play
    mine = [p for p in plays if p[0].startswith('cue_my')]
    theirs_ = [p for p in plays if p[0].startswith('cue_opp')]
    theirs = theirs_
    theirs = [p for p in plays if p[0].startswith('cue_opp')]
    out['cues_my_off'] = {'my': len(mine), 'opp': len(theirs),
                          'opp_max_vol': max([v for k, pn, v in theirs]) if theirs else None,
                          'opp_pans': sorted({pn for k, pn, v in theirs})[:5]}
    # ودلوقتي الاتنين شغالين: لازم يبقى فيه صوتين وباتجاهات مختلفة
    g.settings['vol_my'] = 1.0
    g.settings['vol_opp'] = 1.0
    plays2 = []
    g.sfx.play = lambda key, pan=0.0, vol=1.0: plays2.append((key, round(pan, 3), round(vol, 3)))
    t = 0.0
    while t < 6.0 and g.screen == 'match':
        g.update(1 / 60.0)
        t += 1 / 60.0
    g.sfx.play = real_play
    mine2 = [p for p in plays2 if p[0].startswith('cue_my')]
    opp2 = [p for p in plays2 if p[0].startswith('cue_opp')]
    out['cues_both_on'] = {'my': len(mine2), 'opp': len(opp2),
                           'my_max_vol': max([v for k, pn, v in mine2]) if mine2 else None,
                           'my_pans': sorted({pn for k, pn, v in mine2})[:5],
                           'opp_pans': sorted({pn for k, pn, v in opp2})[:5]}
    out['bed'] = g.bed is not None
    out['commentator'] = g.comm.describe()
    out['settings_rows'] = [r[0] for r in g.settings_rows()]
    g.stop_bed()
    g.match = None
    # اللغات والتحديث
    langs = {}
    for code in ('ar', 'en', 'it', 'es'):
        L.set_lang(code)
        langs[code] = [L.tr(x) for x in g.menu_items()][:3] + [L.tr('الترتيب')]
    L.set_lang('ar')
    out['languages'] = langs
    out['update_menu_row'] = 'البحث عن تحديثات' in g.menu_items()
    out['version_compare'] = [up.parse_version('2.8.0') > up.parse_version('2.7.9'),
                              up.parse_version('2.8') == up.parse_version('2.8.0'),
                              up.parse_version('2.10.0') > up.parse_version('2.9.9')]
    out['update_dir_sibling'] = os.path.basename(up.update_dir(BASE))
    # نص الماتش: قايمة بتوقف اللعب، وبتفتح بالظبط عند نص الوقت
    halves = {}
    length_saved = g.settings.get('length', 1)
    for li, (lname, lmins) in enumerate(LENGTHS[:3]):
        g.settings['length'] = li
        g.start_match()
        g.screen = 'match'
        mm = g.match
        mm.clock = mm.half_at - 1.0
        g.update(0.016)
        before_open = g.screen
        mm.clock = mm.half_at + 0.5
        g.update(0.016)
        halves[lname] = {'minutes': lmins, 'half_at': round(mm.half_at, 1),
                         'screen_before': before_open, 'screen_at_half': g.screen,
                         'items': g.halftime_items()}
        g.idx = 0
        g.activate()
        halves[lname]['resumed'] = g.screen
    g.settings['length'] = length_saved
    out['halftime'] = halves
    # تغيير التشكيل من نص الماتش بيحرك اللاعيبة فعلاً
    g.start_match(); g.screen = 'match'
    m2 = g.match
    m2.clock = m2.half_at + 0.5
    g.update(0.016)
    pos_before = [(round(p.x, 1), round(p.y, 1)) for p in m2.players[0][:5]]
    form_before = g.form
    g.idx = 2
    g.activate()
    pos_after = [(round(p.x, 1), round(p.y, 1)) for p in m2.players[0][:5]]
    out['halftime_form'] = {'form_before': str(form_before), 'form_after': str(g.form),
                            'players_moved': pos_before != pos_after,
                            'count_moved': sum(1 for a, b in zip(pos_before, pos_after) if a != b)}
    # الإعدادات من نص الماتش بترجع لنص الماتش
    g.idx = 3
    g.activate()
    settings_open = g.screen
    g.idx = [r[0] for r in g.settings_rows()].index('back')
    g.activate()
    out['halftime_settings_back'] = {'opened': settings_open, 'back_to': g.screen}
    # نرجّع الماتش شغال زي ما الفحوص اللي بعده متوقعة
    g.screen = 'match'
    if g.match:
        g.match.clock = 30.0
    # المعلق المستمر: كل حدث بيطلع جملة باسم اللاعب، والكثافة بتتحكم في السرعة
    cast = kora_comm.Commentator(2, rng=random.Random(3))
    cast.feed({'kind': 'pass', 'who': 'محمد صلاح', 'to': 'إمام عاشور', 'zone': 'mid'}, 0.0)
    first = cast.next_line(0.0)
    early = cast.next_line(0.5)
    cast.feed({'kind': 'shot', 'who': 'محمد صلاح'}, 5.0)
    second = cast.next_line(5.0)
    cast2 = kora_comm.Commentator(0, rng=random.Random(3))
    cast2.feed({'kind': 'pass', 'who': 'أ', 'to': 'ب', 'zone': 'mid'}, 0.0)
    quiet_pass = cast2.next_line(0.0)
    cast2.feed({'kind': 'tension', 'who': 'ج'}, 10.0)
    quiet_tension = cast2.next_line(10.0)
    out['commentator'] = {'first': first, 'early_blocked': early is None,
                          'second': second, 'has_names': bool(first and 'محمد صلاح' in first),
                          'quiet_skips_pass': quiet_pass is None,
                          'quiet_keeps_tension': bool(quiet_tension and 'الجول' in quiet_tension
                                                      or 'شوت' in (quiet_tension or ''))}
    # فرصة: انت شايل الكورة ومفيش خصم قريب وقريب من المرمى
    g.settings['commentary'] = True
    g.start_match()
    g.screen = 'match'
    chance_said = []
    real_c2 = g.say_comm
    g.say_comm = lambda t: chance_said.append(t)
    mm2 = g.match
    me2 = mm2.controlled_player()
    me2.x, me2.y = mm2.opp_goal_x - mm2.dir * 20.0, 0.0
    for q in mm2.players[1]:
        q.x, q.y = -40.0, 30.0
    mm2.ball['owner'] = me2
    mm2.ball['x'], mm2.ball['y'] = me2.x, me2.y
    mm2.clock = 30.0
    g.update(1 / 60.0)
    g.say_comm = real_c2
    out['cast_chance'] = [t for t in chance_said
                          if 'فرصة' in t or 'لوحدك' in t or 'هجم' in t or 'مساحة' in t or 'المرمى قدامك' in t]
    # آخر الدقايق: المعلق بيقول الوقت والنتيجة
    g.settings['commentary'] = True
    g.start_match()
    g.screen = 'match'
    time_said = []
    real_c3 = g.say_comm
    g.say_comm = lambda t: time_said.append(t)
    mm3 = g.match
    mm3.clock = mm3.minutes * 60 * 0.85
    mm3.score = [1, 1]
    g.update(1 / 60.0)
    g.say_comm = real_c3
    out['cast_time'] = [t for t in time_said if 'الوقت' in t or 'آخر الدقايق' in t or 'فاضل' in t]
    # تشغيل ٦٠ ثانية من ماتش وتعليق مستمر
    said_comm = []
    g.settings['commentary'] = True
    g.settings['vol_comm'] = 0.8
    real_comm = g.say_comm
    g.say_comm = lambda t: said_comm.append(t)
    g.start_match()
    g.screen = 'match'
    mt = g.match
    tt = 0
    while mt.clock < 60 and tt < 5000:
        g.update(1 / 60.0)
        tt += 1
    g.say_comm = real_comm
    # الحركة المتقطعة: كل ضغطة ٣ خطوات، وكل خطوة ليها صوت
    g.sfx.load()
    g.start_match()
    g.screen = 'match'
    g.settings['vol_my'] = 0.7
    stride_sounds = []
    real_sfx_play = g.sfx.play
    g.sfx.play = lambda k, pan=0.0, vol=1.0: stride_sounds.append((k, round(pan, 2)))
    sm = g.match
    sp = sm.controlled_player()
    sx0 = sp.x
    for _ in range(10):
        g.key_down('right')
        g.key_up('right')
        g.update(1 / 60.0)
    dx_taps = round(sp.x - sx0, 2)
    n_taps = len([1 for k, _p in stride_sounds if k == 'step'])
    stride_sounds.clear()
    sx1 = sp.x
    g.key_down('right')
    for _ in range(60):
        g.update(1 / 60.0)
    g.key_up('right')
    dx_hold = round(sp.x - sx1, 2)
    n_hold = len([1 for k, _p in stride_sounds if k == 'step'])
    stride_sounds.clear()
    sx2 = sp.x
    for _ in range(30):
        g.update(1 / 60.0)
    dx_idle = round(sp.x - sx2, 2)
    g.sfx.play = real_sfx_play
    out['stride'] = {'ten_taps_dx': dx_taps, 'ten_taps_steps': n_taps,
                     'hold_1s_dx': dx_hold, 'hold_1s_steps': n_hold,
                     'idle_dx': dx_idle,
                     'one_tap_m': round(dx_taps / 10.0, 2),
                     'step_family': len(g.sfx.families.get('step') or [])}
    # الكابتن في مكانه: بعد اختيار فريقك وقبل الخصم
    g.settings['captain'] = 9
    g.screen = 'team'
    g.idx = 0
    g.activate()
    cap_screen = g.screen
    cap_rows = g.captain_items()
    g.idx = 3
    g.activate()
    out['captain_flow'] = {'screen_after_team': cap_screen,
                           'rows': len(cap_rows),
                           'first_row': cap_rows[0],
                           'picked_index': g.settings.get('captain'),
                           'next_screen': g.screen,
                           'label': g.captain_label(),
                           'in_settings_rows': any(r[0] == 'captain' for r in g.settings_rows())}
    # اختيار الدوري: كل دوري بفرقه، والحفظ بعد إعادة التشغيل
    g2 = None
    g.screen = 'menu'
    g.idx = 0
    g.activate()
    league_screens = {}
    for li, (lid, lname) in enumerate(g.leagues()):
        g.screen = 'league'
        g.idx = li
        g.activate()
        names = [t['name'] for t in g.league_teams()]
        league_screens[lid] = {'count': len(names), 'first': names[:2], 'team_idx': g.team}
    g.settings['league'] = 'en'
    g.save_settings()
    g3 = Game()
    out['league_pick'] = {'per_league': league_screens,
                          'restored_after_restart': g3.leagues()[g3.league][0],
                          'restored_first_team': [t['name'] for t in g3.league_teams()][:2],
                          'english_has_ahly': any('الأهلي' in t['name'] for t in
                                                  [x for k, v in league_screens.items() if k == 'en'
                                                   for x in [{'name': n} for n in v['first']]])}
    g3.spk.close()
    g.settings['league'] = 'eg'
    g.save_settings()
    # صوت الجون: زئير حقيقي لجونك، واستهجان وصوافر لجون الخصم، ومن غير أبواق
    def _goal_sounds(mine):
        g.start_match()
        g.screen = 'match'
        got = []
        real_play = g.sfx.play
        g.sfx.play = lambda k, pan=0.0, vol=1.0: got.append(k)
        mm = g.match
        mm.clock = 60.0
        mm.ball['owner'] = None
        if mine:
            mm.ball['x'] = mm.opp_goal_x - 1.0 * mm.dir
            mm.ball['vx'] = mm.dir * 25.0
            mm.last_touch = mm.players[0][9]
        else:
            mm.ball['x'] = mm.my_goal_x - 1.0 * mm.dir
            mm.ball['vx'] = -mm.dir * 25.0
            mm.last_touch = mm.players[1][9]
        mm.ball['y'] = 0.0
        mm.ball['vy'] = 0.0
        mm.ball['z'] = 0.0
        for _ in range(8):
            g.update(1 / 60.0)
            if mm.score[0] or mm.score[1]:
                break
        g.sfx.play = real_play
        return got
    my_goal = _goal_sounds(True)
    their_goal = _goal_sounds(False)
    out['goal_sounds'] = {
        'mine': my_goal,
        'no_horn_mine': not any(k.startswith('horn') or k == 'flourish' for k in my_goal),
        'roar_mine': any(k.startswith('crowd_roar') for k in my_goal),
        'theirs': their_goal,
        'boo_theirs': any(k.startswith('crowd_boo') for k in their_goal),
        'whistle_theirs': any(k.startswith('whistle') for k in their_goal),
        'no_horn_theirs': not any(k.startswith('horn') for k in their_goal)}
    # لحظة كبيرة بتفرّغ طابور المعلق
    g.settings['commentary'] = True
    g.start_match()
    g.screen = 'match'
    gm = g.match
    g.cast.feed({'kind': 'pass', 'who': 'أ', 'to': 'ب', 'zone': 'mid'}, gm.clock)
    g.cast.feed({'kind': 'shot', 'who': 'ج'}, gm.clock)
    before_q = len(g.cast.queue)
    g.comm_flush('test')
    # مفيش لحظة سكوت: كل نوع حدث لازم يطلع جملة
    try:
        _c = kora_comm.Commentator(density=2)
        _missing = [k for k in _c.KINDS
                    if not _c.phrase({'kind': k, 'who': 'محمد صلاح', 'to': 'إمام عاشور',
                                      'zone': 'mid', 'side': 0, 'in': 'أ', 'out': 'ب'})]
        out['comm_kinds'] = len(_c.KINDS)
        out['comm_kinds_silent'] = _missing
        out['comm_covers_all'] = not _missing
    except Exception as exc:
        out['comm_covers_error'] = repr(exc)
    out['comm_flush'] = {'before': before_q, 'after': len(g.cast.queue),
                         'pending': g.comm_pending}
    out['commentary_thread'] = {'worker': bool(getattr(g, 'comm_thread', None)),
                                'pending_cleared': getattr(g, 'comm_pending', None) is None,
                                'dropped_or_failed': len(getattr(g, 'comm_failed', set()))}
    out['commentary_live'] = {'lines': len(said_comm),
                              'unique': len(set(said_comm)),
                              'sample': said_comm[:3],
                              'names_used': any(pp.name and pp.name in line
                                                for line in said_comm
                                                for pp in (mt.players[0] + mt.players[1]))}
    # تبديل المرامي في نص الماتش
    def _probe(swap):
        mm = sim.Match({'name': 'A', 'players': [{'name': 'a%d' % i, 'num': i + 1,
                        'rating': 75, 'pos': 'MF'} for i in range(11)]},
                       {'name': 'B', 'players': [{'name': 'b%d' % i, 'num': i + 1,
                        'rating': 75, 'pos': 'MF'} for i in range(11)]},
                       minutes=30, level='normal', rng=random.Random(11))
        if swap:
            mm.swap_ends()
        return mm
    sw = {}
    for tag, swap in (('first_half', False), ('second_half', True)):
        mm = _probe(swap)
        sw[tag] = {'my_goal': round(mm.my_goal_x, 1), 'opp_goal': round(mm.opp_goal_x, 1),
                   'dir': mm.dir, 'pan_sign': mm.pan_sign}
        # تسديدة ناحية مرمى الخصم
        mm.phase = 'play'
        p9 = mm.players[0][9]
        p9.x, p9.y = (20.0 if not swap else -20.0), 0.0
        mm.ball['owner'] = p9
        mm.ball['x'], mm.ball['y'] = p9.x, p9.y
        mm.act_cool['shoot'] = 0.0
        mm.do_shoot(False, 0.6)
        sw[tag]['shot_vx'] = round(mm.ball['vx'], 1)
        # جون في مرمى الخصم = ليك
        mm = _probe(swap)
        mm.phase = 'play'
        gx = mm.opp_goal_x - (0.5 if mm.opp_goal_x > 0 else -0.5)
        mm.ball['owner'] = None
        mm.ball['x'], mm.ball['y'] = gx, 0.0
        mm.ball['vx'], mm.ball['vy'], mm.ball['z'] = mm.dir * 20.0, 0.0, 0.0
        mm.last_touch = mm.players[0][9]
        mm.step(0.05)
        sw[tag]['goal_for_me'] = list(mm.score)
        # كورة في مرماك = جون عليك
        mm = _probe(swap)
        mm.phase = 'play'
        mx = mm.my_goal_x - (0.5 if mm.my_goal_x > 0 else -0.5)
        mm.ball['owner'] = None
        mm.ball['x'], mm.ball['y'] = mx, 0.0
        mm.ball['vx'], mm.ball['vy'], mm.ball['z'] = -mm.dir * 20.0, 0.0, 0.0
        mm.last_touch = mm.players[1][9]
        mm.step(0.05)
        sw[tag]['goal_against'] = list(mm.score)
        # الحارس بيتحرك ناحية مكان عبور الكورة
        mm = _probe(swap)
        mm.phase = 'play'
        gk = mm.players[0][0]
        gk.y = 0.0
        mm.ball['owner'] = None
        mm.ball['x'] = mm.my_goal_x + mm.dir * 7.5
        mm.ball['y'] = 8.0
        mm.ball['vx'], mm.ball['vy'], mm.ball['z'] = -mm.dir * 14.0, 0.0, 0.0
        mm.last_touch = mm.players[1][9]
        y0 = gk.y
        mm._keeper_react(0.05)
        sw[tag]['keeper_moved'] = round(gk.y - y0, 2)
    out['swap_ends'] = sw
    # الملاعب: لازم تتغير من ماتش لماتش، وكل ملعب ليه مستوى أرضية مختلف
    stad = {}
    st_vol = {}
    g.settings['stadium'] = len(STADIUMS)
    for _ in range(24):
        g.start_match()
        idx = g.stadium_of_match()
        name = STADIUMS[idx][0]
        stad[name] = stad.get(name, 0) + 1
        st_vol[name] = round(0.42 * g.settings['crowd'] * STADIUMS[idx][2], 3)
    g.settings['stadium'] = 1
    g.start_match()
    fixed = STADIUMS[g.stadium_of_match()][0]
    g.settings['stadium'] = len(STADIUMS)
    out['stadiums_vary'] = {'spread': stad, 'bed_volumes': st_vol,
                            'all_three': len(stad) == len(STADIUMS),
                            'fixed_choice_honoured': fixed == STADIUMS[1][0],
                            'auto_label': g.stadium_label()}
    # الموسم والكأس والحفظ
    g.progress.clear()
    g.season = None
    g.cup = None
    g.open_season()
    out['season_rows'] = g.season_items()
    g.season.record(2, 1)
    g.save_progress()
    out['season_after'] = {'rows': g.season_items()[:2], 'table_top3': g.table_lines()[:3]}
    g.open_cup()
    out['cup_rows'] = g.cup_items()
    g.cup.record(3, 0)
    g.save_progress()
    out['cup_after'] = g.cup_items()[:2]
    # كأس الأبطال: ١٦ فريق، ٤ مجموعات، وبعدين ربع ونص نهائي ونهائي
    g.champ = None
    g.open_champ()
    ch = g.champ
    ch_matches = 0
    ch_rounds = []
    while True:
        fx = ch.next_fixture()
        if not fx:
            break
        ch_rounds.append((fx['stage'], fx['round']))
        ch.record(2, 0)
        ch_matches += 1
        if ch_matches > 10:
            break
    out['champ'] = {'teams': len(ch.teams), 'groups': len(ch.groups),
                    'group_sizes': sorted({len(v) for v in ch.groups.values()}),
                    'my_matches': ch_matches,
                    'rounds': ch_rounds,
                    'champion_is_me': ch.champion == ch.my_id,
                    'ko_sizes': [len(r) for r in ch.ko],
                    'my_group_rows': len(ch.table_of(ch.group_of(ch.my_id)))}
    # تعادل في الخروج المغلوب: لازم يتحسم بركلات ترجيح معلنة، مش بعملة مخفية
    pen_runs = [lg.shootout(random.Random(i)) for i in range(400)]
    out['shootout'] = {'fair': round(sum(1 for a, b in pen_runs if a > b) / len(pen_runs), 2),
                       'no_draws': all(a != b for a, b in pen_runs)}
    g.champ = None
    g.open_champ()
    ch2 = g.champ
    drew = None
    guard = 0
    while guard < 12:
        guard += 1
        fx = ch2.next_fixture()
        if not fx:
            break
        res2 = ch2.record(3, 0) if fx['stage'] == 'group' else ch2.record(1, 1)
        if res2.get('pens'):
            drew = res2
            break
    out['champ_pens'] = {'pens': drew.get('pens') if drew else None,
                         'decided': bool(drew and (drew.get('advanced') or drew.get('eliminated')
                                                   or drew.get('champion') is not None))}
    # إنجاز البطولة: بيتفتح مرة واحدة، وبيبان في شاشة الإنجازات
    ach_test = {'got': {}}
    first = EX.grant(ach_test, 'champ_win', 'كسبت كأس الأبطال')
    second = EX.grant(ach_test, 'champ_win', 'كسبت كأس الأبطال')
    rows_ach = EX.achievement_rows(ach_test)
    out['cup_achievements'] = {
        'first': first, 'second': second,
        'shown': [r for r in rows_ach if 'كأس الأبطال' in r],
        'both_listed': sum(1 for r in rows_ach if 'كسبت الكأس' in r or 'كسبت كأس الأبطال' in r)}
    # الرجوع من الجدول: لازم يرجع لكأس الأبطال مش للموسم
    g.champ = ch
    g.open_champ()
    g.screen = 'champ'
    g.idx = 1
    g.activate()
    tbl_screen = g.screen
    g.activate()
    out['champ_back_nav'] = {'table_opened': tbl_screen, 'back_to': g.screen}
    # بعد ما تعدّي: يقول الدور الجاي والخصم
    said_next = []
    real_say = g.say
    g.champ = lg.ChampionsCup(g.champ_team_list(), g.team_obj()['id'])
    while True:
        fx = g.champ.next_fixture()
        if not fx or fx['stage'] != 'group':
            break
        g.champ.record(3, 0)
    g.say = lambda t: said_next.append(t)
    g.say_next_fixture('champ')
    g.say = real_say
    out['say_next_fixture'] = [t for t in said_next if t.startswith('اللي جاي')]
    g.save_progress()
    g4 = Game()
    out['progress_reload'] = {'season': bool(g4.season), 'cup': bool(g4.cup),
                              'champ': bool(g4.champ),
                              'champ_champion': (g4.champ.champion == g4.champ.my_id) if g4.champ else None,
                              'my_pos': (g4.season.my_position() or {}).get('pos'),
                              'cup_round': g4.cup.round_idx if g4.cup else None}
    g4.spk.close()
    g.progress.clear()
    # الكلام: الأنماط التلاتة، والحفظ
    out['voice_auto'] = g.spk.describe()
    g.spk.mode = 'game'; out['voice_forced_game'] = g.spk.describe()
    g.spk.mode = 'nvda'; out['voice_forced_nvda'] = g.spk.describe()
    g.spk.mode = 'auto'
    g.settings['crowd'] = 0.3
    g.settings['voice'] = 'game'
    g.save_settings()
    g2 = Game()
    out['persist'] = {'crowd': g2.settings['crowd'], 'voice': g2.settings['voice'],
                      'narrator': g2.spk.describe()}
    g2.spk.close()
    g.spk.close()
    # وصف الملعب زي اللي شايفه: التلث والناحية والمسافة والمدافعين والحارس
    _m = g.match
    _me = _m.controlled_player()
    _att = 1.0 if _m.my_goal_x < 0 else -1.0
    _me.x = _att * sim.HALF_X * 0.8
    _me.y = 9.0
    _m.ball['owner'] = _me
    _m.ball['x'] = _me.x
    _m.ball['y'] = _me.y
    _line = g.narrate_scene()
    out['narrate_line'] = _line
    out['narrate_third_ok'] = 'تلث الخصم' in _line
    out['narrate_flank_ok'] = 'على اليمين' in _line
    out['narrate_has_goal_dist'] = 'بينه وبين المرمى' in _line
    out['narrate_has_keeper'] = 'حارسهم' in _line
    out['narrate_key'] = ('narrate' in [k for k, _ in DEFAULT_KEYS])
    # الوصف التلقائي في اللحظات الكبيرة
    _was = g.settings.get('commentary')
    g.settings['commentary'] = True
    _lines = []
    _orig_comm = g.say_comm
    g.say_comm = lambda t, _o=_orig_comm: (_lines.append(t), _o(t))[1]
    g.narr_marks_done = set()
    g.screen = 'match'
    g.half_said = True
    _tot = g.match.minutes * 60.0
    for _f in (0.25, 0.75):
        g.match.clock = _tot * _f + 0.2
        for _ in range(3):
            g.update(1 / 60.0)
    g.say_comm = _orig_comm
    g.settings['commentary'] = _was
    out['narr_marks'] = sorted(g.narr_marks_done)
    out['narr_auto_lines'] = len([x for x in _lines if 'اللي شايف الملعب' in x])
    # صوت العرقلة: تسجيل جسم حقيقي، وبيتشغل في مكانها
    _plays = []
    _op = g.sfx.play
    g.sfx.play = lambda n, *a, **k: (_plays.append(n), _op(n, *a, **k))[1]
    g.screen = 'match'
    g.match.events.append(('tackle', 0, round(g.match.clock, 1), 10.0, 6.0))
    for _ in range(3):
        g.update(1 / 60.0)
    g.sfx.play = _op
    out['tackle_sounds'] = [x for x in _plays if x.startswith('tackle')]
    out['tackle_has_crowd'] = any(x.startswith('crowd') for x in _plays)
    # هوية صوت لكل فريق: كل فريق ليه جمهور بصوته، وبيسمع جوه المرمى وفي التلث الأخير
    try:
        g.start_match()
        g.screen = 'match'
        m = g.match
        g.fans_state = None
        for _ in range(300):
            g.update(1 / 60.0)
        ev = list(g.fans_state['events'])
        out['fans_kickoff'] = [e for e in ev if e[0] == 'kickoff']
        out['fans_kickoff_both'] = len([e for e in ev if e[0] == 'kickoff']) >= 2
        out['fans_two_teams'] = [g.fans_sound(m, 0), g.fans_sound(m, 1)]
        out['fans_pairs'] = [list(g.fans_pair(m, 0)), list(g.fans_pair(m, 1))]
        out['fans_distinct'] = out['fans_pairs'][0] != out['fans_pairs'][1]
        out['fans_goal_voice'] = g.fans_sound(m, 0, 'goal') == g.fans_pair(m, 0)[1]
        out['fans_stable'] = g.fans_sound(m, 0) == g.fans_sound(m, 0)
        att = 1.0 if m.my_goal_x < 0 else -1.0
        me = m.controlled_player()
        m.ball['owner'] = me
        me.x = att * sim.HALF_X * 0.8
        me.y = 0.0
        m.ball['x'] = me.x
        m.ball['y'] = 0.0
        g.fans_state['cool'] = 0.0
        for _ in range(6):
            g.update(1 / 60.0)
        third = [e for e in g.fans_state['events'] if e[0] == 'third']
        out['fans_third'] = third
        out['fans_third_uses_my_voice'] = bool(third) and third[-1][2] == g.fans_sound(m, 0)
        out['fans_pan'] = [round(g._fans_side_pan(0), 2), round(g._fans_side_pan(1), 2)]
        out['fans_pan_opposite'] = out['fans_pan'][0] == -out['fans_pan'][1]
    except Exception as exc:
        out['fans_error'] = repr(exc)
    # أهمية الجون: التعديل في آخر الماتش أهم بكتير من جون وانت كسبان برباعية
    try:
        class _Stub(object):
            pass
        imp = {}
        for tag, sc, clk in (('late_equaliser', [2, 2], 30 * 60 - 120),
                             ('equaliser_early', [2, 2], 600.0),
                             ('big_lead', [4, 0], 30 * 60 - 120),
                             ('trailing_by_one', [1, 2], 30 * 60 - 120)):
            st = _Stub()
            st.score = list(sc)
            st.minutes = 30
            st.clock = clk
            imp[tag] = g.goal_importance(st)
        out['goal_importance'] = imp
        out['goal_importance_ordered'] = imp['late_equaliser'] > imp['big_lead']
        out['goal_importance_late_gt_early'] = imp['late_equaliser'] > imp['equaliser_early']
    except Exception as exc:
        out['goal_importance_error'] = repr(exc)
    print(json.dumps(out, ensure_ascii=False))


def diag():
    """فحص سريع: كل حاجة بتتأكد لوحدها، والنتيجة في start-log.txt والشاشة."""
    lines = []
    lines.append('python ' + sys.version.replace('\n', ' '))
    lines.append('folder ' + BASE)
    lines.append('frozen ' + str(getattr(sys, 'frozen', False)))
    for name in ('pygame', 'numpy', 'soundfile', 'openal', 'accessible_output2',
                 'kora_sim', 'speech', 'dsp', 'league'):
        try:
            mod = __import__(name)
            ver = getattr(mod, '__version__', '')
            lines.append('OK   %-22s %s' % (name, ver))
        except Exception as exc:
            lines.append('FAIL %-22s %r' % (name, exc))
    try:
        pygame.mixer.pre_init(SR, -16, CHANNELS, 512)
        pygame.init()
        init = pygame.mixer.init(SR, -16, CHANNELS, 512)
        lines.append('mixer %r' % (pygame.mixer.get_init(),))
        pygame.quit()
    except Exception as exc:
        lines.append('FAIL mixer %r' % (exc,))
    for path in (os.path.join(BASE, 'sounds'), os.path.join(BASE, 'data', 'squads.json')):
        lines.append(('OK   ' if os.path.exists(path) else 'FAIL ') + path)
    # الاستريو: هل ملفات الجمهور فعلاً ستيريو مختلف اليمين عن الشمال؟
    try:
        import wave as _w
        for nm in ('crowd_wide.wav', 'crowd_2_wide.wav'):
            wp = os.path.join(SOUNDS, nm)
            if not os.path.exists(wp):
                lines.append('FAIL missing ' + nm)
                continue
            w = _w.open(wp, 'rb')
            ch, sr_, n_ = w.getnchannels(), w.getframerate(), w.getnframes()
            raw = w.readframes(min(n_, sr_))
            w.close()
            import struct as _st
            a = _st.unpack('<%dh' % (len(raw) // 2), raw)
            l, r = a[0::2], a[1::2]
            ml, mr = sum(l) / len(l), sum(r) / len(r)
            num = sum((l[i] - ml) * (r[i] - mr) for i in range(0, len(l), 9))
            dl = math.sqrt(sum((x - ml) ** 2 for x in l[::9]))
            dr = math.sqrt(sum((x - mr) ** 2 for x in r[::9]))
            corr = num / (dl * dr) if dl and dr else 1.0
            lines.append('OK   %-16s %dch %dHz corr %.3f' % (nm, ch, sr_, corr))
    except Exception as exc:
        lines.append('FAIL stereo check %r' % (exc,))
    # الكلام والمعلق
    try:
        sp = speechmod.Speech()
        lines.append('voice %s' % sp.describe())
        sp.close()
    except Exception as exc:
        lines.append('FAIL voice %r' % (exc,))
    try:
        cm = speechmod.Commentator()
        lines.append('commentator %s' % cm.describe())
        cm.close()
    except Exception as exc:
        lines.append('FAIL commentator %r' % (exc,))
    try:
        sp2 = speechmod.Speech()
        rep = sp2.report()
        for k in ('mode', 'using', 'nvda_dll', 'nvda_loaded', 'nvda_running',
                  'nvda_last_code', 'screen_reader', 'screen_reader_active', 'sapi_running'):
            lines.append('voice.%-20s %s' % (k, rep.get(k)))
        ok = sp2.say('اختبار الصوت')
        lines.append('voice.say_test %s' % ('ok' if ok else 'FAILED'))
        sp2.close()
    except Exception as exc:
        lines.append('FAIL voice test %r' % (exc,))
    report = '\n'.join(lines)
    filelog(report)
    try:
        print(report)
    except Exception:
        pass
    if os.name == 'nt' and '--diag-box' in sys.argv:
        fatal('كورة بالصوت: نتيجة الفحص', report[:900])
    return 0


def voice_test():
    """اختبار الصوت لوحده: بيجرب كل مسار ويكتب النتيجة، من غير ما يشغّل اللعبة."""
    lines = []
    sp = speechmod.Speech()
    rep = sp.report()
    lines.append('report ' + json.dumps(rep, ensure_ascii=False))
    for path in ('nvda', 'sr', 'sapi'):
        try:
            if path == 'nvda':
                ok = sp.nvda.say('اختبار إن فيدا')
            elif path == 'sr':
                ok = sp.sr.say('اختبار قارئ الشاشة')
            else:
                sp.sapi.ok = False
                sp.sapi.start()
                ok = sp.sapi.say('اختبار صوت اللعبة')
        except Exception as exc:
            ok = 'error %r' % (exc,)
        lines.append('%s -> %s' % (path, ok))
    lines.append('chosen ' + sp.backend_name())
    sp.close()
    report = '\n'.join(lines)
    filelog(report)
    try:
        print(report)
    except Exception:
        pass


def main():
    probe = '--probe' in sys.argv
    step('main start, probe=%s' % probe)
    # كلمة قبل أي حاجة تلمس جهاز الصوت: لو اتسمعت يبقى الصوت شغال،
    # ولو مفيش، المشكلة في مخرج الصوت نفسه مش في NVDA.
    pre = None
    try:
        pre = speechmod.SapiCom()
        if pre.ok:
            filelog('probe: SAPI ready before the mixer, voice=%s' % (pre.name or '?'))
            pre.say_sync('كورة بالصوت بتبدأ.')
            filelog('probe: spoke before the mixer')
        else:
            filelog('probe: SAPI not available before the mixer')
    except Exception as exc:
        filelog('probe: pre-mixer speech failed %r' % (exc,))
    step('mixer.pre_init')
    pygame.mixer.pre_init(SR, -16, CHANNELS, 512)
    step('pygame.init')
    pygame.init()
    step('mixer.init')
    dev = ''
    try:
        with open(os.path.join(BASE, 'settings.json'), encoding='utf-8') as fh:
            dev = (json.load(fh) or {}).get('audio_device') or ''
    except Exception:
        dev = ''
    if dev:
        try:
            pygame.mixer.init(SR, -16, CHANNELS, 512, devicename=dev)
            filelog('mixer opened on chosen device %r' % (dev,))
        except Exception as exc:
            filelog('chosen device %r failed (%r), using the default' % (dev, exc))
            pygame.mixer.init(SR, -16, CHANNELS, 512)
    else:
        pygame.mixer.init(SR, -16, CHANNELS, 512)
    step('mixer is %r' % (pygame.mixer.get_init(),))
    if probe and pre is not None and pre.ok:
        # الاختبار الحاسم: نقفل المكسر ونتكلم تاني، وبعدين نفتحه.
        try:
            pygame.mixer.quit()
            filelog('probe: mixer closed')
            pre.say_sync('قفلت الصوت ولسه بتكلم.')
            filelog('probe: spoke with the mixer closed')
            time.sleep(0.4)
            pygame.mixer.init(SR, -16, CHANNELS, 512)
            filelog('probe: mixer reopened %r' % (pygame.mixer.get_init(),))
            pre.say_sync('فتحت الصوت تاني.')
        except Exception as exc:
            filelog('probe: mixer test failed %r' % (exc,))
    step('display.set_mode')
    screen = pygame.display.set_mode((900, 600))
    pygame.display.set_caption('كورة بالصوت')
    screen.fill((0, 0, 0))
    pygame.display.flip()
    step('Game()')
    g = Game()
    step('sfx.load()')
    g.sfx.load()
    step('first speech')
    g.say('كورة بالصوت. النسخة ' + ar_num(int(open(os.path.join(BASE, 'version.txt')).read().split('.')[0])) + '.')
    g.startup_voice()
    g.say('الصوت شغال من ' + g.spk.describe() + '.')
    g.check_install_place()
    if not g.settings.get('first_run', False):
        g.open_first_run()
    else:
        g.announce_row()
    g.start_update_check()
    clock = pygame.time.Clock()
    while g.running:
        dt = clock.tick(60) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                g.running = False
            elif ev.type == pygame.KEYDOWN:
                if getattr(g, 'key_wait', False):
                    g.bind_key(ev.key)
                    continue
                if getattr(g, 'screen', '') == 'search' and g.search_type(ev):
                    continue
                if getattr(g, 'screen', '') == 'custom' and g.custom_type(ev):
                    continue
                if getattr(g, 'screen', '') == 'apikey' and g.apikey_type(ev):
                    continue
                k = g.action_for(ev.key)
                if k:
                    g.key_down(k)
            elif ev.type == pygame.KEYUP:
                k = g.action_for(ev.key)
                if k:
                    g.key_up(k)
        g.update(dt)
        g.tick_update()
        g.tick_update_check()
        if getattr(g, 'pending_test', 0) == 1 and time.time() >= getattr(g, 'test_at', 0.0):
            g.stereo_test_step()
    for _name, _obj in (('speech', getattr(g, 'spk', None)), ('commentator', getattr(g, 'comm', None)),
                        ('tones', getattr(g, 'tones', None)), ('bed', getattr(g, 'bed', None))):
        try:
            if _obj is not None and hasattr(_obj, 'close'):
                _obj.close()
        except Exception as exc:
            filelog('shutdown: %s close failed %r' % (_name, exc))
    try:
        if getattr(g, 'bed', None) is not None and hasattr(g.bed, 'stop'):
            g.bed.stop()
    except Exception as exc:
        filelog('shutdown: bed stop failed %r' % (exc,))
    up.clear_lock(BASE)
    pygame.quit()


if __name__ == '__main__':
    try:
        for i, a in enumerate(sys.argv):
            if a.startswith('--voice='):
                FORCE_VOICE = a.split('=', 1)[1].strip()
            elif a == '--voice' and i + 1 < len(sys.argv):
                FORCE_VOICE = sys.argv[i + 1].strip()
        if '--voice-test' in sys.argv:
            voice_test()
        elif '--diag' in sys.argv or '--diag-box' in sys.argv:
            diag()
        elif '--selftest' in sys.argv:
            selftest()
        else:
            main()
    except SystemExit:
        raise
    except BaseException:
        tb = traceback.format_exc()
        filelog(tb)
        fatal('كورة بالصوت: وقفت بسبب مشكلة',
              'The game stopped with an error:\n\n' + tb[-900:] + '\n\nLog: ' + LOGFILE)
        raise
