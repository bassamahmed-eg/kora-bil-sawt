# -*- coding: utf-8 -*-
"""معالجة الصوت: ستيريو حقيقي باتساع، فرق توقيت بين الودانين، بُعد، وصدى استاد.

كله numpy، من غير أي مكتبة تانية. بيشتغل على buffers float32 شكلها (n,) أو (n, 2).
"""
import numpy as np

SR = 48000
MAX_ITD = 0.00065      # أقصى فرق توقيت بين الودانين: ٠٫٦٥ مللي ثانية


def to_stereo(buf):
    a = np.asarray(buf, dtype=np.float32)
    if a.ndim == 1:
        a = np.stack([a, a], axis=1)
    return a


def equal_power(pan):
    pan = float(max(-1.0, min(1.0, pan)))
    ang = (pan + 1.0) * np.pi / 4.0
    return float(np.cos(ang)), float(np.sin(ang))


def _delay(x, samples):
    """تأخير بكسر من العينة، بتداخل خطي."""
    n = len(x)
    d = int(np.floor(samples))
    frac = samples - d
    out = np.zeros_like(x)
    if d >= n:
        return out
    if d > 0:
        out[d:] = x[:n - d] * (1.0 - frac)
        if frac > 0 and d + 1 < n:
            out[d + 1:] += x[:n - d - 1] * frac
    else:
        out[:] = x * (1.0 - frac)
    return out


def spatialise(buf, pan=0.0, width=1.0):
    """ستيريو: مستوى متساوي القوة + فرق توقيت حقيقي (ITD) حسب الاتجاه."""
    src = to_stereo(buf)
    mono = src.mean(axis=1)
    pan = float(max(-1.0, min(1.0, pan))) * float(max(0.0, min(1.0, width)))
    gl, gr = equal_power(pan)
    itd = -pan * MAX_ITD * SR          # يمين = الودن اليمين تسبق
    left = _delay(mono, max(0.0, itd))
    right = _delay(mono, max(0.0, -itd))
    out = np.stack([left * gl, right * gr], axis=1)
    # نحافظ على الأصل لو الملف أصلاً ستيريو ومش مونو
    if src.shape[1] == 2 and not np.allclose(src[:, 0], src[:, 1], atol=1e-4):
        out[:, 0] += src[:, 0] * 0.35 * (1.0 - abs(pan))
        out[:, 1] += src[:, 1] * 0.35 * (1.0 - abs(pan))
    return out.astype(np.float32)


def _lowpass(x, cutoff_hz):
    """فلاتر بسيط من الدرجة الأولى، كفاية لتخفيف البُعد."""
    cutoff_hz = float(max(200.0, min(SR / 2.2, cutoff_hz)))
    a = 1.0 - np.exp(-2.0 * np.pi * cutoff_hz / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def by_distance(buf, dist, ref=8.0):
    """أبعد = أوطى وأتخن (ترددات عالية أقل)."""
    a = to_stereo(buf)
    dist = float(max(0.5, dist))
    gain = ref / (ref + dist)
    cutoff = 18000.0 / (1.0 + dist / 12.0)
    out = a.copy()
    if cutoff < 16000.0:
        for ch in range(2):
            out[:, ch] = _lowpass(out[:, ch], cutoff)
    return (out * gain).astype(np.float32)


def reverb(stereo, decay=0.42, mix=0.28, predelay_ms=18.0):
    """صدى استاد: ٤ كومبات + ٢ أل باص، واليمين والشمال مختلفين عشان الصورة تتوسّع."""
    x = to_stereo(stereo)
    n = len(x)
    out = np.zeros_like(x)
    combs = [(0.0297, 0.0), (0.0371, 0.7), (0.0411, -0.7), (0.0437, 1.0)]
    pre = int(predelay_ms * SR / 1000.0)
    for ch in range(2):
        sig = x[:, ch].copy()
        if pre and pre < n:
            sig = np.concatenate([np.zeros(pre, dtype=np.float32), sig[:n - pre]])
        wet = np.zeros(n, dtype=np.float32)
        for delay_s, sign in combs:
            d = int(delay_s * SR) + (7 if ch else 0)
            fb = decay + 0.03 * sign
            y = np.zeros(n, dtype=np.float32)
            for i in range(d, n):
                y[i] = sig[i - d] + fb * y[i - d]
            wet += y / len(combs)
        for delay_s in (0.005, 0.0017):
            d = int(delay_s * SR) + (3 if ch else 0)
            y = wet.copy()
            for i in range(d, n):
                y[i] = wet[i] + (-0.5) * y[i - d]
            wet = y
        out[:, ch] = x[:, ch] * (1.0 - mix) + wet * mix * 0.6
    peak = float(np.max(np.abs(out))) or 1.0
    if peak > 1.0:
        out /= peak
    return out.astype(np.float32)


def render(buf, pan=0.0, dist=8.0, width=1.0, wet=0.0):
    """السلسلة كاملة: بُعد، اتجاه، وبعدين صدى لو مطلوب."""
    a = by_distance(buf, dist)
    a = spatialise(a, pan, width)
    if wet > 0:
        a = reverb(a, mix=wet)
    return a


def measure(stereo):
    """قياسات بنستخدمها في الاختبار: توازن الودانين، فرق التوقيت، الطاقة العالية."""
    a = to_stereo(stereo).astype(np.float64)
    l, r = a[:, 0], a[:, 1]
    rms_l = float(np.sqrt(np.mean(l ** 2)))
    rms_r = float(np.sqrt(np.mean(r ** 2)))
    if rms_l > 1e-9 and rms_r > 1e-9:
        c = np.correlate(l - l.mean(), r - r.mean(), mode='full')
        lag = int(np.argmax(np.abs(c)) - (len(l) - 1))
    else:
        lag = 0
    spec = np.abs(np.fft.rfft(l + r))
    freqs = np.fft.rfftfreq(len(l), 1.0 / SR)
    hi = float(np.sum(spec[freqs > 6000] ** 2))
    tot = float(np.sum(spec ** 2)) or 1.0
    corr = 0.0
    if rms_l > 1e-9 and rms_r > 1e-9:
        corr = float(np.corrcoef(l, r)[0, 1])
    return {'rms_l': round(rms_l, 4), 'rms_r': round(rms_r, 4),
            'ratio_lr': round(rms_l / (rms_r or 1e-9), 3),
            'itd_samples': lag, 'itd_ms': round(lag / SR * 1000.0, 3),
            'high_ratio': round(hi / tot, 4), 'corr': round(corr, 3)}
