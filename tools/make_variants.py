import wave, numpy as np, os, sys

CENTS = [-15, -9, -3, 3, 9, 15]
REFLECT_MS = [3, 5, 7, 9, 11, 13]

def read16(path):
    w = wave.open(path, 'rb')
    n, ch, sr, sw = w.getnframes(), w.getnchannels(), w.getframerate(), w.getsampwidth()
    raw = w.readframes(n); w.close()
    assert sw == 2, 'only 16-bit here'
    d = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0
    return d.reshape(-1, ch), sr

def write16(path, d, sr):
    d = np.clip(d, -1.0, 1.0)
    i = np.round(d * 32767.0).astype('<i2')
    w = wave.open(path, 'wb')
    w.setnchannels(d.shape[1]); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(i.tobytes()); w.close()

def resample(x, factor):
    n_old = x.shape[0]
    n_new = max(2, int(round(n_old / factor)))
    idx = np.linspace(0, n_old - 1, n_new)
    out = np.empty((n_new, x.shape[1]), dtype=np.float32)
    t = np.arange(n_old)
    for c in range(x.shape[1]):
        out[:, c] = np.interp(idx, t, x[:, c]).astype(np.float32)
    return out

def fit_length(x, n):
    if x.shape[0] >= n:
        return x[:n]
    pad = np.zeros((n - x.shape[0], x.shape[1]), dtype=np.float32)
    return np.vstack([x, pad])

def make_variant(x, sr, i):
    f = 2.0 ** (CENTS[i] / 1200.0)
    y = fit_length(resample(x, f), x.shape[0])
    # كل نسخة بتتحط في مكان مختلف: انعكاس مبكر مختلف لكل قناة،
    # وفرق توقيت صغير بين اليمين والشمال بيدي عرض ستيريو حقيقي.
    dL = int(sr * (REFLECT_MS[i]) / 1000.0)
    dR = int(sr * (REFLECT_MS[i] + 1.5 + 0.7 * i) / 1000.0)
    gL = 0.16 + 0.02 * i
    gR = 0.22 - 0.015 * i
    out = y.copy()
    if 0 < dL < y.shape[0]:
        out[dL:, 0] += y[:-dL, 0] * gL
    if 0 < dR < y.shape[0]:
        out[dR:, 1] += y[:-dR, 1] * gR
    # فرق توقيت صغير بين القناتين (0.15 لـ 0.45 مللي ثانية)
    itd = int(sr * (0.00015 + 0.00006 * i))
    if itd > 0:
        shifted = np.zeros_like(out)
        shifted[itd:, 1] = out[:-itd, 1]
        shifted[:, 0] = out[:, 0]
        out = shifted
    y = out
    # لو القناتين بقوا متعاكسين في الطور، بنخلط شوية من الأصل لحد ما
    # الارتباط يرجع في المدى الطبيعي (بين 0.25 و 0.85) عشان الصوت مايبقاش
    # رفيع أو غريب لو اتسمع في مونو.
    for _ in range(8):
        c = float(np.corrcoef(y[:, 0], y[:, 1])[0, 1])
        if 0.25 <= c <= 0.85:
            break
        if c < 0.25:
            y = 0.6 * y + 0.4 * fit_length(x, y.shape[0])
        else:
            break
    peak0 = float(np.abs(x).max()) or 1.0
    peak = float(np.abs(y).max()) or 1.0
    y *= peak0 / peak * 0.98
    return y

def main(names):
    for name in names:
        src = name + '.wav'
        x, sr = read16(src)
        print('%s: %d ch %d Hz %.2fs peak %.3f' % (name, x.shape[1], sr, x.shape[0]/sr, np.abs(x).max()))
        for i in range(6):
            y = make_variant(x, sr, i)
            out = '%s_%d.wav' % (name, i + 1)
            write16(out, y, sr)

if __name__ == '__main__':
    main(sys.argv[1:])
