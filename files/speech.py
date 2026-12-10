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
import time

BASE = os.path.dirname(os.path.abspath(__file__))
LOG = []


def log(msg):
    LOG.append(msg)
    if len(LOG) > 100:
        del LOG[0]


class NvdaBackend:
    """NVDA عن طريق الـ DLL الرسمية."""

    def __init__(self):
        self.ok = False
        self.dll = None
        if not sys.platform.startswith('win'):
            return
        for name in ('nvdaControllerClient64.dll', 'nvdaControllerClient32.dll'):
            path = os.path.join(BASE, name)
            if not os.path.exists(path):
                continue
            try:
                dll = ctypes.WinDLL(path)
                dll.nvdaController_testIfRunning.restype = ctypes.c_long
                dll.nvdaController_speakText.argtypes = [ctypes.c_wchar_p]
                dll.nvdaController_speakText.restype = ctypes.c_long
                dll.nvdaController_cancelSpeech.restype = ctypes.c_long
                self.dll = dll
                self.ok = True
                return
            except Exception as exc:
                log('nvda dll fail: %s' % exc)
        log('nvda dll not found')

    def running(self):
        if not self.ok:
            return False
        try:
            return self.dll.nvdaController_testIfRunning() == 0
        except Exception:
            return False

    def say(self, text, interrupt=False):
        if not self.ok:
            return False
        try:
            if interrupt:
                self.dll.nvdaController_cancelSpeech()
            return self.dll.nvdaController_speakText(text) == 0
        except Exception:
            return False

    def stop(self):
        if self.ok:
            try:
                self.dll.nvdaController_cancelSpeech()
            except Exception:
                pass


class ScreenReaderBackend:
    """قارئ الشاشة: NVDA أو JAWS أو غيره عن طريق accessible_output2."""

    def __init__(self):
        self.ok = False
        self.out = None
        self.name = ''
        try:
            from accessible_output2.outputs.auto import Auto
            self.out = Auto()
            self.ok = True
            try:
                self.name = type(self.out.output).__name__
            except Exception:
                self.name = 'screen reader'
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
            self.proc = subprocess.Popen(
                ['powershell', '-NoProfile', '-NonInteractive', '-Command',
                 self.PS % (rate, volume, self.culture)],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=creation, encoding='utf-8', errors='replace')
            self.ok = True
        except Exception as exc:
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

    def say(self, text, interrupt=False):
        if not self.ok:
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
    """واجهة واحدة: قول الجملة، والباقي عليها هي."""

    MODES = ['auto', 'sr', 'game']

    def __init__(self, mode='auto'):
        if mode == 'nvda':
            mode = 'sr'
        self.mode = mode if mode in self.MODES else 'auto'
        self.sr = ScreenReaderBackend()
        self.nvda = NvdaBackend()
        self.sapi = SapiBackend()
        self.last = ''
        self.last_check = 0.0
        self.nvda_running = False
        self.rate_index = 1
        self.language = 'ar'
        self._check(force=True)

    def _check(self, force=False):
        now = time.time()
        if not force and now - self.last_check < 2.0:
            return
        self.last_check = now
        self.nvda_running = self.nvda.running()

    def backend_name(self):
        self._check()
        if self.mode == 'game':
            return 'game'
        if self.mode in ('auto', 'sr'):
            if self.sr.ok:
                return 'sr'
            if self.nvda_running:
                return 'nvda'
            if self.mode == 'sr':
                return 'game'
        return 'game'

    def describe(self):
        b = self.backend_name()
        if b == 'sr':
            return 'قارئ الشاشة'
        if b == 'nvda':
            return 'NVDA'
        return 'صوت اللعبة'

    def say(self, text, interrupt=False):
        if not text:
            return
        self.last = text
        log('say[%s]: %s' % (self.backend_name(), text))
        if self.backend_name() == 'sr':
            if self.sr.say(text, interrupt):
                return
        if self.backend_name() == 'nvda':
            if self.nvda.say(text, interrupt):
                return
        self.sapi.say(text, interrupt)

    def set_language(self, code):
        """لغة كلام اللعبة: بيختار صوت ويندوز اللي بنفس اللغة."""
        code = (code or 'ar')[:2]
        self.language = code
        self.sapi.set_culture(code)

    RATE_MAP = [-2, 0, 3]     # بطيء، عادي، سريع

    def set_rate(self, index):
        self.rate_index = max(0, min(2, int(index)))
        self.sapi.set_rate(self.RATE_MAP[self.rate_index])

    def stop(self):
        self.sr.stop()
        self.nvda.stop()
        self.sapi.stop()

    def close(self):
        self.sapi.close()


class Commentator:
    """المعلق: طبقة صوت لوحدها، مش قارئ الشاشة، وبمستوى صوت مستقل عن الكلام والقوائم.

    بيشتغل على SAPI في ويندوز. لو مش موجود (زي لينكس وقت الاختبار) بيسكت بهدوء
    وبيقول إنه مقفول، عشان الإعداد يبان في التشخيص بدل ما يفضل سر.
    """

    def __init__(self, volume=0.8, language='ar'):
        self.volume = float(max(0.0, min(1.0, volume)))
        self.language = (language or 'ar')[:2]
        self.backend = SapiBackend(rate=0, volume=int(self.volume * 100), culture=self.language)

    def say(self, text, interrupt=False):
        if not text or self.volume <= 0.01:
            return False
        return self.backend.say(text, interrupt)

    def set_language(self, code):
        code = (code or 'ar')[:2]
        if code == self.language:
            return
        self.language = code
        self.backend.set_culture(code)

    def set_volume(self, v):
        v = float(max(0.0, min(1.0, v)))
        if abs(v - self.volume) < 0.005:
            return
        self.volume = v
        self.backend.set_volume(int(v * 100))

    def stop(self):
        self.backend.stop()

    def describe(self):
        return 'SAPI' if self.backend.ok else 'مقفول'

    def close(self):
        self.backend.close()
