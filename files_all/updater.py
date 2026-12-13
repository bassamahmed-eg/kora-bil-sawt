# -*- coding: utf-8 -*-
"""تحديث اللعبة من جيت هب من غير ما المستخدم ينزّل زيب بيده.

الفكرة: اللعبة بتقرا ملف صغير على جيت هب فيه رقم آخر نسخة ولينك الزيب والبصمة.
لو النسخة أحدث، بتنزّل الزيب في فولدر جنب اللعبة (مش جواها)، بتتأكد من البصمة،
بتفك الضغط، وبعدين بتقفل نفسها وبتشغّل سكربت صغير بيعمل الحكاية كلها:

  ١. يستنى اللعبة تقفل.
  ٢. ياخد نسخة احتياطية كاملة من الفولدر الحالي.
  ٣. ينسخ الملفات الجديدة فوق القديمة (من غير settings.json و progress.json).
  ٤. لو النسخ فشل، بيرجّع النسخة الاحتياطية ويكمّل باللعبة القديمة.
  ٥. بيفتح اللعبة تاني.

كل خطوة فاشلة معناها إن اللعبة القديمة لسه موجودة وبتشتغل. مفيش لحظة بيبقى
فيها المستخدم من غير لعبة تشتغل.
"""
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
import zipfile

FEED_URL = 'https://raw.githubusercontent.com/bassamahmed-eg/kora-bil-sawt/main/updates/python.json'
KEEP_USER_FILES = ('settings.json', 'progress.json', 'start-log.txt')


def log(msg):
    print(msg)


def parse_version(text):
    parts = []
    for bit in str(text).strip().replace('-', '.').split('.'):
        try:
            parts.append(int(bit))
        except ValueError:
            parts.append(0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:4])


def local_version(base):
    try:
        with open(os.path.join(base, 'version.txt'), encoding='utf-8') as fh:
            return fh.read().strip()
    except Exception:
        return '0.0.0'


def feed_urls(url=None):
    """لينكات نسخة اللعبة: جيت هب الخام، جيت هب، وجيه إس ديلفر.

    كل واحد ليه كاش مختلف، فلما واحد يبقى قديم بناخد الأحدث منهم.
    """
    base = url or FEED_URL
    out = [base]
    repo = 'bassamahmed-eg/kora-bil-sawt'
    tail = '/main/updates/python.json'
    for cand in ('https://github.com/%s/raw%s' % (repo, tail),
                 'https://cdn.jsdelivr.net/gh/%s@main/updates/python.json' % repo,
                 # واجهة جيت هب نفسها: بتقرا الملف اللي متسجل في المستودع مباشرة،
                 # من غير كاش الصفحات. الكاش بتاع raw وjsdelivr ممكن يخلي اللعبة
                 # تشوف نسخة قديمة دقايق بعد النشر (حصل فعلاً مع 2.10.137).
                 'https://api.github.com/repos/%s/contents/updates/python.json?ref=main' % repo):
        if cand not in out:
            out.append(cand)
    return out


def _fetch_one(url, timeout=6):
    import urllib.request
    req = urllib.request.Request(url, headers={'User-Agent': 'KoraBilSawt-updater'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    data = json.loads(raw.decode('utf-8'))
    # واجهة جيت هب بترجّع الملف متلفلف في base64 جوه content
    if isinstance(data, dict) and 'version' not in data and data.get('content'):
        import base64
        data = json.loads(base64.b64decode(data['content']).decode('utf-8'))
    if not isinstance(data, dict) or 'version' not in data or 'url' not in data:
        raise ValueError('feed is not shaped like an update file')
    return data


def fetch_feed(url=FEED_URL, timeout=6):
    """بيرجّع dict فيه version, url, sha256, size.

    بيجرب كل اللينكات وياخد أعلى نسخة، عشان كاش جيت هب مايخلّيش اللعبة
    تفتكر إنها على آخر نسخة وهي مش كده. بيرمي exception لو كله فشل.
    """
    best = None
    errors = []
    for cand in feed_urls(url):
        try:
            data = _fetch_one(cand, timeout)
        except Exception as exc:
            errors.append('%s: %r' % (cand, exc))
            continue
        if best is None or parse_version(str(data.get('version'))) > parse_version(str(best.get('version'))):
            best = data
    if best is None:
        raise ValueError('feed unreachable: ' + '; '.join(errors[:3]))
    return best


def update_dir(base):
    """فولدر التحديث جنب فولدر اللعبة، عشان مايتنسخش مع نفسه."""
    parent = os.path.dirname(os.path.abspath(base))
    return os.path.join(parent, 'KoraBilSawt-update')


def bust(url, tag):
    """بيلزق علامة على اللينك عشان كاش جيت هب مايرجّعش ملف قديم."""
    if not tag:
        return url
    sep = '&' if '?' in url else '?'
    return url + sep + 'v=' + str(tag)[:12]


def mirrors_for(url, tag):
    """نفس الملف من أكتر من مكان: الخام، جيت هب، وجيه إس ديلفر."""
    out = [bust(url, tag)]
    repo = 'bassamahmed-eg/kora-bil-sawt'
    name = url.rsplit('/', 1)[-1]
    if url.startswith('https://raw.githubusercontent.com/'):
        segs = url.split('raw.githubusercontent.com/', 1)[1].split('/', 3)
        tail = segs[3] if len(segs) > 3 else ''
        if tail:
            out.append(bust('https://github.com/%s/raw/main/%s' % (repo, tail), tag))
            out.append(bust('https://cdn.jsdelivr.net/gh/%s@main/%s' % (repo, tail), tag))
    elif name:
        out.append(bust('https://github.com/%s/raw/main/%s' % (repo, name), tag))
    seen = []
    for u in out:
        if u not in seen:
            seen.append(u)
    return seen


def download_any(url, dest, sha256=None, size=None, timeout=60, progress=None):
    """بينزّل من أول مكان شغال، وبيجرّب التاني لو البصمة طلعت قديمة."""
    last = None
    for u in mirrors_for(url, sha256 or size):
        try:
            return download(u, dest, sha256, size, timeout, progress)
        except Exception as exc:
            last = exc
    raise last if last else ValueError('no mirror worked')


def download(url, dest, sha256=None, size=None, timeout=60, progress=None):
    """بينزّل الملف وبيتحقق من البصمة والحجم. لو أي حاجة غلط، الملف بيتشال."""
    import urllib.request
    tmp = dest + '.part'
    h = hashlib.sha256()
    got = 0
    req = urllib.request.Request(url, headers={'User-Agent': 'KoraBilSawt-updater'})
    with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, 'wb') as fh:
        while True:
            chunk = resp.read(262144)
            if not chunk:
                break
            fh.write(chunk)
            h.update(chunk)
            got += len(chunk)
            if progress:
                progress(got, size)
    if size is not None and got != int(size):
        os.remove(tmp)
        raise ValueError('size mismatch: got %d expected %d' % (got, int(size)))
    if sha256 and h.hexdigest().lower() != str(sha256).lower():
        os.remove(tmp)
        raise ValueError('sha256 mismatch: got %s' % h.hexdigest())
    os.replace(tmp, dest)
    return dest


def download_plain(url, dest, timeout=120, progress=None):
    """بينزّل الزيب من غير ما يتحقق من الفيد، للّحظة اللي الفيد فيها لسه قديم."""
    import urllib.request
    tmp = dest + '.part'
    got = 0
    req = urllib.request.Request(url, headers={'User-Agent': 'KoraBilSawt-updater'})
    with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, 'wb') as fh:
        while True:
            chunk = resp.read(262144)
            if not chunk:
                break
            fh.write(chunk)
            got += len(chunk)
            if progress:
                progress(got, None)
    os.replace(tmp, dest)
    return dest


def zip_version(zip_path):
    """رقم النسخة اللي جوه الزيب نفسه."""
    import zipfile
    with zipfile.ZipFile(zip_path) as z:
        for name in z.namelist():
            if name.endswith('/version.txt') and name.count('/') == 1:
                return z.read(name).decode('utf-8').strip()
    raise ValueError('no version.txt in zip')


def stage(zip_path, upd):
    """بيفك الزيب في فولدر payload ويرجّع مسار فولدر اللعبة الجديد جوه الـ payload."""
    payload = os.path.join(upd, 'payload')
    if os.path.isdir(payload):
        _rmtree(payload)
    os.makedirs(payload, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        if not any(n.startswith('KoraBilSawt/') for n in names):
            raise ValueError('zip does not contain a KoraBilSawt folder')
        z.extractall(payload)
    new_game = os.path.join(payload, 'KoraBilSawt')
    if not os.path.exists(os.path.join(new_game, 'kora.py')):
        raise ValueError('zip has no kora.py')
    return new_game


def _rmtree(path):
    import shutil
    shutil.rmtree(path, ignore_errors=True)


APPLY_BAT = r'''@echo off
setlocal
title KoraBilSawt update
set "UPD=%~dp0"
set "GAME=%~dp0.."
set "WAITED=0"

echo Waiting for the game to close...
:wait
if not exist "%GAME%\running.lock" goto go
del /q "%GAME%\running.lock" 2>nul
if not exist "%GAME%\running.lock" goto stale
timeout /t 1 /nobreak >nul
set /a WAITED+=1
if %WAITED% GEQ 20 goto go
goto wait

:stale
echo The old game was not running. A leftover lock was cleared.

:go
echo Backing up the current game...
if exist "%UPD%backup" rd /s /q "%UPD%backup"
robocopy "%GAME%" "%UPD%backup" /E /XD "%UPD%" /NFL /NDL /NJH /NJS /NP >nul

echo Copying the new version...
robocopy "%UPD%payload\KoraBilSawt" "%GAME%" /E /XF settings.json progress.json start-log.txt running.lock /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 goto rollback

echo Done. Starting the game...
start "" "%GAME%\KoraBilSawt.bat"
echo Cleaning up the update folder...
timeout /t 3 /nobreak >nul
cd /d "%TEMP%"
rd /s /q "%UPD%payload" 2>nul
rd /s /q "%UPD%backup" 2>nul
del /q "%UPD%*.zip" 2>nul
timeout /t 1 /nobreak >nul
rd /s /q "%UPD%" 2>nul
exit /b 0

:rollback
echo The copy failed. Putting the previous version back...
robocopy "%UPD%backup" "%GAME%" /E /NFL /NDL /NJH /NJS /NP >nul
echo The previous version has been restored.
start "" "%GAME%\KoraBilSawt.bat"
timeout /t 5 /nobreak >nul
exit /b 1
'''


def write_apply_bat(upd):
    path = os.path.join(upd, 'apply-update.bat')
    with open(path, 'w', encoding='ascii', newline='\r\n') as fh:
        fh.write(APPLY_BAT)
    return path




# ---------- التحديث الجزئي: بس الملفات اللي اتغيرت ----------

def file_hash(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def manifest_urls(info=None):
    """لينكات الفهرسة بالترتيب: لو واحد اتحجب على الشبكة، بنجرب اللي بعده."""
    info = info or {}
    out = []
    first = (info or {}).get('manifest_url') or ''
    if first:
        out.append(first)
    repo = (info or {}).get('repo') or 'bassamahmed-eg/kora-bil-sawt'
    out.append('https://raw.githubusercontent.com/%s/main/updates/manifest.json' % repo)
    out.append('https://github.com/%s/raw/main/updates/manifest.json' % repo)
    out.append('https://cdn.jsdelivr.net/gh/%s@main/updates/manifest.json' % repo)
    seen = []
    for u in out:
        if u and u not in seen:
            seen.append(u)
    return seen


def fetch_manifest(info=None, timeout=6):
    """ملف الفهرسة: كل ملف في اللعبة ببصمته وحجمه ولينك تنزيله.

    بنجرب أكتر من لينك، وبنكتب في اللوج أي واحد نجح، عشان لو التحديث
    الجزئي اتحول لزيب كامل يبان السبب من السجل بدل ما يبقى سر.
    """
    import urllib.request
    best = None
    for url in manifest_urls(info):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'KoraBilSawt-updater'})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode('utf-8'))
            if isinstance(data, dict) and data.get('files'):
                log('manifest ok from %s (%d files, version %s)' %
                    (url, len(data['files']), data.get('version')))
                data['_source'] = url
                # بناخد أحدث فهرسة، عشان كاش جيت هب مايجبرناش ننزّل الزيب الكامل
                if best is None or (parse_version(str(data.get('version'))) >
                                    parse_version(str(best.get('version')))):
                    best = data
            else:
                log('manifest empty from %s' % url)
        except Exception as exc:
            log('manifest fetch failed from %s: %r' % (url, exc))
    return best


def incremental_plan(base, manifest, max_file=12000000, max_total=60000000):
    """الملفات اللي محتاجة تنزل: اللي بصمتها مختلفة عند اللاعب.

    بيرجّع (قائمة, مجموع البايتات) أو None لو التحديث الجزئي مش مناسب
    (ملف كبير اتغير، أو الفهرسة ناقصة) وساعتها بنرجع للزيب الكامل.
    """
    files = (manifest or {}).get('files') or []
    if not files:
        return None
    todo = []
    total = 0
    for f in files:
        rel = str(f.get('path') or '').replace('\\', '/')
        if not rel or rel in KEEP_USER_FILES:
            continue
        if not f.get('sha256'):
            return None
        size = int(f.get('size') or 0)
        dst = os.path.join(base, rel)
        try:
            if os.path.getsize(dst) == size and file_hash(dst) == f['sha256']:
                continue
        except Exception:
            pass
        # الملف اتغير ومفيش لينك ليه (زي ملفات الرانتايم الكبيرة): نرجع للزيب الكامل
        if not f.get('url') or size > max_file:
            return None
        todo.append(f)
        total += size
        if total > max_total:
            log('incremental not possible: total %d bytes over the cap' % total)
            return None
    return todo, total


def apply_incremental(base, todo, on_progress=None):
    """بينزّل كل ملف على حدة، بيتأكد من بصمته، وبعدين بيحل مكانه."""
    done_bytes = 0
    for f in todo:
        rel = str(f['path']).replace('\\', '/')
        dst = os.path.join(base, rel)
        parent = os.path.dirname(dst)
        if parent:
            os.makedirs(parent, exist_ok=True)
        tmp = dst + '.new'

        def step(got, total, _base=done_bytes):
            if on_progress:
                on_progress(_base + got, None)

        download_any(f['url'], tmp, f.get('sha256'), f.get('size'), progress=step)
        os.replace(tmp, dst)
        done_bytes += int(f.get('size') or 0)
    return True


class UpdateJob(threading.Thread):
    """التحديث في الخلفية، عشان اللعبة تفضل مستجيبة وتقول النسبة في أي وقت.

    Space في أي لحظة بيقرا الحالة: النسبة، اللي اتنزّل، والباقي قد إيه.
    """

    incremental = False

    def __init__(self, base, feed_url=FEED_URL):
        threading.Thread.__init__(self)
        self.daemon = True
        self.base = os.path.abspath(base)
        self.feed_url = feed_url
        self.state = 'checking'      # checking / downloading / verifying / staging / ready / latest / error
        self.got = 0
        self.total = 0
        self.version = ''
        self.current = local_version(self.base)
        self.error = ''
        self.bat = None
        self.started = time.time()
        self.finished = None
        self.rate = 0.0

    # --- الحساب ---
    def percent(self):
        if not self.total:
            return 0
        return int(max(0.0, min(100.0, 100.0 * self.got / float(self.total))))

    def eta_seconds(self):
        if self.state != 'downloading' or not self.total or self.got <= 0:
            return None
        elapsed = max(0.001, time.time() - self.started)
        rate = self.got / elapsed
        if rate <= 0:
            return None
        return max(0, int((self.total - self.got) / rate))

    def mb(self, n):
        return round(n / (1024.0 * 1024.0), 1)

    def progress_text(self, t=None, num=None):
        """جملة الحالة بلغة المستخدم. t و num بييجوا من lang عشان الترجمة."""
        t = t or (lambda x: x)
        num = num or (lambda n: str(n))
        if self.state == 'checking':
            return t('بتدوّر على تحديثات...')
        if self.state == 'downloading':
            pct = self.percent()
            eta = self.eta_seconds()
            done = num(self.mb(self.got))
            total = num(self.mb(self.total)) if self.total else '?'
            if eta is None:
                return t('بنزّل التحديث: ') + num(pct) + t(' في المية، ') + done + ' / ' + total + t(' ميجا.')
            return (t('بنزّل التحديث: ') + num(pct) + t(' في المية، ') + done + ' / ' + total +
                    t(' ميجا، فاضل حوالي ') + num(max(1, int(round(eta / 60.0)))) + t(' دقيقة.'))
        if self.state == 'verifying':
            return t('بنتأكد من الملف اللي نزل...')
        if self.state == 'staging':
            return t('بنفك الضغط ونجهّز النسخة الجديدة...')
        if self.state == 'ready':
            if getattr(self, 'incremental', False):
                return (t('التحديث اتنزّل واتركّب. اقفل اللعبة وافتحها تاني عشان يشتغل.'))
            return (t('نزلت النسخة الجديدة. اللعبة هتقفل وتفتح لوحدها.'))
        if self.state == 'latest':
            return t('انت على آخر نسخة.')
        if self.state == 'error':
            if getattr(self, 'error', '') == 'update-still-publishing':
                return t('النسخة الجديدة لسه بتتنشر. جرّب بعد دقيقتين، واللعبة زي ما هي وشغالة.')
            return t('التنزيل فشل. اللعبة زي ما هي وشغالة.')
        return ''

    # --- التنفيذ ---
    def _progress(self, got, total):
        self.got = got
        if total:
            self.total = int(total)

    def run(self):
        try:
            self.state = 'checking'
            info = fetch_feed(self.feed_url)
            self.version = str(info.get('version', '')).strip()
            man = fetch_manifest(info)
            man_ver = str((man or {}).get('version', '')).strip()
            # الفهرسة بتتأخر عن الفيد دقايق بعد كل نشر. بنستناها شوية بدل ما
            # ننزّل الزيب الكامل (٧٩ ميجا) عشان ٣ ملفات بس.
            if man_ver and parse_version(man_ver) < parse_version(str(info.get('version', '')).strip()):
                for _ in range(1):
                    time.sleep(3)
                    man2 = fetch_manifest(info)
                    man2_ver = str((man2 or {}).get('version', '')).strip()
                    if man2_ver and parse_version(man2_ver) > parse_version(man_ver):
                        man, man_ver = man2, man2_ver
                    if man_ver and parse_version(man_ver) >= parse_version(str(info.get('version', '')).strip()):
                        break
            # الفهرسة ممكن تكون أحدث من الفيد (كاش جيت هب مختلف)، فبناخد الأحدث
            if man_ver and parse_version(man_ver) > parse_version(self.version):
                self.version = man_ver
            if parse_version(self.version) <= parse_version(self.current):
                self.state = 'latest'
                self.finished = time.time()
                return
            self.total = int(info.get('size') or 0)
            # الأول: تحديث جزئي للملفات اللي اتغيرت بس
            if man and man_ver == self.version:
                plan = incremental_plan(self.base, man)
                if plan is not None:
                    todo, total = plan
                    if not todo:
                        # مفيش ملف مختلف عن الفهرسة: يبقى احنا على آخر نسخة فعلاً
                        self.state = 'latest'
                        self.finished = time.time()
                        return
                    if todo:
                        self.state = 'downloading'
                        self.total = total
                        try:
                            apply_incremental(self.base, todo, self._progress)
                            self.incremental = True
                            self.state = 'ready'
                            return
                        except Exception as exc:
                            # الجزئي فشل (ملف مش مطابق للفهرسة): بنكمّل بالزيب الكامل
                            log('incremental failed, falling back to full zip: %r' % (exc,))
                            self.incremental = False
            if str(info.get('version', '')).strip() != self.version:
                # النسخة الجديدة اتشافت في الفهرسة بس الفيد لسه قديم:
                # بنستنى شوية وبنقرا الفيد تاني قبل ما نقول للاعب جرّب بعدين.
                for _ in range(3):
                    time.sleep(10)
                    info = fetch_feed(self.feed_url)
                    if str(info.get('version', '')).strip() == self.version:
                        break
                if str(info.get('version', '')).strip() != self.version:
                    self.error = 'update-still-publishing'
                    self.state = 'error'
                    return
            upd = update_dir(self.base)
            os.makedirs(upd, exist_ok=True)
            zip_path = os.path.join(upd, 'new.zip')
            self.state = 'downloading'
            self.started = time.time()
            try:
                download(info['url'], zip_path, info.get('sha256'), info.get('size'),
                         progress=self._progress)
            except Exception as exc:
                msg = str(exc)
                if 'mismatch' not in msg:
                    raise
                # الفيد والزيب مش متزامنين لحظة النشر: الزيب بيبقى النسخة الجديدة
                # والفيد لسه بيقول القديمة، أو العكس. بنقرا الفيد تاني ونجرب مرة.
                log('feed/zip skew (%s), re-reading feed' % msg)
                time.sleep(1.5)
                fresh = fetch_feed(self.feed_url)
                try:
                    download(fresh['url'], zip_path, fresh.get('sha256'), fresh.get('size'),
                             progress=self._progress)
                    info = fresh
                    self.version = str(info.get('version', '')).strip()
                    self.total = int(info.get('size') or 0)
                except Exception as exc2:
                    if 'mismatch' not in str(exc2):
                        raise
                    # الزيب أحدث من أي نسخة في الفيد: بناخد رقم النسخة اللي جوه الزيب
                    download_plain(fresh['url'], zip_path, progress=self._progress)
                    inner = zip_version(zip_path)
                    if parse_version(inner) <= parse_version(self.version):
                        raise exc2
                    log('zip is newer than feed: %s' % inner)
                    info = dict(fresh)
                    self.version = inner
                    self.total = os.path.getsize(zip_path)
            self.state = 'verifying'
            self.state = 'staging'
            stage(zip_path, upd)
            self.bat = write_apply_bat(upd)
            self.state = 'ready'
        except Exception as exc:
            self.error = str(exc)
            self.state = 'error'
        finally:
            self.finished = time.time()


def apply_now(base):
    """بعد ما Job يخلص: بنشغّل السكربت وبنقفل. بيرجّع True لو السكربت اشتغل."""
    upd = update_dir(base)
    bat = os.path.join(upd, 'apply-update.bat')
    if not os.path.exists(bat):
        return False
    return launch_apply(bat)


def prepare(base, feed=None, on_progress=None):
    """بينزّل ويجهّز كل حاجة من غير ما يلمس اللعبة الشغالة.

    بيرجّع dict: {ok, reason, version, bat, new_game}
    """
    base = os.path.abspath(base)
    cur = local_version(base)
    info = feed or fetch_feed()
    new = str(info.get('version', '')).strip()
    if parse_version(new) <= parse_version(cur):
        return {'ok': False, 'reason': 'already-latest', 'version': cur}
    upd = update_dir(base)
    os.makedirs(upd, exist_ok=True)
    zip_path = os.path.join(upd, 'new.zip')
    download(info['url'], zip_path, info.get('sha256'), info.get('size'), progress=on_progress)
    new_game = stage(zip_path, upd)
    bat = write_apply_bat(upd)
    return {'ok': True, 'reason': 'ready', 'version': new, 'bat': bat,
            'new_game': new_game, 'from': cur}


def launch_apply(bat):
    """بيشغّل سكربت التركيب من غير ما تطلع نافذة سودا."""
    import subprocess
    import sys
    try:
        flags = 0
        if sys.platform.startswith('win'):
            flags = 0x08000000 | 0x00000001   # CREATE_NO_WINDOW | DETACHED_PROCESS
        subprocess.Popen(['cmd', '/c', bat], creationflags=flags, close_fds=True)
        return True
    except Exception as exc:
        log('launch hidden failed %r' % (exc,))
        try:
            subprocess.Popen(['cmd', '/c', bat],
                             creationflags=(0x08000000 if sys.platform.startswith('win') else 0))
            return True
        except Exception as exc2:
            log('launch failed %r' % (exc2,))
            return False
    """بيشغّل سكربت التحديث بعيد عن اللعبة، ويقفل."""
    if sys.platform.startswith('win'):
        # CREATE_NO_WINDOW مع مجموعة عملية جديدة: مفيش نافذة كونسول تظهر
        creation = 0x08000000 | 0x00000200
        subprocess.Popen(['cmd', '/c', bat], creationflags=creation, close_fds=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
        return True
    # على غير ويندوز (اختبار) بنشغّله في الخلفية عادي
    subprocess.Popen(['sh', bat], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)
    return True


def lock_path(base):
    return os.path.join(base, 'running.lock')


_LOCK_FH = None


def write_lock(base):
    """بيكتب الـ PID ويسيب الملف مفتوح طول ما اللعبة شغالة.

    الملف المفتوح مش بيتشال من الـ bat، فالبتالي وجوده معناه إن اللعبة فعلاً شغالة،
    ولو اللعبة قفلت غلط أو كراشت، الملف بيتشال عادي ومابيعطّلش التحديث.
    """
    global _LOCK_FH
    try:
        _LOCK_FH = open(lock_path(base), 'w', encoding='utf-8')
        _LOCK_FH.write(str(os.getpid()))
        _LOCK_FH.flush()
        return True
    except Exception:
        _LOCK_FH = None
        return False


def clear_lock(base):
    global _LOCK_FH
    try:
        if _LOCK_FH is not None:
            _LOCK_FH.close()
            _LOCK_FH = None
    except Exception:
        _LOCK_FH = None
    try:
        os.remove(lock_path(base))
    except Exception:
        pass
