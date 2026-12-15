# -*- coding: utf-8 -*-
"""الكلام: NVDA لو شغال، وإلا صوت ويندوز نفسه.

- NVDA: عن طريق nvdaControllerClient64.dll المضمومة في الفولدر (ctypes، مفيش أي مكتبة).
- صوت اللعبة: SAPI عن طريق باورشل مخفي شغال في الخلفية (System.Speech).
- الإعدادات: تلقائي (NVDA لو شغال) / NVDA / صوت اللعبة.
"""
import os
import sys
import ctypes
import subprocess
import threading
import time

BASE = os.path.dirname(os.path.abspath(__file__))
LOG = []
LOG_FILE = os.path.join(BASE, 'speech-log.txt')
LOG_HOOK = None          # kora.py بيحطها عشان كل سطر يروح للوج الرئيسي كمان


def log(msg):
    LOG.append(msg)
    if len(LOG) > 200:
        del LOG[0]
    line = '[speech] ' + str(msg)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as fh:
            fh.write(line + '\n')
    except Exception:
        pass
    if LOG_HOOK:
        try:
            LOG_HOOK(line)
        except Exception:
            pass


class NvdaBackend:
    """NVDA عن طريق الـ DLL الرسمية."""

    def __init__(self):
        self.ok = False
        self.dll = None
        self.dll_name = ''
        self.last_code = None
        self.hung = False
        self.spoken = 0
        self.failed = 0
        if not sys.platform.startswith('win'):
            log('nvda: not windows, skipped')
            return
        for name in ('nvdaControllerClient64.dll', 'nvdaControllerClient32.dll'):
            path = os.path.join(BASE, name)
            if not os.path.exists(path):
                log('nvda: %s not in folder' % name)
                continue
            try:
                dll = ctypes.WinDLL(path)
                dll.nvdaController_testIfRunning.restype = ctypes.c_long
                dll.nvdaController_speakText.argtypes = [ctypes.c_wchar_p]
                dll.nvdaController_speakText.restype = ctypes.c_long
                dll.nvdaController_cancelSpeech.restype = ctypes.c_long
                self.dll = dll
                self.dll_name = name
                self.ok = True
                log('nvda: loaded %s (%d bytes, 64-bit=%s)' % (
                    name, os.path.getsize(path), sys.maxsize > 2**32))
                return
            except Exception as exc:
                log('nvda: %s failed to load: %r' % (name, exc))
        log('nvda: no controller dll could be loaded')

    def running(self):
        if not self.ok:
            return False
        try:
            code = self.dll.nvdaController_testIfRunning()
            if code != 0:
                log('nvda: testIfRunning -> %d (not running)' % code)
            return code == 0
        except Exception as exc:
            log('nvda: testIfRunning raised %r' % (exc,))
            return False

    TIMEOUT = 1.5

    def _call(self, fn, *args):
        """بينادي دالة NVDA في ثريد لوحده، عشان لو NVDA علّق اللعبة ماتعلّقش معاه."""
        import threading
        box = {}

        def run():
            try:
                box['v'] = fn(*args)
            except BaseException as exc:
                box['e'] = exc

        th = threading.Thread(target=run, daemon=True)
        th.start()
        th.join(self.TIMEOUT)
        if th.is_alive():
            return 'hung'
        if 'e' in box:
            raise box['e']
        return box['v']

    def say(self, text, interrupt=False):
        if not self.ok or self.hung:
            return False
        try:
            if interrupt:
                self._call(self.dll.nvdaController_cancelSpeech)
            code = self._call(self.dll.nvdaController_speakText, text)
            if code == 'hung':
                self.hung = True
                self.failed += 1
                log('nvda: speakText did not answer in %.1fs, NVDA is stuck - leaving NVDA' % self.TIMEOUT)
                return False
            self.last_code = code
            if code == 0:
                self.spoken += 1
                if self.spoken <= 5 or self.spoken % 50 == 0:
                    log('nvda: speakText ok (%d spoken)' % self.spoken)
                return True
            self.failed += 1
            log('nvda: speakText returned %d (failed %d)' % (code, self.failed))
            return False
        except Exception as exc:
            log('nvda: speakText raised %r' % (exc,))
            return False

    def stop(self):
        if self.ok and not self.hung:
            try:
                self._call(self.dll.nvdaController_cancelSpeech)
            except Exception:
                pass


class ScreenReaderBackend:
    """قارئ الشاشة: NVDA أو JAWS أو غيره عن طريق accessible_output2."""

    def __init__(self):
        self.ok = False
        self.out = None
        self.name = ''
        self.active = False
        try:
            from accessible_output2.outputs.auto import Auto
            self.out = Auto()
            try:
                self.name = type(self.out.output).__name__
            except Exception:
                self.name = 'screen reader'
            # ok بس لو فيه قارئ شاشة فعلاً شغال، مش بس المكتبة اتحمّلت
            try:
                inner = self.out.output
                self.active = bool(inner.is_active()) if hasattr(inner, 'is_active') else True
            except Exception as exc:
                log('screen reader is_active failed: %r' % (exc,))
                self.active = False
            self.ok = self.active
            log('screen reader: %s active=%s' % (self.name, self.active))
        except Exception as exc:
            log('screen reader off: %s' % exc)

    def say(self, text, interrupt=False):
        if not self.ok:
            return False
        try:
            self.out.speak(text, interrupt=bool(interrupt))
            return True
        except Exception as exc:
            log('sr speak fail: %s' % exc)
            self.ok = False
            return False

    def stop(self):
        if not self.ok:
            return
        try:
            self.out.silence()
        except Exception:
            try:
                self.out.stop()
            except Exception:
                pass


class SapiBackend:
    """صوت ويندوز: باورشل مخفي، سطر لكل جملة، بيختار صوت عربي لو موجود."""

    PS = (
        "Add-Type -AssemblyName System.Speech;"
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer;"
        "$s.Rate = %d; $s.Volume = %d;"
        "$want = '%s';"
        "$v = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like ($want + '*') };"
        "if (-not $v) { $v = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like 'ar*' } };"
        "if ($v) { $s.SelectVoice($v[0].VoiceInfo.Name) };"
        "[Console]::Error.WriteLine('VOICE:' + $s.Voice.VoiceName + ' CULTURE:' + $s.Voice.Culture.Name);"
        "while ($true) { $line = [Console]::In.ReadLine();"
        " if ($line -eq $null) { break }"
        " if ($line -eq '') { continue }"
        " if ($line -eq '__STOP__') { $s.SpeakAsyncCancelAll(); continue }"
        " $s.Speak($line) }"
    )

    def __init__(self, rate=0, volume=100, culture='ar'):
        self.ok = False
        self.proc = None
        self.rate = rate
        self.volume = volume
        self.culture = culture
        if not sys.platform.startswith('win'):
            return
        self.start()

    def start(self):
        try:
            creation = 0x08000000
            self.errfile = open(os.path.join(BASE, 'sapi-voice.log'), 'a', encoding='utf-8')
            self.proc = subprocess.Popen(
                ['powershell', '-NoProfile', '-NonInteractive', '-Command',
                 self.PS % (self.rate, self.volume, self.culture)],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=self.errfile,
                creationflags=creation, encoding='utf-8', errors='replace')
            self.ok = True
            log('sapi: started pid %s rate %s volume %s lang %s' % (self.proc.pid, self.rate, self.volume, self.culture))
        except Exception as exc:
            self.ok = False
            log('sapi off: %s' % exc)

    def set_rate(self, rate):
        """سرعة الكلام: بنعيد تشغيل العملية بالإعداد الجديد."""
        if rate == self.rate:
            return
        self.rate = rate
        self.close()
        self.ok = False
        if sys.platform.startswith('win'):
            self.start()

    def set_culture(self, culture):
        """لغة الصوت: بنعيد تشغيل العملية بصوت اللغة الجديدة."""
        culture = (culture or 'ar')[:2]
        if culture == self.culture:
            return
        self.culture = culture
        self.close()
        self.ok = False
        if sys.platform.startswith('win'):
            self.start()

    def set_volume(self, volume):
        """مستوى صوت المعلق: من ٠ لـ ١٠٠."""
        volume = int(max(0, min(100, volume)))
        if volume == self.volume:
            return
        self.volume = volume
        self.close()
        self.ok = False
        if sys.platform.startswith('win'):
            self.start()

    def alive(self):
        return bool(self.ok and self.proc and self.proc.poll() is None)

    def say(self, text, interrupt=False):
        if not self.alive():
            if self.ok and self.proc and self.proc.poll() is not None:
                log('sapi: process exited with %s, restarting once' % self.proc.poll())
                self.ok = False
                self.start()
            if not self.alive():
                return False
        try:
            if interrupt:
                self.proc.stdin.write('__STOP__\n')
            self.proc.stdin.write(text.replace('\n', ' ') + '\n')
            self.proc.stdin.flush()
            return True
        except Exception as exc:
            log('sapi write fail: %s' % exc)
            self.ok = False
            return False

    def stop(self):
        if self.ok:
            try:
                self.proc.stdin.write('__STOP__\n')
                self.proc.stdin.flush()
            except Exception:
                pass

    def close(self):
        if self.proc:
            try:
                self.proc.stdin.close()
                self.proc.terminate()
            except Exception:
                pass


class Speech:
    """واجهة واحدة للكلام، ومستحيل تسكت من غير ما تقول ليه.

    الترتيب: NVDA لو شغال (بنشوف كود الإرجاع)، وبعده قارئ الشاشة عن طريق
    accessible_output2، وبعده صوت اللعبة. أي مسار بيرجّع فشل بيتخطّى فوراً
    لللي بعده، وكل حاجة بتتكتب في start-log.txt.
    """

    MODES = ['auto', 'sr', 'game']

    def __init__(self, mode='auto'):
        if mode == 'nvda':
            mode = 'sr'
        self.mode = mode if mode in self.MODES else 'auto'
        self.sr = ScreenReaderBackend()
        self.nvda = NvdaBackend()
        self.sapi_com = SapiCom()
        self.sapi = SapiBackend()
        self.piper = PiperBackend()
        self.last = ''
        self.last_check = 0.0
        self.nvda_running = False
        self.rate_index = 1
        self.language = 'ar'
        self.path = None
        self.failures = {'nvda': 0, 'sr': 0, 'sapi': 0}
        self._check(force=True)
        log('speech: mode=%s nvda=%s sr=%s sapi=%s' % (
            self.mode, self.nvda_running, self.sr.name if self.sr.ok else 'off',
            'on' if self.sapi.ok else 'off'))

    def _check(self, force=False):
        now = time.time()
        if not force and now - self.last_check < 2.0:
            return
        self.last_check = now
        self.nvda_running = self.nvda.running()

    DEMOTE_AFTER = 3

    def order(self):
        """المسارات اللي هنجربها بالترتيب، من الأفضل للأسوأ.

        أي مسار فشل ٣ مرات بيتشال من الترتيب، عشان مانفضلش نحاول نكلم NVDA
        وهو مش بيرد في كل جملة.
        """
        if self.mode == 'game':
            paths = ['sapi', 'sr', 'nvda', 'piper']
        elif self.mode == 'sr':
            paths = ['nvda', 'sr', 'sapi', 'piper']
        else:
            self._check()
            if self.nvda_running:
                paths = ['nvda', 'sr', 'sapi', 'piper']
            elif self.sr.ok:
                paths = ['sr', 'nvda', 'sapi', 'piper']
            else:
                paths = ['sapi', 'nvda', 'sr', 'piper']
        alive = [p for p in paths if self.failures.get(p, 0) < self.DEMOTE_AFTER]
        return alive or paths[-1:]

    def backend_name(self):
        if self.path:
            return self.path
        return self.order()[0]

    def describe(self):
        b = self.backend_name()
        if b == 'nvda':
            return 'NVDA'
        if b == 'sr':
            return 'قارئ الشاشة'
        if b == 'piper':
            return 'الصوت المضموم'
        return 'صوت اللعبة'

    def _speak(self, path, text, interrupt):
        if path == 'nvda':
            return self.nvda.say(text, interrupt)
        if path == 'sr':
            return self.sr.say(text, interrupt)
        if path == 'piper':
            return self.piper.say(text, interrupt)
        # صوت اللعبة: الأول من جوه اللعبة، وبعده باورشل
        if self.sapi_com.say(text, interrupt):
            return True
        return self.sapi.say(text, interrupt)

    def say(self, text, interrupt=False):
        if not text:
            return False
        self.last = text
        for path in self.order():
            if self._speak(path, text, interrupt):
                if path != self.path:
                    log('speech: now speaking through %s' % path)
                    self.path = path
                return True
            self.failures[path] = self.failures.get(path, 0) + 1
            log('speech: %s failed (%d times), trying next' % (path, self.failures[path]))
        log('speech: EVERY PATH FAILED, could not say: %s' % text[:120])
        return False

    def report(self):
        """تشخيص كامل لصوت اللعبة، بيتكتب في اللوج وبيتعرض في --diag."""
        self._check(force=True)
        return {
            'mode': self.mode,
            'using': self.describe(),
            'nvda_dll': self.nvda.dll_name or 'none',
            'nvda_loaded': self.nvda.ok,
            'nvda_running': self.nvda_running,
            'nvda_last_code': self.nvda.last_code,
            'nvda_spoken': self.nvda.spoken,
            'nvda_failed': self.nvda.failed,
            'screen_reader': self.sr.name if self.sr.ok else 'off',
            'screen_reader_active': self.sr.ok,
            'sapi_com': self.sapi_com.alive(),
            'sapi_com_voice': getattr(self.sapi_com, 'name', ''),
            'sapi_running': self.sapi.alive(),
            'sapi_language': getattr(self.sapi, 'culture', ''),
            'failures': dict(self.failures),
        }

    RATE_MAP = [-2, 0, 3]     # بطيء، عادي، سريع

    def set_language(self, code):
        """لغة كلام اللعبة: بيختار صوت ويندوز اللي بنفس اللغة."""
        code = (code or 'ar')[:2]
        self.language = code
        self.sapi_com.set_culture(code)
        self.sapi.set_culture(code)

    def set_rate(self, index):
        self.rate_index = max(0, min(2, int(index)))
        self.sapi_com.set_rate(self.RATE_MAP[self.rate_index])
        self.sapi.set_rate(self.RATE_MAP[self.rate_index])

    def stop(self):
        """بس المسار اللي بيتكلم فعلاً هو اللي بيتقفل، عشان مانسكتش NVDA وهو مش بيتكلم."""
        if self.path == 'sr':
            self.sr.stop()
        elif self.path == 'nvda':
            self.nvda.stop()
        self.sapi_com.stop()
        self.sapi.stop()

    def close(self):
        try:
            self.sapi_com.close()
        except Exception:
            pass
        self.sapi.close()


class PiperBackend:
    """صوت مضموم جوه اللعبة: محرك كلام محلي، من غير إنترنت ولا حساب ولا تثبيت.

    العملية بتشتغل مرة واحدة (مش عملية لكل جملة)، وبتقرا سطر لكل جملة من
    الـstdin، وبتكتب ملف WAV لكل جملة وبتطبع مساره على الـstdout، واللعبة
    بتشغله أول ما يظهر. المحرك والموديل جوه فولدر اللعبة نفسه.
    """

    def __init__(self, folder=None, voice=None, rate=1.0):
        self.ok = False
        self.proc = None
        self.folder = folder or os.path.join(BASE, 'piper')
        self.voice = voice or os.path.join(BASE, 'voice', 'ar_JO-kareem-low.onnx')
        self.rate = rate
        self.outdir = os.path.join(BASE, 'piper-out')
        self.binary = self._binary()
        self.channel = None
        self.spoken = 0
        self.played = 0
        self.last_ms = 0
        self._q = []
        self._lock = threading.Lock()
        if not self.binary:
            log('piper: المحرك مش موجود في %s' % self.folder)
            return
        if not os.path.exists(self.voice):
            # المحرك موجود والموديل لسه. مفيش تنزيل من نفسه: التنزيل بيتطلب
            # لما اللاعب يختار صوت المعلق المضموم بنفسه. قبل كده اللعبة كانت
            # بتحاول تنزّل ٦٣ ميجا في الخلفية على جهاز باسام، واللعبة بقت تقيلة
            # وصوت الملعب بيتخنق. الافتراضي بقى قارئ الشاشة.
            log('piper: الموديل مش موجود — مستني ما اللاعب يختار الصوت المضموم')
            self.ready = False
            return
        self.ready = True
        self.start()

    def _binary(self):
        for name in ('piper.exe', 'piper'):
            path = os.path.join(self.folder, name)
            if os.path.exists(path):
                return path
        return None

    VOICE_URL = ('https://huggingface.co/rhasspy/piper-voices/resolve/main/ar/ar_JO/'
                 'kareem/low/ar_JO-kareem-low.onnx')
    VOICE_CFG_URL = VOICE_URL + '.json'

    def piper_ready(self):
        """المحرك شغال والموديل موجود؟ من غير أي انتظار أو شبكة."""
        try:
            return bool(getattr(self, 'ok', False) and os.path.exists(self.voice))
        except Exception:
            return False

    def fetch_voice(self, done=None):
        """الموديل بيتنزّل مرة واحدة من مشروع piper الرسمي، مش بيتوزع مع اللعبة."""
        def _run():
            try:
                import urllib.request
                os.makedirs(os.path.dirname(self.voice), exist_ok=True)
                for url, dst in ((self.VOICE_URL, self.voice),
                                 (self.VOICE_CFG_URL, self.voice + '.json')):
                    if os.path.exists(dst):
                        continue
                    log('piper: بينزّل %s' % os.path.basename(dst))
                    tmp = dst + '.part'
                    with urllib.request.urlopen(url, timeout=180) as r, open(tmp, 'wb') as fh:
                        while True:
                            chunk = r.read(1 << 16)
                            if not chunk:
                                break
                            fh.write(chunk)
                    os.replace(tmp, dst)
                log('piper: الموديل نزل %s' % self.voice)
                self.start()
            except Exception as exc:
                log('piper: تنزيل الموديل فشل: %r' % (exc,))
            if done:
                try:
                    done()
                except Exception:
                    pass
        threading.Thread(target=_run, daemon=True).start()

    def start(self):
        try:
            os.makedirs(self.outdir, exist_ok=True)
            env = dict(os.environ)
            data = os.path.join(self.folder, 'espeak-ng-data')
            if os.path.isdir(data):
                env['ESPEAK_DATA_PATH'] = data
            kw = {}
            if sys.platform.startswith('win'):
                kw['creationflags'] = 0x08000000
            self.errfile = open(os.path.join(BASE, 'piper-voice.log'), 'a', encoding='utf-8')
            self.proc = subprocess.Popen(
                [self.binary, '-m', self.voice, '-d', self.outdir, '-q',
                 '--espeak_data', data, '--length_scale', '%.2f' % self.rate],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.errfile,
                env=env, encoding='utf-8', errors='replace', bufsize=1, **kw)
            threading.Thread(target=self._reader, daemon=True).start()
            self.ok = True
            log('piper: شغال pid %s موديل %s' % (self.proc.pid, os.path.basename(self.voice)))
        except Exception as exc:
            self.ok = False
            log('piper off: %s' % exc)

    def _reader(self):
        """كل سطر على الـstdout = مسار ملف جملة جاهزة."""
        try:
            for line in self.proc.stdout:
                path = (line or '').strip()
                if not path:
                    continue
                with self._lock:
                    self._q.append(path)
                self._drain()
        except Exception as exc:
            log('piper reader stopped: %r' % (exc,))
        self.ok = False

    def _drain(self):
        while True:
            with self._lock:
                if not self._q:
                    return
                path = self._q.pop(0)
            self._play(path)

    def _play(self, path):
        try:
            import pygame
            if not pygame.mixer.get_init():
                return
            snd = pygame.mixer.Sound(path)
            self.channel = snd.play()
            self.played += 1
        except Exception as exc:
            log('piper play failed: %r' % (exc,))
        finally:
            try:
                os.remove(path)
            except Exception:
                pass

    def say(self, text, interrupt=False):
        if not self.ok or self.proc is None or self.proc.poll() is not None:
            return False
        text = (text or '').strip().replace('\n', ' ')
        if not text:
            return False
        try:
            t0 = time.time()
            if interrupt:
                self.stop_audio()
            self.proc.stdin.write(text + '\n')
            self.proc.stdin.flush()
            self.spoken += 1
            self.last_ms = int((time.time() - t0) * 1000)
            return True
        except Exception as exc:
            log('piper say failed: %r' % (exc,))
            self.ok = False
            return False

    def stop_audio(self):
        try:
            if self.channel is not None:
                self.channel.stop()
                self.channel = None
        except Exception:
            pass

    def set_rate(self, rate):
        if abs(rate - self.rate) < 0.01:
            return
        self.rate = rate
        self.close()
        self.start()

    def close(self):
        self.ok = False
        try:
            if self.proc is not None:
                self.proc.stdin.close()
                self.proc.terminate()
        except Exception:
            pass
        self.proc = None


class SapiCom:
    """صوت ويندوز من جوه اللعبة نفسها، من غير باورشل.

    باورشل كان بيفشل على جهازه، فالمعلق وكل الصوت الاحتياطي كانوا بيسكتوا.
    ده بيستخدم comtypes (مضموم في الفولدر) وبيكلم SAPI مباشرة.
    """

    SVSF_ASYNC = 1
    SVSFPURGE = 2

    def __init__(self, rate=0, volume=100, culture='ar', voice_desc=''):
        self.ok = False
        self.voice = None
        self.rate = rate
        self.volume = volume
        self.culture = culture
        self.voice_desc = voice_desc or ''
        self.name = ''
        if not sys.platform.startswith('win'):
            log('sapi-com: not windows, skipped')
            return
        self.start()

    def start(self):
        try:
            import comtypes.client
            self.voice = comtypes.client.CreateObject('SAPI.SpVoice')
            self.apply()
            self.ok = True
            log('sapi-com: ready voice=%s culture=%s' % (self.name, self.culture))
        except Exception as exc:
            self.ok = False
            log('sapi-com: failed %r' % (exc,))

    def _pick_voice(self):
        try:
            voices = self.voice.GetVoices()
            want = (self.culture or 'ar')[:2].lower()
            chosen = None
            # صوت مطلوب بالاسم: المعلق التاني بيتكلم بصوت تاني غير الأول
            if self.voice_desc:
                for i in range(voices.Count):
                    tok = voices.Item(i)
                    try:
                        desc = tok.GetDescription()
                    except Exception:
                        desc = ''
                    if desc.strip().lower() == self.voice_desc.strip().lower():
                        chosen = (tok, desc)
                        break
            for i in range(voices.Count):
                if chosen is not None:
                    break
                tok = voices.Item(i)
                try:
                    desc = tok.GetDescription()
                except Exception:
                    desc = ''
                low = desc.lower()
                if want in low or (want == 'ar' and ('arab' in low or 'ar-' in low)):
                    chosen = (tok, desc)
                    break
            if chosen is None and voices.Count:
                tok = voices.Item(0)
                try:
                    chosen = (tok, tok.GetDescription())
                except Exception:
                    chosen = (tok, '')
            if chosen:
                self.voice.Voice = chosen[0]
                self.name = chosen[1]
        except Exception as exc:
            log('sapi-com: voice pick failed %r' % (exc,))

    def apply(self):
        try:
            self.voice.Rate = int(max(-10, min(10, self.rate)))
        except Exception:
            pass
        try:
            self.voice.Volume = int(max(0, min(100, self.volume)))
        except Exception:
            pass
        self._pick_voice()

    def alive(self):
        return bool(self.ok and self.voice is not None)

    def say(self, text, interrupt=False):
        if not self.alive():
            if not self.ok:
                self.start()
            if not self.alive():
                return False
        try:
            flags = self.SVSF_ASYNC | (self.SVSFPURGE if interrupt else 0)
            self.voice.Speak(text.replace('\n', ' '), flags)
            return True
        except Exception as exc:
            log('sapi-com: speak failed %r' % (exc,))
            self.ok = False
            return False

    def say_sync(self, text):
        """بيتكلم ويستنى لحد ما يخلص.

        بنستخدمه في أول اللعبة قبل ما نفتح جهاز الصوت، عشان نعرف إذا كان
        الصوت نفسه شغال ولا لأ، من غير ما المكسر يكون لامس الجهاز.
        """
        if not self.alive():
            if not self.ok:
                self.start()
            if not self.alive():
                return False
        try:
            self.voice.Speak(str(text).replace('\n', ' '), 0)
            return True
        except Exception as exc:
            log('sapi-com: sync speak failed %r' % (exc,))
            self.ok = False
            return False

    def stop(self):
        try:
            self.voice.Speak('', self.SVSFPURGE | self.SVSF_ASYNC)
        except Exception:
            pass

    def set_rate(self, rate):
        self.rate = rate
        if self.alive():
            self.apply()

    def set_volume(self, volume):
        self.volume = int(max(0, min(100, volume)))
        if self.alive():
            self.apply()

    def set_culture(self, culture):
        culture = (culture or 'ar')[:2]
        if culture == self.culture:
            return
        self.culture = culture
        if self.alive():
            self.apply()

    def close(self):
        self.voice = None
        self.ok = False


def _measure_wav(path):
    """طول الملف ومستواه، من غير أي مكتبة صوتية خارجية."""
    import wave
    import struct
    with wave.open(path, 'rb') as wf:
        frames = wf.getnframes()
        rate = wf.getframerate() or 1
        width = wf.getsampwidth()
        raw = wf.readframes(frames)
    seconds = frames / float(rate)
    peak = 0
    total = 0.0
    count = 0
    if width == 2:
        for (v,) in struct.iter_unpack('<h', raw[:len(raw) - (len(raw) % 2)]):
            a = v if v >= 0 else -v
            if a > peak:
                peak = a
            total += float(v) * v
            count += 1
    elif width == 1:
        for (v,) in struct.iter_unpack('<B', raw):
            v = v - 128
            a = v if v >= 0 else -v
            if a > peak:
                peak = a
            total += float(v) * v
            count += 1
    rms = (total / count) ** 0.5 if count else 0.0
    return {'seconds': round(seconds, 2), 'peak': int(peak), 'rms': round(rms, 1)}


def list_sapi_voices():
    """أصوات ويندوز المتاحة على الجهاز ده، ومنها اللي بيتكلم عربي.

    ليه: اللعبة كانت بتاخد أول صوت عربي وتقف. عشان يبقى فيه أكتر من معلق
    لازم نعرف الأصوات الموجودة كلها ونسمّيها للاعب، مش نفترض.
    """
    out = []
    if not sys.platform.startswith('win'):
        return out
    try:
        import comtypes.client
        try:
            import comtypes
            comtypes.CoInitialize()
        except Exception:
            pass
        voice = comtypes.client.CreateObject('SAPI.SpVoice')
        toks = voice.GetVoices()
        for i in range(getattr(toks, 'Count', 0)):
            tok = toks.Item(i)
            desc = ''
            try:
                desc = tok.GetDescription() or ''
            except Exception:
                desc = ''
            lang = 0
            try:
                lang = int(tok.GetAttribute('Language'))
            except Exception:
                lang = 0
            # العربية: لغة SAPI الأساسية ٠١، أو الاسم نفسه بيقول عربي
            arabic = (lang & 0x3FF) == 0x01 or ('arab' in desc.lower())
            out.append({'index': i, 'desc': desc, 'language': lang,
                        'arabic': bool(arabic)})
    except Exception as exc:
        log('voice list failed %r' % (exc,))
    return out


class OnlineVoice:
    """تعليق أونلاين اختياري بمفتاح المستخدم نفسه.

    مفيش مفتاح = مفيش أي اتصال بالنت خالص. لو المستخدم حط مفتاحه، الجمل
    بتتبعت لـGemini TTS وترجع WAV بيتشغل زي أي صوت تاني. أي فشل بيرجع False
    واللعبة بتكمل بالصوت المضموم.
    """

    URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
    MODEL = 'gemini-3.8-flash-tts'
    VOICE = 'Kore'

    def __init__(self, key='', language='ar'):
        self.key = (key or '').strip()
        self.language = (language or 'ar')[:2]
        self.channel = None
        self.ok = bool(self.key)
        self.last_error = ''
        self.calls = 0

    def set_key(self, key):
        self.key = (key or '').strip()
        self.ok = bool(self.key)

    def _body(self, text):
        return {
            'model': self.MODEL,
            'input': [{'type': 'user_input', 'content': [
                {'type': 'text', 'text': text,
                 'annotations': [{'type': 'speech_metadata',
                                  'style': 'football commentator, excited'}]}]}],
            'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': self.VOICE}]},
        }

    def _fetch(self, text):
        """بيرجع (مسار ملف WAV، رسالة خطأ)."""
        import json as _json, base64 as _b64, tempfile, urllib.request
        try:
            req = urllib.request.Request(
                self.URL, data=_json.dumps(self._body(text)).encode('utf-8'), method='POST',
                headers={'Content-Type': 'application/json', 'x-goog-api-key': self.key})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = _json.loads(r.read().decode('utf-8', 'replace'))
        except Exception as exc:
            return (None, str(exc)[:180])
        raw = None
        for step in (data.get('steps') or []):
            for c in (step.get('content') or []):
                if isinstance(c, dict) and c.get('data'):
                    raw = c['data']
                    break
            if raw:
                break
        if not raw:
            return (None, 'no audio in response')
        try:
            blob = _b64.b64decode(raw)
        except Exception as exc:
            return (None, 'bad audio: %r' % (exc,))
        path = os.path.join(tempfile.gettempdir(), 'kora-online-%d.wav' % int(time.time() * 1000))
        with open(path, 'wb') as fh:
            fh.write(blob)
        return (path, '')

    def test(self, text='التعليق الأونلاين شغال.'):
        path, err = self._fetch(text)
        self.last_error = err
        if path:
            try:
                os.remove(path)
            except Exception:
                pass
        return (bool(path), err)

    def say(self, text, interrupt=False):
        if not self.ok or not (text or '').strip():
            return False
        def _run():
            path, err = self._fetch(text)
            if not path:
                self.last_error = err
                log('online voice failed: %s' % err)
                return
            try:
                import pygame
                if not pygame.mixer.get_init():
                    return
                snd = pygame.mixer.Sound(path)
                if interrupt and self.channel is not None:
                    try:
                        self.channel.stop()
                    except Exception:
                        pass
                self.channel = snd.play()
                self.calls += 1
            except Exception as exc:
                self.last_error = repr(exc)
            finally:
                try:
                    os.remove(path)
                except Exception:
                    pass
        threading.Thread(target=_run, daemon=True).start()
        return True

    def stop(self):
        try:
            if self.channel is not None:
                self.channel.stop()
        except Exception:
            pass


class Commentator:
    """المعلق: طبقة صوت لوحدها، مش قارئ الشاشة، وبمستوى صوت مستقل.

    بيروح لـ SAPI من جوه اللعبة (comtypes)، ولو فشل بيروح لباورشل، ولو الاتنين
    فشلوا بيسكت ويقول إنه مقفول في التشخيص بدل ما يفضل سر.
    """

    def __init__(self, volume=0.8, language='ar', voice_desc=''):
        self.volume = float(max(0.0, min(1.0, volume)))
        self.language = (language or 'ar')[:2]
        self.voice_desc = voice_desc or ''
        self.online = OnlineVoice(language=self.language)
        self.com = SapiCom(rate=0, volume=int(self.volume * 100), culture=self.language,
                           voice_desc=self.voice_desc)
        self.ps = None
        if not self.com.ok:
            self.ps = SapiBackend(rate=0, volume=int(self.volume * 100), culture=self.language)
        self.piper = PiperBackend()

    def piper_ready(self):
        """المعلق المضمون جاهز؟ (كان بينادي دالة مش موجودة، فالتعليق ماكانش بيشتغل)"""
        pb = getattr(self, 'piper', None)
        try:
            return bool(pb is not None and pb.piper_ready())
        except Exception:
            return False

    def fetch_voice(self, done=None):
        pb = getattr(self, 'piper', None)
        if pb is None:
            return None
        return pb.fetch_voice(done)

    def _render_piper(self, text, path=None):
        """جملة التعليق بصوت piper المضمون، ملف WAV، من غير شبكة."""
        pb = getattr(self, 'piper', None)
        if pb is None or not self.piper_ready():
            return None
        data = os.path.join(pb.folder, 'espeak-ng-data')
        path = path or os.path.join(os.environ.get('TEMP', '.'), 'kora-comm-piper.wav')
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            pass
        env = dict(os.environ)
        if os.path.isdir(data):
            env['ESPEAK_DATA_PATH'] = data
        kw = {}
        if sys.platform.startswith('win'):
            kw['creationflags'] = 0x08000000
        try:
            p = subprocess.run([pb.binary, '-m', pb.voice, '-f', path,
                                '--espeak_data', data,
                                '--length_scale', '%.2f' % getattr(pb, 'rate', 1.0)],
                               input=str(text).encode('utf-8'), capture_output=True,
                               timeout=15, env=env, **kw)
        except Exception as exc:
            log('comm piper render failed %r' % (exc,))
            return None
        try:
            if not os.path.exists(path) or os.path.getsize(path) < 1000:
                log('comm piper render: no file %r' % ((getattr(p, 'stderr', b'') or b'')[-160:],))
                return None
        except Exception:
            return None
        try:
            info = _measure_wav(path)
        except Exception:
            info = {}
        if info and (info.get('peak', 0) < 300 or info.get('seconds', 0) < 0.15):
            log('comm piper render: silent %r' % (info,))
            return None
        self.last_render = info
        self.last_backend = 'piper'
        return path

    def voice_name(self):
        """اسم الصوت اللي بيتكلم بيه فعلاً (من SAPI نفسه، مش من الإعدادات)."""
        try:
            return self.com.name or ''
        except Exception:
            return ''

    def set_voice(self, desc):
        """تغيير صوت المعلق بالاسم. بيرجع True لو الصوت اتغيّر فعلاً."""
        desc = desc or ''
        self.voice_desc = desc
        try:
            self.com.voice_desc = desc
            self.com.apply()
            got = (self.com.name or '')
            return bool(desc) and got.strip().lower() == desc.strip().lower()
        except Exception as exc:
            log('set_voice failed %r' % (exc,))
            return False

    def _backend(self):
        if self.com.ok:
            return self.com
        if self.ps is not None:
            if not self.ps.ok:
                self.ps.start()
            return self.ps
        return None

    def set_online_key(self, key):
        """مفتاح التعليق الأونلاين بتاع المستخدم نفسه. فاضي = مقفول."""
        try:
            self.online.set_key(key)
            return self.online.ok
        except Exception:
            return False

    def say(self, text, interrupt=False):
        if not text or self.volume <= 0.01:
            return False
        # لو المستخدم حط مفتاحه، التعليق بيروح للصوت الأونلاين الأول
        if self.online is not None and self.online.ok and self.online.say(text, interrupt):
            return True
        b = self._backend()
        if b is None:
            return False
        return b.say(text, interrupt)

    def set_language(self, code):
        code = (code or 'ar')[:2]
        if code == self.language:
            return
        self.language = code
        self.com.set_culture(code)
        if self.ps is not None:
            self.ps.set_culture(code)

    def set_rate(self, rate):
        """سرعة كلام المعلق لوحده، من -2 لـ +2."""
        self.rate = int(max(-2, min(2, rate)))
        try:
            self.com.set_rate(int(max(-2, min(2, rate))))
            if self.ps is not None:
                self.ps.set_rate(int(max(-2, min(2, rate))))
        except Exception as exc:
            log('comm rate failed %r' % (exc,))

    def set_volume(self, v):
        v = float(max(0.0, min(1.0, v)))
        if abs(v - self.volume) < 0.005:
            return
        self.volume = v
        self.com.set_volume(int(v * 100))
        if self.ps is not None:
            self.ps.set_volume(int(v * 100))

    def stop(self):
        self.com.stop()
        if self.ps is not None:
            self.ps.stop()

    def describe(self):
        if self.volume <= 0.01:
            return 'مقفول (الصوت على صفر)'
        if self.com.ok:
            return 'SAPI من جوه اللعبة'
        if self.ps is not None and self.ps.ok:
            return 'SAPI باورشل'
        if self.ps is None:
            return 'مقفول (مفيش صوت ويندوز)'
        return 'مقفول (باورشل مش راضي يشتغل)'
        return 'مقفول'


    # ---------- التعليق عن طريق مكسر اللعبة ----------

    def _co_init(self):
        """COM لازم يتهيّأ في كل خيط بيستخدم comtypes، وإلا SAPI بيفشل في الخلفية."""
        try:
            import comtypes
            comtypes.CoInitialize()
            return True
        except Exception as exc:
            log('coinitialize failed %r' % (exc,))
            return False

    def render_to_wav_ps(self, text, path):
        """تسجيل الجملة بصوت ويندوز عن طريق PowerShell (System.Speech).

        بديل لـcomtypes: لو COM مش راضي يشتغل على جهاز، ده المسار التاني
        اللي بيطلّع نفس صوت ويندوز في ملف WAV.
        """
        if not sys.platform.startswith('win'):
            return None
        txt = path + '.txt'
        try:
            with open(txt, 'w', encoding='utf-8') as fh:
                fh.write(str(text))
        except Exception as exc:
            log('ps render: cannot write text %r' % (exc,))
            return None
        ps = ("Add-Type -AssemblyName System.Speech; "
              "$t = Get-Content -Raw -Encoding UTF8 '%s'; "
              "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              "try { $s.Rate = %d } catch {}; "
              "try { if ('%s' -ne '') { $s.SelectVoice('%s') } } catch {}; "
              "$s.SetOutputToWaveFile('%s'); $s.Speak($t); $s.Dispose()"
              % (txt.replace("'", "''"), int(max(-10, min(10, getattr(self, 'rate', 0) * 2))),
                 (self.voice_desc or '').replace("'", "''"),
                 (self.voice_desc or '').replace("'", "''"),
                 path.replace("'", "''")))
        try:
            _kw = {}
            if sys.platform.startswith('win'):
                # من غير ده ويندوز بيفتح نافذة كونسول لحظة لكل جملة: باسام شافها
                # بتظهر وتقفل في نص الماتش.
                _kw['creationflags'] = 0x08000000   # CREATE_NO_WINDOW
            r = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps],
                               capture_output=True, timeout=25, **_kw)
        except Exception as exc:
            log('ps render failed %r' % (exc,))
            return None
        finally:
            try:
                os.remove(txt)
            except Exception:
                pass
        if r.returncode != 0 or not os.path.exists(path):
            log('ps render rc=%s err=%s' % (r.returncode, (r.stderr or b'')[:200]))
            return None
        try:
            info = _measure_wav(path)
        except Exception:
            info = {}
        if not info or info.get('peak', 0) < 300 or info.get('seconds', 0) < 0.15:
            log('ps render: file looks silent %r' % (info,))
            return None
        self.last_render = info
        self.last_backend = 'powershell'
        return path

    def render_to_wav(self, text, path=None):
        """بيسجّل الجملة بصوت ويندوز في ملف WAV ويرجّع مساره.

        ليه: الكلام المباشر من SAPI بيروح لجهاز الصوت الافتراضي، وساعات
        المكسر بيبقى ماسك الجهاز فيطلع صامت. التسجيل في ملف وتشغيله
        بالمكسر بيخلي التعليق يمشي على نفس مسار الأصوات اللي بيسمعها.
        """
        got = self._render_piper(text)
        if got:
            return got
        if not sys.platform.startswith('win'):
            return None
        try:
            import comtypes.client
        except Exception as exc:
            log('comm render: no comtypes %r' % (exc,))
            return None
        path = path or os.path.join(os.environ.get('TEMP', '.'), 'kora-comm-line.wav')
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            pass
        stream = None
        self._co_init()
        try:
            voice = comtypes.client.CreateObject('SAPI.SpVoice')
            stream = comtypes.client.CreateObject('SAPI.SpFileStream')
            try:
                stream.Open(path, 3, False)
            except Exception:
                stream.Open(path, 3)
            voice.AudioOutputStream = stream
            try:
                voice.Volume = 100
                voice.Rate = int(max(-2, min(2, getattr(self, 'rate', 0))))
            except Exception:
                pass
            try:
                self._pick_voice_on(voice)
            except Exception:
                pass
            voice.Speak(str(text), 0)
            try:
                stream.Close()
            except Exception:
                pass
            stream = None
        except Exception as exc:
            log('comm render failed %r (trying powershell)' % (exc,))
            self.last_error = repr(exc)
            return self.render_to_wav_ps(text, path)
        finally:
            try:
                if stream is not None:
                    stream.Close()
            except Exception:
                pass
        try:
            info = _measure_wav(path)
        except Exception:
            info = {}
        if info and (info.get('peak', 0) < 300 or info.get('seconds', 0) < 0.15):
            log('comm render: file looks silent %r (trying powershell)' % (info,))
            self.last_error = 'silent file %r' % (info,)
            return self.render_to_wav_ps(text, path)
        self.last_render = info
        self.last_backend = 'comtypes'
        return path

    def _pick_voice_on(self, voice):
        """بيختار نفس صوت المعلق المختار للكلام المباشر."""
        want = (self.language or 'ar')[:2].lower()
        try:
            voices = voice.GetVoices()
        except Exception:
            return
        if self.voice_desc:
            for i in range(getattr(voices, 'Count', 0)):
                tok = voices.Item(i)
                try:
                    desc = tok.GetDescription() or ''
                except Exception:
                    desc = ''
                if desc.strip().lower() == self.voice_desc.strip().lower():
                    voice.Voice = tok
                    return
        for i in range(getattr(voices, 'Count', 0)):
            tok = voices.Item(i)
            try:
                desc = tok.GetDescription()
            except Exception:
                desc = ''
            low = desc.lower()
            if want in low or (want == 'ar' and ('arab' in low or 'ar-' in low)):
                voice.Voice = tok
                return

    # ---------- قياس حقيقي لصوت المعلق ----------
    def render_check(self, text='ده صوت المعلق جوه اللعبة.'):
        """بيخلّي صوت ويندوز نفسه يسجّل الجملة في ملف WAV ويقيسه.

        ليه: `say` بيرجع True بمجرد إن الصوت استلم الطلب، ومش دليل إن حد
        سمع حاجة. التسجيل والقياس بيقولوا إن الصوت طلع فعلاً، والطول
        والمستوى بيقولوا إنه كلام مش سكوت.
        """
        out = {'ok': False, 'backend': self.describe(), 'voice': '', 'seconds': 0.0,
               'peak': 0, 'rms': 0.0, 'path': '', 'error': '', 'render_backend': ''}
        got = self._render_piper(text)
        if got:
            out.update(_measure_wav(got))
            out.update({'ok': True, 'backend': 'piper', 'voice': 'ar_JO-kareem-low',
                        'render_backend': 'piper', 'path': got, 'error': ''})
            return out
        if not sys.platform.startswith('win'):
            out['error'] = 'not windows'
            return out
        try:
            import comtypes.client
        except Exception as exc:
            out['error'] = 'comtypes: %r' % (exc,)
            # من غير comtypes: باورشل ممكن يطلّع الصوت برضه
            p2 = os.path.join(os.environ.get('TEMP', '.'), 'kora-comm-check.wav')
            got = self.render_to_wav_ps(text, p2)
            if got:
                out.update(_measure_wav(got))
                out['path'] = got
                out['render_backend'] = 'powershell'
                out['ok'] = bool(out['seconds'] >= 0.4 and out['peak'] > 400)
                out['error'] = ''
            return out
        path = os.path.join(os.environ.get('TEMP', '.'), 'kora-comm-check.wav')
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            pass
        voice = None
        stream = None
        try:
            voice = comtypes.client.CreateObject('SAPI.SpVoice')
            stream = comtypes.client.CreateObject('SAPI.SpFileStream')
            try:
                stream.Open(path, 3, False)
            except Exception:
                stream.Open(path, 3)
            voice.AudioOutputStream = stream
            try:
                voice.Volume = 100
                voice.Rate = 0
            except Exception:
                pass
            try:
                out['voice'] = voice.Voice.GetDescription()
            except Exception:
                out['voice'] = ''
            voice.Speak(str(text), 0)
            try:
                stream.Close()
            except Exception:
                pass
            stream = None
        except Exception as exc:
            out['error'] = repr(exc)
            log('comm render_check failed %r' % (exc,))
            return out
        finally:
            try:
                if stream is not None:
                    stream.Close()
            except Exception:
                pass
        try:
            out.update(_measure_wav(path))
            out['path'] = path
        except Exception as exc:
            out['error'] = 'measure: %r' % (exc,)
            return out
        out['ok'] = bool(out['seconds'] >= 0.4 and out['peak'] > 400)
        out['render_backend'] = 'comtypes'
        if not out['ok']:
            # الملف طلع ساكت: بنجرب باورشل قبل ما نقول إن الصوت مش شغال
            p2 = os.path.join(os.environ.get('TEMP', '.'), 'kora-comm-check-ps.wav')
            got = self.render_to_wav_ps(text, p2)
            if got:
                out.update(_measure_wav(got))
                out['path'] = got
                out['render_backend'] = 'powershell'
                out['ok'] = bool(out['seconds'] >= 0.4 and out['peak'] > 400)
                out['error'] = ''
        return out


    def close(self):
        self.com.close()
        if self.ps is not None:
            self.ps.close()

class EspeakBackend:
    """صوت المعلق المضموم: espeak-ng جوّه اللعبة، ترخيص GPL، مفيش نت ومفيش تنزيل.

    بيسجّل الجملة في الذاكرة (WAV) ويرجّعها، فمفيش ملف بيتكتب على القرص لكل جملة.
    """

    def __init__(self, folder=None):
        self.folder = folder or os.path.join(BASE, 'espeak')
        self.binary = os.path.join(self.folder, 'espeak_ng.exe')
        self.data = os.path.join(self.folder, 'espeak-ng-data')
        self.voice = 'ar'
        self.ok = os.path.exists(self.binary) and os.path.isdir(self.data)
        self.report = {}

    def ready(self):
        return bool(self.ok)

    def render(self, text, timeout=6.0):
        """WAV في الذاكرة. بيرفع استثناء لو فشل، ومابيستناش أكتر من timeout."""
        import subprocess
        if not self.ok:
            raise RuntimeError('espeak: الملفات مش موجودة')
        env = dict(os.environ)
        env['ESPEAK_DATA_PATH'] = self.data
        kw = {}
        if sys.platform.startswith('win'):
            kw['creationflags'] = 0x08000000
        p = subprocess.run([self.binary, '-v', self.voice, '--stdout', str(text)],
                           capture_output=True, timeout=timeout, env=env, **kw)
        out = p.stdout or b''
        if len(out) < 64 or out[:4] != b'RIFF':
            raise RuntimeError('espeak: مفيش صوت (%s)' % ((p.stderr or b'')[-120:].decode('utf-8', 'replace'),))
        return out

    def self_check(self):
        """تشخيص أول مرة: بيقول بصراحة إذا كان شغال، وأنهي صوت، وأول جملة طلعت."""
        res = {'ok': False, 'binary': self.binary, 'data': self.data,
               'voice': self.voice, 'seconds': 0.0, 'error': ''}
        try:
            wav = self.render('الكورة في النص.')
            import io as _io
            import wave as _wave
            with _wave.open(_io.BytesIO(wav)) as w:
                res['seconds'] = round(w.getnframes() / float(w.getframerate() or 1), 2)
            res['ok'] = res['seconds'] >= 0.3
        except Exception as exc:
            res['error'] = repr(exc)[:200]
        self.report = res
        return res
