#!/usr/bin/env python3
"""تجهيز أصوات حقيقية للعبة من باك CC0.

بيشتغل على أي فولدر فيه ملفات WAV/MP3 نزلت من باك رخصته اتأكدت.
بيطبع جدول: الملف، الطول، أعلى مستوى، متوسط المستوى — عشان أي ملف ساكت
أو قصير أوي يتبان قبل ما يدخل اللعبة. مفيش توليد ولا تعديل على الطابع.

الاستخدام:
    python3 sounds_prep.py /downloads/football-stadium-pack
    python3 sounds_prep.py /downloads/pack --convert     # يحوّل لـ48k ستيريو
"""
import os
import struct
import subprocess
import sys
import wave


def measure(path):
    with wave.open(path, 'rb') as wf:
        frames = wf.getnframes()
        rate = wf.getframerate() or 1
        width = wf.getsampwidth()
        raw = wf.readframes(min(frames, rate * 20))
    seconds = frames / float(rate)
    peak = 0
    total = 0.0
    count = 0
    if width == 2:
        for (v,) in struct.iter_unpack('<h', raw[:len(raw) - (len(raw) % 2)]):
            a = v if v >= 0 else -v
            peak = max(peak, a)
            total += float(v) * v
            count += 1
    elif width == 1:
        for (v,) in struct.iter_unpack('<B', raw):
            v -= 128
            peak = max(peak, abs(v))
            total += float(v) * v
            count += 1
    rms = (total / count) ** 0.5 if count else 0.0
    return seconds, peak, rms, rate, width


def convert(src, dst):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src,
                    '-ar', '48000', '-ac', '2', dst], check=True)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    root = sys.argv[1]
    do_convert = '--convert' in sys.argv
    rows = []
    for dirpath, _dirs, files in os.walk(root):
        for name in sorted(files):
            low = name.lower()
            if not (low.endswith('.wav') or low.endswith('.mp3') or low.endswith('.flac')):
                continue
            src = os.path.join(dirpath, name)
            dst = os.path.splitext(src)[0] + '-48k.wav'
            if do_convert and low.endswith(('.mp3', '.flac')):
                try:
                    convert(src, dst)
                    src = dst
                except Exception as exc:
                    rows.append((name, 'convert failed', repr(exc), '', ''))
                    continue
            if not src.lower().endswith('.wav'):
                rows.append((os.path.relpath(src, root), 'not wav yet', '', '', ''))
                continue
            try:
                sec, peak, rms, rate, width = measure(src)
            except Exception as exc:
                rows.append((os.path.relpath(src, root), 'unreadable', repr(exc), '', ''))
                continue
            flag = ''
            if sec < 0.15:
                flag = 'too short'
            elif peak < 500:
                flag = 'silent?'
            rows.append((os.path.relpath(src, root), '%.2fs' % sec, 'peak %d' % peak,
                         'rms %.0f' % rms, '%d Hz %d-bit %s' % (rate, width * 8, flag)))
    print('%-52s %-8s %-10s %-10s %s' % ('file', 'length', 'peak', 'rms', 'notes'))
    for r in rows:
        print('%-52s %-8s %-10s %-10s %s' % r)
    print('\n%d files. أي ملف عليه silent? أو too short ميتحطش في اللعبة.' % len(rows))
    return 0


if __name__ == '__main__':
    sys.exit(main())
